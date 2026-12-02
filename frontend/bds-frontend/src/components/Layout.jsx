import { useEffect } from 'react';
import { PAGES } from '../config.js';
import { Link, NavLink } from '../router.jsx';
import { HomeIcon } from './Icons.jsx';

// Khung chung của mọi trang: thanh điều hướng ở trên, chân trang ở dưới.
export default function Layout({ path, children }) {
  useEffect(() => {
    const page = PAGES.find((p) => p.path === path) ?? PAGES[0];
    document.title = `${page.label} – Dự đoán giá nhà đất`;
    window.scrollTo(0, 0);
  }, [path]);

  return (
    <div className="app">
      <header className="top">
        <div className="wrap">
          <Link to="/" className="brand">
            <HomeIcon size={32} style={{ color: 'var(--purple)' }} />
            Dự đoán giá nhà đất
          </Link>
          <nav className="nav" aria-label="Điều hướng chính">
            {PAGES.map((p) => (
              <NavLink key={p.path} to={p.path}>
                {p.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>

      {children}

      <footer>
        <div className="wrap">
          <span className="foot-brand">
            <HomeIcon size={22} />
            Dự đoán giá nhà đất
          </span>
          <span>© 2026. Tất cả quyền được bảo lưu.</span>
        </div>
      </footer>
    </div>
  );
}
