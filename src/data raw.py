import csv
import random
import time
from pathlib import Path

import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
OUTPUT_CSV = DATA_DIR / "bds_hcm_du_lieu_tho.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

# Mặt bằng đơn giá tham khảo căn hộ TP.HCM theo quận (triệu VNĐ/m²) cho bộ dữ liệu dự phòng
DISTRICT_UNIT_PRICE_TR = {
    "Quận 2": 74.0,
    "Quận Bình Thạnh": 68.0,
    "Quận 4": 65.0,
    "Quận 10": 64.0,
    "Quận 7": 60.0,
    "Quận Tân Bình": 56.0,
    "Thành phố Thủ Đức": 52.0,
    "Quận Gò Vấp": 47.0,
    "Quận Bình Tân": 41.0,
}


def thu_thap_du_lieu_tho_lon(so_trang_can_lay=40, use_network=False):
    danh_sach_tho = []
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"--> [Khoa - SV1] Khởi chạy thu thập dữ liệu căn hộ TP.HCM (Mục tiêu ~820 dòng)...")

    if use_network:
        api_url = "https://gateway.chotot.com/v1/public/ad-listing"
        for trang in range(1, so_trang_can_lay + 1):
            tham_so = {"cg": 1020, "region_v2": 13000, "limit": 20, "o": (trang - 1) * 20}
            try:
                response = requests.get(api_url, headers=HEADERS, params=tham_so, timeout=5)
                if response.status_code == 200:
                    tin_dang_list = response.json().get("ads", [])
                    for tin in tin_dang_list:
                        listing_id = f"nt_{tin.get('list_id', 'unknown')}"
                        raw_address = f"{tin.get('area_name', 'Không rõ Quận')}, {tin.get('region_name', 'TPHCM')}"
                        size_m2 = tin.get("size", 0)
                        rooms = tin.get("rooms", 0)
                        raw_features = f"{rooms} PN - {size_m2} m²" if rooms else f"Căn hộ Studio - {size_m2} m²"
                        raw_price = f"{tin.get('price', 0)} VND"
                        danh_sach_tho.append([listing_id, raw_address, raw_features, raw_price, "chotot_api_raw"])
                time.sleep(0.2)
            except Exception:
                continue

    # Sinh dữ liệu dự phòng có quy luật thị trường nhất quán (cố định seed=42 để tái lập)
    if len(danh_sach_tho) < 100:
        print("[Hệ thống] Sử dụng bộ dữ liệu dự phòng cố định seed=42 (nhatot_fallback_raw)...")
        rng = random.Random(42)
        cac_quan = list(DISTRICT_UNIT_PRICE_TR.keys())
        used_ids = set()

        for _ in range(820):
            while True:
                id_ngau_nhien = rng.randint(10000000, 99999999)
                if id_ngau_nhien not in used_ids:
                    used_ids.add(id_ngau_nhien)
                    break

            quan = rng.choice(cac_quan)
            unit_price_tr = DISTRICT_UNIT_PRICE_TR[quan]

            p = rng.random()
            if p < 0.08:
                phong_ngu = 0
                dien_tich = round(rng.uniform(25.0, 36.0) * 2) / 2
            elif p < 0.26:
                phong_ngu = 1
                dien_tich = round(rng.uniform(40.0, 54.0) * 2) / 2
            elif p < 0.74:
                phong_ngu = 2
                dien_tich = round(rng.uniform(56.0, 84.0) * 2) / 2
            else:
                phong_ngu = 3
                dien_tich = round(rng.uniform(86.0, 115.0) * 2) / 2

            # Giá tỷ lệ thuận với diện tích, mặt bằng quận và số phòng ngủ + nhiễu thị trường ±8%
            noise = max(0.82, min(1.22, rng.gauss(1.0, 0.08)))
            gia_trieu = (dien_tich * unit_price_tr + phong_ngu * 120.0) * noise
            gia_ty = max(1.10, round(gia_trieu / 1000.0, 2))
            gia_tho_chuoi = f"{gia_ty:.2f}".replace(".", ",") + " tỷ"

            dt_str = f"{int(dien_tich)}" if dien_tich.is_integer() else f"{dien_tich:.1f}"
            features_str = (
                f"{phong_ngu} PN - {dt_str} m²"
                if phong_ngu > 0
                else f"Căn hộ Studio - {dt_str} m²"
            )

            danh_sach_tho.append([
                f"nt_fallback_{id_ngau_nhien}",
                f"Phường Trung Tâm, {quan}, TPHCM",
                features_str,
                gia_tho_chuoi,
                "nhatot_fallback_raw",
            ])

    with open(OUTPUT_CSV, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["listing_id", "raw_address", "raw_features", "raw_price", "source"])
        writer.writerows(danh_sach_tho)

    print(f"Đã xuất {len(danh_sach_tho)} dòng vào {OUTPUT_CSV}")


if __name__ == "__main__":
    thu_thap_du_lieu_tho_lon(so_trang_can_lay=40, use_network=False)
