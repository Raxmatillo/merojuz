import type { MetadataRoute } from "next";
import { api, siteUrl, type PageResult, type Category } from "@/lib/blog";
type Tag={id:number;name:string;slug:string};
export default async function sitemap():Promise<MetadataRoute.Sitemap>{
 const base=siteUrl();if(process.env.BLOG_NOINDEX==="true")return [];
 const [first,categories,tags]=await Promise.all([api<PageResult>("/blog/articles?page=1&page_size=50",300),api<Category[]>("/blog/categories",300),api<Tag[]>("/blog/tags",300)]);
 const pages=first?await Promise.all(Array.from({length:Math.max(0,first.pages-1)},(_,i)=>api<PageResult>(`/blog/articles?page=${i+2}&page_size=50`,300))):[];
 const articles=[...(first?.items||[]),...pages.flatMap(p=>p?.items||[])];
 return [
  {url:`${base}/blog/`,lastModified:new Date(),changeFrequency:"daily",priority:0.8},
  ...articles.map(a=>({url:`${base}/blog/${a.slug}/`,lastModified:a.published_at?new Date(a.published_at):new Date(),changeFrequency:"weekly" as const,priority:0.7})),
  ...(categories||[]).map(c=>({url:`${base}/blog/category/${c.slug}/`,changeFrequency:"weekly" as const,priority:0.5})),
  ...(tags||[]).map(t=>({url:`${base}/blog/tag/${t.slug}/`,changeFrequency:"weekly" as const,priority:0.4}))
 ];
}
