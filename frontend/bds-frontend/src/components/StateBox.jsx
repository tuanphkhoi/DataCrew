// Khung thông báo trạng thái: trống / đang tải / lỗi.
export function Spinner() {
  return <div className="spin" aria-hidden="true" />;
}

export default function StateBox({ tone = 'neutral', icon, title, children, action, minHeight }) {
  return (
    <div className={`stbox${tone === 'bad' ? ' bad' : ''}`} style={minHeight ? { minHeight } : undefined}>
      {icon}
      <h3>{title}</h3>
      {children && <p>{children}</p>}
      {action}
    </div>
  );
}
