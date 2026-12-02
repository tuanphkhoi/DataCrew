import { BarsIcon, DatabaseIcon, GearIcon, TargetIcon } from '../components/Icons.jsx';
import { Link } from '../router.jsx';

// Hình các toà nhà mờ làm nền cho phần đầu trang: [x, y, rộng, cao]
const BUILDINGS = [
  [250, 290, 110, 130],
  [380, 230, 120, 190],
  [520, 140, 110, 280],
  [650, 60, 130, 360],
  [800, 180, 100, 240],
  [920, 100, 120, 320],
  [1060, 220, 140, 200],
];

function HeroArt() {
  return (
    <svg className="hero-art" viewBox="0 0 1200 420" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">
      {BUILDINGS.map(([x, y, w, h]) => (
        <g key={x}>
          <rect x={x} y={y} width={w} height={h} fill="#fff" />
          {Array.from({ length: Math.max(0, Math.floor((h - 50) / 50)) }).flatMap((_, row) =>
            [0, 1, 2].map((col) => (
              <rect key={`${row}-${col}`} x={x + 20 + col * 30} y={y + 25 + row * 50} width="14" height="18" fill="#35286f" />
            )),
          )}
        </g>
      ))}
    </svg>
  );
}

const OVERVIEW = [
  { icon: TargetIcon, title: 'Mục tiêu', text: 'Dự đoán giá bán căn hộ tại TP.HCM bằng mô hình học máy.' },
  { icon: DatabaseIcon, title: 'Dữ liệu', text: '820 tin rao bán căn hộ tại TP.HCM, đã qua làm sạch: chuẩn hoá giá về VNĐ, 9 khu vực chuẩn, diện tích và số phòng ngủ.' },
  {
    icon: GearIcon,
    title: 'Phương pháp',
    text: 'So sánh các mô hình học máy (Ridge, Random Forest) với mốc đoán theo giá trung vị, rồi đánh giá bằng MAE, RMSE và R².',
  },
  { icon: BarsIcon, title: 'Kỳ vọng', text: 'Cung cấp công cụ tham khảo giá nhanh chóng, kèm số liệu đánh giá minh bạch về độ chính xác của mô hình.' },
];

export default function Home() {
  return (
    <>
      <section className="hero">
        <HeroArt />
        <div className="in">
          <div className="hero-main">
            <h1>Dự đoán giá bất động sản</h1>
            <p className="lead">Ứng dụng học máy để ước lượng giá bán căn hộ tại TP.HCM.</p>
            <p className="desc">
              Website hỗ trợ người dùng ước lượng giá rao bán căn hộ dựa trên diện tích, số phòng ngủ và khu vực.
              Kết quả chỉ là mức giá tham khảo, đi kèm số liệu khám phá dữ liệu và đánh giá mô hình.
            </p>
            <Link to="/du-doan" className="cta">
              Thử dự đoán ngay
            </Link>
          </div>

          <aside className="summary">
            <h2>Tóm tắt nhanh</h2>
            <dl>
              <div>
                <dt>Phạm vi</dt>
                <dd>Căn hộ tại TP.HCM</dd>
              </div>
              <div>
                <dt>Đầu vào</dt>
                <dd>Diện tích (m²), số phòng ngủ, khu vực</dd>
              </div>
              <div>
                <dt>Đầu ra</dt>
                <dd>Giá rao bán ước tính (VNĐ), giá trên m² (VNĐ/m²), phiên bản mô hình, cảnh báo ngoài phạm vi</dd>
              </div>
            </dl>
            <Link to="/danh-gia" className="cta light">
              Xem đánh giá mô hình
            </Link>
          </aside>
        </div>
      </section>

      <main>
        <h2 className="section-title">Tổng quan đề tài</h2>
        <div className="row overview">
          {OVERVIEW.map(({ icon: Icon, title, text }) => (
            <article className="card ov-card" key={title}>
              <Icon size={36} style={{ color: 'var(--purple)' }} />
              <h3>{title}</h3>
              <p>{text}</p>
            </article>
          ))}
        </div>
        <p className="disclaimer">
          <b>Lưu ý:</b> kết quả dự đoán là giá rao bán ước tính, chỉ mang tính tham khảo, không phải giá giao dịch và không thay thế định giá chuyên nghiệp.
        </p>
      </main>
    </>
  );
}
