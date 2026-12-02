// Định dạng số theo kiểu Việt Nam: dấu chấm ngăn cách hàng nghìn, dấu phẩy cho phần thập phân.
// Luôn ghi kèm đơn vị: VNĐ, tỷ VNĐ, triệu VNĐ/m², m², %.

const intFormat = new Intl.NumberFormat('vi-VN');

export const formatInt = (n) => intFormat.format(Math.round(n));

export const formatDecimal = (n, digits = 2) =>
  new Intl.NumberFormat('vi-VN', { maximumFractionDigits: digits }).format(n);

/** 3850000000 -> "3.850.000.000 VNĐ" */
export const formatVND = (n) => `${formatInt(n)} VNĐ`;

/** 3850000000 -> "3,85 tỷ VNĐ" */
export const formatTy = (n) => `${formatDecimal(n / 1e9, 2)} tỷ VNĐ`;

/** 77000000 -> "77 triệu VNĐ/m²" */
export const formatTrieuPerM2 = (n) => `${formatDecimal(n / 1e6, 1)} triệu VNĐ/m²`;

/** 0.78 -> "78%" */
export const formatPercent = (ratio, digits = 0) => `${formatDecimal(ratio * 100, digits)}%`;
