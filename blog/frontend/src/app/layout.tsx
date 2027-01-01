import type { Metadata } from "next";
import "./globals.css";

const site = (process.env.NEXT_PUBLIC_SITE_URL || "https://www.meroj.uz").replace(/\/$/, "");
export const metadata: Metadata = {
  metadataBase: new URL(site),
  title: { default: "Meroj Blog — Bilim, yangilik va imkoniyat", template: "%s | Meroj Blog" },
  description: "Ta’lim, texnologiya va rivojlanish haqida foydali maqolalar.",
  applicationName: "Meroj Blog",
  openGraph: { type: "website", locale: "uz_UZ", siteName: "Meroj Blog", title: "Meroj Blog", description: "Bilim. Yangilik. Imkoniyat." },
  robots: process.env.BLOG_NOINDEX === "true" ? { index: false, follow: false } : { index: true, follow: true }
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="uz">
      <body>
        <header className="site-header">
          <a className="brand" href="/blog/" aria-label="Meroj Blog bosh sahifasi">
            <img src="https://www.meroj.uz/assets/meroj-logo.svg" alt="Meroj" />
            <span className="brand-caption">BLOG<small>Bilim. Yangilik. Imkoniyat.</small></span>
          </a>
          <nav aria-label="Asosiy navigatsiya">
            <a href="/blog/">Bosh sahifa</a>
            <a href="/blog/?sort=popular">Ko‘p o‘qilgan</a>
            <a href="/blog/#categories">Kategoriyalar</a>
          </nav>
        </header>
        <main>{children}</main>
        <footer className="site-footer">
          <div className="footer-brand">
            <img src="https://www.meroj.uz/assets/meroj-logo.svg" alt="Meroj" />
            <span>Bilim ulashamiz. Kelajak yaratamiz.</span>
          </div>
          <div className="footer-links">
            <strong>Foydali havolalar</strong>
            <a href="https://omr.meroj.uz" target="_blank" rel="noopener noreferrer">OMR platformasi</a>
            <a href="https://mandat.meroj.uz" target="_blank" rel="noopener noreferrer">Mandat platformasi</a>
          </div>
          <small>© {new Date().getFullYear()} Meroj. Barcha huquqlar himoyalangan.</small>
        </footer>
      </body>
    </html>
  );
}
