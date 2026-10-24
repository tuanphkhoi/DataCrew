import csv
import os
import re

def chuyen_doi_gia_vnd_tuan2():
    file_tho = "bds_hcm_du_lieu_tho.csv"
    file_sach = "bds_hcm_du_lieu_gia_vnd.csv"
    
    if not os.path.exists(file_tho):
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
                        price_vnd = int(so_goc * 1_000_000_000)
                    elif "triệu" in raw_price or "trieu" in raw_price:
                        price_vnd = int(so_goc * 1_000_000)
                    else:
                        if so_goc < 100: price_vnd = int(so_goc * 1_000_000_000)
                        else: price_vnd = int(so_goc)
                
                data_xu_ly.append({
                    "listing_id": row.get("listing_id"),
                    "raw_address": row.get("raw_address"),
                    "raw_features": row.get("raw_features"),
                    "raw_price": row.get("raw_price"),
                    "price_vnd": price_vnd,
                    "source": row.get("source")
                })
            except:
                continue

    cac_cot = ["listing_id", "raw_address", "raw_features", "raw_price", "price_vnd", "source"]
    with open(file_sach, mode="w", encoding="utf-8-sig", newline="") as f_out:
        writer = csv.DictWriter(f_out, fieldnames=cac_cot)
        writer.writeheader()
        writer.writerows(data_xu_ly)
    print(f"[Thành công] Đã xuất file định giá chuẩn VNĐ: '{file_sach}' ({len(data_xu_ly)} dòng)")

if __name__ == "__main__":
    chuyen_doi_gia_vnd_tuan2()
