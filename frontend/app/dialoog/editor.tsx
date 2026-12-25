import { useEffect, useRef } from "react";
import { EditorContent, useEditor, useEditorState, type Editor, type JSONContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import styles from "./dialoog.module.css";

// Precies wat backend/aimm/duiding/opdracht.py naar de modelinvoer omzet.
const UITBREIDINGEN = [StarterKit.configure({ heading: false, code: false, codeBlock: false, horizontalRule: false, strike: false,
  underline: false, link: false })];

const KNOPPEN = [
  ["bold", "Vet", "B", (e: Editor) => e.chain().focus().toggleBold().run()],
  ["italic", "Cursief", "I", (e: Editor) => e.chain().focus().toggleItalic().run()],
  ["bulletList", "Opsomming", "•", (e: Editor) => e.chain().focus().toggleBulletList().run()],
  ["orderedList", "Genummerde lijst", "1.", (e: Editor) => e.chain().focus().toggleOrderedList().run()],
  ["blockquote", "Citaat", "”", (e: Editor) => e.chain().focus().toggleBlockquote().run()],
] as const;

/** Een compacte editor. Enter begint een alinea, Ctrl/⌘+Enter verstuurt. De aanroeper geeft per concept een eigen `key`. */
export function Schrijfvlak({ begin, wijzig, verstuur, klaar, opening, label }: {
  begin?: JSONContent; wijzig: (inhoud: JSONContent | undefined) => void; verstuur: () => void; klaar: (editor: Editor | null) => void;
  /** De knop voor een openingsvraag; zonder `doe` kan zij nog niet. */ opening: { tekst: string; doe?: () => void }; label: string;
}) {
  const laatste = useRef({ wijzig, verstuur });
  laatste.current = { wijzig, verstuur };
  const editor = useEditor({
    extensions: UITBREIDINGEN, content: begin, immediatelyRender: false,
    editorProps: {
      attributes: { role: "textbox", "aria-multiline": "true", "aria-label": label, class: styles.invoer! },
      handleKeyDown: (_, event) => {
        if (event.key !== "Enter" || !(event.ctrlKey || event.metaKey)) return false;
        laatste.current.verstuur();
        return true;
      },
    },
    onUpdate: ({ editor }) => laatste.current.wijzig(editor.getText().trim() ? editor.getJSON() : undefined),
  });
  useEffect(() => {
    klaar(editor);
    return () => klaar(null);
  }, [editor, klaar]);
  const aan = useEditorState({ editor, selector: ({ editor }) => KNOPPEN.map(([soort]) => editor?.isActive(soort) ?? false) });

  return <div className={styles.schrijfvlak}>
    <div className={styles.werkbalk} role="toolbar" aria-label="Opmaak">
      {KNOPPEN.map(([soort, naam, teken, doe], i) => <button key={soort} type="button" aria-label={naam} title={naam}
        aria-pressed={!!aan?.[i]} disabled={!editor} onClick={() => doe(editor!)}>{teken}</button>)}
      <button type="button" disabled={!editor || !opening.doe} onClick={opening.doe}>{opening.tekst}</button>
    </div>
    <EditorContent editor={editor} className={styles.tekstvak}/>
  </div>;
}

/** Voeg gewone tekst toe op de plaats van de cursor. */
export const voegIn = (editor: Editor, tekst: string) => editor.chain().focus().insertContent({ type: "text", text: tekst }).run();

const DELEN = { paragraph: "p", bulletList: "ul", listItem: "li", blockquote: "blockquote" } as const;

/** Een verstuurd bericht zoals het is geschreven. */
export function Bericht({ inhoud }: { inhoud: JSONContent }) {
  const kinderen = inhoud.content?.map((deel, i) => <Bericht key={i} inhoud={deel}/>);
  if (inhoud.type === "text") return (inhoud.marks ?? []).reduce((tekst, { type }) => type === "bold" ? <strong>{tekst}</strong> : <em>{tekst}</em>, <>{inhoud.text}</>);
  if (inhoud.type === "hardBreak") return <br/>;
  if (inhoud.type === "orderedList") return <ol start={inhoud.attrs?.start ?? 1}>{kinderen}</ol>;
  const Deel = DELEN[inhoud.type as keyof typeof DELEN];
  return Deel ? <Deel>{kinderen}</Deel> : <>{kinderen}</>;
}
