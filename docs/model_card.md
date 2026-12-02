# Model Card – Real Estate Price Prediction (SV2)

## 1. Thông tin chung
- Tên mô hình đang được đóng gói: Ridge Regression.
- Phiên bản ghi trong metadata hiện tại: 1.0.
- Bài toán: hồi quy dự đoán tổng giá rao bán căn hộ.
- Đơn vị đầu ra: VNĐ.
- Artifact: `models/pipeline.joblib`.
- Metadata: `models/metadata.json`.
- Script huấn luyện: `src/model/train.py`.
- Script đánh giá: `src/model/evaluate.py`.

## 2. Dữ liệu và phạm vi
- Tệp dữ liệu: `data/bds_hcm_du_lieu_sach_tuan3.csv`.
- Số dòng sau các kiểm tra cơ bản trong lần chạy hiện tại: 812.
- Các đặc trưng đầu vào: `area_name`, `area_m2`, `bedrooms`.
- Biến mục tiêu: `price_vnd` (tổng giá rao bán, VNĐ).
- Dữ liệu mô tả căn hộ tại TP.HCM theo nguồn và thời điểm có trong bộ dữ liệu. Không suy rộng thành giá giao dịch thực tế.

## 3. Tiền xử lý
- Biến số: điền thiếu bằng trung vị và chuẩn hóa StandardScaler.
- Biến phân loại: điền thiếu bằng giá trị phổ biến nhất và OneHotEncoder.
- OneHotEncoder dùng `handle_unknown='ignore'` cho danh mục mới.
- Các bước tiền xử lý nằm trong cùng sklearn Pipeline với estimator.

## 4. Huấn luyện và đánh giá
- Seed: 42.
- Cách chia hiện tại: ngẫu nhiên 70% Train, 15% Validation, 15% Test.
- Số mẫu: 568 Train, 121 Validation, 123 Test.
- Mô hình được chọn trong lần chạy được ghi nhận: Ridge, alpha=1.0.
- Chọn mô hình dựa trên MAE Validation; sau đó fit lại trên Train+Validation.
- Baseline: dự đoán bằng trung vị `price_vnd` của Train.
- Kết quả Test và so sánh Baseline được lưu tại `reports/metrics.csv`.

## 5. Kết quả hiện tại
Các con số được sinh lại bằng `python src/model/evaluate.py`; xem `reports/metrics.csv` để lấy giá trị chính xác.

- MAE, RMSE được báo cáo bằng VNĐ; R² là chỉ số bổ sung.
- Nếu R² âm, cần nêu rõ mô hình chưa giải thích tốt biến thiên giá trên tập Test.
- Không tuyên bố mô hình vượt Baseline nếu MAE trên cùng Test không thấp hơn Baseline.

## 6. Hạn chế
- Bộ dữ liệu có quy mô nhỏ (812 dòng trong lần chạy này).
- Chỉ dùng ba đặc trưng; có thể còn thiếu thông tin quan trọng như chất lượng nội thất, vị trí chi tiết, pháp lý, tuổi tòa nhà và thời điểm đăng.
- Split hiện tại là random split, chưa chứng minh không có cùng căn hộ/nhóm căn hộ ở nhiều tập. Cần SV1 xác nhận nhận diện trùng và manifest.
- Giá là giá rao bán trong dữ liệu, không phải giá giao dịch đã xác thực.
- Mô hình không được khuyến nghị dùng làm căn cứ định giá chính thức hoặc quyết định tài chính.

## 7. Sử dụng dự kiến và ngoài dự kiến
- Dự kiến: minh họa học máy và đưa ra ước lượng tham khảo cho căn hộ có đặc trưng tương tự dữ liệu huấn luyện.
- Ngoài dự kiến: định giá pháp lý, cam kết giá bán, tư vấn đầu tư hoặc dự đoán ngoài phạm vi dữ liệu.

## 8. Tích hợp
- Backend cần nạp trực tiếp `models/pipeline.joblib` khi khởi động.
- Không tự triển khai lại chuẩn hóa/mã hóa ở API.
- Cần kiểm thử T07: cùng một input phải cho kết quả nhất quán giữa gọi Pipeline trực tiếp và endpoint `/predict` trong dung sai đã thống nhất.

## 9. Tái lập
Từ thư mục gốc repository:

```bash
python src/model/train.py
python src/model/evaluate.py
python src/model/tune.py
```

Lưu ý: `tune.py` chỉ tìm tham số trên Validation và ghi `models/best_params.json`; chưa tự thay đổi cấu hình trong `train.py` hay cập nhật Pipeline đã lưu. Sau khi nhóm duyệt cấu hình tốt nhất, cần cập nhật huấn luyện chính thức và chốt lại Test.
