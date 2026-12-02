// Dải tiêu đề màu tím ở đầu các trang 2–4.
export default function PageBanner({ title, children }) {
  return (
    <section className="banner">
      <div className="in">
        <h1>{title}</h1>
        <p>{children}</p>
      </div>
    </section>
  );
}
