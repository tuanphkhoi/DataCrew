# KẾ HOẠCH KIỂM THỬ (TEST PLAN) - DỰ ÁN DATA CREW
**Đề tài:** Dự đoán giá rao bán căn hộ tại TP.HCM (Real Estate Price Prediction)  
**Người lập kế hoạch:** SV5 (Trưởng nhóm & Kiểm thử tích hợp)  
**Phiên bản:** 1.1 (Cập nhật tiến độ & Lịch trình kiểm thử)

---

## 1. Mục tiêu kiểm thử
Đảm bảo toàn bộ hệ thống từ **Giao diện (Frontend) -> API (Backend) -> Mô hình (ML Pipeline)** hoạt động trơn tru, chính xác, không tràn màn hình, không bị sập ứng dụng (lỗi 500) và trả về thông báo lỗi rõ ràng khi người dùng nhập sai dữ liệu.

---

## 2. Phạm vi & Môi trường kiểm thử
- **Màn hình giao diện (F01 - F06):** Form nhập liệu, màn hình kết quả dự đoán, Dashboard EDA và trang đánh giá mô hình.
- **Dịch vụ API:** Các endpoint `/health`, `/metadata`, `/predict`, `/model-metrics`.
- **Mô hình học máy:** Kiểm tra tính khớp kết quả giữa Pipeline gốc và phản hồi API.
- **Môi trường thực thi:** Chrome DevTools, Python Pytest, FastAPI Swagger UI, Môi trường sạch (Clean Environment).

---

## 3. Khung & Lịch trình kịch bản kiểm thử chi tiết (T01 - T12)

| Mã | Tình huống kiểm thử | Dữ liệu đầu vào (Input) | Kết quả mong đợi (Expected Output) | Loại kiểm thử | Thời gian test | Phụ trách chính |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **T01** | Dự đoán thành công với dữ liệu chuẩn | Khu vực: `Quận 7`, Diện tích: `65` m², Số phòng: `2` | Trả về tổng giá VNĐ (> 0), giá/m², mã HTTP 200. | Chức năng | **Tuần 4 - 5** | SV3 & SV5 |
| **T02** | Thiếu trường dữ liệu bắt buộc | Chọn Diện tích: `65` m², bỏ trống trường Khu vực | Giao diện báo lỗi sát ô chọn, nút Dự đoán bị vô hiệu hóa. | Giao diện (UI) | **Tuần 4 - 5** | SV4 & SV5 |
| **T03** | Nhập diện tích âm hoặc bằng 0 | Diện tích: `-50` hoặc `0` | Backend từ chối với lỗi 422 (Unprocessable Entity). | Dữ liệu | **Tuần 3 - 4** | SV3 & SV5 |
| **T04** | Nhập số phòng ngủ âm/số thập phân | Số phòng ngủ: `-1` hoặc `2.5` | Hệ thống báo sai kiểu dữ liệu theo Schema. | Dữ liệu | **Tuần 3 - 4** | SV3 & SV5 |
| **T05** | Nhập căn hộ có thông số ngoài phạm vi | Diện tích: `5000` m² | Trả về giá kèm cảnh báo "Vượt ngoài phạm vi mô hình hỗ trợ". | Cảnh báo | **Tuần 5 - 6** | SV2 & SV5 |
| **T06** | Mất kết nối Backend / Thiếu file Model | Tắt server FastAPI, bấm Dự đoán trên Web | Web hiển thị thông báo "Không thể kết nối máy chủ, vui lòng thử lại". | Ngoại lệ | **Tuần 5 - 6** | SV4 & SV5 |
| **T07** | Đối chiếu độ khớp giá dự đoán | Cùng 1 căn hộ nhập qua Python Pipeline và qua API | Kết quả `price_vnd` qua 2 cách phải khớp nhau tuyệt đối. | Đăng kiểm | **Tuần 5 - 6** | SV2 & SV5 |
| **T08** | Kiểm tra rò rỉ dữ liệu (Trùng lặp) | Kiểm tra danh sách ID trong tập Train, Val, Test | Không có căn hộ (`property_group_id`) nào giao nhau giữa 3 tập. | Dữ liệu | **Tuần 3 - 4** | SV1 & SV5 |
| **T09** | Tái huấn luyện mô hình | Chạy lại file `train.py` với cùng random seed | Các chỉ số MAE, RMSE, R² tái lập đúng với kết quả cũ. | Mô hình | **Tuần 5 - 6** | SV2 & SV5 |
| **T10** | Kiểm thử hiển thị điện thoại (Responsive) | Mở Web trên giao diện di động (độ rộng 375px) | Bố cục không tràn ngang, không che nút bấm, phím gõ bình thường. | Trải nghiệm (UX) | **Tuần 6 - 7** | SV4 & SV5 |
| **T11** | Chạy thử trên môi trường sạch | Clone repo về máy mới, chạy theo hướng dẫn `README.md` | Hệ thống khởi động thành công và thực hiện được dự đoán. | Tái lập | **Tuần 7** | SV5 |
| **T12** | Đánh giá độ trễ hệ thống (Latency) | Bấm dự đoán 30 lần liên tục sau khi mở server | Thời gian phản hồi API trung bình dưới 2 giây/lượt request. | Hiệu năng | **Tuần 7** | SV5 |

---

## 4. Phân loại mức độ lỗi & Lộ trình xử lý (Bug Severity)
- **Nghiêm trọng (Blocker - Xử lý trong 24h):** Sai đơn vị tiền (triệu/tỷ), dự đoán bị sập (lỗi 500), rò rỉ dữ liệu Train/Test.
- **Mức độ Cao (High - Xử lý trong 48h):** Endpoint API bị ngắt, giao diện bị đơ không gửi được form.
- **Mức độ Thấp (Low - Fix trước Tuần 8):** Lỗi canh lề chữ, lỗi chính tả, thông báo lỗi chưa thật sự mượt mà.