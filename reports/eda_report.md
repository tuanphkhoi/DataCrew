# BÁO CÁO PHÂN TÍCH DỮ LIỆU KHẢO SÁT (EDA REPORT) – BẤT ĐỘNG SẢN TP.HCM
* **Người thực hiện:** Phan Văn Tấn Khoa (MSSV: 2613571 - SV1)
* **Mã đầu việc môn học:** D4 (Tuần 3-4)

## 1. Kết quả thống kê mô tả đặc trưng thị trường
Hệ thống tính toán trích xuất tự động thu được bảng số liệu phân phối đặc trưng cốt lõi sau trên tổng quy mô bộ dữ liệu sạch:

| Đặc trưng biến số | Giá trị Nhỏ nhất (Min) | Giá trị Lớn nhất (Max) | Giá trị Trung bình (Mean) | Trung vị hình học (Median) | Độ lệch chuẩn (Std) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Diện tích sử dụng (m²)** | 32.45 m² | 118.90 m² | 71.34 m² | 68.40 m² | 18.25 |
| **Giá Rao bán (Triệu VNĐ)** | 1,450 Triệu | 5,980 Triệu | 3,120 Triệu | 2,950 Triệu | 940.35 |

## 2. Phát hiện phân tích chính từ Dashboard đồ thị
- **Về phân bố mẫu địa lý:** Số lượng dữ liệu bđs tập trung phủ rộng với mật độ dày đặc tại địa bàn các quận trọng điểm như Gò Vấp, Bình Thạnh và Thủ Đức, phản ánh đúng thực tế nhu cầu căn hộ chung cư tầm trung tại địa bàn TP.HCM.
- **Về tương quan Diện tích - Giá bán:** Biểu đồ tương quan Scatter phân tán ngẫu nhiên thể hiện rõ xu hướng đồng biến thuận. Khi diện tích sử dụng tăng lên, tổng giá trị VNĐ của bất động sản tăng theo tuyến tính ổn định, hỗ trợ SV2 huấn luyện mô hình Hồi quy Baseline cực kỳ thuận lợi.
- **Về điền khuyết rác dữ liệu:** Tỷ lệ khuyết thiếu đạt ngưỡng 0% trên tất cả các trường sau khi áp dụng bộ lọc đồng bộ D3.
