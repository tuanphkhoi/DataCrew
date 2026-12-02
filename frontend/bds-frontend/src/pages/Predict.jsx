import { useRef, useState } from 'react';
import { ApiError, getOptions, predictPrice } from '../api/index.js';
import { AREA_LIMIT, DATA_AREA_MAX, DATA_AREA_MIN } from '../config.js';
import { Field, Select, asOptions, describedBy } from '../components/Field.jsx';
import { SendIcon } from '../components/Icons.jsx';
import PageBanner from '../components/PageBanner.jsx';
import ResultPanel from '../components/ResultPanel.jsx';
import { useAsync } from '../hooks/useAsync.js';
import { formatDecimal } from '../lib/format.js';
import { parseDecimal, validatePredict } from '../lib/validate.js';

const EMPTY = { area: '', bedrooms: '', district: '' };
const REQUIRED_ORDER = ['area', 'bedrooms', 'district'];

export default function Predict() {
  const [values, setValues] = useState(EMPTY);
  const [errors, setErrors] = useState({});
  // empty | loading | ok | input-error | system-error
  const [status, setStatus] = useState('empty');
  const [result, setResult] = useState(null);
  const [summary, setSummary] = useState('');

  const runId = useRef(0); // để bỏ qua kết quả cũ nếu người dùng bấm lại
  const refs = { area: useRef(null), bedrooms: useRef(null), district: useRef(null) };

  // Danh mục khu vực / loại hình / số phòng ngủ lấy từ API (không gõ cứng trong giao diện).
  const options = useAsync(getOptions, []);
  const optionsReady = options.status === 'ready';
  const busy = status === 'loading';
  // Nút chỉ bật khi đã nhập đủ 3 trường bắt buộc (theo test T02 của SV5).
  const missing = REQUIRED_ORDER.filter((k) => !String(values[k]).trim());
  const canSubmit = optionsReady && !busy && missing.length === 0;

  function setField(name, value) {
    setValues((v) => ({ ...v, [name]: value }));
    if (errors[name]) setErrors(({ [name]: _removed, ...rest }) => rest); // gõ lại thì xoá lỗi của ô đó
  }

  async function run(current) {
    const id = ++runId.current;
    setStatus('loading');
    try {
      const area = parseDecimal(current.area);
      const data = await predictPrice({
        area,
        bedrooms: Number(current.bedrooms),
        district: current.district,
      });
      if (id !== runId.current) return;
      const bedroomLabel = options.data?.bedrooms.find((b) => b.value === current.bedrooms)?.label ?? current.bedrooms;
      const bedroomText = current.bedrooms === '0' ? bedroomLabel : `${bedroomLabel} phòng ngủ`;
      setSummary(`Căn hộ ${formatDecimal(area)} m² · ${bedroomText} · ${current.district}`);
      setResult(data);
      setStatus('ok');
    } catch (err) {
      if (id !== runId.current) return;
      if (err instanceof ApiError && err.status === 422) {
        // Backend báo nhập sai: hiện lỗi dưới đúng ô, giống lỗi kiểm tra tại giao diện.
        const fields = Object.keys(err.fields).length ? err.fields : { area: 'Thông tin nhập chưa hợp lệ.' };
        setErrors(fields);
        setStatus('input-error');
        refs[REQUIRED_ORDER.find((k) => fields[k]) || 'area'].current?.focus();
      } else {
        setStatus('system-error');
      }
    }
  }

  function submit() {
    if (!canSubmit) return;
    const found = validatePredict(values);
    setErrors(found);
    const firstBad = REQUIRED_ORDER.find((k) => found[k]);
    if (firstBad) {
      setStatus('input-error');
      refs[firstBad].current?.focus();
      return;
    }
    run(values);
  }

  return (
    <>
      <PageBanner title="Dự đoán giá căn hộ">Nhập thông tin căn hộ để nhận mức giá rao bán ước tính tại TP.HCM.</PageBanner>

      <main className="up">
        <div className="row">
          {/* VỊ TRÍ BIỂU MẪU: cột trái (trên điện thoại nằm phía trên kết quả) */}
          <form
            className="card sh form-card"
            noValidate
            onSubmit={(e) => {
              e.preventDefault();
              submit();
            }}
          >
            <h2>Nhập thông tin căn hộ</h2>
            <p className="req-note">
              Các trường có dấu <span className="req">*</span> là bắt buộc.
            </p>

            <Field
              id="area"
              label="Diện tích"
              required
              hint={`Nhập số lớn hơn 0, tối đa ${AREA_LIMIT.toLocaleString('vi-VN')}. Dùng dấu phẩy cho số thập phân (ví dụ 65,5). Dữ liệu huấn luyện gồm căn từ ${DATA_AREA_MIN} đến ${DATA_AREA_MAX} m².`}
              error={errors.area}
            >
              <div className="input-unit">
                <input
                  id="area"
                  ref={refs.area}
                  type="text"
                  inputMode="decimal"
                  autoComplete="off"
                  placeholder="Ví dụ: 65"
                  className={`f${errors.area ? ' bad' : ''}`}
                  value={values.area}
                  onChange={(e) => setField('area', e.target.value)}
                  aria-required="true"
                  aria-invalid={errors.area ? true : undefined}
                  aria-describedby={describedBy('area', true, errors.area)}
                />
                <span className="unit">m²</span>
              </div>
            </Field>

            <Field id="bedrooms" label="Số phòng ngủ" required error={errors.bedrooms}>
              <Select
                id="bedrooms"
                ref={refs.bedrooms}
                value={values.bedrooms}
                onChange={(v) => setField('bedrooms', v)}
                options={options.data?.bedrooms ?? []}
                placeholder={optionsReady ? 'Chọn số phòng ngủ' : 'Đang tải danh sách…'}
                disabled={!optionsReady}
                error={errors.bedrooms}
              />
            </Field>

            <Field id="district" label="Vị trí / Khu vực" required error={errors.district}>
              <Select
                id="district"
                ref={refs.district}
                value={values.district}
                onChange={(v) => setField('district', v)}
                options={asOptions(options.data?.districts)}
                placeholder={optionsReady ? 'Chọn quận / khu vực' : 'Đang tải danh sách…'}
                disabled={!optionsReady}
                error={errors.district}
              />
            </Field>

            <button type="submit" className="btn" disabled={!canSubmit} aria-describedby="submit-hint">
              <SendIcon size={18} />
              {busy ? 'Đang tính…' : 'Dự đoán giá'}
            </button>
            {optionsReady && missing.length > 0 && !busy && (
              <p id="submit-hint" className="submit-hint">
                Nhập diện tích, số phòng ngủ và khu vực để bật nút "Dự đoán giá".
              </p>
            )}
          </form>

          {/* VỊ TRÍ KẾT QUẢ: cột phải */}
          <ResultPanel status={status} result={result} summary={summary} onRetry={submit} />
        </div>
      </main>
    </>
  );
}
