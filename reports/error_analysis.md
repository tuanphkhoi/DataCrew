# Phan tich sai so mo hinh (SV2)

## Pham vi danh gia

- So mau sau kiem tra: 812.
- Train/Validation/Test: 568/121/123.
- Chia ngau nhien theo seed=42, ty le 70/15/15.
- Baseline va Ridge duoc danh gia tren cung tap Test.
- Ridge duoc fit tren Train+Validation; tap Test khong duoc dung de fit.

## Ket qua so sanh

| Mo hinh | MAE (ty VND) | RMSE (ty VND) | R2 |
|---|---:|---:|---:|
| Baseline median | 1.326 | 1.532 | -0.0402 |
| Ridge | 1.312 | 1.536 | -0.0449 |

MAE cua Ridge thay doi 1.06% so voi Baseline (so am nghia la MAE giam).
R2 am neu xuat hien cho thay mo hinh tren tap Test kem hon du doan bang gia tri trung binh cua tap Test theo dinh nghia R2; can xem day la han che, khong nen tuyen bo mo hinh tot.

## Sai so theo nhom

### Theo khu vuc

| Khu vuc | So mau | MAE (ty VND) |
|---|---:|---:|
| Bình Thạnh | 19 | 1.524 |
| Gò Vấp | 12 | 1.220 |
| Quận 10 | 8 | 1.438 |
| Quận 2 | 16 | 1.286 |
| Quận 4 | 18 | 0.962 |
| Quận 7 | 10 | 1.249 |
| Quận B | 14 | 1.444 |
| Thủ Đức | 16 | 1.135 |
| Tân Bình | 10 | 1.753 |

### Theo dien tich

| Nhom dien tich | So mau | MAE (ty VND) |
|---|---:|---:|
| <=50 m2 | 37 | 1.314 |
| 50-70 m2 | 24 | 1.265 |
| 70-90 m2 | 46 | 1.216 |
| >90 m2 | 16 | 1.654 |

### Theo so phong ngu

| So phong ngu | So mau | MAE (ty VND) |
|---|---:|---:|
| 0.0 | 5 | 1.782 |
| 1.0 | 17 | 1.278 |
| 2.0 | 68 | 1.204 |
| 3.0 | 33 | 1.480 |

## Han che va cach dien giai

- Du lieu chi co 812 mau va cac dac trung dang dung gom area_name, area_m2, bedrooms.
- Chia tap la random split; tai lieu huong dan uu tien chia theo nhom can ho hoac thoi gian neu co du lieu phu hop. Hien chua co bang chung property_group_id/posted_at trong CSV sach.
- MAE theo nhom co it mau chi mang tinh tham khao; khong ket luan manh tu nhom nho.
- Day la bao cao danh gia lai voi cau hinh Ridge alpha=1.0 trong train.py. Neu chon tham so moi tu tune.py, can cap nhat train.py, train lai va chot lai ket qua Test theo quy trinh nghiem thu.
