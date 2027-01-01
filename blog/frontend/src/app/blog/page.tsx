import type { Metadata } from "next";
import Link from "next/link";
import { api, dateLabel, type Article, type Category, type PageResult } from "@/lib/blog";
export const metadata: Metadata = { title: "Blog — ta’lim, texnologiya va yangiliklar", description: "Meroj Blog’da ta’lim, texnologiya va rivojlanish haqidagi so‘nggi maqolalarni o‘qing.", alternates: { canonical: "/blog/" } };
const demo: Article[] = [
 {id:1,title:"Zamonaviy ta’limda sun’iy intellektning o‘rni",slug:"zamonaviy-talimda-suniy-intellekt",excerpt:"Sun’iy intellekt o‘qituvchi va o‘quvchilar uchun qanday imkoniyatlar yaratmoqda?",published_at:"2027-01-01T08:00:00Z",reading_time_minutes:6,view_count:2480,category:{id:1,name:"Ta’lim",slug:"talim"}},
 {id:2,title:"Raqamli ko‘nikmalar — kelajak kasblari kaliti",slug:"raqamli-konikmalar-kelajak-kasblari",excerpt:"Bugun o‘rganish kerak bo‘lgan eng muhim raqamli ko‘nikmalar.",published_at:"2026-12-29T08:00:00Z",reading_time_minutes:5,view_count:1920,category:{id:2,name:"Texnologiya",slug:"texnologiya"}},
 {id:3,title:"IELTS imtihoniga samarali tayyorgarlik",slug:"ielts-imtihoniga-tayyorgarlik",excerpt:"Maqsadli reja, muntazam mashq va foydali manbalar.",published_at:"2026-12-25T08:00:00Z",reading_time_minutes:7,view_count:1640,category:{id:3,name:"Qo‘llanma",slug:"qollanma"}}
];
function Card({a}:{a:Article}) { return <Link className="article-card" href={`/blog/${a.slug}/`}><div className="article-image">{a.cover_image_url?<img src={a.cover_image_url} alt={a.cover_image_alt||a.title}/>:<span>MEROJ • BLOG</span>}</div><div className="article-body"><span className="category">{a.category?.name||"Maqola"}</span><h3>{a.title}</h3><p>{a.excerpt}</p><div className="meta"><span>{dateLabel(a.published_at)} · {a.reading_time_minutes} daq.</span><span>◉ {(a.view_count||0).toLocaleString("uz-UZ")}</span></div></div></Link> }
export default async function BlogHome({searchParams}:{searchParams:Promise<{page?:string;q?:string}>}) {
 const params=await searchParams; const page=Math.max(1,Number(params.page||1)||1); const q=params.q?.trim();
 const [result,latest,popular,categories,tags]=await Promise.all([
  api<PageResult>(q?`/blog/search?q=${encodeURIComponent(q)}&page=${page}&page_size=12`:`/blog/articles?page=${page}&page_size=12`),
  api<Article[]>("/blog/latest?limit=6"),
  api<Article[]>("/blog/popular?limit=5"),
  api<Category[]>("/blog/categories"),
  api<{id:number;name:string;slug:string}[]>("/blog/tags")
 ]);
 const items=result?result.items:(process.env.BLOG_NOINDEX==="true"?demo:[]);
 const latestItems=latest||items.slice(0,6);
 const popularItems=popular||[...items].sort((a,b)=>(b.view_count||0)-(a.view_count||0)).slice(0,5);
 return <div className="container"><section className="hero"><div className="eyebrow">MEROJ • TA’LIM VA TEXNOLOGIYA</div><h1>Bilim sari yangi imkoniyatlar</h1><p>Ta’lim, texnologiya va kelajak haqida foydali maqolalar. O‘rganing, izlaning va rivojlaning.</p></section>
 <form action="/blog/" method="get" className="search-form"><input name="q" defaultValue={q||""} placeholder="Maqola, mavzu yoki teg qidiring…" aria-label="Blog qidiruvi"/><button type="submit">Qidirish</button></form>
 <div className="section-head"><div><h2>{q?`“${q}” bo‘yicha natijalar`:"So‘nggi maqolalar"}</h2><p className="muted">{q?"Qidiruv natijalari":"Eng yangi bilim va yangiliklar"}</p></div><span className="muted">{result?.total ?? items.length} ta maqola</span></div>
 {items.length?<div className="article-grid">{items.map(a=><Card key={a.id} a={a}/>)}</div>:<div className="empty">Bu so‘rov bo‘yicha maqola topilmadi.</div>}
 <div className="columns"><section className="panel"><h2>🔥 Eng ko‘p ko‘rilganlar</h2>{popularItems.map((a,i)=><div className="rank" key={a.id}><Link className="text-link" href={`/blog/${a.slug}/`}>{i+1}. {a.title}</Link><b>{(a.view_count||0).toLocaleString("uz-UZ")}</b></div>)}</section><section className="panel" id="categories"><h2>Kategoriyalar</h2><div className="tag-list">{(categories||[]).map(t=><Link className="tag" href={`/blog/category/${t.slug}/`} key={t.id}>{t.name}</Link>)}</div><h2 style={{marginTop:22}}>Teglar</h2><div className="tag-list">{(tags||[]).map(t=><Link className="tag" href={`/blog/tag/${t.slug}/`} key={t.id}>#{t.name}</Link>)}</div></section></div>
 <section><div className="section-head"><h2>Yangi qo‘shilganlar</h2></div><div className="article-grid">{latestItems.slice(0,3).map(a=><Card key={a.id} a={a}/>)}</div></section>
 {result&&result.pages>1?<nav className="pagination" aria-label="Maqolalar sahifalari">{page>1&&<Link href={`/blog/?page=${page-1}`}>← Oldingi</Link>}<span className="muted"> {page} / {result.pages} </span>{page<result.pages&&<Link href={`/blog/?page=${page+1}`}>Keyingi →</Link>}</nav>:null}
 </div>;
}