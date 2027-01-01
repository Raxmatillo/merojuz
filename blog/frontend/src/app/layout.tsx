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
  return <html lang="uz"><body><header className="site-header"><a className="brand" href="/blog/"><span className="brand-mark">M</span><span>MEROJ <b>BLOG</b><small>Bilim. Yangilik. Imkoniyat.</small></span></a><nav aria-label="Asosiy navigatsiya"><a href="/blog/">Bosh sahifa</a><a href="/blog/?sort=popular">Ko‘p o‘qilgan</a><a href="/blog/#categories">Kategoriyalar</a></nav></header><main>{children}</main><footer className="site-footer"><span>© {new Date().getFullYear()} Meroj Blog</span><span>Bilim ulashamiz. Kelajak yaratamiz.</span></footer></body></html>;
}