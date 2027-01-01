import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Maqolalar va yangiliklar",
  alternates: { canonical: "/blog/" },
};

export default function BlogHomePage() {
  return (
    <main className="page-shell">
      <header className="site-header">
        <a className="brand" href="https://www.meroj.uz/" aria-label="ME’ROJ bosh sahifa">
          <span className="brand-mark">M</span>
          <span>ME’ROJ<span className="brand-dot">.</span></span>
        </a>
        <span className="header-label">BILIM VA TA’LIM JURNALI</span>
        <a className="back-link" href="https://www.meroj.uz/">Asosiy sayt ↗</a>
      </header>

      <section className="hero">
        <p className="eyebrow">ME’ROJ BLOG</p>
        <h1>Bilim sari har bir qadam — <em>yangi imkoniyat.</em></h1>
        <p className="intro">
          Abituriyentlar, o‘qituvchilar va ta’limga qiziquvchilar uchun foydali
          maqolalar, qo‘llanmalar va yangiliklar.
        </p>
      </section>

      <section className="empty-state" aria-labelledby="articles-heading">
        <div className="empty-icon" aria-hidden="true">✦</div>
        <p className="eyebrow">BIRINCHI MAQOLALAR TEZ ORADA</p>
        <h2 id="articles-heading">Bu yerda yangi bilimlar jamlanadi.</h2>
        <p>Maqolalar CMS orqali nashr etila boshlagach, shu sahifada ko‘rinadi.</p>
      </section>

      <footer className="footer">
        <span>© {new Date().getFullYear()} ME’ROJ</span>
        <span>Mustaqil ta’lim platformasi</span>
      </footer>
    </main>
  );
}
