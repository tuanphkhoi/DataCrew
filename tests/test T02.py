import os
from pathlib import Path
import re
import joblib
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
BASE_DATA_DIR = REPO_ROOT / "data"
PIPELINE_PATH = REPO_ROOT / "models" / "pipeline.joblib"
RAW_CSV_PATH = BASE_DATA_DIR / "bds_hcm_du_lieu_tho.csv"
PRICE_VND_CSV_PATH = BASE_DATA_DIR / "bds_hcm_du_lieu_gia_vnd.csv"
CLEAN_CSV_PATH = BASE_DATA_DIR / "bds_hcm_du_lieu_sach_tuan3.csv"


def parse_price_ty_to_vnd(raw_price_str):
    if pd.isna(raw_price_str):
        return None
    s = str(raw_price_str).lower().replace("tỷ", "").replace(",", ".").strip()
    try:
        return float(s) * 1_000_000_000
    except ValueError:
        return None


def parse_features(raw_feat_str):
    if pd.isna(raw_feat_str):
        return None, None
    s = str(raw_feat_str)

    if "studio" in s.lower():
        bedrooms = 0
    else:
        m_bed = re.search(r"(\d+)\s*PN", s, flags=re.IGNORECASE)
        bedrooms = int(m_bed.group(1)) if m_bed else None

    m_area = re.search(r"(\d+(?:[.,]\d+)?)\s*m", s, flags=re.IGNORECASE)
    area_m2 = float(m_area.group(1).replace(",", ".")) if m_area else None

    return bedrooms, area_m2


def run_t02_feature_and_preprocessing():
    print("=" * 65)
    print(" BẮT ĐẦU KIỂM THỬ T02: FEATURE EXTRACTION & PREPROCESSING TEST")
    print("=" * 65)

    df_raw = pd.read_csv(RAW_CSV_PATH)
    df_price = pd.read_csv(PRICE_VND_CSV_PATH)
    df_clean = pd.read_csv(CLEAN_CSV_PATH)

    # 1. Đối chiếu trích xuất đặc trưng từ raw_features sang area_m2, bedrooms
    merged_clean = pd.merge(df_raw, df_clean, on="listing_id", suffixes=("_raw", "_clean"))
    assert len(merged_clean) > 0, "❌ Không khớp listing_id giữa file thô và file sạch tuần 3!"

    if "raw_features" in merged_clean.columns:
        sample = merged_clean.dropna(subset=["raw_features"]).head(15)
        for _, row in sample.iterrows():
            exp_bed, exp_area = parse_features(row["raw_features"])
            if exp_area is not None:
                assert abs(float(row["area_m2"]) - exp_area) < 1e-6, (
                    f"❌ Lệch area_m2 ở {row['listing_id']}: {row['area_m2']} vs {exp_area}"
                )
            if exp_bed is not None:
                assert int(row["bedrooms"]) == exp_bed, (
                    f"❌ Lệch bedrooms ở {row['listing_id']}: {row['bedrooms']} vs {exp_bed}"
                )
        print("✅ Trích xuất area_m2 và bedrooms từ raw_features khớp với dữ liệu sạch.")

    # 2. Đối chiếu quy đổi giá từ raw_price sang price_vnd
    if "listing_id" in df_price.columns and "price_vnd" in df_price.columns:
        merged_price = pd.merge(df_raw, df_price, on="listing_id", suffixes=("_raw", "_vnd"))
        if "raw_price" in merged_price.columns:
            sample_p = merged_price.dropna(subset=["raw_price", "price_vnd"]).head(15)
            for _, row in sample_p.iterrows():
                exp_vnd = parse_price_ty_to_vnd(row["raw_price"])
                if exp_vnd is not None:
                    assert abs(float(row["price_vnd"]) - exp_vnd) <= 5_000_000, (
                        f"❌ Lệch price_vnd ở {row['listing_id']}: {row['price_vnd']} vs {exp_vnd}"
                    )
            print("✅ Quy đổi giá từ raw_price sang price_vnd khớp.")

    # 3. Kiểm tra pipeline.joblib (nếu đã có)
    if os.path.exists(PIPELINE_PATH):
        pipeline = joblib.load(PIPELINE_PATH)
        assert hasattr(pipeline, "predict"), "❌ Pipeline thiếu phương thức .predict()!"
        X_sample = df_clean[["area_name", "area_m2", "bedrooms"]].head(3)
        preds = pipeline.predict(X_sample)
        assert len(preds) == len(X_sample), "❌ Số lượng kết quả dự đoán không khớp!"
        print(f"✅ Nạp thành công {PIPELINE_PATH} và chạy thử .predict() ổn định.")
    else:
        print(f"ℹ️ Chưa có {PIPELINE_PATH} (đã kiểm tra xong phần biến đổi dữ liệu/đặc trưng).")

    print("✅ T02 PASSED!")


if __name__ == "__main__":
    run_t02_feature_and_preprocessing()
