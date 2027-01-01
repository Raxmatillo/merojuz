"use client";
import { useEditor, EditorContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import Link from "@tiptap/extension-link";

export default function RichEditor({value,onChange}:{value:string;onChange:(value:string)=>void}) {
 const editor=useEditor({immediatelyRender:false,extensions:[StarterKit,Link.configure({openOnClick:false,autolink:true,linkOnPaste:true,HTMLAttributes:{rel:"noopener noreferrer"}})],content:value, onUpdate:({editor})=>onChange(editor.getHTML()),editorProps:{attributes:{class:"rich-editor-content", "aria-label":"Maqola matni"}}});
 if(!editor)return <div className="rich-editor-loading">Muharrir yuklanmoqda…</div>;
 const actions=[["B","bold"],["I","italic"],["H2","heading"],["•","bulletList"],["1.","orderedList"],["❝","blockquote"]];
 return <div className="rich-editor"><div className="rich-toolbar">{actions.map(([label,action])=><button type="button" key={action} className={editor.isActive(action==="heading"?{level:2}:action)?"selected":""} onClick={()=>{if(action==="heading")editor.chain().focus().toggleHeading({level:2}).run();else if(action==="bold"||action==="italic"||action==="bulletList"||action==="orderedList"||action==="blockquote")editor.chain().focus()[`toggle${action[0].toUpperCase()}${action.slice(1)}` as "toggleBold"]().run();}}>{label}</button>)}</div><EditorContent editor={editor}/></div>;
}
