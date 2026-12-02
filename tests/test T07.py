import os
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import requests

BASE_URL = "http://127.0.0.1:8000"
PREDICT_ENDPOINT = f"{BASE_URL}/predict"

# Dùng đường dẫn tương đối theo thư mục gốc repository (chạy được trên mọi máy)
PIPELINE_PATH = str(Path(__file__).resolve().parents[1] / "models" / "pipeline.joblib")

# Ngưỡng sai số cho phép (tuyệt đối theo VNĐ và tương đối)
ABS_TOL = 1_000_000.0   # 1 triệu VNĐ (điều chỉnh nếu cần chặt hơn, ví dụ 10.0)
REL_TOL = 1e-3          # 0.1%

# Các mẫu kiểm thử hợp lệ (dùng area_name thuộc danh mục như Quận 7, Bình Thạnh...)
SAMPLE_CASES = [
    {
        "name": "TC07-A (Căn hộ 2PN - Quận 7)",
        "payload": {
            "area_name": "Quận 7",
            "area_m2": 65.0,
            "bedrooms": 2,
            "bathrooms": 2,
        },
    },
    {
        "name": "TC07-B (Căn hộ 3PN - Bình Thạnh)",
        "payload": {
            "area_name": "Bình Thạnh",
            "area_m2": 90.0,
            "bedrooms": 3,
            "bathrooms": 2,
        },
    },
]


def extract_predicted_price(data):
    """Tìm trường giá dự đoán trong JSON trả về từ API."""
    candidate_keys = [
        "predicted_price",
        "predicted_price_vnd",
        "price_vnd",
        "prediction",
        "price",
        "estimated_price",
    ]
    if isinstance(data, dict):
        for k in candidate_keys:
            if k in data and isinstance(data[k], (int, float)):
                return float(data[k]), k
        for wrapper in ["data", "result", "output"]:
            nested = data.get(wrapper)
            if isinstance(nested, dict):
                for k in candidate_keys:
                    if k in nested and isinstance(nested[k], (int, float)):
                        return float(nested[k]), f"{wrapper}.{k}"
    return None, None


def predict_via_pipeline(pipeline, payload: dict) -> float:
    """Chạy dự đoán trực tiếp bằng pipeline.joblib (hỗ trợ cả Pipeline lẫn dict bọc model)."""
    model = pipeline
    if isinstance(pipeline, dict):
        for k in ["pipeline", "model", "estimator"]:
            if k in pipeline:
                model = pipeline[k]
                break

    # Thử truyền DataFrame đầy đủ các cột có trong payload
    df_full = pd.DataFrame([payload])
    try:
        pred = model.predict(df_full)
        return float(np.asarray(pred).reshape(-1)[0])
    except Exception as e_full:
        # Nếu pipeline chỉ nhận đúng 3 cột đặc trưng chính (area_name, area_m2, bedrooms)
        core_cols = [c for c in ["area_name", "area_m2", "bedrooms"] if c in payload]
        try:
            df_core = pd.DataFrame([{c: payload[c] for c in core_cols}])
            pred = model.predict(df_core)
            return float(np.asarray(pred).reshape(-1)[0])
        except Exception as e_core:
            raise RuntimeError(
                f"Không chạy được pipeline.predict() trực tiếp. "
                f"Lỗi full input: {e_full} | Lỗi core input: {e_core}"
            )


def run_t07_test():
    print("=" * 65)
    print(" BẮT ĐẦU KIỂM THỬ T07: PIPELINE VS API PARITY TEST")
    print("=" * 65)

    if not os.path.exists(PIPELINE_PATH):
        print(f"❌ FAILED: Không tìm thấy file mô hình tại: {PIPELINE_PATH}")
        print("   👉 Cần có models/pipeline.joblib trước khi chạy đối chiếu T07.")
        print("=" * 65)
        return

    try:
        pipeline = joblib.load(PIPELINE_PATH)
        print(f"✅ Đã nạp mô hình từ: {PIPELINE_PATH}")
    except Exception as e:
        print(f"❌ FAILED: Lỗi khi đọc file {PIPELINE_PATH}: {e}")
        print("=" * 65)
        return

    try:
        requests.get(f"{BASE_URL}/health", timeout=5)
    except requests.exceptions.ConnectionError:
        print(f"❌ ERROR: Không kết nối được API tại {BASE_URL}. Hãy kiểm tra Uvicorn!")
        print("=" * 65)
        return

    passed_count = 0

    for case in SAMPLE_CASES:
        print(f"\n🔍 Đang đối chiếu {case['name']}...")
        payload = case["payload"]

        try:
            local_pred = predict_via_pipeline(pipeline, payload)
        except Exception as e:
            print(f"   ❌ FAILED (Pipeline local): {e}")
            continue

        try:
            res = requests.post(PREDICT_ENDPOINT, json=payload, timeout=10)
            if res.status_code != 200:
                print(f"   ❌ FAILED (API): Kỳ vọng HTTP 200 nhưng nhận HTTP {res.status_code}")
                print(f"   📄 Chi tiết: {res.text}")
                continue

            api_data = res.json()
            api_pred, key_used = extract_predicted_price(api_data)
            if api_pred is None:
                print(f"   ❌ FAILED (API): Không tìm thấy giá dự đoán trong JSON: {api_data}")
                continue

        except Exception as e:
            print(f"   ❌ FAILED (API request): {e}")
            continue

        diff = abs(local_pred - api_pred)
        is_close = np.isclose(local_pred, api_pred, rtol=REL_TOL, atol=ABS_TOL)

        print(f"   • Dự đoán Pipeline trực tiếp : {local_pred:,.2f} VNĐ")
        print(f"   • Dự đoán qua API ({key_used}) : {api_pred:,.2f} VNĐ")
        print(f"   • Độ chênh lệch tuyệt đối      : {diff:,.2f} VNĐ")

        if is_close:
            print("   ✅ PASSED: Kết quả giữa Pipeline và API khớp nhau.")
            passed_count += 1
        else:
            print("   ❌ FAILED: Kết quả giữa Pipeline và API lệch vượt ngưỡng cho phép!")

    print("\n" + "=" * 65)
    print(f" KẾT QUẢ T07: Đạt {passed_count}/{len(SAMPLE_CASES)} ca đối chiếu.")
    if passed_count == len(SAMPLE_CASES):
        print(" 🎉 KIỂM THỬ T07 ĐẠT CHUẨN (PASSED)!")
    else:
        print(" ⚠️ T07 CHƯA ĐẠT: Kiểm tra lại file pipeline.joblib hoặc logic xử lý trong service.py.")
    print("=" * 65)


if __name__ == "__main__":
    run_t07_test()
