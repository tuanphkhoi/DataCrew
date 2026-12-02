import csv
import random
import re
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
REPORTS_DIR = REPO_ROOT / "reports"
SEED = 42


def quy_trinh_tuan_3_khoa():
    file_goc = DATA_DIR / "bds_hcm_du_lieu_tho.csv"
    file_sach = DATA_DIR / "bds_hcm_du_lieu_sach_tuan3.csv"
    file_manifest = DATA_DIR / "split_manifest.csv"
    file_dashboard = REPORTS_DIR / "bds_hcm_dashboard.html"

    if not file_goc.exists():
        print(f"[Lỗi] Không tìm thấy file thô '{file_goc}'!")
        return

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    data_sach = []
    id_da_xuat_hien = set()
    to_hop_da_xuat_hien = set()

    tong_dong_dau = 0
    loai_trung_id = 0
    loai_trung_can = 0
    loai_sai_dien_tich = 0

    thong_ke_khu_vuc = {}
    danh_sach_x_dien_tich = []
    danh_sach_y_gia_trieu = []

    print("--> [Tuần 3 - SV1: Khoa] Đang lọc dữ liệu và chuẩn hóa tên Quận/Huyện...")

    with open(file_goc, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tong_dong_dau += 1
            try:
                listing_id = row.get("listing_id", "").strip()
                if not listing_id or listing_id in id_da_xuat_hien:
                    loai_trung_id += 1
                    continue

                dia_chi_tho = row.get("raw_address", "Chưa xác định").strip()
                dia_chi_lower = dia_chi_tho.lower()

                if "thủ đức" in dia_chi_lower or "thu duc" in dia_chi_lower:
                    area_name = "Thủ Đức"
                elif "bình thạnh" in dia_chi_lower or "binh thanh" in dia_chi_lower or "bth" in dia_chi_lower:
                    area_name = "Bình Thạnh"
                elif "bình tân" in dia_chi_lower or "binh tan" in dia_chi_lower:
                    area_name = "Bình Tân"
                elif "gò vấp" in dia_chi_lower or "go vap" in dia_chi_lower or "gv" in dia_chi_lower:
                    area_name = "Gò Vấp"
                elif "tân bình" in dia_chi_lower or "tan binh" in dia_chi_lower:
                    area_name = "Tân Bình"
                elif "bình chánh" in dia_chi_lower or "binh chanh" in dia_chi_lower:
                    area_name = "Bình Chánh"
                else:
                    match_so = re.search(r"(quận \d+|huyện \d+)", dia_chi_lower)
                    if match_so:
                        area_name = match_so.group(0).strip().title()
                    else:
                        area_name = "Quận Khác"

                if area_name == "Chưa xác định":
                    continue

                dac_diem_tho = row.get("raw_features", "").lower()
                area_m2 = 0.0
                match_area = re.search(r"(\d+(?:[.,]\d+)?)\s*m", dac_diem_tho)
                if match_area:
                    area_m2 = float(match_area.group(1).replace(",", "."))

                if area_m2 <= 0:
                    loai_sai_dien_tich += 1
                    continue

                bedrooms = 1
                if "studio" in dac_diem_tho:
                    bedrooms = 0
                else:
                    match_beds = re.search(r"(\d+)\s*pn", dac_diem_tho)
                    if match_beds:
                        bedrooms = int(match_beds.group(1))

                gia_tho = row.get("raw_price", "0").lower().strip().replace(",", ".")
                match_num = re.search(r"[-+]?\d*\.\d+|\d+", gia_tho)
                price_vnd = 0
                if match_num:
                    num_goc = float(match_num.group(0))
                    if "tỷ" in gia_tho or "ty" in gia_tho:
                        price_vnd = int(round(num_goc * 1_000_000_000))
                    elif "triệu" in gia_tho or "trieu" in gia_tho:
                        price_vnd = int(round(num_goc * 1_000_000))
                    else:
                        if num_goc < 100:
                            price_vnd = int(round(num_goc * 1_000_000_000))
                        else:
                            price_vnd = int(round(num_goc))

                if price_vnd <= 0:
                    loai_sai_dien_tich += 1
                    continue

                to_hop_dac_diem = f"{area_name}_{area_m2}_{bedrooms}_{price_vnd}"
                if to_hop_dac_diem in to_hop_da_xuat_hien:
                    loai_trung_can += 1
                    continue

                id_da_xuat_hien.add(listing_id)
                to_hop_da_xuat_hien.add(to_hop_dac_diem)

                gia_trieu = price_vnd / 1_000_000
                danh_sach_x_dien_tich.append(area_m2)
                danh_sach_y_gia_trieu.append(gia_trieu)
                thong_ke_khu_vuc[area_name] = thong_ke_khu_vuc.get(area_name, 0) + 1

                source = row.get("source", "nhatot_fallback_raw")
                data_sach.append([listing_id, area_name, area_m2, bedrooms, price_vnd, source])
            except Exception:
                loai_sai_dien_tich += 1
                continue

    with open(file_sach, mode="w", encoding="utf-8-sig", newline="") as f_out:
        writer = csv.writer(f_out)
        writer.writerow(["listing_id", "area_name", "area_m2", "bedrooms", "price_vnd", "source"])
        writer.writerows(data_sach)

    # Xuất split_manifest.csv khớp 100% với cách chia 70/15/15 (seed=42) trong src/model/train.py
    rng = np.random.default_rng(SEED)
    n = len(data_sach)
    shuffled = rng.permutation(np.arange(n))
    n_train = int(n * 0.70)
    n_val = int(n * 0.15)
    train_set = set(shuffled[:n_train].tolist())
    val_set = set(shuffled[n_train : n_train + n_val].tolist())

    with open(file_manifest, mode="w", encoding="utf-8", newline="") as f_manifest:
        writer_m = csv.writer(f_manifest)
        writer_m.writerow(["listing_id", "split"])
        for idx, row_data in enumerate(data_sach):
            split_label = (
                "train" if idx in train_set else ("validation" if idx in val_set else "test")
            )
            writer_m.writerow([row_data[0], split_label])

    # Vẽ lại Dashboard EDA HTML khớp dữ liệu sạch
    khu_vuc_labels = sorted(thong_ke_khu_vuc.keys())
    khu_vuc_counts = [thong_ke_khu_vuc[k] for k in khu_vuc_labels]

    max_count = max(khu_vuc_counts) if khu_vuc_counts else 1
    svg_bars = ""
    for idx, (label, count) in enumerate(zip(khu_vuc_labels, khu_vuc_counts)):
        x_pos = 45 + idx * 55
        bar_height = (count / max_count) * 160
        y_pos = 210 - bar_height
        svg_bars += (
            f'<rect x="{x_pos}" y="{y_pos:.1f}" width="28" height="{bar_height:.1f}" fill="#3498db" rx="2" />'
            f'<text x="{x_pos+14}" y="230" font-size="9" text-anchor="middle" font-weight="bold" '
            f'transform="rotate(15, {x_pos+14}, 230)">{label}</text>'
            f'<text x="{x_pos+14}" y="{y_pos-4:.1f}" font-size="9" text-anchor="middle" font-weight="bold" fill="#2c3e50">{count}</text>'
        )

    min_x, max_x = min(danh_sach_x_dien_tich), max(danh_sach_x_dien_tich)
    min_y, max_y = min(danh_sach_y_gia_trieu), max(danh_sach_y_gia_trieu)
    range_x = (max_x - min_x) or 1
    range_y = (max_y - min_y) or 1

    dot_rng = random.Random(SEED)
    svg_dots = ""
    for sx, sy in zip(danh_sach_x_dien_tich, danh_sach_y_gia_trieu):
        cx = max(50, min(450, 50 + ((sx - min_x) / range_x) * 380 + dot_rng.uniform(-2.0, 2.0)))
        cy = max(40, min(210, 210 - ((sy - min_y) / range_y) * 150 + dot_rng.uniform(-2.0, 2.0)))
        svg_dots += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="#e67e22" opacity="0.7" />'

    html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="utf-8">
    <title>BDS HCM Dashboard - SV1 Khoa</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f4f6f9; color: #333; }}
        h2 {{ text-align: center; color: #2c3e50; margin-bottom: 5px; }}
        .meta-p {{ text-align: center; color: #7f8c8d; margin-bottom: 30px; font-size: 15px; }}
        .container {{ display: flex; flex-wrap: wrap; gap: 25px; justify-content: center; }}
        .card {{ background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); width: 46%; min-width: 520px; }}
        h3 {{ color: #34495e; border-bottom: 2px solid #ecf0f1; padding-bottom: 10px; margin-top: 0; }}
    </style>
</head>
<body>
    <h2>📊 BÁO CÁO PHÂN TÍCH DỮ LIỆU BĐS TP.HCM (EDA TUẦN 3)</h2>
    <p class="meta-p"><b>Sinh viên thực hiện:</b> Phan Văn Tấn Khoa (MSSV: 2613571 - SV1) · Tổng số mẫu sạch: {len(data_sach)}</p>
    <div class="container">
        <div class="card">
            <h3>📍 Số mẫu theo Quận/Huyện</h3>
            <svg width="100%" height="280" viewBox="0 0 550 280">
                {svg_bars}
                <line x1="30" y1="210" x2="530" y2="210" stroke="#bdc3c7" stroke-width="2" />
            </svg>
        </div>
        <div class="card">
            <h3>📐 Tương quan Diện tích - Giá bán</h3>
            <svg width="100%" height="280" viewBox="0 0 500 280">
                {svg_dots}
                <line x1="40" y1="210" x2="460" y2="210" stroke="#bdc3c7" stroke-width="2" />
                <line x1="40" y1="40" x2="40" y2="210" stroke="#bdc3c7" stroke-width="2" />
                <text x="250" y="260" font-size="11" text-anchor="middle" font-weight="bold">Diện tích sử dụng (m2)</text>
                <text x="15" y="125" font-size="11" text-anchor="middle" font-weight="bold" transform="rotate(-90,15,125)">Giá bán (Triệu VND)</text>
            </svg>
        </div>
    </div>
</body>
</html>"""

    file_dashboard.write_text(html_content, encoding="utf-8")
    print(f"Đầu vào: {tong_dong_dau} | Sạch: {len(data_sach)} | Trùng ID: {loai_trung_id} | Trùng căn: {loai_trung_can} | Lỗi: {loai_sai_dien_tich}")
    print(f"Khu vực ({len(khu_vuc_labels)}): {khu_vuc_labels}")


if __name__ == "__main__":
    quy_trinh_tuan_3_khoa()
