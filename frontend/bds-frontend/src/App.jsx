import Layout from './components/Layout.jsx';
import Evaluate from './pages/Evaluate.jsx';
import Explore from './pages/Explore.jsx';
import Home from './pages/Home.jsx';
import Predict from './pages/Predict.jsx';
import { usePath } from './router.jsx';

// Bảng "địa chỉ -> trang". Thêm trang mới: tạo file trong src/pages rồi thêm một dòng ở đây
// (và một dòng trong PAGES ở src/config.js để hiện lên thanh điều hướng).
const ROUTES = {
  '/': Home,
  '/du-doan': Predict,
  '/kham-pha': Explore,
  '/danh-gia': Evaluate,
};

export default function App() {
  const path = usePath();
  const known = path in ROUTES;
  const Page = known ? ROUTES[path] : Home; // địa chỉ lạ -> về trang Giới thiệu

  return (
    <Layout path={known ? path : '/'}>
      <Page key={path} />
    </Layout>
  );
}
