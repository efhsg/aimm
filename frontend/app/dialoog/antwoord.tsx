import { memo } from "react";
import Markdown, { type Options } from "react-markdown";
import remarkGfm from "remark-gfm";
import styles from "./dialoog.module.css";

// Eén ~ betekent ongeveer en blijft staan; alleen ~~ streept door. Zo leest ook backend/aimm/duiding/vraag.py het antwoord.
const UITBREIDINGEN = [[remarkGfm, { singleTilde: false }]] satisfies Options["remarkPlugins"];
/** Wat AIMM aan het antwoord toevoegt, hoort niet in een citaat. */
const Toevoeging = ({ children }: { children: React.ReactNode }) => <span data-toevoeging=""> ({children})</span>;

/** Het antwoord als Markdown, zonder HTML of beelden. Alleen een verwijzing naar een meegegeven kaart is te openen; elke andere
    link blijft tekst, want de specialist kon haar niet openen en AIMM heeft haar niet gecontroleerd. `citeerbaar` is de beurt
    waaruit ik kan citeren. */
export const Antwoord = memo(function Antwoord({ tekst, kaarten, open, citeerbaar }: {
  tekst: string; kaarten: readonly string[]; open: (kaart: string) => void; citeerbaar?: string;
}) {
  return <div className={styles.antwoord} data-antwoord={citeerbaar}><Markdown remarkPlugins={UITBREIDINGEN} urlTransform={url => url} components={{
    a: ({ href = "", children }) => {
      const kaart = href.startsWith("aimm:") ? href.slice(5) : undefined;
      if (kaart && kaarten.includes(kaart)) return <button type="button" className={styles.verwijzing} onClick={() => open(kaart)}>{children}</button>;
      return <>{children}<Toevoeging>{kaart ? "geen meegegeven kaart" : href}</Toevoeging></>;
    },
    img: ({ alt }) => <>{alt}</>,
    table: ({ children }) => <div className="table-box"><table className="table">{children}</table></div>,
  }}>{tekst}</Markdown></div>;
});

/** Een aangewezen deel van een antwoord. */
export type Passage = { beurt: string; passage: string };

/** De geselecteerde passage uit één antwoord, tot hele woorden aangevuld, met een teken als ≈ dat ervoor staat. `null` na een klik zonder selectie in een antwoord. */
export function geselecteerd(): Passage | null | undefined {
  const selectie = getSelection();
  if (!selectie?.rangeCount) return undefined;
  const bereik = selectie.getRangeAt(0).cloneRange();
  const antwoord = van(bereik.startContainer);
  if (!antwoord) return undefined;
  if (selectie.isCollapsed) return null;
  if (van(bereik.endContainer) !== antwoord) return undefined;
  const { startContainer: begin, endContainer: eind } = bereik;
  if (begin.nodeType === Node.TEXT_NODE && /\S/.test(begin.textContent![bereik.startOffset] ?? ""))
    bereik.setStart(begin, begin.textContent!.slice(0, bereik.startOffset).search(/([≈~≤≥<>±]\s*)?\S*$/));
  if (eind.nodeType === Node.TEXT_NODE && /\S/.test(eind.textContent![bereik.endOffset - 1] ?? ""))
    bereik.setEnd(eind, bereik.endOffset + /^\S*/.exec(eind.textContent!.slice(bereik.endOffset))![0].length);
  const passage = passagetekst(bereik.cloneContents());
  return passage ? { beurt: antwoord.dataset.antwoord!, passage } : null;
}

const van = (knoop: Node) => (knoop instanceof Element ? knoop : knoop.parentElement)?.closest<HTMLElement>("[data-antwoord]");

/** Elke zin uit de antwoorden, om zonder selecteren te citeren. */
export function zinnen(wortel: Element): Passage[] {
  const knip = new Intl.Segmenter("nl", { granularity: "sentence" });
  return [...wortel.querySelectorAll<HTMLElement>("[data-antwoord]")].reverse().flatMap(antwoord =>
    [...antwoord.querySelectorAll("p, li, tr, h1, h2, h3, h4, h5, h6, pre")].filter(blok => !blok.querySelector("p, li"))
      .flatMap(blok => [...knip.segment(passagetekst(blok).replace(/^- /, ""))].map(({ segment }) => ({ beurt: antwoord.dataset.antwoord!, passage: segment.trim() })))
      .filter(({ passage }) => /[\p{L}\p{N}]/u.test(passage)));
}

/** De leesbare tekst, met een regel per alinea of punt. */
function passagetekst(wortel: Node) {
  const lees = (knoop: Node): string => {
    if (knoop.nodeType === Node.TEXT_NODE) return knoop.textContent!.replace(/\s+/g, " ");
    if (knoop instanceof HTMLElement && knoop.dataset.toevoeging !== undefined) return "";
    if (knoop.nodeName === "BR") return "\n";
    const tekst = [...knoop.childNodes].map(lees).join("");
    if (knoop.nodeName === "LI") return `\n- ${tekst.trim()}\n`;
    if (knoop.nodeName === "TD" || knoop.nodeName === "TH") return `${tekst} | `;
    return ["P", "TR", "PRE", "BLOCKQUOTE", "UL", "OL"].includes(knoop.nodeName) || /^H\d$/.test(knoop.nodeName) ? `\n${tekst}\n` : tekst;
  };
  return lees(wortel).split("\n").map(r => r.replace(/ +/g, " ").trim().replace(/ \|$/, "")).filter(Boolean).join("\n");
}
