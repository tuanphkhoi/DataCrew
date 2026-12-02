import { getEvaluation } from '../api/index.js';
import { ScatterChart } from '../components/charts.jsx';
import { AlertTriangleIcon } from '../components/Icons.jsx';
import PageBanner from '../components/PageBanner.jsx';
import StateBox, { Spinner } from '../components/StateBox.jsx';
import { useAsync } from '../hooks/useAsync.js';
import { formatDecimal, formatInt } from '../lib/format.js';
import { DATA_SOURCES } from '../lib/stats.js';

const TABLE_ROWS = 10; // số dòng hiển thị trong bảng so sánh
const bn = (vnd) => formatDecimal(vnd / 1e9, 2); // VNĐ -> tỷ VNĐ

/** Nhận xét được sinh trực tiếp từ số liệu, nên luôn khớp với bảng chỉ số. */
function buildNotes(ev) {
  const { metrics: m, baseline: b } = ev;
  const maePct = (m.maeVnd / ev.meanActualVnd) * 100;
  const notes = [
    `Sai số tuyệt đối trung bình (MAE) của ${ev.model} là ${bn(m.maeVnd)} tỷ VNĐ, tương đương khoảng ${formatDecimal(maePct, 0)}% giá rao bán trung bình của tập kiểm thử (${bn(ev.meanActualVnd)} tỷ VNĐ).`,
  ];
  if (m.r2 <= 0) {
    notes.push(
      `R² = ${formatDecimal(m.r2, 3)} (không dương): ở lần đánh giá này mô hình chưa giải thích được biến động giá, kết quả không tốt hơn việc luôn đoán một mức giá trung bình.`,
    );
  } else {
    notes.push(`R² = ${formatDecimal(m.r2, 3)}: mô hình giải thích được khoảng ${formatDecimal(m.r2 * 100, 0)}% biến động giá trong tập kiểm thử.`);
  }
  notes.push(
    `Mốc so sánh "${b.label.toLowerCase()}" có MAE ${bn(b.maeVnd)} tỷ VNĐ và R² ${formatDecimal(b.r2, 3)}; ${
      m.maeVnd < b.maeVnd ? 'mô hình nhỉnh hơn mốc này một chút.' : 'mô hình chưa vượt được mốc này.'
    }`,
  );
  return notes;
}

export default function Evaluate() {
  const evaluation = useAsync(getEvaluation, []);
  const ev = evaluation.data;
  const samples = ev?.samples ?? [];

  const metricRows = ev
    ? [
        ['MAE – sai số tuyệt đối trung bình', bn(ev.metrics.maeVnd), bn(ev.baseline.maeVnd), 'tỷ VNĐ', 'Trung bình mô hình lệch bao nhiêu so với giá rao bán thực tế. Càng nhỏ càng tốt.'],
        ['RMSE – căn bậc hai sai số bình phương', bn(ev.metrics.rmseVnd), bn(ev.baseline.rmseVnd), 'tỷ VNĐ', 'Giống MAE nhưng phạt nặng các mẫu lệch lớn. Càng nhỏ càng tốt.'],
        ['R² – hệ số xác định', formatDecimal(ev.metrics.r2, 3), formatDecimal(ev.baseline.r2, 3), 'không có đơn vị', 'Mức mô hình giải thích được biến động giá. Gần 1 là tốt; ≤ 0 nghĩa là không hơn việc đoán giá trung bình.'],
      ]
    : [];

  return (
    <>
      <PageBanner title="Đánh giá mô hình">Đối chiếu giá rao bán thực tế với giá dự đoán của mô hình trên tập kiểm thử.</PageBanner>

      <main className="up stack">
        <div aria-live="polite">
          {evaluation.status === 'loading' && (
            <div className="card sh">
              <StateBox icon={<Spinner />} title="Đang tải kết quả đánh giá…" minHeight={320}>
                Vui lòng chờ trong giây lát.
              </StateBox>
            </div>
          )}

          {evaluation.status === 'error' && (
            <div className="card sh">
              <StateBox
                tone="bad"
                icon={<AlertTriangleIcon size={48} style={{ color: 'var(--err)' }} />}
                title="Không tải được kết quả đánh giá"
                minHeight={320}
                action={
                  <button type="button" className="btn sec" onClick={evaluation.reload}>
                    Thử lại
                  </button>
                }
              >
                Đã có lỗi khi đọc dữ liệu đánh giá. Vui lòng thử lại.
              </StateBox>
            </div>
          )}
        </div>

        {ev && (
          <>
            <section className="card sh">
              <h2>Bảng chỉ số đánh giá</h2>
              <p className="chart-unit">
                Mô hình {ev.model} (phiên bản {ev.modelVersion}), tính trên {formatInt(ev.testRows)} căn hộ của tập kiểm thử.
              </p>
              <div className="ov">
                <table className="metric-table">
                  <thead>
                    <tr>
                      <th>Chỉ số</th>
                      <th>{ev.model}</th>
                      <th>Mốc so sánh</th>
                      <th>Đơn vị</th>
                      <th>Ý nghĩa</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metricRows.map(([name, value, base, unit, meaning]) => (
                      <tr key={name}>
                        <td>{name}</td>
                        <td>
                          <strong>{value}</strong>
                        </td>
                        <td>{base}</td>
                        <td>{unit}</td>
                        <td>{meaning}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="note">
                Mốc so sánh: {ev.baseline.label.toLowerCase()} ({bn(ev.baseline.valueVnd)} tỷ VNĐ). Số liệu do SV2 cung cấp (models/metadata.json).
              </p>
            </section>

            <section className="card sh">
              <h2 className="chart-title">So sánh giá thực tế và giá dự đoán</h2>
              <p className="chart-unit">Mỗi chấm là một căn hộ trong tập kiểm thử. Đơn vị: tỷ VNĐ</p>
              <ScatterChart
                points={samples.map((s) => ({ x: s.actualVnd / 1e9, y: s.predictedVnd / 1e9 }))}
                xTitle="Giá thực tế (tỷ VNĐ)"
                yTitle="Giá dự đoán (tỷ VNĐ)"
                diagonal
                label="Biểu đồ phân tán giá thực tế và giá dự đoán (tỷ VNĐ) của các căn hộ trong tập kiểm thử"
              />
            </section>

            <div className="row">
              <section className="card eval-table">
                <h2>Dự báo và so sánh</h2>
                <div className="ov">
                  <table>
                    <thead>
                      <tr>
                        <th>STT</th>
                        <th>Diện tích (m²)</th>
                        <th>Phòng ngủ</th>
                        <th>Khu vực</th>
                        <th>Giá thực tế (tỷ VNĐ)</th>
                        <th>Giá dự đoán (tỷ VNĐ)</th>
                        <th>Sai số (%)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {samples.slice(0, TABLE_ROWS).map((s) => {
                        const errorPct = (Math.abs(s.actualVnd - s.predictedVnd) / s.actualVnd) * 100;
                        return (
                          <tr key={s.id}>
                            <td>{s.id}</td>
                            <td>{formatDecimal(s.area, 1)}</td>
                            <td>{s.bedrooms}</td>
                            <td>{s.district}</td>
                            <td>{bn(s.actualVnd)}</td>
                            <td>{bn(s.predictedVnd)}</td>
                            <td>{formatDecimal(errorPct, 1)}%</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
                <p className="note">
                  Hiển thị {Math.min(TABLE_ROWS, samples.length)} trên {formatInt(samples.length)} căn hộ kiểm thử. Sai số (%) = |giá thực tế − giá dự đoán| ÷ giá thực tế × 100.
                </p>
              </section>

              <section className="card eval-notes">
                <h2>Nhận xét</h2>
                <ul className="notes-list">
                  {buildNotes(ev).map((n) => (
                    <li key={n}>{n}</li>
                  ))}
                </ul>
                <h3 className="notes-sub">Hạn chế cần lưu ý</h3>
                <ul className="notes-list">
                  <li>
                    Mô hình chỉ dùng 3 đầu vào: diện tích, số phòng ngủ và khu vực. Dữ liệu có {formatInt(ev.trainRows + ev.validationRows + ev.testRows)} tin, chia {ev.split}.
                  </li>
                  <li>Giá là giá rao bán do người đăng tin đặt, không phải giá giao dịch.</li>
                  <li>
                    Dữ liệu chia ngẫu nhiên vì không có mã nhóm căn hộ (property_group_id) hoặc thời gian đăng tin (posted_at); SV2 ghi chú cần xác nhận cách chia này với SV1.
                  </li>
                  {DATA_SOURCES.some((x) => /fallback/i.test(x)) && (
                    <li>
                      Cột nguồn (source) của toàn bộ dữ liệu ghi "{DATA_SOURCES.join(', ')}", tức là dữ liệu dự phòng; cần SV1 xác nhận đây là tin đăng thật trước khi dùng cho báo cáo.
                    </li>
                  )}
                </ul>
              </section>
            </div>
          </>
        )}
      </main>
    </>
  );
}
