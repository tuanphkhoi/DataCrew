from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
BASE_DATA_DIR = REPO_ROOT / "data"

RAW_CSV_PATH = BASE_DATA_DIR / "bds_hcm_du_lieu_tho.csv"
PRICE_VND_CSV_PATH = BASE_DATA_DIR / "bds_hcm_du_lieu_gia_vnd.csv"
CLEAN_CSV_PATH = BASE_DATA_DIR / "bds_hcm_du_lieu_sach_tuan3.csv"


def run_t01_data_cleaning():
    print("=" * 65)
    print(" BẮT ĐẦU KIỂM THỬ T01: DATA CLEANING & QUALITY TEST")
    print("=" * 65)

    df_raw = pd.read_csv(RAW_CSV_PATH)
    df_price = pd.read_csv(PRICE_VND_CSV_PATH)
    df_clean = pd.read_csv(CLEAN_CSV_PATH)

    print(
        f"📁 Raw: {len(df_raw)} dòng | "
        f"Giá VNĐ: {len(df_price)} dòng | "
        f"Sạch (Tuần 3): {len(df_clean)} dòng"
    )
    assert len(df_raw) > 0 and len(df_clean) > 0, "❌ File dữ liệu rỗng!"

    # 1. Kiểm tra cột bắt buộc ở bản dữ liệu sạch tuần 3
    expected_clean_cols = ["listing_id", "area_name", "area_m2", "bedrooms", "price_vnd", "source"]
    missing_cols = [c for c in expected_clean_cols if c not in df_clean.columns]
    assert not missing_cols, f"❌ Thiếu cột ở file sạch: {missing_cols}"

    # 2. Kiểm tra thiếu giá trị (NaN) ở các trường trọng yếu
    assert df_clean["listing_id"].notna().all(), "❌ Có listing_id bị NaN!"
    assert df_clean["area_name"].notna().all(), "❌ Có area_name bị NaN!"
    assert df_clean["area_m2"].notna().all(), "❌ Có area_m2 bị NaN!"
    assert df_clean["bedrooms"].notna().all(), "❌ Có bedrooms bị NaN!"
    assert df_clean["price_vnd"].notna().all(), "❌ Có price_vnd bị NaN!"

    # 3. Kiểm tra miền giá trị hợp lệ
    assert (df_clean["area_m2"] > 0).all(), "❌ Phát hiện area_m2 <= 0!"
    assert (df_clean["bedrooms"] >= 0).all(), "❌ Phát hiện bedrooms < 0!"
    assert (df_clean["price_vnd"] > 0).all(), "❌ Phát hiện price_vnd <= 0!"

    # 4. Kiểm tra không trùng lặp listing_id
    dup_ids = df_clean["listing_id"].duplicated().sum()
    assert dup_ids == 0, f"❌ Phát hiện {dup_ids} dòng trùng listing_id!"

    # 5. Kiểm tra area_name không còn dính rác địa chỉ thô
    bad_area = df_clean["area_name"].astype(str).str.contains(
        "Phường Trung Tâm|TPHCM|TP.HCM|Thành phố", case=False, na=False
    ).sum()
    assert bad_area == 0, f"❌ Phát hiện {bad_area} dòng area_name chưa bóc tách sạch!"

    # 6. Kiểm tra cột price_vnd tồn tại và hợp lệ ở file giá VNĐ
    assert "price_vnd" in df_price.columns, "❌ Thiếu cột price_vnd ở bds_hcm_du_lieu_gia_vnd.csv!"
    assert (df_price["price_vnd"].dropna() > 0).all(), "❌ Có giá trị price_vnd <= 0 ở file giá VNĐ!"

    print("✅ T01 PASSED: Dữ liệu thô, file giá VNĐ và file sạch tuần 3 đều hợp lệ.")


if __name__ == "__main__":
    run_t01_data_cleaning()
