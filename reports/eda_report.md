# BÁO CÁO PHÂN TÍCH DỮ LIỆU KHẢO SÁT (EDA REPORT) – BẤT ĐỘNG SẢN TP.HCM
* **Người thực hiện:** Phan Văn Tấn Khoa (MSSV: 2613571 - SV1)
* **Mã đầu việc môn học:** D4 (Tuần 3–4)
* **Tệp dữ liệu nguồn:** `data/bds_hcm_du_lieu_sach_tuan3.csv` (**820 mẫu sạch**, nguồn `nhatot_fallback_raw`, cố định `seed=42`)

## 1. Kết quả thống kê mô tả đặc trưng thị trường
Bảng số liệu phân phối được tính trực tiếp từ bộ dữ liệu sạch (khớp 100% với trang Khám phá dữ liệu trên Web):

| Đặc trưng biến số | Nhỏ nhất (Min) | Lớn nhất (Max) | Trung bình (Mean) | Trung vị (Median) | Độ lệch chuẩn (Std) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Diện tích sử dụng (m²)** | 25.00 m² | 115.00 m² | 71.08 m² | 71.00 m² | 22.73 m² |
| **Giá rao bán (Triệu VNĐ)** | 1,130.00 Triệu | 9,120.00 Triệu | 4,383.77 Triệu | 4,285.00 Triệu | 1,637.63 Triệu |

## 2. Phân bố mẫu theo 9 khu vực (TP.HCM)
| Khu vực | Thủ Đức | Quận 7 | Bình Thạnh | Gò Vấp | Bình Tân | Quận 4 | Quận 10 | Tân Bình | Quận 2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Số mẫu** | 110 | 101 | 97 | 90 | 88 | 86 | 85 | 85 | 78 |

## 3. Phát hiện phân tích chính từ Dashboard đồ thị
- **Về phân bố mẫu địa lý:** Dữ liệu phủ đều trên **9 quận/thành phố trọng điểm** tại TP.HCM (mỗi khu vực từ 78 đến 110 mẫu), không còn giá trị lỗi tên quận (`Quận Bình Tân` đã được chuẩn hóa đúng thành `Bình Tân`).
- **Về tương quan Diện tích & Phòng ngủ – Giá bán:** Hệ số tương quan Pearson giữa diện tích và giá rao bán đạt **`r = +0,8673`**, giữa số phòng ngủ và giá rao bán đạt **`r = +0,8313`**, thể hiện xu hướng đồng biến rõ rệt và nhất quán với mặt bằng giá từng khu vực.
- **Về chất lượng dữ liệu & minh bạch nguồn:** Tỷ lệ khuyết thiếu đạt `0%`, không trùng `listing_id`, giá đã quy đổi chuẩn VNĐ (không hụt sai số dấu phẩy động). Cột `source` ghi nhận minh bạch `nhatot_fallback_raw` (dữ liệu dự phòng phục vụ đồ án, không phải giá giao dịch thực tế).
