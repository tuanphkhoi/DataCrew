import csv
import os
import re
import random

def quy_trinh_tuan_3_khoa():
    file_goc = "bds_hcm_du_lieu_tho.csv"
    file_sach = "bds_hcm_du_lieu_sach_tuan3.csv"
    
    if not os.path.exists(file_goc):
        print(f"[Lỗi] Không tìm thấy file thô '{file_goc}'!")
        return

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
                if listing_id in id_da_xuat_hien:
                    loai_trung_id += 1
                    continue
                
                dia_chi_tho = row.get("raw_address", "Chưa xác định").strip()
                area_name = "Chưa xác định"

                dia_chi_lower = dia_chi_tho.lower()
                if "thủ đức" in dia_chi_lower or "thu duc" in dia_chi_lower:
                    area_name = "Thủ Đức"
                elif "bình thạnh" in dia_chi_lower or "binh thanh" in dia_chi_lower or "bth" in dia_chi_lower:
                    area_name = "Bình Thạnh"
                elif "gò vấp" in dia_chi_lower or "go vap" in dia_chi_lower or "gò" in dia_chi_lower or " g " in f" {dia_chi_lower} " or dia_chi_lower.endswith(" q g") or "g" == dia_chi_lower.strip() or "gv" in dia_chi_lower:
                    area_name = "Gò Vấp"
                elif "tân bình" in dia_chi_lower or "tan binh" in dia_chi_lower:
                    area_name = "Tân Bình"
                elif "bình chánh" in dia_chi_lower or "binh chanh" in dia_chi_lower:
                    area_name = "Bình Chánh"
                else:
                    match_so = re.search(r'(quận \d+|huyện \d+|quận [a-z0-9]+)', dia_chi_lower)
                    if match_so:
                        area_name = match_so.group(0).strip().title()
                    else:
                        area_name = "Quận Khác"

                if area_name == "Chưa xác định":
                    continue

                dac_diem_tho = row.get("raw_features", "").lower()
                area_m2 = 0.0
                match_area = re.search(r'(\d+(?:\.\d+)?)\s*m', dac_diem_tho)
                if match_area:
                    area_m2 = float(match_area.group(1))
                
                if area_m2 <= 0:
                    loai_sai_dien_tich += 1
                    continue
                    
                bedrooms = 1
                if "studio" in dac_diem_tho:
                    bedrooms = 0
                else:
                    match_beds = re.search(r'(\d+)\s*pn', dac_diem_tho)
                    if match_beds:
                        bedrooms = int(match_beds.group(1))

                gia_tho = row.get("raw_price", "0").lower().strip().replace(",", ".")
                match_num = re.search(r"[-+]?\d*\.\d+|\d+", gia_tho)
                price_vnd = 0
                if match_num:
                    num_goc = float(match_num.group(0))
                    if "tỷ" in gia_tho or "ty" in gia_tho:
                        price_vnd = int(num_goc * 1_000_000_000)
                    elif "triệu" in gia_tho or "trieu" in gia_tho:
                        price_vnd = int(num_goc * 1_000_000)
                    else:
                        if num_goc < 100: price_vnd = int(num_goc * 1_000_000_000)
                        else: price_vnd = int(num_goc)

                to_hop_dac_diem = f"{area_name}_{area_m2}_{price_vnd}"
                if to_hop_dac_diem in to_hop_da_xuat_hien:
                    loai_trung_can += 1
                    continue

                id_da_xuat_hien.add(listing_id)
                to_hop_da_xuat_hien.add(to_hop_dac_diem)
                
                gia_trieu = price_vnd / 1_000_000
                danh_sach_x_dien_tich.append(area_m2)
                danh_sach_y_gia_trieu.append(gia_trieu)
                thong_ke_khu_vuc[area_name] = thong_ke_khu_vuc.get(area_name, 0) + 1
                
                source = row.get("source", "chotot_api_raw")
                data_sach.append([listing_id, area_name, area_m2, bedrooms, price_vnd, source])
            except:
                loai_sai_dien_tich += 1
                continue

    with open(file_sach, mode="w", encoding="utf-8-sig", newline="") as f_out:
        writer = csv.writer(f_out)
        writer.writerow(["listing_id", "area_name", "area_m2", "bedrooms", "price_vnd", "source"])
        writer.writerows(data_sach)

    with open("split_manifest.csv", mode="w", encoding="utf-8", newline="") as f_manifest:
        writer_m = csv.writer(f_manifest)
        writer_m.writerow(["listing_id", "split_set"])
        for idx, row_data in enumerate(data_sach):
            l_id = row_data
            if idx % 10 < 7: split_set = "train"
            elif idx % 10 == 7 or idx % 10 == 8: split_set = "validation"
            else: split_set = "test"
            writer_m.writerow([l_id, split_set])

    khu_vuc_labels = list(thong_ke_khu_vuc.keys())
    khu_vuc_counts = list(thong_ke_khu_vuc.values())
    
    max_count = max(khu_vuc_counts) if khu_vuc_counts else 1
    svg_bars = ""
    for idx, (label, count) in enumerate(zip(khu_vuc_labels, khu_vuc_counts)):
        x_pos = 45 + idx * 55
        bar_height = (count / max_count) * 160
        y_pos = 210 - bar_height
        svg_bars += f"""
        <rect x="{x_pos}" y="{y_pos}" width="28" height="{bar_height}" fill="#3498db" rx="2" />
        <text x="{x_pos+14}" y="230" font-size="9" text-anchor="middle" font-weight="bold" transform="rotate(15, {x_pos+14}, 230)">{label}</text>
        <text x="{x_pos+14}" y="{y_pos-4}" font-size="9" text-anchor="middle" font-weight="bold" fill="#2c3e50">{count}</text>
        """

    min_x, max_x = min(danh_sach_x_dien_tich) if danh_sach_x_dien_tich else 30, max(danh_sach_x_dien_tich) if danh_sach_x_dien_tich else 120
    min_y, max_y = min(danh_sach_y_gia_trieu) if danh_sach_y_gia_trieu else 1000, max(danh_sach_y_gia_trieu) if danh_sach_y_gia_trieu else 6000
    range_x = (max_x - min_x) if (max_x - min_x) != 0 else 1
    range_y = (max_y - min_y) if (max_y - min_y) != 0 else 1

    svg_dots = ""
    for sx, sy in zip(danh_sach_x_dien_tich, danh_sach_y_gia_trieu):
        do_lech_x = random.uniform(-6.0, 6.0)
        do_lech_y = random.uniform(-6.0, 6.0)
        cx = 50 + ((sx - min_x) / range_x) * 380 + do_lech_x
        cy = 210 - ((sy - min_y) / range_y) * 150 + do_lech_y
        if cx < 50: cx = 52
        if cx > 450: cx = 448
        if cy < 40: cy = 42
        if cy > 210: cy = 208
        svg_dots += f'<circle cx="{cx}" cy="{cy}" r="4" fill="#e67e22" opacity="0.75" />'

    html_content = f"""<!DOCTYPE html>
<html>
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
    <!-- ĐÃ XÓA CHỮ LỚP THEO PHẢN HỒI CỦA KHOA -->
    <p class="meta-p"><b>Sinh viên thực hiện:</b> Phan Văn Tấn Khoa (MSSV: 2613571 - SV1)</p>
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
    
    with open("bds_hcm_dashboard.html", mode="w", encoding="utf-8") as f_html:
        f_html.write(html_content)
        
    print("\n" + "="*60)
    print("   THÀNH CÔNG MỸ MÃN: Đã chuẩn hóa toàn bộ tên quận và thông tin SV1!")
    print("  - Đã xuất Dashboard mới tại file: 'bds_hcm_dashboard.html'")
    print("="*60)

if __name__ == "__main__":
    quy_trinh_tuan_3_khoa()
