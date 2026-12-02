# Báo cáo phần mô hình học máy – SV2

## 1. Mục tiêu
Xây dựng pipeline dự đoán tổng giá rao bán căn hộ tại TP.HCM, đánh giá hiệu quả so với Baseline và bàn giao artifact cho SV3 tích hợp API.

## 2. Dữ liệu và đặc trưng
- Tệp: `data/bds_hcm_du_lieu_sach_tuan3.csv`.
- Số mẫu sau kiểm tra cơ bản: 812.
- Target: `price_vnd` (VNĐ).
- Features: `area_name`, `area_m2`, `bedrooms`.
- `listing_id` chỉ dùng định danh, không làm đầu vào mô hình.

## 3. Tiền xử lý
- Dữ liệu số (`area_m2`, `bedrooms`): SimpleImputer(strategy='median') và StandardScaler.
- Dữ liệu phân loại (`area_name`): SimpleImputer(strategy='most_frequent') và OneHotEncoder(handle_unknown='ignore').
- Tiền xử lý được đóng gói trong sklearn Pipeline cùng estimator.

## 4. Baseline và mô hình
- Baseline: dự đoán mọi mẫu bằng trung vị giá của tập Train.
- Mô hình thử nghiệm: Ridge Regression và Random Forest.
- Trong lần chạy chính thức hiện có, Ridge alpha=1.0 được chọn theo MAE Validation.
- Tập Test chỉ được dùng sau khi chọn mô hình; Ridge được fit lại trên Train+Validation.

## 5. Thiết lập thực nghiệm
- Seed: 42.
- Chia ngẫu nhiên: 70% Train, 15% Validation, 15% Test.
- Số mẫu: 568 / 121 / 123.
- Chỉ số: MAE, RMSE (VNĐ) và R².

## 6. Kết quả
Bảng kết quả có thể tái tạo bằng `python src/model/evaluate.py` và được lưu trong `reports/metrics.csv`. Phân tích sai số theo khu vực, diện tích và số phòng ngủ nằm trong `reports/error_analysis.md` cùng các CSV tương ứng.

**Kết quả lần huấn luyện đã lưu trong metadata:** Ridge có MAE Test khoảng 1.312 tỷ VNĐ, RMSE Test khoảng 1.536 tỷ VNĐ và R² = -0.0449. R² âm cho thấy hiệu quả giải thích biến thiên trên Test còn yếu; cần trình bày trung thực và so sánh MAE với Baseline trên cùng tập Test trước khi kết luận.

## 7. Tinh chỉnh tham số
Script `src/model/tune.py` thực hiện tìm kiếm giới hạn trên Validation cho Ridge và Random Forest. Kết quả được lưu ở `reports/tuning_results.csv`, cấu hình tốt nhất ở `models/best_params.json`. Tập Test không được dùng trong quá trình tìm kiếm tham số. Cấu hình tìm được cần được nhóm duyệt và tích hợp vào lần huấn luyện chốt trước khi công bố kết quả nghiệm thu.

## 8. Bàn giao
- `src/model/train.py`: huấn luyện và lưu pipeline/metadata.
- `src/model/evaluate.py`: đánh giá Baseline và Ridge, xuất metric và phân tích lỗi.
- `src/model/tune.py`: tìm tham số trên Validation.
- `models/pipeline.joblib`: Pipeline đã huấn luyện.
- `models/metadata.json`: thông tin mô hình và metric.
- `models/best_params.json`: cấu hình tốt nhất từ tìm kiếm Validation.
- `reports/metrics.csv`: bảng so sánh metric trên Test.
- `reports/error_analysis.md`: phân tích sai số theo nhóm.
- `docs/model_card.md`: mô tả mục đích, dữ liệu, giới hạn và cách sử dụng mô hình.

## 9. Hạn chế và việc cần phối hợp
1. SV1 xác nhận manifest, cách nhận diện trùng và nguy cơ cùng căn hộ xuất hiện ở nhiều tập. Hiện script dùng random split do CSV chưa có `property_group_id`/`posted_at`.
2. SV2 cập nhật cấu hình được chọn từ `best_params.json` vào quy trình huấn luyện chính thức, sau đó chốt lại metric Test.
3. SV3 tích hợp trực tiếp `pipeline.joblib` vào API; endpoint không được dùng công thức giả lập.
4. SV2 và SV3 chạy T07 để xác nhận dự đoán API khớp Pipeline trực tiếp.

## 10. Kết luận
Repository đã có baseline, hai mô hình ứng viên, quy trình chọn theo Validation và artifact Pipeline/Metadata. Các sản phẩm bổ sung trong thư mục này giúp hoàn thiện hồ sơ đánh giá và mô tả mô hình. Chưa thể xác nhận tích hợp API và nghiệm thu T07 cho đến khi backend dùng đúng Pipeline và kiểm thử được chạy thành công.
