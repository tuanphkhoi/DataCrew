// BỘ ĐIỀU HƯỚNG NHỎ (không cần cài thêm thư viện).
// Trang hiện tại được lưu trong phần sau dấu # của địa chỉ, ví dụ:
//   http://localhost:5173/#/du-doan   ->  trang Dự đoán giá
// Cách này chạy được cả khi mở file trực tiếp, và không cần cấu hình máy chủ.

import { useEffect, useState } from 'react';

function readPath() {
  const hash = window.location.hash.replace(/^#/, '');
  return hash.split('?')[0] || '/'; // "#/du-doan?mock=error" -> "/du-doan"
}

/** Trả về đường dẫn hiện tại và tự cập nhật khi người dùng đổi trang. */
export function usePath() {
  const [path, setPath] = useState(readPath);
  useEffect(() => {
    const onChange = () => setPath(readPath());
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);
  return path;
}

/** Liên kết sang trang khác: <Link to="/du-doan">...</Link> */
export function Link({ to, children, ...rest }) {
  return (
    <a href={`#${to}`} {...rest}>
      {children}
    </a>
  );
}

/** Liên kết trên thanh điều hướng: tự tô đậm khi đang ở đúng trang. */
export function NavLink({ to, children }) {
  const active = usePath() === to;
  return (
    <a href={`#${to}`} className={active ? 'on' : undefined} aria-current={active ? 'page' : undefined}>
      {children}
    </a>
  );
}
