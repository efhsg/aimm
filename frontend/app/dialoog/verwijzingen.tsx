import { createContext, useContext } from "react";
import { Node, NodeViewContent, NodeViewWrapper, ReactNodeViewRenderer, type Editor, type JSONContent, type NodeViewProps } from "@tiptap/react";
import { TextSelection } from "@tiptap/pm/state";
import { cijfernaam, type Cijferverwijzing } from "./cijfers";
import styles from "./dialoog.module.css";

/** Een passage uit een antwoord in dit gesprek, met wie haar schreef. De server controleert dat zij er woordelijk staat. */
export type Citaat = { beurt: string; nummer: number; rol: string; passage: string };

/** Wat het schrijfvlak van een verwijzing moet weten: opent haar herkomst of oorsprong, en of zij nog bij het concept past. */
type Omgeving = { toonCijfer: (cijfer: Cijferverwijzing) => void; toonBeurt: (beurt: string) => void; past: (cijfer: Cijferverwijzing) => boolean };
const Bron = createContext<Omgeving | undefined>(undefined);
export const Verwijzingsbron = Bron.Provider;

export const AANNAME = "Mijn aanname";

export function Cijferchip({ cijfer }: { cijfer: Cijferverwijzing }) {
  const omgeving = useContext(Bron);
  const past = omgeving?.past(cijfer) ?? true;
  return <button type="button" className={`${styles.cijfer}${past ? "" : ` ${styles.vervallen}`}`} title="Toon herkomst"
    onClick={() => omgeving?.toonCijfer(cijfer)}>{!past && "Vervallen: "}{cijfernaam(cijfer)}: {cijfer.tekst}</button>;
}

export function Citaatblok({ citaat, children }: { citaat: Citaat; children?: React.ReactNode }) {
  const omgeving = useContext(Bron);
  return <figure className={styles.citaat}>
    <figcaption><span>Citaat van <strong>{citaat.rol}</strong> (AI-rol)</span>
      <button type="button" className={styles.verwijzing} onClick={() => omgeving?.toonBeurt(citaat.beurt)}>antwoord op vraag {citaat.nummer}</button>{children}</figcaption>
    <blockquote>{citaat.passage}</blockquote>
  </figure>;
}

const Weg = ({ naam, deleteNode }: { naam: string; deleteNode: () => void }) =>
  <button type="button" className={styles.weg} contentEditable={false} aria-label={`${naam} verwijderen`} onClick={deleteNode}>×</button>;

/** De kenmerken gaan als één geheel mee, ook bij knippen en plakken binnen het schrijfvlak. */
const kenmerken = (namen: readonly string[]) => Object.fromEntries(namen.map(naam => [naam, {
  default: null,
  parseHTML: (element: HTMLElement) => { try { return JSON.parse(element.dataset.verwijzing ?? "{}")[naam] ?? null; } catch { return null; } },
  renderHTML: () => ({}),
}]));

export const VERWIJZINGEN = [
  Node.create({
    name: "cijfer", group: "inline", inline: true, atom: true,
    addAttributes: () => kenmerken(["id", "kaart", "begrip", "jaar", "tekst", "basis", "periode"]),
    parseHTML: () => [{ tag: "span[data-verwijzing]" }],
    renderHTML: ({ node }) => ["span", { "data-verwijzing": JSON.stringify(node.attrs) }, `${cijfernaam(node.attrs as Cijferverwijzing)}: ${node.attrs.tekst}`],
    renderText: ({ node }) => `${cijfernaam(node.attrs as Cijferverwijzing)}: ${node.attrs.tekst}`,
    addNodeView: () => ReactNodeViewRenderer(({ node, deleteNode }: NodeViewProps) => {
      const cijfer = node.attrs as Cijferverwijzing;
      return <NodeViewWrapper as="span" className={styles.cijfervak}><Cijferchip cijfer={cijfer}/><Weg naam={cijfernaam(cijfer)} deleteNode={deleteNode}/></NodeViewWrapper>;
    }, { as: "span" }),
  }),
  Node.create({
    name: "citaat", group: "block", atom: true,
    addAttributes: () => kenmerken(["beurt", "nummer", "rol", "passage"]),
    parseHTML: () => [{ tag: "div[data-verwijzing]" }],
    renderHTML: ({ node }) => ["div", { "data-verwijzing": JSON.stringify(node.attrs) }, node.attrs.passage],
    renderText: ({ node }) => node.attrs.passage,
    addNodeView: () => ReactNodeViewRenderer(({ node, deleteNode }: NodeViewProps) =>
      <NodeViewWrapper><Citaatblok citaat={node.attrs as Citaat}><Weg naam="Citaat" deleteNode={deleteNode}/></Citaatblok></NodeViewWrapper>),
  }),
  // Alleen eigen tekst en cijfers: wat een specialist zei, kan geen aanname van mij worden.
  Node.create({
    name: "aanname", group: "block", content: "(paragraph | bulletList | orderedList)+", defining: true,
    parseHTML: () => [{ tag: "section[data-aanname]" }],
    renderHTML: () => ["section", { "data-aanname": "" }, 0],
    addNodeView: () => ReactNodeViewRenderer(({ deleteNode }: NodeViewProps) => <NodeViewWrapper className={styles.aanname}>
      <p className={styles.aannamekop} contentEditable={false}><strong>{AANNAME}</strong><Weg naam={AANNAME} deleteNode={deleteNode}/></p>
      <NodeViewContent/></NodeViewWrapper>),
  }),
];

/** Voeg gewone tekst of een cijfer toe op de plaats van de cursor, met een spatie waar zij anders aan een woord vastzit. */
export function voegIn(editor: Editor, deel: string | JSONContent) {
  const { $to } = editor.state.selection;
  if (!$to.parent.isTextblock) return voegBlokkenIn(editor, [{ type: "paragraph", content: [typeof deel === "string" ? { type: "text", text: deel } : deel] }]);
  const naast = (van: number, tot: number) => $to.parent.textBetween(Math.max(0, van), Math.min($to.parent.content.size, tot), undefined, "\ufffc");
  const voor = /\S$/.test(naast($to.parentOffset - 1, $to.parentOffset)) ? " " : "";
  const na = /^[\s.,;:!?)]/.test(naast($to.parentOffset, $to.parentOffset + 1)) ? "" : " ";
  editor.chain().focus().insertContentAt($to.pos, typeof deel === "string" ? [{ type: "text", text: voor + deel + (na && $to.parentOffset < $to.parent.content.size ? na : "") }]
    : [...voor ? [{ type: "text", text: voor }] : [], deel, ...na ? [{ type: "text", text: na }] : []]).run();
}

/** Voeg blokken toe waar de cursor staat; midden in een alinea loopt haar tekst na de blokken door. In een lijst blijven zij bij het punt
    van de cursor. Een aanname blijft heel: daar volgen de blokken na. De cursor staat daarna in of achter het laatste blok. */
export function voegBlokkenIn(editor: Editor, blokken: JSONContent[]) {
  editor.chain().focus().command(({ tr, state }) => {
    const { $to, to } = tr.selection;
    const knopen = blokken.map(blok => state.schema.nodeFromJSON(blok));
    const inAanname = Array.from({ length: $to.depth }, (_, i) => i + 1).find(diepte => $to.node(diepte).type.name === "aanname");
    let plek = to, tot = to;
    if (inAanname) plek = tot = $to.after(inAanname);
    else if ($to.parent.isTextblock) {
      const { size } = $to.parent.content;
      // Een lijstpunt begint altijd met zijn eigen alinea.
      const eersteVanPunt = $to.node(-1).type.name === "listItem" && $to.index(-1) === 0;
      if (!size && !eersteVanPunt) [plek, tot] = [$to.before(), $to.after()];
      else if ($to.parentOffset === size) plek = tot = $to.after();
      else if ($to.parentOffset === 0 && !eersteVanPunt) plek = tot = $to.before();
      else {
        tr.split(to);
        plek = tot = to + 1;
      }
    }
    tr.replaceWith(plek, tot, knopen);
    const einde = plek + knopen.reduce((som, knoop) => som + knoop.nodeSize, 0);
    if (knopen.at(-1)!.isAtom) {
      // Achter een citaat is altijd plaats om te schrijven.
      if (!tr.doc.resolve(einde).nodeAfter?.isTextblock) tr.insert(einde, state.schema.nodes.paragraph!.create());
      tr.setSelection(TextSelection.create(tr.doc, einde + 1));
    } else tr.setSelection(TextSelection.near(tr.doc.resolve(einde), -1));
    return true;
  }).run();
}

/** Zet een voorgestelde vraag onder wat ik al schreef, als eigen alinea. Staat zij er al, dan blijft het bij die ene keer. */
export function voegAchteraanIn(editor: Editor, tekst: string) {
  if (!editor.getText().includes(tekst)) editor.chain().command(({ tr, state }) => {
    const { doc } = tr, laatste = doc.lastChild, alinea = state.schema.nodes.paragraph!.create(null, state.schema.text(tekst));
    const leeg = laatste?.type.name === "paragraph" && !laatste.content.size;
    tr.replaceWith(doc.content.size - (leeg ? laatste.nodeSize : 0), doc.content.size, alinea);
    return true;
  }).run();
  // Meteen, want de focus van Tiptap komt pas in het volgende beeld.
  editor.commands.setTextSelection(editor.state.doc.content.size - 1);
  editor.view.focus();
}

/** Haal een citaat overal uit het concept. */
export function haalCitaatWeg(editor: Editor, { beurt, passage }: Citaat) {
  editor.chain().focus().command(({ tr }) => {
    const plekken: number[] = [];
    tr.doc.descendants((knoop, plek) => { if (knoop.type.name === "citaat" && knoop.attrs.beurt === beurt && knoop.attrs.passage === passage) plekken.push(plek); });
    for (const plek of plekken.reverse()) tr.delete(plek, plek + 1);
    return true;
  }).run();
}

/** Een opdracht of vraag is mijn eigen vraagtekst en valt dus buiten een aanname. */
export function voegVraagIn(editor: Editor, tekst: string) {
  const { $to } = editor.state.selection;
  if (Array.from({ length: $to.depth }, (_, i) => $to.node(i + 1)).some(knoop => knoop.type.name === "aanname"))
    voegBlokkenIn(editor, [{ type: "paragraph", content: [{ type: "text", text: tekst }] }]);
  else voegIn(editor, tekst);
}

/** Alle verwijzingen van één soort in een bericht, in leesvolgorde. */
export const verwijzingen = <T,>(inhoud: JSONContent | undefined, soort: "cijfer" | "citaat"): T[] =>
  !inhoud ? [] : inhoud.type === soort ? [inhoud.attrs as T] : inhoud.content?.flatMap(deel => verwijzingen<T>(deel, soort)) ?? [];
