import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Web gọi "/api/..." -> Vite chuyển tiếp tới backend của SV3 (http://127.0.0.1:8000),
// nhờ vậy trình duyệt không bị chặn CORS (backend hiện chưa bật CORS).
const proxy = {
  '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true, rewrite: (path) => path.replace(/^\/api/, '') },
};

export default defineConfig({
  plugins: [react()],
  base: './',
  server: { proxy },
  preview: { proxy },
});
