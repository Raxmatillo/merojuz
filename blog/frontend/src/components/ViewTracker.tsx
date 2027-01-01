"use client";
import { useEffect } from "react";
export default function ViewTracker({slug}:{slug:string}) {
 useEffect(()=>{const base=process.env.NEXT_PUBLIC_BLOG_API_URL;if(!base)return;void fetch(`${base.replace(/\/$/,"")}/blog/articles/${encodeURIComponent(slug)}/view`,{method:"POST",credentials:"include",keepalive:true}).catch(()=>{});},[slug]);
 return null;
}