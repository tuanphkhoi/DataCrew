# Phân tích sai số mô hình (SV2)

## Phạm vi đánh giá

- Số mẫu sau kiểm tra: 820.
- Train/Validation/Test: 574/123/123.
- Chia ngẫu nhiên theo seed=42, tỷ lệ 70/15/15 (đồng bộ với `data/split_manifest.csv`).
- Baseline và RandomForest được đánh giá trên cùng tập Test.
- RandomForest được fit trên Train+Validation; tập Test không dùng để chọn tham số.

## Kết quả so sánh

| Mô hình | MAE (tỷ VNĐ) | RMSE (tỷ VNĐ) | R² |
|---|---:|---:|---:|
| Baseline median | 1.425 | 1.716 | -0.0312 |
| RandomForest | 0.325 | 0.436 | 0.9333 |

MAE của RandomForest thay đổi **-77.16%** so với Baseline (số âm nghĩa là MAE giảm).

## Sai số theo nhóm

### Theo khu vực

| Khu vực | Số mẫu | MAE (tỷ VNĐ) |
|---|---:|---:|
| Bình Thạnh | 15 | 0.472 |
| Bình Tân | 9 | 0.226 |
| Gò Vấp | 10 | 0.181 |
| Quận 10 | 22 | 0.338 |
| Quận 2 | 8 | 0.557 |
| Quận 4 | 15 | 0.322 |
| Quận 7 | 15 | 0.311 |
| Thủ Đức | 17 | 0.336 |
| Tân Bình | 12 | 0.166 |

### Theo diện tích

| Nhóm diện tích | Số mẫu | MAE (tỷ VNĐ) |
|---|---:|---:|
| <=50 m2 | 25 | 0.180 |
| 50-70 m2 | 30 | 0.316 |
| 70-90 m2 | 37 | 0.316 |
| >90 m2 | 31 | 0.464 |

### Theo số phòng ngủ

| Số phòng ngủ | Số mẫu | MAE (tỷ VNĐ) |
|---|---:|---:|
| 0 | 8 | 0.122 |
| 1 | 21 | 0.230 |
| 2 | 55 | 0.303 |
| 3 | 39 | 0.450 |

## Hạn chế và cách diễn giải

- Bộ dữ liệu gồm 820 mẫu với 3 đặc trưng đầu vào: `area_name`, `area_m2`, `bedrooms`.
- Nguồn dữ liệu hiện là `nhatot_fallback_raw` (dữ liệu dự phòng cố định seed=42); cần thay bằng tin đăng thu thập thực tế trước khi triển khai thương mại.
- Giá dự đoán là giá rao bán tham khảo, không phải giá giao dịch đã xác thực.
