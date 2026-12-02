// Các thông số dùng chung. Sửa ở đây là áp dụng cho toàn bộ web.
// Đồng bộ 100% với backend/app/schemas.py (SV3), models/metadata.json (SV2) và data/bds_hcm_du_lieu_sach_tuan3.csv (SV1).

// Giới hạn mà backend chấp nhận (schemas.py): diện tích > 0 và ≤ 5000 m²; phòng ngủ 0–30.
export const AREA_LIMIT = 5000;

// Phạm vi dữ liệu huấn luyện thật (tính từ file CSV sạch). Ngoài phạm vi này kết quả kém tin cậy.
export const DATA_AREA_MIN = 25;
export const DATA_AREA_MAX = 115;
export const DATA_BEDROOMS_MAX = 3;

// Danh sách 9 khu vực hợp lệ: khớp chính xác AreaNameEnum trong backend/app/schemas.py.
export const DISTRICTS = ['Bình Thạnh', 'Bình Tân', 'Gò Vấp', 'Quận 2', 'Quận 4', 'Quận 7', 'Quận 10', 'Tân Bình', 'Thủ Đức'];

// Số phòng ngủ trong ô chọn (0 = Studio).
export const BEDROOM_OPTIONS = [
  { value: '0', label: 'Studio' },
  { value: '1', label: '1' },
  { value: '2', label: '2' },
  { value: '3', label: '3' },
  { value: '4', label: '4' },
  { value: '5', label: '5' },
];

// Danh sách trang: dùng cho thanh điều hướng và tiêu đề tab trình duyệt.
export const PAGES = [
  { path: '/', label: 'Giới thiệu đề tài' },
  { path: '/du-doan', label: 'Dự đoán giá' },
  { path: '/kham-pha', label: 'Khám phá dữ liệu' },
  { path: '/danh-gia', label: 'Đánh giá mô hình' },
];
