"""M5 - Danh gia baseline va mo hinh da chot tren cung tap Test.

Chay tu thu muc goc repository:
    python src/model/evaluate.py

Script dung cung cach lam sach va seed=42 trong train.py, fit preprocessing
chi tren Train, chon Ridge theo cau hinh hien tai trong train.py, fit lai tren
Train+Validation va danh gia tren Test. Khong dung Test de chon tham so.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/bds_hcm_du_lieu_sach_tuan3.csv"
NUM = ["area_m2", "bedrooms"]
CAT = ["area_name"]
TARGET = "price_vnd"
ID = "listing_id"
SEED = 42


def metrics(y_true, y_pred):
    return {
        "MAE_VND": float(mean_absolute_error(y_true, y_pred)),
        "RMSE_VND": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": float(r2_score(y_true, y_pred))
    }


def main():
    df = pd.read_csv(DATA)
    required = [ID] + NUM + CAT + [TARGET]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Thieu cot: {missing}")
    df = df[required].copy().dropna(subset=[ID, TARGET])
    df = df.drop_duplicates(subset=[ID])
    for col in NUM + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[TARGET])
    df = df[(df["area_m2"] > 0) & (df[TARGET] > 0)]

    rng = np.random.default_rng(SEED)
    indices = rng.permutation(df.index.to_numpy())
    n_train = int(len(indices)*0.70)
    n_val = int(len(indices)*0.15)
    train_ids = indices[:n_train]
    val_ids = indices[n_train:n_train+n_val]
    test_ids = indices[n_train+n_val:]
    train = df.loc[train_ids].copy()
    val = df.loc[val_ids].copy()
    test = df.loc[test_ids].copy()

    X_cols = NUM + CAT
    baseline = float(train[TARGET].median())
    baseline_pred = np.full(len(test), baseline)

    preprocessor = ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ]), NUM),
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore"))
        ]), CAT)
    ])
    model = Pipeline([
        ("preprocessing", preprocessor),
        ("model", Ridge(alpha=1.0))
    ])
    train_val = pd.concat([train, val], axis=0)
    model.fit(train_val[X_cols], train_val[TARGET])
    model_pred = model.predict(test[X_cols])

    rows = []
    for name, pred in [("Baseline_Median", baseline_pred), ("Ridge", model_pred)]:
        rows.append({
            "model": name,
            **metrics(test[TARGET], pred),
            "test_rows": int(len(test)),
            "split_method": "random 70/15/15, seed=42",
            "target_unit": "VND"
        })
    metrics_df = pd.DataFrame(rows)
    metrics_df.to_csv(ROOT/"reports/metrics.csv", index=False)

    pred_df = test[[ID, "area_name", "area_m2", "bedrooms", TARGET]].copy()
    pred_df["predicted_price_vnd"] = model_pred
    pred_df["absolute_error_vnd"] = (pred_df[TARGET]-pred_df["predicted_price_vnd"]).abs()
    pred_df.to_csv(ROOT/"reports/test_predictions.csv", index=False)

    def grouped_error(frame, column, label):
        out = frame.groupby(column, dropna=False).agg(
            sample_count=(TARGET, "size"),
            MAE_VND=("absolute_error_vnd", "mean")
        ).reset_index().rename(columns={column: label})
        return out

    by_area = grouped_error(pred_df, "area_name", "area_name")
    by_bedrooms = grouped_error(pred_df, "bedrooms", "bedrooms")
    pred_df["area_group"] = pd.cut(
        pred_df["area_m2"], bins=[0, 50, 70, 90, np.inf],
        labels=["<=50 m2", "50-70 m2", "70-90 m2", ">90 m2"],
        include_lowest=True
    )
    by_area_size = grouped_error(pred_df, "area_group", "area_group")
    by_area.to_csv(ROOT/"reports/error_by_area.csv", index=False)
    by_bedrooms.to_csv(ROOT/"reports/error_by_bedrooms.csv", index=False)
    by_area_size.to_csv(ROOT/"reports/error_by_area_size.csv", index=False)

    baseline_row = metrics_df.iloc[0]
    ridge_row = metrics_df.iloc[1]
    mae_change = (baseline_row.MAE_VND-ridge_row.MAE_VND)/baseline_row.MAE_VND*100
    lines = [
        "# Phan tich sai so mo hinh (SV2)", "",
        "## Pham vi danh gia", "",
        f"- So mau sau kiem tra: {len(df)}.",
        f"- Train/Validation/Test: {len(train)}/{len(val)}/{len(test)}.",
        "- Chia ngau nhien theo seed=42, ty le 70/15/15.",
        "- Baseline va Ridge duoc danh gia tren cung tap Test.",
        "- Ridge duoc fit tren Train+Validation; tap Test khong duoc dung de fit.",
        "", "## Ket qua so sanh", "",
        "| Mo hinh | MAE (ty VND) | RMSE (ty VND) | R2 |",
        "|---|---:|---:|---:|",
        f"| Baseline median | {baseline_row.MAE_VND/1e9:.3f} | {baseline_row.RMSE_VND/1e9:.3f} | {baseline_row.R2:.4f} |",
        f"| Ridge | {ridge_row.MAE_VND/1e9:.3f} | {ridge_row.RMSE_VND/1e9:.3f} | {ridge_row.R2:.4f} |",
        "",
        f"MAE cua Ridge thay doi {mae_change:.2f}% so voi Baseline (so am nghia la MAE giam).",
        "R2 am neu xuat hien cho thay mo hinh tren tap Test kem hon du doan bang gia tri trung binh cua tap Test theo dinh nghia R2; can xem day la han che, khong nen tuyen bo mo hinh tot.",
        "", "## Sai so theo nhom", "",
        "### Theo khu vuc", "",
        "| Khu vuc | So mau | MAE (ty VND) |",
        "|---|---:|---:|"
    ]
    for _, r in by_area.iterrows():
        lines.append(f"| {r['area_name']} | {int(r['sample_count'])} | {r['MAE_VND']/1e9:.3f} |")
    lines += ["", "### Theo dien tich", "", "| Nhom dien tich | So mau | MAE (ty VND) |", "|---|---:|---:|"]
    for _, r in by_area_size.iterrows():
        lines.append(f"| {r['area_group']} | {int(r['sample_count'])} | {r['MAE_VND']/1e9:.3f} |")
    lines += ["", "### Theo so phong ngu", "", "| So phong ngu | So mau | MAE (ty VND) |", "|---|---:|---:|"]
    for _, r in by_bedrooms.iterrows():
        lines.append(f"| {r['bedrooms']} | {int(r['sample_count'])} | {r['MAE_VND']/1e9:.3f} |")
    lines += [
        "", "## Han che va cach dien giai", "",
        "- Du lieu chi co 812 mau va cac dac trung dang dung gom area_name, area_m2, bedrooms.",
        "- Chia tap la random split; tai lieu huong dan uu tien chia theo nhom can ho hoac thoi gian neu co du lieu phu hop. Hien chua co bang chung property_group_id/posted_at trong CSV sach.",
        "- MAE theo nhom co it mau chi mang tinh tham khao; khong ket luan manh tu nhom nho.",
        "- Day la bao cao danh gia lai voi cau hinh Ridge alpha=1.0 trong train.py. Neu chon tham so moi tu tune.py, can cap nhat train.py, train lai va chot lai ket qua Test theo quy trinh nghiem thu.",
        ""
    ]
    (ROOT/"reports/error_analysis.md").write_text("\n".join(lines), encoding="utf-8")
    print("Da tao reports/metrics.csv, test_predictions.csv, error_analysis.md va cac bang sai so theo nhom.")
    print(metrics_df.to_string(index=False))


if __name__ == "__main__":
    main()
