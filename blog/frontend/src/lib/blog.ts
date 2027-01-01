export type Category = { id: number; name: string; slug: string; description?: string | null };
export type Article = {
  id: number; title: string; slug: string; excerpt: string; content?: string;
  cover_image_url?: string | null; cover_image_alt?: string | null;
  published_at?: string | null; updated_at?: string | null; reading_time_minutes: number; view_count?: number;
  seo_title?: string | null; seo_description?: string | null; canonical_url?: string | null;
  category?: Category | null; tags?: string[]; youtube_url?: string | null; gallery?: {position:number;caption?:string|null;alt_text?:string|null;media:{id:number;public_url:string;mime_type:string;alt_text?:string|null}}[];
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

export function youtubeEmbed(value?: string | null): string | null {
  if (!value) return null;
  try {
    const url = new URL(value);
    if (url.protocol !== "https:") return null;
    if (url.hostname === "youtu.be") return `https://www.youtube-nocookie.com/embed/${url.pathname.slice(1)}`;
    if (["youtube.com", "www.youtube.com", "m.youtube.com"].includes(url.hostname)) {
      const id = url.pathname === "/watch" ? url.searchParams.get("v") : url.pathname.startsWith("/embed/") ? url.pathname.split("/")[2] : null;
      return id ? `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}` : null;
    }
  } catch {}
  return null;
}
