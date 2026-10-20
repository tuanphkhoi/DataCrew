# TỪ ĐIỂN DỮ LIỆU (DATA DICTIONARY) – ĐỀ TÀI REAL ESTATE PRICE PREDICTION
* **Người thực hiện:** Phan Văn Tấn Khoa (MSSV: 2613671 – SV1)
* **Mã đầu việc môn học:** D2 (Tuần 1–2)
* **Phiên bản dữ liệu gốc:** v1.0.0 (Ngày tải: 2026-10-20)

| Tên cột | Kiểu dữ liệu | Đơn vị tính | Tỷ lệ thiếu | Ví dụ minh họa | Quy tắc xử lý lập trình |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **listing_id** | Chuỗi (String) | Mã tin | 0% | `nt_14521` | Giữ nguyên gốc, dùng để định danh dòng, không đưa vào mô hình học máy. |
| **raw_address** | Chuỗi (String) | Chữ | 0% | `Quận 7, TPHCM` | Địa chỉ thô gốc từ website, làm căn cứ tách Quận/Huyện ở tuần sau. |
| **raw_features** | Chuỗi (String) | Chữ | 0% | `2 PN - 75 m²` | Đặc điểm vật lý thô, làm căn cứ tách số phòng ngủ và diện tích. |
| **raw_price** | Chuỗi (String) | Chữ | 0% | `3.2 tỷ` | Giá gốc dạng chuỗi chữ, dùng để chạy script quy đổi sang đơn vị VNĐ. |
| **price_vnd** | Số nguyên lớn | VNĐ | 0% | `3200000000` | **Biến mục tiêu (Target)**. Kết quả dạng số sau khi quy đổi để đưa vào học máy. |
| **source** | Chuỗi (String) | Ký tự | 0% | `chotot_api_raw` | Gán nhãn cố định để theo dõi xuất xứ nguồn gốc của dữ liệu. |
