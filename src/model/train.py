# ============================================================
# M2 - XAY DUNG BASELINE DU DOAN GIA CAN HO
# Du lieu dau vao: bds_hcm_du_lieu_tho.csv
# Baseline 1: Trung vi gia tren toan bo tap Train
# Baseline 2: Trung vi gia theo khu vuc, fallback trung vi toan cuc
# ============================================================

import re
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 1. DOC DU LIEU
FILE_INPUT = "bds_hcm_du_lieu_tho.csv"
RANDOM_STATE = 42
TEST_SIZE = 0.20

df = pd.read_csv(FILE_INPUT)

# Kiem tra cac cot can thiet
required_columns = ["listing_id", "raw_address", "raw_features", "raw_price"]
for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Thieu cot bat buoc: {col}")

# 2. CHUAN HOA DU LIEU
def parse_area_name(address):
    """Lay ten khu vuc tu dia chi."""
    if pd.isna(address):
        return np.nan

    address = str(address).strip()
    address = re.sub(r",\s*TPHCM\s*$", "", address, flags=re.IGNORECASE)
    address = re.sub(r"^Phường ngẫu nhiên,\s*", "", address, flags=re.IGNORECASE)
    return address.strip()

def parse_area_m2(features):
    """Lay dien tich tu chuoi, vi du: '2 PN - 68 m²'."""
    if pd.isna(features):
        return np.nan

    match = re.search(r"(\d+(?:[.,]\d+)?)\s*m", str(features), flags=re.IGNORECASE)
    if not match:
        return np.nan

    return float(match.group(1).replace(",", "."))

def parse_bedrooms(features):
    """Lay so phong ngu; Studio duoc quy uoc la 0 phong ngu."""
    if pd.isna(features):
        return np.nan

    features = str(features)
    if re.search(r"studio", features, flags=re.IGNORECASE):
        return 0

    match = re.search(r"(\d+)\s*PN", features, flags=re.IGNORECASE)
    if match:
        return int(match.group(1))

    return np.nan

def parse_price_vnd(price):
    """Chuyen gia dang '3.2 Ty' hoac '950 Trieu' thanh VNĐ."""
    if pd.isna(price):
        return np.nan

    value = str(price).strip().lower()
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*(tỷ|ty|triệu|trieu)", value)

    if not match:
        return np.nan

    number = float(match.group(1).replace(",", "."))
    unit = match.group(2)

    if unit in ["tỷ", "ty"]:
        return number * 1_000_000_000
    else:
        return number * 1_000_000

df["area_name"] = df["raw_address"].apply(parse_area_name)
df["area_m2"] = df["raw_features"].apply(parse_area_m2)
df["bedrooms"] = df["raw_features"].apply(parse_bedrooms)
df["price_vnd"] = df["raw_price"].apply(parse_price_vnd)

# Chi giu cac dong co du thong tin can thiet
df = df.dropna(subset=["listing_id", "area_name", "price_vnd"]).copy()
df = df[df["price_vnd"] > 0].copy()

if len(df) < 5:
    raise ValueError("Khong du du lieu hop le de chia Train/Test.")

# Luu du lieu da chuan hoa de kiem tra
clean_columns = [
    "listing_id", "area_name", "area_m2", "bedrooms",
    "price_vnd", "raw_price", "source"
]
clean_columns = [c for c in clean_columns if c in df.columns]
df[clean_columns].to_csv("du_lieu_da_chuan_hoa.csv", index=False, encoding="utf-8-sig")

# 3. CHIA TRAIN VA TEST
# Luu y: file hien tai khong co property_group_id de gom cac tin cung mot can ho.
# Vi vay tam thoi chia theo listing_id; can thay bang split_manifest cua SV1 khi co.
train, test = train_test_split(
    df,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE
)

# Luu manifest de cac mo hinh khac co the dung cung mot split
manifest = pd.concat([
    train[["listing_id"]].assign(split="train"),
    test[["listing_id"]].assign(split="test")
], ignore_index=True)
manifest.to_csv("split_manifest_baseline.csv", index=False, encoding="utf-8-sig")

# 4. XAY DUNG BASELINE 1: TRUNG VI TOAN CUC
global_median = train["price_vnd"].median()
pred_global = np.full(len(test), global_median)

# 5. XAY DUNG BASELINE 2: TRUNG VI THEO KHU VUC
median_by_area = train.groupby("area_name")["price_vnd"].median()
pred_by_area = test["area_name"].map(median_by_area)

# Khu vuc chua xuat hien trong Train -> fallback ve trung vi toan cuc
pred_by_area = pred_by_area.fillna(global_median).to_numpy()

# 6. HAM DANH GIA
def evaluate_model(name, y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)

    return {
        "model": name,
        "MAE_VND": mae,
        "RMSE_VND": rmse,
        "R2": r2
    }

y_test = test["price_vnd"].to_numpy()

results = pd.DataFrame([
    evaluate_model("Baseline trung vi toan cuc", y_test, pred_global),
    evaluate_model("Baseline trung vi theo khu vuc", y_test, pred_by_area)
])

results.to_csv("ket_qua_baseline.csv", index=False, encoding="utf-8-sig")

# 7. LUU DU DOAN TUNG DONG DE PHAN TICH
predictions = test[["listing_id", "area_name", "price_vnd"]].copy()
predictions["pred_baseline_global"] = pred_global
predictions["pred_baseline_area"] = pred_by_area
predictions.to_csv("du_doan_baseline_test.csv", index=False, encoding="utf-8-sig")

# 8. IN KET QUA
print("\n========== THONG TIN DU LIEU ==========")
print("So dong hop le:", len(df))
print("So dong Train:", len(train))
print("So dong Test:", len(test))
print("So khu vuc:", df["area_name"].nunique())
print("Trung vi gia Train: {:,.0f} VNĐ".format(global_median))

print("\n========== KET QUA BASELINE ==========")
print(results.to_string(index=False, formatters={
    "MAE_VND": lambda x: f"{x:,.0f}",
    "RMSE_VND": lambda x: f"{x:,.0f}",
    "R2": lambda x: f"{x:.4f}"
}))

print("\nDa tao cac file:")
print("1. du_lieu_da_chuan_hoa.csv")
print("2. split_manifest_baseline.csv")
print("3. ket_qua_baseline.csv")
print("4. du_doan_baseline_test.csv")

# Canh bao ve nguon du lieu
if "source" in df.columns:
    print("\nNguon du lieu:")
    print(df["source"].value_counts(dropna=False).to_string())
    if df["source"].astype(str).str.contains("fallback", case=False).any():
        print("CANH BAO: Du lieu co nhan fallback. Chi nen dung de thu nghiem code,")
        print("khong xem metric nay la ket qua danh gia du lieu thi truong thuc te.")

