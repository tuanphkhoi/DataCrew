import { forwardRef } from 'react';

/** Biến danh sách chữ ['Quận 1', ...] thành [{ value, label }] cho ô chọn. */
export const asOptions = (list = []) => list.map((v) => ({ value: v, label: v }));

/** Nối id gợi ý / lỗi để trình đọc màn hình đọc được thông báo của ô nhập. */
export const describedBy = (id, hint, error) =>
  [hint && `${id}-hint`, error && `${id}-err`].filter(Boolean).join(' ') || undefined;

/**
 * Một trường của biểu mẫu: nhãn + ô nhập (children) + gợi ý + thông báo lỗi.
 * Thông báo lỗi luôn hiện NGAY DƯỚI ô nhập, chữ đỏ kèm biểu tượng ⚠ (không chỉ dựa vào màu).
 */
export function Field({ id, label, required, optional, hint, error, children }) {
  return (
    <div className="fg">
      <label htmlFor={id}>
        {label}
        {required && <span className="req"> *</span>}
        {optional && <span className="opt"> (không bắt buộc)</span>}
      </label>
      {children}
      {hint && (
        <p className="hint" id={`${id}-hint`}>
          {hint}
        </p>
      )}
      {error && (
        <p className="err" id={`${id}-err`} role="alert">
          {error}
        </p>
      )}
    </div>
  );
}

/** Ô chọn (danh sách thả xuống). Dòng đầu là gợi ý, không chọn được trừ khi allowEmpty. */
export const Select = forwardRef(function Select(
  { id, value, onChange, options, placeholder, error, hint, disabled, allowEmpty = false, small = false },
  ref,
) {
  return (
    <select
      id={id}
      ref={ref}
      className={`f${small ? ' sm' : ''}${error ? ' bad' : ''}`}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      disabled={disabled}
      aria-invalid={error ? true : undefined}
      aria-describedby={describedBy(id, hint, error)}
    >
      <option value="" disabled={!allowEmpty}>
        {placeholder}
      </option>
      {options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>
  );
});
