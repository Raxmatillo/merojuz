"use client";
import { useEditor, EditorContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import Link from "@tiptap/extension-link";

export default function RichEditor({value,onChange}:{value:string;onChange:(value:string)=>void}) {
 const editor=useEditor({immediatelyRender:false,extensions:[StarterKit,Link.configure({openOnClick:false,autolink:true,linkOnPaste:true,HTMLAttributes:{rel:"noopener noreferrer"}})],content:value,onUpdate:({editor})=>onChange(editor.getHTML()),editorProps:{attributes:{class:"rich-editor-content","aria-label":"Maqola matni"}}});
 if(!editor)return <div className="rich-editor-loading">Muharrir yuklanmoqda…</div>;
 const run=(action:string)=>{const chain=editor.chain().focus();switch(action){case "bold":chain.toggleBold().run();break;case "italic":chain.toggleItalic().run();break;case "heading":chain.toggleHeading({level:2}).run();break;case "bullet":chain.toggleBulletList().run();break;case "ordered":chain.toggleOrderedList().run();break;case "quote":chain.toggleBlockquote().run();break;}};
 return <div className="rich-editor"><div className="rich-toolbar"><button type="button" onClick={()=>run("bold")} className={editor.isActive("bold")?"selected":""}>B</button><button type="button" onClick={()=>run("italic")} className={editor.isActive("italic")?"selected":""}>I</button><button type="button" onClick={()=>run("heading")} className={editor.isActive("heading",{level:2})?"selected":""}>H2</button><button type="button" onClick={()=>run("bullet")}>• Ro‘yxat</button><button type="button" onClick={()=>run("ordered")}>1. Ro‘yxat</button><button type="button" onClick={()=>run("quote")}>❝</button></div><EditorContent editor={editor}/></div>;
}
