import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { api, dateLabel, type PageResult } from "@/lib/blog";
type Props={params:Promise<{slug:string}>};
export async function generateMetadata({params}:Props):Promise<Metadata>{const {slug}=await params;return {title:`#${slug} — maqolalar`,description:`#${slug} tegi bo‘yicha Meroj Blog maqolalari.`,alternates:{canonical:`/blog/tag/${slug}/`}}}
export default async function TagPage({params}:Props){const {slug}=await params;const result=await api<PageResult>(`/blog/tags/${encodeURIComponent(slug)}?page_size=50`);if(!result||!result.items.length)notFound();return <div className="container" style={{paddingTop:42}}><Link href="/blog/" className="text-link">← Blog</Link><h1>#{slug}</h1><p className="muted">Ushbu teg bilan belgilangan maqolalar</p><div className="article-grid">{result.items.map(a=><Link className="article-card" key={a.id} href={`/blog/${a.slug}/`}><div className="article-image">{a.cover_image_url?<img src={a.cover_image_url} alt={a.cover_image_alt||a.title}/>:<span>MEROJ BLOG</span>}</div><div className="article-body"><h3>{a.title}</h3><p>{a.excerpt}</p><div className="meta"><span>{dateLabel(a.published_at)}</span><span>◉ {a.view_count||0}</span></div></div></Link>)}</div></div>}
