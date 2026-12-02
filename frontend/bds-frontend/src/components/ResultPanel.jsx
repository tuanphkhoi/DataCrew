import { formatTrieuPerM2, formatTy, formatVND } from '../lib/format.js';
import { AlertCircleIcon, AlertTriangleIcon, CheckCircleIcon, HomeIcon } from './Icons.jsx';
import StateBox, { Spinner } from './StateBox.jsx';

/**
 * Khung "Kết quả dự đoán" – có 5 trạng thái:
 *   empty        chưa nhập gì
 *   loading      đang tính
 *   input-error  nhập thiếu / sai (lỗi chi tiết hiện ngay dưới từng ô của biểu mẫu)
 *   system-error API / mô hình lỗi (có nút Thử lại, dữ liệu đã nhập được giữ nguyên)
 *   ok           có kết quả
 */
export default function ResultPanel({ status, result, summary, onRetry }) {
  return (
    <section className="card sh result-card" aria-live="polite">
      <h2>Kết quả dự đoán</h2>

      {status === 'empty' && (
        <StateBox icon={<HomeIcon size={56} style={{ color: 'var(--purple)' }} />} title="Chưa có kết quả">
          Nhập thông tin căn hộ ở biểu mẫu rồi bấm "Dự đoán giá" để xem mức giá ước tính.
        </StateBox>
      )}

      {status === 'loading' && (
        <StateBox icon={<Spinner />} title="Đang tính toán…">
          Hệ thống đang ước lượng giá, vui lòng chờ trong giây lát.
        </StateBox>
      )}

      {status === 'input-error' && (
        <StateBox
          tone="bad"
          icon={<AlertCircleIcon size={48} style={{ color: 'var(--err)' }} />}
          title="Chưa thể dự đoán"
        >
          Vui lòng kiểm tra các trường được đánh dấu màu đỏ trong biểu mẫu, sau đó bấm "Dự đoán giá" lại.
        </StateBox>
      )}

      {status === 'system-error' && (
        <StateBox
          tone="bad"
          icon={<AlertTriangleIcon size={48} style={{ color: 'var(--err)' }} />}
          title="Không thể kết nối đến máy chủ dự đoán"
          action={
            <button type="button" className="btn sec" onClick={onRetry}>
              Thử lại
            </button>
          }
        >
          Không nhận được phản hồi từ máy chủ (có thể máy chủ chưa chạy hoặc đang lỗi). Thông tin bạn nhập vẫn được giữ nguyên, hãy bấm Thử lại sau ít phút.
        </StateBox>
      )}

      {status === 'ok' && result && (
        <div>
          {summary && <p className="result-summary">{summary}</p>}

          <div className="price-box">
            <HomeIcon size={64} style={{ color: 'var(--purple)' }} />
            <div>
              <div className="label">Giá rao bán ước tính</div>
              <div className="price">{formatVND(result.priceVnd)}</div>
              <div className="label">(≈ {formatTy(result.priceVnd)})</div>
            </div>
          </div>

          <div className="row tiles">
            <div className="tile">
              <div className="label">Giá trên m²</div>
              <div className="value">≈ {formatTrieuPerM2(result.pricePerM2Vnd)}</div>
            </div>
            <div className="tile">
              <div className="label">Phiên bản mô hình</div>
              <div className="value">{result.modelVersion || 'Không rõ'}</div>
            </div>
          </div>

          {result.warnings?.length > 0 && (
            <div className="warn-box" role="status">
              <AlertTriangleIcon size={22} style={{ color: 'var(--warn)', flex: 'none' }} />
              <div>
                <div className="status-title">Lưu ý về kết quả</div>
                <ul>
                  {result.warnings.map((w) => (
                    <li key={w}>{w}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          <div className="status-box">
            <CheckCircleIcon size={26} style={{ color: 'var(--ok)', flex: 'none' }} />
            <div>
              <div className="status-title">Trạng thái: nhận được kết quả dự đoán</div>
              <p>
                Đây là giá rao bán ước tính dựa trên các tin đăng trong dữ liệu huấn luyện, chỉ mang tính tham khảo. Đây không phải giá giao
                dịch thực tế và không thay thế định giá chuyên nghiệp.
              </p>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
