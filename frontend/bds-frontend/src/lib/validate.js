import { AREA_LIMIT } from '../config.js';

/** Đọc số người dùng gõ. Chấp nhận "65", "65,5", "65.5". Trả về NaN nếu không phải số không âm. */
export function parseDecimal(raw) {
  const s = String(raw).trim();
  if (!/^\d+([.,]\d+)?$/.test(s)) return NaN;
  return Number(s.replace(',', '.'));
}

/** Kiểm tra biểu mẫu Dự đoán giá. Trả về object { tênTrường: 'thông báo lỗi' } (rỗng = hợp lệ). */
export function validatePredict({ area, bedrooms, district }) {
  const errors = {};

  if (!String(area).trim()) {
    errors.area = 'Vui lòng nhập diện tích.';
  } else if (/^\s*-/.test(String(area))) {
    errors.area = 'Diện tích không được là số âm.';
  } else {
    const n = parseDecimal(area);
    if (Number.isNaN(n)) errors.area = 'Diện tích phải là một số (ví dụ: 65 hoặc 65,5).';
    else if (n <= 0) errors.area = 'Diện tích phải lớn hơn 0 m².';
    else if (n > AREA_LIMIT) errors.area = `Diện tích tối đa là ${AREA_LIMIT.toLocaleString('vi-VN')} m² (giới hạn của mô hình).`;
  }
  if (!bedrooms) errors.bedrooms = 'Vui lòng chọn số phòng ngủ.';
  if (!district) errors.district = 'Vui lòng chọn quận / khu vực.';

  return errors;
}

/** Kiểm tra bộ lọc diện tích ở trang Khám phá dữ liệu. Trả về thông báo lỗi, hoặc '' nếu hợp lệ. */
export function validateFilters({ areaFrom, areaTo }) {
  const a = String(areaFrom).trim();
  const b = String(areaTo).trim();
  const na = a ? parseDecimal(a) : null;
  const nb = b ? parseDecimal(b) : null;

  if ((a && Number.isNaN(na)) || (b && Number.isNaN(nb))) {
    return 'Diện tích phải là số không âm (ví dụ: 50 hoặc 65,5).';
  }
  if (na !== null && nb !== null && na > nb) {
    return "Diện tích 'Từ' phải nhỏ hơn hoặc bằng 'Đến'.";
  }
  return '';
}
