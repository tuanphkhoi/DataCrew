# Website Dự đoán giá căn hộ TP.HCM – phần giao diện (SV4)

Giao diện viết bằng **React + Vite**. Web gọi API thật của SV3 để dự đoán giá, và dùng số liệu thật của SV1, SV2 trong repo để vẽ biểu đồ.

## 1. Chạy web (cần chạy cả backend)

**Bước 1 – backend (SV3).** Mở terminal trong thư mục `DataCrew/backend`:
```
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```
Mở thử http://127.0.0.1:8000/health, thấy `{"status":"ready",...}` là backend đã chạy.

**Bước 2 – giao diện (SV4).** Mở terminal thứ hai trong thư mục `bds-frontend` này:
```
npm install
npm run dev
```
Mở địa chỉ hiện ra (thường là http://localhost:5173). Dừng bằng `Ctrl + C`.

Nếu backend chưa chạy, trang Dự đoán giá sẽ báo "Không thể kết nối đến máy chủ dự đoán" và có nút Thử lại. Hai trang Khám phá dữ liệu và Đánh giá mô hình vẫn xem được vì dùng số liệu có sẵn trong `src/data/`.

## 2. Web lấy dữ liệu từ đâu

| Trang | Nguồn | Ghi chú |
|---|---|---|
| Dự đoán giá | `POST /predict` của SV3 (qua địa chỉ `/api`) | Gửi `area_name`, `area_m2`, `bedrooms`; nhận `price_vnd`, `price_per_m2`, `model_version`, `warnings` |
| Khám phá dữ liệu | `src/data/dataset.json` = file `data/bds_hcm_du_lieu_sach_tuan3.csv` của SV1 (812 tin) | Backend chưa có `/stats` nên web tự tính |
| Đánh giá mô hình | `src/data/evaluation.json` = `models/metadata.json` + dự đoán của `models/pipeline.joblib` (SV2) trên 123 căn hộ tập kiểm thử | Đã đối chiếu: MAE 1.312.003.743; RMSE 1.535.687.060; R² −0,0449 khớp metadata |

`vite.config.js` chuyển tiếp `/api/...` tới `http://127.0.0.1:8000`, nên không bị lỗi CORS dù backend chưa bật CORS. Backend chạy ở địa chỉ khác thì tạo file `.env` với `VITE_API_URL=http://địa-chỉ-khác` (khi đó backend phải bật CORS).

### Cập nhật số liệu khi SV1 hoặc SV2 đổi dữ liệu / mô hình
Thay file CSV, `metadata.json`, `pipeline.joblib` rồi chạy lại 2 file `dataset.json`, `evaluation.json` trong `src/data/` (script tạo ra chúng nằm trong tài liệu thiết kế). Các trang tự cập nhật, không cần sửa code.

## 3. Các file quan trọng

| File / thư mục | Dùng để làm gì |
|---|---|
| `src/pages/` | 4 trang: `Home`, `Predict`, `Explore`, `Evaluate` |
| `src/api/index.js` | **Nơi duy nhất** web "hỏi" dữ liệu. Đổi tên trường giữa web và backend ở đây |
| `src/config.js` | Danh sách khu vực (phải trùng backend), giới hạn diện tích, phạm vi dữ liệu huấn luyện |
| `src/lib/validate.js` | Luật kiểm tra ô nhập và nội dung thông báo lỗi |
| `src/lib/stats.js` | Tính số liệu cho trang Khám phá dữ liệu |
| `src/components/charts.jsx` | Biểu đồ SVG: cột, tròn, phân tán |
| `src/styles.css` | Màu sắc và giao diện |

## 4. Điều cần biết (ghi chú cho cả nhóm)

- `/predict` của SV3 đang trả **giá giả lập** (50 triệu × diện tích, phiên bản `v1.0.0-mock`). Web hiện cảnh báo này cho người dùng. Khi SV3 nạp `pipeline.joblib` thật, cảnh báo tự biến mất.
- Mô hình Ridge có **R² = −0,045** (không hơn việc đoán giá trung bình); dự đoán gần như một đường phẳng quanh 3,8 tỷ. Trang Đánh giá nêu đúng điều này.
- Cột `source` của toàn bộ 812 dòng là `nhatot_fallback_raw` (dữ liệu dự phòng do `data raw.py` sinh khi không gọi được API). Trang Đánh giá có ghi chú, cần SV1 xác nhận.
- "Quận B" là giá trị lỗi của bước làm sạch dữ liệu nhưng backend đang chấp nhận, nên web vẫn liệt kê.
- Backend chỉ dùng 3 đầu vào (diện tích, số phòng ngủ, khu vực); web không có ô "loại hình", "độ tin cậy".
- Backend chưa bật CORS; nếu cần deploy riêng, nhờ SV3 thêm `CORSMiddleware`.

## 5. Tiến độ theo kế hoạch của SV4

- **F1** phác thảo 4 trang · **F2** frontend React, điều hướng, biểu mẫu · **F3** kiểm tra ô nhập, trạng thái chờ, thử lại · **F4** kết quả (giá, giá/m², phiên bản mô hình, cảnh báo) · **F5** API thật, biểu đồ và bảng metric từ số liệu SV1, SV2 · **F6** điện thoại và máy tính, bàn phím, cảnh báo dài · **F7** bỏ dữ liệu mẫu khỏi chế độ chính, ảnh chụp màn hình, tài liệu thiết kế: đã làm xong.
