// BỘ BIỂU ĐỒ SVG TỰ VIẾT (không cần thư viện ngoài).
// Mỗi biểu đồ nhận dữ liệu qua props và luôn ghi rõ ĐƠN VỊ trên trục / chú thích.
// Di chuột lên cột / điểm để xem giá trị chính xác (tooltip có sẵn của trình duyệt).

import { formatDecimal } from '../lib/format.js';

export const COLORS = ['#35286f', '#d9731a', '#2a8c82', '#7b6bd6', '#c06c9b', '#8c85b8', '#e0b341'];
const TEXT = '#4a4570';
const GRID = '#e4e0f3';
const AXIS = '#8c85b8';

/** Chia trục thành các mốc đẹp: 0, 0.5, 1, 1.5, ... */
function niceScale(maxValue, count = 5) {
  if (!(maxValue > 0)) return { max: 1, ticks: [0, 1] };
  const rough = maxValue / count;
  const pow = 10 ** Math.floor(Math.log10(rough));
  const norm = rough / pow;
  const step = (norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 5 ? 5 : 10) * pow;
  const max = Math.ceil(maxValue / step - 1e-9) * step;
  const ticks = [];
  for (let v = 0; v <= max + step / 2; v += step) ticks.push(Number(v.toFixed(10)));
  return { max, ticks };
}

function Legend({ items }) {
  return (
    <ul className="leg above">
      {items.map((it) => (
        <li key={it.label}>
          {it.line ? (
            <svg width="28" height="8" aria-hidden="true">
              <line x1="0" y1="4" x2="28" y2="4" stroke={it.color} strokeWidth="3" strokeDasharray={it.dash} />
            </svg>
          ) : (
            <span className="sw" style={{ background: it.color }} />
          )}
          {it.label}
        </li>
      ))}
    </ul>
  );
}

/** Khung trục chung: đường lưới, số trên trục dọc, tên đơn vị xoay dọc. */
function YAxis({ ticks, y, left, right, W, top, plotH, format, unit }) {
  return (
    <>
      {ticks.map((t) => (
        <g key={t}>
          <line x1={left} x2={W - right} y1={y(t)} y2={y(t)} stroke={t === 0 ? AXIS : GRID} />
          <text x={left - 8} y={y(t) + 4} textAnchor="end" fontSize="12" fill={TEXT}>
            {format(t)}
          </text>
        </g>
      ))}
      <text
        transform={`rotate(-90 14 ${top + plotH / 2})`}
        x="14"
        y={top + plotH / 2}
        textAnchor="middle"
        fontSize="12"
        fill={TEXT}
      >
        {unit}
      </text>
    </>
  );
}

/** Cột nhóm: mỗi mục trên trục ngang có nhiều cột (mỗi cột là một series). Giá trị null = bỏ qua. */
export function GroupedBarChart({ data, xKey, series, unit, label }) {
  const W = 640;
  const H = 290;
  const left = 64;
  const right = 12;
  const top = 12;
  const bottom = 40;
  const plotW = W - left - right;
  const plotH = H - top - bottom;

  const maxValue = Math.max(0, ...data.flatMap((d) => series.map((s) => d[s] ?? 0)));
  const { max: yMax, ticks } = niceScale(maxValue);
  const y = (v) => top + plotH - (v / yMax) * plotH;

  const groupW = plotW / data.length;
  const barW = Math.min(24, (groupW * 0.78) / series.length);
  const clusterW = barW * series.length;

  return (
    <>
      <Legend items={series.map((s, i) => ({ label: s, color: COLORS[i % COLORS.length] }))} />
      <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={label}>
        <YAxis ticks={ticks} y={y} left={left} right={right} W={W} top={top} plotH={plotH} format={(t) => formatDecimal(t, 2)} unit={unit} />
        {data.map((d, i) => {
          const cx = left + groupW * (i + 0.5);
          return (
            <g key={d[xKey]}>
              {series.map((s, j) =>
                d[s] == null ? null : (
                  <rect
                    key={s}
                    x={cx - clusterW / 2 + j * barW}
                    y={y(d[s])}
                    width={barW - 2}
                    height={y(0) - y(d[s])}
                    fill={COLORS[j % COLORS.length]}
                    rx="2"
                  >
                    <title>{`${s} – ${d[xKey]}: ${formatDecimal(d[s])} ${unit}`}</title>
                  </rect>
                ),
              )}
              <text x={cx} y={top + plotH + 20} textAnchor="middle" fontSize="12" fill={TEXT}>
                {d[xKey]}
              </text>
            </g>
          );
        })}
      </svg>
    </>
  );
}

/** Cột đơn: số lượng theo từng loại hình, có ghi số trên đầu cột. */
export function CountBarChart({ data, xKey, valueKey, unit, label, digits = 0, width = 400 }) {
  const W = width;
  const H = 250;
  const left = 64;
  const right = 12;
  const top = 24;
  const bottom = 36;
  const plotW = W - left - right;
  const plotH = H - top - bottom;

  const { max: yMax, ticks } = niceScale(Math.max(0, ...data.map((d) => d[valueKey])), 4);
  const y = (v) => top + plotH - (v / yMax) * plotH;
  const groupW = plotW / data.length;
  const barW = Math.min(64, groupW * 0.62);

  return (
    <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={label}>
      <YAxis ticks={ticks} y={y} left={left} right={right} W={W} top={top} plotH={plotH} format={(t) => formatDecimal(t, digits)} unit={unit} />
      {data.map((d, i) => {
        const cx = left + groupW * (i + 0.5);
        return (
          <g key={d[xKey]}>
            <rect x={cx - barW / 2} y={y(d[valueKey])} width={barW} height={y(0) - y(d[valueKey])} fill={COLORS[i % COLORS.length]} rx="2">
              <title>{`${d[xKey]}: ${formatDecimal(d[valueKey], digits)} ${unit}`}</title>
            </rect>
            <text x={cx} y={y(d[valueKey]) - 6} textAnchor="middle" fontSize="12" fontWeight="600" fill="#1d1747">
              {formatDecimal(d[valueKey], digits)}
            </text>
            <text x={cx} y={top + plotH + 18} textAnchor="middle" fontSize="11" fill={TEXT}>
              {d[xKey]}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

/** Biểu đồ tròn (vành khuyên) kèm chú thích có phần trăm. */
export function DonutChart({ data, nameKey, valueKey, label }) {
  const total = data.reduce((sum, d) => sum + d[valueKey], 0) || 1;
  let cumulative = 0;

  return (
    <div className="donut">
      <svg className="donut-fig" viewBox="0 0 42 42" width="180" height="180" role="img" aria-label={label}>
        {data.map((d, i) => {
          const part = (d[valueKey] / total) * 100;
          const offset = 25 - cumulative; // bắt đầu từ 12 giờ, đi theo chiều kim đồng hồ
          cumulative += part;
          return (
            <circle
              key={d[nameKey]}
              cx="21"
              cy="21"
              r="15.9155"
              fill="none"
              stroke={COLORS[i % COLORS.length]}
              strokeWidth="9"
              strokeDasharray={`${part} ${100 - part}`}
              strokeDashoffset={offset}
            >
              <title>{`${d[nameKey]}: ${formatDecimal(d[valueKey], 1)}%`}</title>
            </circle>
          );
        })}
      </svg>
      <ul className="leg col">
        {data.map((d, i) => (
          <li key={d[nameKey]}>
            <span className="sw" style={{ background: COLORS[i % COLORS.length] }} />
            {d[nameKey]} ({formatDecimal(d[valueKey], 1)}%)
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Đường: giá thực tế (nét liền) so với giá dự đoán (nét đứt) theo từng mẫu kiểm thử. */
export function CompareLineChart({ data, label }) {
  const W = 580;
  const H = 280;
  const left = 64;
  const right = 16;
  const top = 12;
  const bottom = 56;
  const plotW = W - left - right;
  const plotH = H - top - bottom;

  const maxValue = Math.max(...data.flatMap((d) => [d.actual, d.predicted]));
  const { max: yMax, ticks } = niceScale(maxValue);
  const y = (v) => top + plotH - (v / yMax) * plotH;
  const step = plotW / Math.max(1, data.length - 1);
  const x = (i) => left + i * step;
  const points = (key) => data.map((d, i) => `${x(i)},${y(d[key])}`).join(' ');

  return (
    <>
      <Legend
        items={[
          { label: 'Giá thực tế', color: '#35286f', line: true },
          { label: 'Giá dự đoán', color: '#d9731a', line: true, dash: '7 4' },
        ]}
      />
      <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={label}>
        <YAxis ticks={ticks} y={y} left={left} right={right} W={W} top={top} plotH={plotH} format={(t) => formatDecimal(t, 2)} unit="tỷ VNĐ" />
        {data.map((d, i) =>
          d.n === 1 || d.n % 5 === 0 ? (
            <text key={d.n} x={x(i)} y={top + plotH + 18} textAnchor="middle" fontSize="12" fill={TEXT}>
              {d.n}
            </text>
          ) : null,
        )}
        <text x={left + plotW / 2} y={H - 8} textAnchor="middle" fontSize="12" fill={TEXT}>
          Mẫu dữ liệu (số thứ tự)
        </text>
        <polyline fill="none" stroke="#35286f" strokeWidth="3" strokeLinejoin="round" points={points('actual')} />
        <polyline fill="none" stroke="#d9731a" strokeWidth="3" strokeLinejoin="round" strokeDasharray="8 5" points={points('predicted')} />
        {data.map((d, i) => (
          <rect key={d.n} x={x(i) - step / 2} y={top} width={step} height={plotH} fill="transparent">
            <title>{`Mẫu số ${d.n} – thực tế: ${formatDecimal(d.actual)} tỷ VNĐ; dự đoán: ${formatDecimal(d.predicted)} tỷ VNĐ`}</title>
          </rect>
        ))}
      </svg>
    </>
  );
}

/**
 * Biểu đồ phân tán: mỗi chấm là một căn hộ. points = [{ x, y }].
 * diagonal = true vẽ thêm đường y = x ("dự đoán đúng hoàn toàn"): chấm càng gần đường này càng chính xác.
 */
export function ScatterChart({ points, xTitle, yTitle, label, diagonal = false, color = '#35286f' }) {
  const W = 640;
  const H = 330;
  const left = 64;
  const right = 16;
  const top = 12;
  const bottom = 52;
  const plotW = W - left - right;
  const plotH = H - top - bottom;

  const maxX = Math.max(...points.map((p) => p.x));
  const maxY = Math.max(...points.map((p) => p.y));
  const both = diagonal ? Math.max(maxX, maxY) : null;
  const sx = niceScale(both ?? maxX);
  const sy = niceScale(both ?? maxY);
  const x = (v) => left + (v / sx.max) * plotW;
  const y = (v) => top + plotH - (v / sy.max) * plotH;

  return (
    <>
      {diagonal && (
        <Legend
          items={[
            { label: 'Căn hộ trong tập kiểm thử', color },
            { label: 'Đường dự đoán đúng hoàn toàn (thực tế = dự đoán)', color: '#d9731a', line: true, dash: '7 4' },
          ]}
        />
      )}
      <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={label}>
        <YAxis ticks={sy.ticks} y={y} left={left} right={right} W={W} top={top} plotH={plotH} format={(t) => formatDecimal(t, 2)} unit={yTitle} />
        {sx.ticks.map((t) => (
          <text key={t} x={x(t)} y={top + plotH + 18} textAnchor="middle" fontSize="12" fill={TEXT}>
            {formatDecimal(t, 2)}
          </text>
        ))}
        <text x={left + plotW / 2} y={H - 8} textAnchor="middle" fontSize="12" fill={TEXT}>
          {xTitle}
        </text>
        {diagonal && <line x1={x(0)} y1={y(0)} x2={x(sx.max)} y2={y(sx.max)} stroke="#d9731a" strokeWidth="2.5" strokeDasharray="8 5" />}
        {points.map((p, i) => (
          <circle key={i} cx={x(p.x)} cy={y(p.y)} r="4" fill={color} fillOpacity="0.55" stroke="#fff" strokeWidth="0.8">
            <title>{`${xTitle}: ${formatDecimal(p.x, 2)}; ${yTitle}: ${formatDecimal(p.y, 2)}`}</title>
          </circle>
        ))}
      </svg>
    </>
  );
}
