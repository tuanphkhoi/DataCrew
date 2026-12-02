// LỚP GỌI API – mọi trang chỉ gọi hàm trong file này, không tự gọi fetch.
//
// - /predict      : gọi API THẬT của SV3 (FastAPI), đúng tên trường backend (area_name, area_m2, bedrooms).
// - Khám phá dữ liệu: tính từ file CSV sạch của SV1 (src/data/dataset.json) – backend chưa có /stats.
// - Đánh giá mô hình: dùng metric trong models/metadata.json của SV2 và dự đoán của pipeline.joblib trên tập test
//   (src/data/evaluation.json) – backend chưa có /model-metrics trả dữ liệu thật.
//
// Địa chỉ API: mặc định "/api" (vite.config.js chuyển tiếp tới http://127.0.0.1:8000, nên không bị chặn CORS).
// Muốn đổi: tạo file .env với VITE_API_URL=http://địa-chỉ-khác

import evaluation from '../data/evaluation.json';
import { BEDROOM_OPTIONS, DATA_AREA_MAX, DATA_AREA_MIN, DATA_BEDROOMS_MAX, DISTRICTS } from '../config.js';
import { formatDecimal } from '../lib/format.js';
import { computeStats } from '../lib/stats.js';

const IS_STANDALONE =
  import.meta.env.VITE_STANDALONE === '1' ||
  (typeof window !== 'undefined' && window.location.protocol === 'file:');
const DEFAULT_BASE_URL = IS_STANDALONE ? 'https://datacrew-bds-hcm.netlify.app/api' : '/api';
const BASE_URL = (import.meta.env.VITE_API_URL || DEFAULT_BASE_URL).replace(/\/$/, '');

/** Lỗi từ API. status = mã HTTP (422 = nhập sai, 0 = không kết nối được), fields = lỗi theo từng ô. */
export class ApiError extends Error {
  constructor(message, status, fields = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
}

// Backend dùng tên trường khác giao diện -> đổi qua lại ở ĐÂY.
const FIELD_FROM_API = { area_m2: 'area', bedrooms: 'bedrooms', area_name: 'district' };

async function request(path, { method = 'GET', body } = {}) {
  let res;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError('Không kết nối được máy chủ', 0);
  }
  if (!res.ok) {
    const fields = {};
    if (res.status === 422) {
      // SV3: { success:false, error_type:"ValidationError", message, details:[{field,message}] }
      const payload = await res.json().catch(() => ({}));
      (payload.details || []).forEach((d) => {
        const key = FIELD_FROM_API[String(d.field).split(' -> ').pop()];
        if (key && !fields[key]) fields[key] = d.message;
      });
    }
    throw new ApiError(`API trả về lỗi ${res.status}`, res.status, fields);
  }
  return res.json();
}

const resolved = (value) => Promise.resolve(value);

/** Danh mục cho các ô chọn. */
export const getOptions = () => resolved({ districts: DISTRICTS, bedrooms: BEDROOM_OPTIONS });

/** Cảnh báo do giao diện tự thêm (ngoài các cảnh báo backend trả về). */
function localWarnings({ area, bedrooms }, modelVersion) {
  const list = [];
  if (area < DATA_AREA_MIN || area > DATA_AREA_MAX) {
    list.push(
      `Dữ liệu huấn luyện chỉ gồm căn hộ từ ${DATA_AREA_MIN} đến ${DATA_AREA_MAX} m²; diện tích ${formatDecimal(area)} m² nằm ngoài phạm vi này nên kết quả kém tin cậy.`,
    );
  }
  if (bedrooms > DATA_BEDROOMS_MAX) {
    list.push(`Dữ liệu huấn luyện chỉ có căn hộ từ 0 đến ${DATA_BEDROOMS_MAX} phòng ngủ; ${bedrooms} phòng ngủ nằm ngoài phạm vi này.`);
  }
  if (/mock/i.test(modelVersion || '')) {
    list.push('Máy chủ đang chạy mô hình giả lập (phiên bản "mock"): mức giá chỉ để minh họa, chưa phải kết quả của mô hình học máy.');
  }
  return list;
}

/**
 * input: { area, bedrooms, district } -> { priceVnd, pricePerM2Vnd, modelVersion, warnings[] }
 * Ném ApiError khi lỗi (status 422 = nhập sai, 0 = mất kết nối, khác = lỗi máy chủ).
 */
export async function predictPrice(input) {
  const data = await request('/predict', {
    method: 'POST',
    body: { area_name: input.district, area_m2: input.area, bedrooms: input.bedrooms },
  });
  return {
    priceVnd: data.price_vnd,
    pricePerM2Vnd: data.price_per_m2,
    modelVersion: data.model_version,
    warnings: [...(data.warnings || []), ...localWarnings(input, data.model_version)],
  };
}

/** filters: { district, bedrooms, areaFrom, areaTo } -> số liệu cho trang Khám phá dữ liệu */
export const getStats = (filters) => resolved(computeStats(filters));

/** -> thông tin đánh giá mô hình của SV2 (xem src/data/evaluation.json) */
export const getEvaluation = () => resolved(evaluation);
