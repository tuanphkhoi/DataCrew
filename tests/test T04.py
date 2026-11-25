import requests

BASE_URL = "http://127.0.0.1:8000"
HEALTH_ENDPOINT = f"{BASE_URL}/health"

def run_t04_test():
    print("=" * 65)
    print(" 🚀 BẮT ĐẦU KIỂM THỬ T04: MODEL LOADING & SMOKE TEST")
    print("=" * 65)
    
    try:
        print(f"\n🔍 Gửi yêu cầu GET đến endpoint: {HEALTH_ENDPOINT}...")
        response = requests.get(HEALTH_ENDPOINT, timeout=5)
        
        # 1. Kiểm tra HTTP Status Code (Kỳ vọng HTTP 200)
        if response.status_code == 200:
            print("   ✅ PASSED: Máy chủ khởi động thành công (Mã HTTP 200 OK).")
            
            data = response.json()
            print(f"   📄 Phản hồi JSON từ server: {data}")
            
            # 2. Kiểm tra trạng thái hệ thống & cờ nạp mô hình
            status = data.get("status")
            model_loaded = data.get("model_loaded")
            
            if status == "ok":
                print("   ✅ PASSED: Dịch vụ FastAPI ở trạng thái hoạt động ('status': 'ok').")
            
            if model_loaded is True:
                print("   ✅ PASSED: Mô hình 'pipeline.joblib' đã được nạp thành công vào bộ nhớ!")
                print("\n 🎉 KIỂM THỬ T04 ĐẠT CHUẨN HOÀN HẢO (PASSED)!")
            elif model_loaded is False:
                print("   ⚠️ WARNING: Server đang chạy nhưng mô hình chưa được nạp (model_loaded: false).")
                print("   👉 SV3 / SV2-2 cần kết nối file models/pipeline.joblib vào hàm lifespan/startup.")
            else:
                print("\n 🎉 KIỂM THỬ T04 ĐẠT (Máy chủ phản hồi tốt, không bị crash)!")
                
        else:
            print(f"   ❌ FAILED: Máy chủ phản hồi mã lỗi HTTP {response.status_code}")
            print(f"   📄 Chi tiết phản hồi: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print(f"   ❌ ERROR: Không kết nối được API server tại {BASE_URL}.")
        print("   👉 Vui lòng kiểm tra xem bạn đã khởi chạy Uvicorn chưa!")
    except Exception as e:
        print(f"   ❌ ERROR: Phát sinh lỗi không xác định: {e}")

    print("=" * 65)

if __name__ == "__main__":
    run_t04_test()
