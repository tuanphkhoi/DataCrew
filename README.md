# DataCrew – Dự đoán giá rao bán căn hộ tại TP.HCM

🌐 **Website chạy online 24/7 (Netlify):** **https://datacrew-bds-hcm.netlify.app**  
*(Đã tích hợp cả Frontend React lẫn API dự đoán `RandomForest-v1.1` trên Netlify Functions — chạy 24/7 kể cả khi tắt máy cá nhân).*

Hệ thống học máy và ứng dụng web dự đoán giá rao bán căn hộ tại TP.HCM gồm 4 thành phần đồng bộ:
* **Dữ liệu & EDA (SV1):** `src/data raw.py`, `src/clean-d2.py`, `src/clean_tuan3.py`, `data/`, `reports/eda_report.md`, `reports/bds_hcm_dashboard.html`
* **Mô hình học máy (SV2):** `src/model/tune.py`, `train.py`, `evaluate.py`, `models/pipeline.joblib`, `models/metadata.json`, `reports/metrics.csv`, `reports/model_metrics.json`
* **Backend API – FastAPI (SV3):** `backend/app/main.py`, `schemas.py`, `service.py`, `docs/api_spec.md`
* **Frontend Web – React + Vite (SV4):** `frontend/bds-frontend/`
* **Kiểm thử tích hợp (SV5):** `tests/test T01.py` – `test T07.py`, `docs/test_plan.md`

---

## 1. Yêu cầu môi trường
* **Python 3.10+** (khuyến nghị tạo môi trường ảo `.venv`)
* **Node.js 18+ (LTS)** và `npm`

---

## 2. Chạy Backend (FastAPI – cổng `8000`)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Kiểm tra nhanh:
* Health check: `http://127.0.0.1:8000/health`
* Swagger UI: `http://127.0.0.1:8000/docs`
* Metadata & Metrics: `http://127.0.0.1:8000/metadata`, `http://127.0.0.1:8000/model-metrics`

---

## 3. Chạy Frontend (React + Vite – cổng `5173`, hoặc mở file `.html` độc lập)

* **Cách nhanh nhất (không cần Node.js / `npm` / Backend cục bộ):** mở thẳng link **https://datacrew-bds-hcm.netlify.app**, hoặc nhấn đúp file **`frontend/datacrew-web.html`** bằng Chrome/Edge (đã trỏ sẵn về API 24/7 tại `https://datacrew-bds-hcm.netlify.app/api`).
* **Chế độ phát triển (React + Vite):**
```bash
cd frontend/bds-frontend
npm install
npm run dev
```
*(Chạy `npm run build:html` để đóng gói lại `frontend/datacrew-web.html` sau khi sửa code Frontend).*

Mở trình duyệt tại **`http://localhost:5173`**. `vite.config.js` tự chuyển tiếp `/api/...` sang `http://127.0.0.1:8000`.

---

## 4. Tái tạo dữ liệu, huấn luyện mô hình & đồng bộ Frontend (tùy chọn)

Chạy từ thư mục gốc repository (đã kích hoạt `.venv`):
```bash
python "src/data raw.py"
python src/clean-d2.py
python src/clean_tuan3.py
python src/model/tune.py
python src/model/train.py
python src/model/evaluate.py
python frontend/bds-frontend/tools/export_json.py . frontend/bds-frontend/src/data reports/test_predictions.csv
```

---

## 5. Chạy bộ kiểm thử tự động (`T01 – T07`)

Giữ Backend chạy ở cổng `8000`, sau đó chạy từ thư mục gốc repository:
```bash
python "tests/test T01.py"
python "tests/test T02.py"
python "tests/test T03.py"
python "tests/test T04.py"
python "tests/test T05.py"
python "tests/test T06.py"
python "tests/test T07.py"
```
