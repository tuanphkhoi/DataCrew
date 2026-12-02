import { useEffect, useState } from 'react';

/**
 * Chạy một hàm bất đồng bộ (gọi API) và theo dõi trạng thái:
 *   status: 'loading' | 'ready' | 'error'
 * Gọi reload() để thử lại. Đổi giá trị trong `deps` thì tự gọi lại.
 */
export function useAsync(fn, deps = []) {
  const [state, setState] = useState({ status: 'loading', data: null });
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setState({ status: 'loading', data: null });
    fn().then(
      (data) => !cancelled && setState({ status: 'ready', data }),
      () => !cancelled && setState({ status: 'error', data: null }),
    );
    return () => {
      cancelled = true; // bỏ qua kết quả cũ nếu người dùng đã đổi bộ lọc / rời trang
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);

  return { ...state, reload: () => setTick((t) => t + 1) };
}
