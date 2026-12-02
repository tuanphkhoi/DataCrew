// Tính số liệu tổng hợp cho trang "Khám phá dữ liệu" từ file CSV sạch của SV1 (src/data/dataset.json).
import dataset from '../data/dataset.json';
import { DISTRICTS } from '../config.js';
import { parseDecimal } from './validate.js';

const ROWS = dataset.rows.map(([district, area, bedrooms, price]) => ({ district, area, bedrooms, price }));
export const DATA_SOURCES = dataset.sources;
export const DATA_FILE = dataset.file;
export const DATA_TOTAL = ROWS.length;

const avg = (list) => list.reduce((a, b) => a + b, 0) / list.length;
const round = (n, d) => Math.round(n * 10 ** d) / 10 ** d;

/** filters: { district, bedrooms, areaFrom, areaTo } (bỏ trống = tất cả) */
export function computeStats(filters = {}) {
  const from = filters.areaFrom ? parseDecimal(filters.areaFrom) : null;
  const to = filters.areaTo ? parseDecimal(filters.areaTo) : null;
  const rows = ROWS.filter(
    (r) =>
      (!filters.district || r.district === filters.district) &&
      (!filters.bedrooms || String(r.bedrooms) === String(filters.bedrooms)) &&
      (from === null || r.area >= from) &&
      (to === null || r.area <= to),
  );
  if (rows.length === 0) return { total: 0 };

  const districts = DISTRICTS.filter((d) => rows.some((r) => r.district === d));
  const bedroomValues = [...new Set(rows.map((r) => r.bedrooms))].sort((a, b) => a - b);
  return {
    total: rows.length,
    avgPriceVnd: Math.round(avg(rows.map((r) => r.price))),
    avgPricePerM2Vnd: Math.round(avg(rows.map((r) => r.price / r.area))),
    priceByDistrict: districts.map((d) => ({
      district: d,
      avgBillion: round(avg(rows.filter((r) => r.district === d).map((r) => r.price)) / 1e9, 2),
    })),
    countByBedrooms: bedroomValues.map((b) => ({
      bedrooms: b === 0 ? 'Studio' : `${b} PN`,
      count: rows.filter((r) => r.bedrooms === b).length,
    })),
    shareByDistrict: districts.map((d) => ({
      district: d,
      share: round((100 * rows.filter((r) => r.district === d).length) / rows.length, 1),
    })),
    points: rows.map((r) => ({ x: r.area, y: r.price / 1e9 })),
  };
}
