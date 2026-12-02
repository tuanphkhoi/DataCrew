# TÀI LIỆU ĐẶC TẢ API (API SPECIFICATION) – DỰ ÁN DATA CREW

* **Phụ trách Backend:** SV3 (`backend/app/`)
* **Kiểm tra chéo:** SV4 (Frontend) & SV5 (Kiểm thử tích hợp)
* **Base URL cục bộ:** `http://127.0.0.1:8000`
* **Swagger UI (tài liệu tương tác):** `http://127.0.0.1:8000/docs`

---

## 1. Đồng bộ tên trường Schema (`area_name` / `district`)

| Trường chuẩn (Backend & ML Pipeline) | Alias hỗ trợ đầu vào | Kiểu dữ liệu | Bắt buộc | Quy tắc kiểm tra |
| :--- | :--- | :--- | :---: | :--- |
| **`area_name`** | `district` | `string` (Enum) | Có | Thuộc 9 khu vực chuẩn: `Bình Thạnh`, `Bình Tân`, `Gò Vấp`, `Quận 2`, `Quận 4`, `Quận 7`, `Quận 10`, `Tân Bình`, `Thủ Đức`. |
| **`area_m2`** | — | `float` | Có | `> 0` và `<= 5000` (dữ liệu huấn luyện: `25–115 m²`; cảnh báo khi `> 300 m²`). |
| **`bedrooms`** | — | `int` | Có | Số nguyên từ `0` (Studio) đến `30` (dữ liệu huấn luyện: `0–3`; cảnh báo khi `> 10`). |
| **`bathrooms`** | — | `int` | Không | Mặc định `1`, `0 <= bathrooms <= 30`. |
| **`furnishing`** | — | `string \| null` | Không | Tùy chọn. |

> **Ghi chú đồng bộ:** Tên trường chính thức trong Pydantic Schema, OpenAPI, Pipeline (`models/pipeline.joblib`) và Frontend (`frontend/bds-frontend/src/api/index.js`) là **`area_name`**. Backend đồng thời hỗ trợ nhận **`district`** như alias đầu vào để tương thích ngược.

---

## 2. Danh sách Endpoints

### 2.1. `GET /health`
Kiểm tra trạng thái dịch vụ và việc nạp file `models/pipeline.joblib`.

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_version": "RandomForest-v1.1",
  "error": null
}
```

### 2.2. `GET /metadata`
Đọc dữ liệu thật từ `models/metadata.json`, trả về đặc trưng, danh mục 9 khu vực và phạm vi hỗ trợ (`25–115 m²`, `0–3` phòng ngủ, `820` mẫu).

### 2.3. `GET /model-metrics`
Đọc chỉ số đánh giá thật từ `reports/model_metrics.json`, `reports/metrics.csv` và `models/metadata.json`, bao gồm cả so sánh `Baseline_Median` (`MAE ≈ 1,42 tỷ`, `R² = -0,0312`) với mô hình chốt `RandomForest` (`MAE ≈ 325,5 triệu`, `RMSE ≈ 436,5 triệu`, `R² = 0,9333`).

### 2.4. `POST /predict`
Dự đoán tổng giá rao bán và đơn giá trên m² bằng `models/pipeline.joblib`.

**Request Body:**
```json
{
  "area_name": "Quận 7",
  "area_m2": 65,
  "bedrooms": 2
}
```
*(Gửi `"district": "Quận 7"` thay cho `"area_name"` cũng được chấp nhận).*

---

## 3. Cấu hình CORS & Chuẩn hóa ngoại lệ (HTTP 422, 500)

* **CORS:** Bật `CORSMiddleware` cho phép `GET`, `POST`, `OPTIONS` và mọi header. Mặc định `CORS_ORIGINS="*"` (có thể giới hạn qua biến môi trường `CORS_ORIGINS`).
* **Chuẩn hóa phản hồi lỗi (`ErrorResponse`)** kèm header `Access-Control-Allow-Origin`:
  * **HTTP `422` (`ValidationError`):** trả lỗi chi tiết theo từng trường bằng tiếng Việt (`details: [{field, message}]`), tự chuẩn hóa alias `district` → `area_name`.
  * **HTTP `404` / `503` (`HTTPException`):** trả cùng cấu trúc `ErrorResponse`.
  * **HTTP `500` (`InternalServerError`):** ghi log phía server, không lộ traceback, trả JSON chuẩn hóa cho Frontend.
