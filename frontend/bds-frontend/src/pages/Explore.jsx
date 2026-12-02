import { useState } from 'react';
import { getOptions, getStats } from '../api/index.js';
import { CountBarChart, DonutChart, ScatterChart } from '../components/charts.jsx';
import { asOptions } from '../components/Field.jsx';
import { AlertTriangleIcon, SearchIcon } from '../components/Icons.jsx';
import PageBanner from '../components/PageBanner.jsx';
import StateBox, { Spinner } from '../components/StateBox.jsx';
import { useAsync } from '../hooks/useAsync.js';
import { formatDecimal, formatInt } from '../lib/format.js';
import { DATA_FILE, DATA_TOTAL } from '../lib/stats.js';
import { validateFilters } from '../lib/validate.js';

const NO_FILTER = { district: '', bedrooms: '', areaFrom: '', areaTo: '' };

function Kpi({ title, value, unit }) {
  return (
    <div className="card sh kpi">
      <small>{title}</small>
      <b>{value}</b>
      <small className="unit-line">{unit}</small>
    </div>
  );
}

export default function Explore() {
  const [draft, setDraft] = useState(NO_FILTER); // nội dung đang chọn trong bộ lọc
  const [applied, setApplied] = useState(NO_FILTER); // bộ lọc đã bấm "Áp dụng"
  const [filterError, setFilterError] = useState('');

  const options = useAsync(getOptions, []);
  const stats = useAsync(() => getStats(applied), [applied]);
  const data = stats.data;

  const set = (name) => (e) => setDraft((d) => ({ ...d, [name]: e.target.value }));

  function apply(e) {
    e.preventDefault();
    const message = validateFilters(draft);
    setFilterError(message);
    if (message) return;
    setApplied({ ...draft });
  }

  return (
    <>
      <PageBanner title="Khám phá dữ liệu">
        Xem phân bố giá căn hộ theo khu vực, số phòng ngủ và diện tích trong bộ dữ liệu huấn luyện.
      </PageBanner>

      <main className="up">
        <div className="row">
          {/* BỘ LỌC: cột trái */}
          <form className="card sh filter-card" onSubmit={apply} noValidate>
            <h2>Bộ lọc</h2>

            <div className="fg s">
              <label htmlFor="f-district">Khu vực</label>
              <select id="f-district" className="f sm" value={draft.district} onChange={set('district')}>
                <option value="">Tất cả quận/huyện</option>
                {asOptions(options.data?.districts).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="fg s">
              <label htmlFor="f-bedrooms">Số phòng ngủ</label>
              <select id="f-bedrooms" className="f sm" value={draft.bedrooms} onChange={set('bedrooms')}>
                <option value="">Tất cả</option>
                {(options.data?.bedrooms ?? []).slice(0, 4).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="fg">
              <label htmlFor="f-from">Diện tích (m²)</label>
              <div className="range">
                <input
                  id="f-from"
                  aria-label="Diện tích từ (m²)"
                  type="text"
                  inputMode="decimal"
                  placeholder="Từ"
                  className={`f sm${filterError ? ' bad' : ''}`}
                  value={draft.areaFrom}
                  onChange={set('areaFrom')}
                  aria-invalid={filterError ? true : undefined}
                  aria-describedby={filterError ? 'f-err' : undefined}
                />
                <span aria-hidden="true">–</span>
                <input
                  id="f-to"
                  aria-label="Diện tích đến (m²)"
                  type="text"
                  inputMode="decimal"
                  placeholder="Đến"
                  className={`f sm${filterError ? ' bad' : ''}`}
                  value={draft.areaTo}
                  onChange={set('areaTo')}
                  aria-invalid={filterError ? true : undefined}
                  aria-describedby={filterError ? 'f-err' : undefined}
                />
              </div>
              {filterError && (
                <p className="err" id="f-err" role="alert">
                  {filterError}
                </p>
              )}
            </div>

            <button type="submit" className="btn sm" disabled={stats.status === 'loading'}>
              Áp dụng
            </button>
          </form>

          {/* KẾT QUẢ: cột phải */}
          <div className="stats-col" aria-live="polite">
            {stats.status === 'loading' && (
              <div className="card">
                <StateBox icon={<Spinner />} title="Đang tải dữ liệu…" minHeight={360}>
                  Biểu đồ sẽ cập nhật theo bộ lọc bạn vừa chọn.
                </StateBox>
              </div>
            )}

            {stats.status === 'error' && (
              <div className="card">
                <StateBox
                  tone="bad"
                  icon={<AlertTriangleIcon size={48} style={{ color: 'var(--err)' }} />}
                  title="Không tải được dữ liệu"
                  minHeight={360}
                  action={
                    <button type="button" className="btn sec" onClick={stats.reload}>
                      Thử lại
                    </button>
                  }
                >
                  Đã có lỗi từ hệ thống. Vui lòng thử lại sau ít phút.
                </StateBox>
              </div>
            )}

            {stats.status === 'ready' && data.total === 0 && (
              <div className="card">
                <StateBox
                  icon={<SearchIcon size={52} style={{ color: 'var(--purple)' }} />}
                  title="Không có dữ liệu phù hợp"
                  minHeight={360}
                >
                  Không tìm thấy căn hộ nào khớp với bộ lọc hiện tại. Hãy mở rộng khoảng diện tích hoặc chọn "Tất cả".
                </StateBox>
              </div>
            )}

            {stats.status === 'ready' && data.total > 0 && (
              <div className="stack">
                <div className="row kpis">
                  <Kpi title="Tổng số mẫu" value={formatInt(data.total)} unit="căn hộ" />
                  <Kpi title="Giá trung bình" value={`${formatDecimal(data.avgPriceVnd / 1e9, 2)} tỷ`} unit="VNĐ" />
                  <Kpi
                    title="Giá/m² trung bình"
                    value={`${formatDecimal(data.avgPricePerM2Vnd / 1e6, 1)} triệu`}
                    unit="VNĐ/m²"
                  />
                </div>

                <section className="card">
                  <h2 className="chart-title">Giá rao bán trung bình theo khu vực</h2>
                  <p className="chart-unit">Đơn vị: tỷ VNĐ</p>
                  <CountBarChart
                    data={data.priceByDistrict}
                    xKey="district"
                    valueKey="avgBillion"
                    unit="tỷ VNĐ"
                    digits={2}
                    width={640}
                    label="Biểu đồ cột giá rao bán trung bình (tỷ VNĐ) theo khu vực"
                  />
                </section>

                <div className="row two">
                  <section className="card">
                    <h2 className="chart-title">Số lượng căn hộ theo số phòng ngủ</h2>
                    <p className="chart-unit">Đơn vị: căn hộ (PN = phòng ngủ)</p>
                    <CountBarChart
                      data={data.countByBedrooms}
                      xKey="bedrooms"
                      valueKey="count"
                      unit="căn hộ"
                      label="Biểu đồ cột số lượng căn hộ theo số phòng ngủ"
                    />
                  </section>

                  <section className="card">
                    <h2 className="chart-title">Tỷ lệ phân bố theo khu vực</h2>
                    <p className="chart-unit">Đơn vị: % số mẫu</p>
                    <DonutChart
                      data={data.shareByDistrict}
                      nameKey="district"
                      valueKey="share"
                      label="Biểu đồ tròn tỷ lệ số mẫu theo khu vực"
                    />
                  </section>
                </div>

                <section className="card">
                  <h2 className="chart-title">Diện tích và giá rao bán</h2>
                  <p className="chart-unit">Mỗi chấm là một căn hộ. Đơn vị: m² (trục ngang), tỷ VNĐ (trục dọc)</p>
                  <ScatterChart
                    points={data.points}
                    xTitle="Diện tích (m²)"
                    yTitle="Giá rao bán (tỷ VNĐ)"
                    label="Biểu đồ phân tán diện tích (m²) và giá rao bán (tỷ VNĐ)"
                  />
                </section>

                <p className="note">
                  Nguồn: {formatInt(DATA_TOTAL)} tin trong file {DATA_FILE} (SV1). Các con số trên là giá rao bán, không phải giá giao dịch.
                </p>
              </div>
            )}
          </div>
        </div>
      </main>
    </>
  );
}
