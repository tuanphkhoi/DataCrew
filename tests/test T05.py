import requests

BASE_URL = "http://127.0.0.1:8000"
CANDIDATE_ENDPOINTS = ["/predict", "/api/predict"]


def find_predict_url():
    """Tự kiểm tra xem server FastAPI đang dùng /predict hay /api/predict."""
    for ep in CANDIDATE_ENDPOINTS:
        url = f"{BASE_URL}{ep}"
        try:
            # Gửi request rỗng/tối giản chỉ để xem endpoint có tồn tại (không phải 404)
            res = requests.post(url, json={}, timeout=5)
            if res.status_code != 404:
                return url
        except requests.exceptions.ConnectionError:
            return None
        except Exception:
            continue
    return f"{BASE_URL}/predict"


def extract_predicted_price(data):
    """Tìm giá trị dự đoán trong cấu trúc JSON trả về từ API."""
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

        # Nếu bọc bên trong key 'data' hoặc 'result'
        for wrapper in ["data", "result", "output"]:
            nested = data.get(wrapper)
            if isinstance(nested, dict):
                for k in candidate_keys:
                    if k in nested and isinstance(nested[k], (int, float)):
                        return float(nested[k]), f"{wrapper}.{k}"

    return None, None


def run_t05_test():
    print("=" * 65)
    print(" BẮT ĐẦU KIỂM THỬ T05: PREDICTION ENDPOINT SMOKE TEST")
    print("=" * 65)

    endpoint_url = find_predict_url()
    if endpoint_url is None:
        print(f"❌ ERROR: Không kết nối được tới {BASE_URL}. Hãy kiểm tra xem Uvicorn đã bật chưa!")
        print("=" * 65)
        return

    print(f"🔗 Endpoint mục tiêu: {endpoint_url}")

    # Danh sách các payload hợp lệ mẫu (hỗ trợ cả area_name và district)
    valid_cases = [
    {
        "name": "TC05-A (Căn hộ 2PN - Quận 7)",
        "payload": {
            "area_name": "Quận 7",
            "area_m2": 65.0,
            "bedrooms": 2,
        },
    },
    {
        "name": "TC05-B (Căn hộ 3PN - Bình Thạnh)",
        "payload": {
            "area_name": "Bình Thạnh",
            "area_m2": 90.0,
            "bedrooms": 3,
        },
    },
]
    passed = 0

    for case in valid_cases:
        print(f"\n🔍 Đang chạy {case['name']}...")
        payload = case["payload"]

        try:
            res = requests.post(endpoint_url, json=payload, timeout=10)

            # Nếu schema của SV3 dùng 'district' thay vì 'area_name' và báo thiếu area_name
            if res.status_code == 422 and "area_name" in payload:
                alt_payload = dict(payload)
                alt_payload["district"] = alt_payload.pop("area_name")
                res = requests.post(endpoint_url, json=alt_payload, timeout=10)
                if res.status_code == 200:
                    print("   ℹ️ Lưu ý: Schema của SV3 đang dùng khóa 'district' thay vì 'area_name'.")

            if res.status_code != 200:
                print(f"   ❌ FAILED: Kỳ vọng HTTP 200 nhưng nhận HTTP {res.status_code}")
                print(f"   📄 Chi tiết phản hồi: {res.text}")
                continue

            data = res.json()
            pred_price, matched_key = extract_predicted_price(data)

            if pred_price is None:
                print(f"   ❌ FAILED: HTTP 200 nhưng không tìm thấy trường giá dự đoán trong JSON: {data}")
                continue

            if pred_price <= 0:
                print(f"   ❌ FAILED: Giá dự đoán không hợp lệ (<= 0): {pred_price} (khóa '{matched_key}')")
                continue

            print(f"   ✅ PASSED: HTTP 200 | Khóa '{matched_key}' = {pred_price:,.0f} VNĐ")
            passed += 1

        except requests.exceptions.ConnectionError:
            print(f"   ❌ ERROR: Mất kết nối tới {endpoint_url} trong lúc gửi request.")
            break
        except Exception as e:
            print(f"   ❌ ERROR: Lỗi khi thực thi ca kiểm thử: {e}")

    print("\n" + "=" * 65)
    print(f" KẾT QUẢ T05: Đạt {passed}/{len(valid_cases)} ca kiểm thử dự đoán hợp lệ.")
    if passed == len(valid_cases):
        print(" 🎉 KIỂM THỬ T05 ĐẠT CHUẨN (PASSED)!")
    else:
        print(" ⚠️ T05 CHƯA ĐẠT TRỌN VẸN: Kiểm tra schema đầu vào/đầu ra hoặc trạng thái nạp model.")
    print("=" * 65)


if __name__ == "__main__":
    run_t05_test()
