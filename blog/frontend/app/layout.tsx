import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL("https://www.meroj.uz"),
  title: {
    default: "ME’ROJ Blog — ta’lim va bilim haqida",
    template: "%s | ME’ROJ Blog",
  },
  description:
    "ME’ROJ platformasidan ta’lim, imtihonlar, abituriyentlar va o‘qituvchilar uchun foydali maqolalar.",
  robots: { index: true, follow: true },
  openGraph: {
    type: "website",
    siteName: "ME’ROJ",
    locale: "uz_UZ",
    title: "ME’ROJ Blog — ta’lim va bilim haqida",
    description:
      "Ta’lim, imtihonlar, abituriyentlar va o‘qituvchilar uchun foydali maqolalar.",
    url: "/blog/",
  },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="uz-Latn">
      <body>{children}</body>
    </html>
  );
}
