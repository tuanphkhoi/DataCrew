import csv
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"


def chuyen_doi_gia_vnd_tuan2():
    file_tho = DATA_DIR / "bds_hcm_du_lieu_tho.csv"
    file_sach = DATA_DIR / "bds_hcm_du_lieu_gia_vnd.csv"

    if not file_tho.exists():
        print(f"[Lỗi] Không tìm thấy file thô '{file_tho}'!")
        return

    data_xu_ly = []
    with open(file_tho, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                raw_price = row.get("raw_price", "0").lower().strip().replace(",", ".")
                match = re.search(r"[-+]?\d*\.\d+|\d+", raw_price)
                price_vnd = 0

                if match:
                    so_goc = float(match.group(0))
                    if "tỷ" in raw_price or "ty" in raw_price:
                        price_vnd = int(round(so_goc * 1_000_000_000))
                    elif "triệu" in raw_price or "trieu" in raw_price:
                        price_vnd = int(round(so_goc * 1_000_000))
                    else:
                        if so_goc < 100:
                            price_vnd = int(round(so_goc * 1_000_000_000))
                        else:
                            price_vnd = int(round(so_goc))

                data_xu_ly.append({
                    "listing_id": row.get("listing_id"),
                    "raw_address": row.get("raw_address"),
                    "raw_features": row.get("raw_features"),
                    "raw_price": row.get("raw_price"),
                    "price_vnd": price_vnd,
                    "source": row.get("source"),
                })
            except Exception:
                continue

    cac_cot = ["listing_id", "raw_address", "raw_features", "raw_price", "price_vnd", "source"]
    with open(file_sach, mode="w", encoding="utf-8-sig", newline="") as f_out:
        writer = csv.DictWriter(f_out, fieldnames=cac_cot)
        writer.writeheader()
        writer.writerows(data_xu_ly)
    print(f"[Thành công] Đã xuất '{file_sach}' ({len(data_xu_ly)} dòng)")


if __name__ == "__main__":
    chuyen_doi_gia_vnd_tuan2()
