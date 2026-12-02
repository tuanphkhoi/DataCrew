import requests

BASE_URL = "http://127.0.0.1:8000"
PREDICT_ENDPOINT = f"{BASE_URL}/predict"

# Danh sách 5 ca kiểm thử (Negative & Positive Test Cases)
test_cases = [
    {
        "name": "TC01: Diện tích âm (area_m2 = -50)",
        "payload": {"area_name": "Quận 7", "area_m2": -50.0, "bedrooms": 2, "bathrooms": 1},
        "expected_status": 422
    },
    {
        "name": "TC02: Diện tích bằng 0 (area_m2 = 0)",
        "payload": {"area_name": "Quận 7", "area_m2": 0, "bedrooms": 2, "bathrooms": 1},
        "expected_status": 422
    },
    {
        "name": "TC03: Thiếu trường bắt buộc (Thiếu area_m2)",
        "payload": {"area_name": "Quận 7", "bedrooms": 2, "bathrooms": 1},
        "expected_status": 422
    },
    {
        "name": "TC04: Sai kiểu dữ liệu (bedrooms là chuỗi chữ)",
        "payload": {"area_name": "Quận 7", "area_m2": 50.0, "bedrooms": "hai", "bathrooms": 1},
        "expected_status": 422
    },
    {
        "name": "TC05: Dữ liệu hợp lệ (Positive Test Case)",
        "payload": {"area_name": "Quận 7", "area_m2": 65.5, "bedrooms": 2, "bathrooms": 2},
        "expected_status": 200
    }
]

def run_t03_test():
    print("=" * 65)
    print(" 🚀 BẮT ĐẦU KIỂM THỬ T03: INPUT VALIDATION SCHEMA TEST")
    print("=" * 65)
    
    passed_count = 0
    
    for case in test_cases:
        print(f"\n🔍 Đang chạy {case['name']}...")
        try:
            response = requests.post(PREDICT_ENDPOINT, json=case["payload"])
            status_code = response.status_code
            
            if status_code == case["expected_status"]:
                print(f"   ✅ PASSED: Trả về mã HTTP {status_code} đúng kỳ vọng.")
                if status_code == 422:
                    body = response.json()
                    if "details" in body and body["details"]:
                        detail_msg = body["details"][0].get("message", "Unprocessable Entity")
                    else:
                        detail_msg = body.get("detail", [{}])[0].get("msg", "Unprocessable Entity")
                    print(f"   📄 Thông báo lỗi từ Pydantic: {detail_msg}")
                passed_count += 1
            else:
                print(f"   ❌ FAILED: Kỳ vọng HTTP {case['expected_status']} nhưng nhận được HTTP {status_code}")
                print(f"   📄 Phản hồi chi tiết: {response.text}")
                
        except Exception as e:
            print(f"   ❌ ERROR: Không kết nối được API server tại {BASE_URL}. Vui lòng kiểm tra Uvicorn!")
            return

    print("\n" + "=" * 65)
    print(f" 📊 KẾT QUẢ T03: Hoàn thành {passed_count}/{len(test_cases)} ca kiểm thử.")
    if passed_count == len(test_cases):
        print(" 🎉 KIỂM THỬ T03 ĐẠT CHUẨN (PASSED)!")
    else:
        print(" ⚠️ CÓ CA KIỂM THỬ THẤT BẠI: SV3 cần cập nhật Pydantic Schema!")
    print("=" * 65)

if __name__ == "__main__":
    run_t03_test()
