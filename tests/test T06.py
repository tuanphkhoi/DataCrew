import requests

BASE_URL = "http://127.0.0.1:8000"

# Danh sách các nhóm endpoint phụ cần kiểm tra (hỗ trợ cả dấu gạch ngang và gạch dưới)
ENDPOINT_GROUPS = [
    {
        "name": "Health Check",
        "candidates": ["/health", "/api/health"],
        "required": True,
    },
    {
        "name": "Metadata",
        "candidates": ["/metadata", "/api/metadata", "/model-info"],
        "required": False,
    },
    {
        "name": "Model Metrics",
        "candidates": ["/model-metrics", "/model_metrics", "/api/model-metrics", "/metrics"],
        "required": False,
    },
]


def check_endpoint_group(group: dict):
    group_name = group["name"]
    candidates = group["candidates"]
    required = group["required"]

    print(f"\n🔍 Đang kiểm tra nhóm [{group_name}]...")

    last_status = None
    last_url = None
    last_text = ""

    for ep in candidates:
        url = f"{BASE_URL}{ep}"
        res = requests.get(url, timeout=5)
        last_status = res.status_code
        last_url = url
        last_text = res.text

        if res.status_code == 200:
            try:
                data = res.json()
                is_valid_json = isinstance(data, (dict, list)) and len(data) > 0
            except Exception:
                data = res.text
                is_valid_json = len(res.text.strip()) > 0

            if is_valid_json:
                print(f"   ✅ PASSED: {ep} -> HTTP 200 OK")
                print(f"   📄 Dữ liệu phản hồi: {data}")
                return "PASSED"
            else:
                print(f"   ⚠️ WARNING: {ep} -> HTTP 200 nhưng nội dung rỗng: {data}")
                return "WARNING"

    # Nếu không endpoint nào trong nhóm trả về 200
    if last_status == 404:
        if required:
            print(f"   ❌ FAILED: Bắt buộc phải có [{group_name}] nhưng nhận HTTP 404 tại {last_url}")
            return "FAILED"
        else:
            print(f"   ⚠️ OPTIONAL/NOT FOUND: [{group_name}] chưa được cài đặt (HTTP 404 tại {candidates[0]}).")
            return "SKIPPED"
    else:
        print(f"   ❌ FAILED: [{group_name}] tại {last_url} trả về HTTP {last_status}")
        print(f"   📄 Chi tiết: {last_text}")
        return "FAILED"


def run_t06_test():
    print("=" * 65)
    print(" BẮT ĐẦU KIỂM THỬ T06: AUXILIARY ENDPOINTS TEST")
    print("=" * 65)

    try:
        # Thử kết nối nhanh tới server trước
        requests.get(f"{BASE_URL}/health", timeout=5)
    except requests.exceptions.ConnectionError:
        print(f"❌ ERROR: Không kết nối được tới {BASE_URL}. Hãy kiểm tra xem Uvicorn đã bật chưa!")
        print("=" * 65)
        return

    passed_count = 0
    failed_count = 0
    skipped_count = 0

    for group in ENDPOINT_GROUPS:
        status = check_endpoint_group(group)
        if status in ("PASSED", "WARNING"):
            passed_count += 1
        elif status == "FAILED":
            failed_count += 1
        else:
            skipped_count += 1

    print("\n" + "=" * 65)
    print(
        f" KẾT QUẢ T06: {passed_count} đạt | "
        f"{skipped_count} chưa cài/tùy chọn | "
        f"{failed_count} lỗi"
    )
    if failed_count == 0 and passed_count >= 1:
        print(" 🎉 KIỂM THỬ T06 ĐẠT CHUẨN (PASSED)!")
    else:
        print(" ⚠️ KIỂM THỬ T06 CẦN KIỂM TRA THÊM CÁC ENDPOINT BỊ LỖI.")
    print("=" * 65)


if __name__ == "__main__":
    run_t06_test()
