import { useEffect, useRef, type ReactNode } from "react";
import { EditorContent, useEditor, useEditorState, type Editor, type JSONContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import { AANNAME, Cijferchip, Citaatblok, VERWIJZINGEN, verwijzingen, type Citaat } from "./verwijzingen";
import { cijfernaam, type Cijferverwijzing } from "./cijfers";
import styles from "./dialoog.module.css";

// Precies wat backend/aimm/duiding/vraag.py naar de modelinvoer omzet.
const UITBREIDINGEN = [StarterKit.configure({ heading: false, code: false, codeBlock: false, horizontalRule: false, strike: false,
  underline: false, link: false }), ...VERWIJZINGEN];

const KNOPPEN = [
  ["bold", "Vet", "B", (e: Editor) => e.chain().focus().toggleBold().run()],
  ["italic", "Cursief", "I", (e: Editor) => e.chain().focus().toggleItalic().run()],
  ["bulletList", "Opsomming", "•", (e: Editor) => e.chain().focus().toggleBulletList().run()],
  ["orderedList", "Genummerde lijst", "1.", (e: Editor) => e.chain().focus().toggleOrderedList().run()],
  ["blockquote", "Inspringen", "❝", (e: Editor) => e.chain().focus().toggleBlockquote().run()],
] as const;

/** Een begonnen keuze: `@` of `/` aan het begin van een woord, met wat erachter staat en waar zij begint. */
export type Getypt = { teken: "@" | "/"; zoek: string; van: number; tot: number };

function getypt({ state: { selection: { empty, $from } } }: Editor): Getypt | undefined {
  if (!empty || !$from.parent.isTextblock) return undefined;
  const [, teken, zoek] = /(?:^|[\s\ufffc])([@/])([\p{L}\p{N}-]*)$/u.exec($from.parent.textBetween(0, $from.parentOffset, undefined, "\ufffc")) ?? [];
  return teken ? { teken: teken as "@" | "/", zoek: zoek!, van: $from.pos - zoek!.length - 1, tot: $from.pos } : undefined;
}

/** Een compacte editor. Enter begint een alinea, Ctrl/⌘+Enter verstuurt. De aanroeper geeft per concept een eigen `key`. */
export function Schrijfvlak({ begin, wijzig, verstuur, terug, klaar, typ, toets, opmaak, boven, onder, label }: {
  begin?: JSONContent; wijzig: (inhoud: JSONContent | undefined) => void; verstuur: () => void; /** Escape, die de editor anders zelf opneemt. */ terug: () => void; klaar: (editor: Editor | null) => void;
  /** Meldt een begonnen keuze tijdens het typen, en niets zodra de cursor daar weg is. */ typ: (keuze?: Getypt) => void;
  /** Laat een open keuzelijst de toets afhandelen. */ toets: (event: KeyboardEvent) => boolean;
  /** Of de opmaakknoppen erbij staan. */ opmaak: boolean; /** Rechtsboven en onder de tekst, in hetzelfde kader. */ boven: ReactNode; onder: ReactNode; label: string;
}) {
  const laatste = useRef({ wijzig, verstuur, terug, typ, toets });
  laatste.current = { wijzig, verstuur, terug, typ, toets };
  const editor = useEditor({
    extensions: UITBREIDINGEN, content: begin, immediatelyRender: false,
    editorProps: {
      attributes: { role: "textbox", "aria-multiline": "true", "aria-label": label, class: styles.invoer! },
      handleKeyDown: (_, event) => {
        if (event.isComposing) return false;
        if (laatste.current.toets(event)) return true;
        if (event.key === "Escape") {
          laatste.current.terug();
          return true;
        }
        if (event.key !== "Enter" || !(event.ctrlKey || event.metaKey)) return false;
        laatste.current.verstuur();
        return true;
      },
    },
    onUpdate: ({ editor }) => {
      laatste.current.wijzig(editor.getText().trim() ? editor.getJSON() : undefined);
      laatste.current.typ(getypt(editor));
    },
    onSelectionUpdate: ({ editor, transaction }) => { if (!transaction.docChanged && !getypt(editor)) laatste.current.typ(); },
  });
  useEffect(() => {
    klaar(editor);
    return () => klaar(null);
  }, [editor, klaar]);
  const aan = useEditorState({ editor, selector: ({ editor }) => KNOPPEN.map(([soort]) => editor?.isActive(soort) ?? false) });

  return <div className={styles.schrijfvlak}>
    <div className={styles.schrijfkop}>
      {opmaak ? <div className={styles.werkbalk} role="toolbar" aria-label="Opmaak">{KNOPPEN.map(([soort, naam, teken, doe], i) => <button key={soort} type="button" aria-label={naam} title={naam}
        aria-pressed={!!aan?.[i]} disabled={!editor} onClick={() => doe(editor!)}>{teken}</button>)}</div> : <span aria-hidden="true">{label}</span>}
      {boven}
    </div>
    <EditorContent editor={editor} className={styles.tekstvak}/>
    <div className={styles.schrijfvoet}>{onder}</div>
  </div>;
}

const DELEN = { paragraph: "p", bulletList: "ul", listItem: "li", blockquote: "blockquote" } as const;

/** Het bericht op één regel, vanaf mijn eerste eigen woorden; een aanname houdt haar opschrift. Staat er alleen een citaat, dan dat citaat. */
export function berichtregel(inhoud: JSONContent) {
  const eigen = ({ type, text = "", attrs, content = [] }: JSONContent): string => {
    if (type === "citaat") return "";
    if (type === "hardBreak") return " ";
    if (type === "cijfer") return `${cijfernaam(attrs as Cijferverwijzing)}: ${attrs!.tekst}`;
    const tekst = text + content.map(eigen).join(type === "paragraph" ? "" : " ");
    return type === "aanname" && tekst.trim() ? `${AANNAME}: ${tekst}` : tekst;
  };
  return eigen(inhoud).replace(/\s+/g, " ").trim() || verwijzingen<Citaat>(inhoud, "citaat").map(c => `“${c.passage}”`).join(" ");
}

/** Een verstuurd bericht zoals het is geschreven. */
export function Bericht({ inhoud }: { inhoud: JSONContent }) {
  const kinderen = inhoud.content?.map((deel, i) => <Bericht key={i} inhoud={deel}/>);
  if (inhoud.type === "text") return (inhoud.marks ?? []).reduce((tekst, { type }) => type === "bold" ? <strong>{tekst}</strong> : <em>{tekst}</em>, <>{inhoud.text}</>);
  if (inhoud.type === "hardBreak") return <br/>;
  if (inhoud.type === "cijfer") return <Cijferchip cijfer={inhoud.attrs as Cijferverwijzing}/>;
  if (inhoud.type === "citaat") return <Citaatblok citaat={inhoud.attrs as Citaat}/>;
  if (inhoud.type === "aanname") return <div className={styles.aanname}><p className={styles.aannamekop}><strong>{AANNAME}</strong></p>{kinderen}</div>;
  if (inhoud.type === "orderedList") return <ol start={inhoud.attrs?.start ?? 1}>{kinderen}</ol>;
  const Deel = DELEN[inhoud.type as keyof typeof DELEN];
  return Deel ? <Deel>{kinderen}</Deel> : <>{kinderen}</>;
}
