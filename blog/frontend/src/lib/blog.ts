export type Category = { id: number; name: string; slug: string; description?: string | null };
export type Article = {
  id: number; title: string; slug: string; excerpt: string; content?: string;
  cover_image_url?: string | null; cover_image_alt?: string | null;
  published_at?: string | null; reading_time_minutes: number; view_count?: number;
  seo_title?: string | null; seo_description?: string | null; canonical_url?: string | null;
  category?: Category | null; tags?: string[];
};
export type PageResult = { items: Article[]; page: number; page_size: number; total: number; pages: number };

const API = process.env.BLOG_API_URL;
export async function api<T>(path: string, revalidate = 60): Promise<T | null> {
  if (!API) return null;
  try {
    const response = await fetch(`${API.replace(/\/$/, "")}${path}`, {
      next: { revalidate }, headers: { Accept: "application/json" }
    });
    if (!response.ok) return null;
    return await response.json() as T;
  } catch { return null; }
}
export function dateLabel(value?: string | null) {
  if (!value) return "Yaqinda";
  return new Intl.DateTimeFormat("uz-UZ", { day: "numeric", month: "long", year: "numeric" }).format(new Date(value));
}
export function siteUrl() { return (process.env.NEXT_PUBLIC_SITE_URL || "https://www.meroj.uz").replace(/\/$/, ""); }
