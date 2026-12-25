import { createContext, useContext, type ComponentProps, type ReactNode } from "react";
import Markdown, { type Components, type ExtraProps, type Options } from "react-markdown";
import remarkGfm from "remark-gfm";
import { PLEK, PLEKKEN, verzamel, type Vindplaats } from "./uitspraak";
import { passageVan, type Aangehaald } from "./verslagtekst";
import styles from "./dialoog.module.css";

// Eén ~ betekent ongeveer en blijft staan; alleen ~~ streept door. Zo leest ook backend/aimm/duiding/vraag.py het antwoord.
const UITBREIDINGEN = [[remarkGfm, { singleTilde: false }]] satisfies Options["remarkPlugins"];
/** Wat AIMM aan het antwoord toevoegt, hoort niet in een citaat. */
const Toevoeging = ({ children }: { children: React.ReactNode }) => <span data-toevoeging=""> ({children})</span>;

/** Wat een antwoord van zijn beurt moet weten. `cijfer` geeft per plek het gecontroleerde gegeven of de reden waarom dat ontbreekt; zolang het
    antwoord binnenkomt of de controle loopt, geen van beide. */
export type Omgeving = {
  kaarten: readonly string[]; openKaart: (kaart: string) => void;
  cijfer: (plek: number) => { naam: string; reden?: undefined } | { naam?: undefined; reden: string } | undefined;
  /** De aangehaalde passages; zolang het antwoord binnenkomt nog niet bekend. */ passages?: Record<string, Aangehaald>; openPassage: (nummer: number) => void;
  gekozen?: number; kies: (plek: number, knop: HTMLElement) => void;
  /** De onderbouwing onder de alinea of tabel met het gekozen getal, als zij niet naast het gesprek staat. */ blok?: ReactNode;
};
const Beurtbron = createContext<Omgeving | undefined>(undefined);

type Deel<Naam extends "a" | "p" | "li" | "table" | "h1"> = ComponentProps<Naam> & ExtraProps;
const plekVan = (node: ExtraProps["node"], naam: string) => node?.properties[naam];

/** Alleen een verwijzing naar een meegegeven kaart of een gecontroleerd gegeven is te openen; elke andere link blijft tekst, want de
    specialist kon haar niet openen en AIMM heeft haar niet gecontroleerd. */
function Verwijzing({ node, href = "", children }: Deel<"a">) {
  const { kaarten, openKaart, passages, openPassage, cijfer, gekozen, kies } = useContext(Beurtbron)!;
  const plek = plekVan(node, PLEK) as number | undefined;
  const kaart = href.startsWith("aimm:") ? href.slice(5) : undefined;
  const verslag = passageVan(href);
  if (verslag) {
    const passage = passages?.[verslag];
    if (!passage) return <>{children}{passages && <Toevoeging>geen meegegeven passage</Toevoeging>}</>;
    // De vindplaats komt uit het vastgelegde, ook als de specialist andere woorden tussen de haken zette.
    const bron = `${passage.naam}, ${passage.plaats}`;
    return <><button type="button" className={styles.verwijzing} title={passage.koppen.join(" › ")} aria-label={`${tekstVan(node!)}, open de passage: ${bron}`}
      onClick={() => openPassage(passage.nummer)}>{children}</button>{!tekstVan(node!).includes(bron) && <Toevoeging>{bron}</Toevoeging>}</>;
  }
  if (plek === undefined) return kaart && kaarten.includes(kaart)
    ? <button type="button" className={styles.verwijzing} onClick={() => openKaart(kaart)}>{children}</button>
    : <>{children}<Toevoeging>{kaart ? "geen meegegeven kaart of cijfer" : href}</Toevoeging></>;
  const uitslag = cijfer(plek);
  if (!uitslag) return <>{children}</>;
  if (uitslag.reden !== undefined) return <>{children}<Toevoeging>niet te controleren: {uitslag.reden}</Toevoeging></>;
  return <button type="button" className={`${styles.verwijzing} ${styles.getal}`} data-plek={plek} aria-pressed={plek === gekozen}
    aria-label={`${tekstVan(node!)}, controleer ${uitslag.naam}`} title={uitslag.naam}
    // Een cijfer controleren laat mijn tekstselectie voor een citaat staan.
    onMouseDown={event => event.preventDefault()} onClick={event => {
      event.currentTarget.focus({ preventScroll: true });
      kies(plek, event.currentTarget);
    }}>{children}</button>;
}

const tekstVan = (knoop: { value?: unknown; children?: unknown[] }): string =>
  typeof knoop.value === "string" ? knoop.value : (knoop.children ?? []).map(k => tekstVan(k as typeof knoop)).join("");

/** De onderbouwing als dit het tekstdeel met het gekozen getal is. */
function useBlok(node: ExtraProps["node"]) {
  const { gekozen, blok } = useContext(Beurtbron)!;
  return gekozen !== undefined && blok && String(plekVan(node, PLEKKEN) ?? "").split(" ").includes(String(gekozen)) ? blok : null;
}
const metBlok = (Naam: "p" | "h1" | "h2" | "h3" | "h4" | "h5" | "h6") => function Tekstdeel({ node, children }: Deel<"p">) {
  return <><Naam>{children}</Naam>{useBlok(node)}</>;
};
const Punt = ({ node, children }: Deel<"li">) => <li>{children}{useBlok(node)}</li>;
const Tabel = ({ node, children }: Deel<"table">) => <><div className="table-box"><table className="table">{children}</table></div>{useBlok(node)}</>;

// Vast, zodat een keuze de tekst en mijn selectie daarin laat staan.
const DELEN: Components = { a: Verwijzing, img: ({ alt }) => <>{alt}</>, table: Tabel, li: Punt, p: metBlok("p"),
  h1: metBlok("h1"), h2: metBlok("h2"), h3: metBlok("h3"), h4: metBlok("h4"), h5: metBlok("h5"), h6: metBlok("h6") };

/** Het antwoord als Markdown, zonder HTML of beelden, met de plek van elke cijferverwijzing in leesvolgorde. */
export function leesAntwoord(tekst: string) {
  const vindplaatsen: Vindplaats[] = [];
  const inhoud = Markdown({ children: tekst, remarkPlugins: UITBREIDINGEN, rehypePlugins: [verzamel(vindplaatsen)], urlTransform: url => url, components: DELEN });
  return { inhoud, vindplaatsen };
}

/** `citeerbaar` is de beurt waaruit ik kan citeren. */
export function Antwoord({ inhoud, omgeving, citeerbaar }: { inhoud: ReactNode; omgeving: Omgeving; citeerbaar?: string }) {
  return <div className={styles.antwoord} data-antwoord={citeerbaar}><Beurtbron value={omgeving}>{inhoud}</Beurtbron></div>;
}

/** Een aangewezen deel van een antwoord. */
export type Passage = { beurt: string; passage: string };

/** De geselecteerde passage uit één antwoord, tot hele woorden aangevuld, met het teken dat bij het getal hoort, zoals ≈ of −. `null` na een klik zonder selectie in een antwoord. */
export function geselecteerd(): Passage | null | undefined {
  const selectie = getSelection();
  if (!selectie?.rangeCount) return undefined;
  const bereik = selectie.getRangeAt(0).cloneRange();
  const antwoord = van(bereik.startContainer);
  if (!antwoord) return undefined;
  if (selectie.isCollapsed) return null;
  if (van(bereik.endContainer) !== antwoord) return undefined;
  const begin = plaats(bereik.startContainer, bereik.startOffset), eind = plaats(bereik.endContainer, bereik.endOffset);
  if (begin) {
    const van = begin.index + /^\s*/.exec(begin.tekst.slice(begin.index))![0].length;
    let woord = van === begin.tekst.length ? van : begin.tekst.slice(0, van).search(/\S*$/);
    for (let deel; (deel = hoortErvoor(begin.tekst.slice(0, woord), begin.tekst.slice(woord)));) woord -= deel;
    if (woord < begin.index) bereik.setStart(...punt(begin.blok, woord));
  }
  if (eind) {
    const rest = new RegExp(String.raw`\S*(?:(?<=${GROEPEN})(?:[^\S\n]\d{3})+(?!\d)\S*)?(?:(?<=\d)\s%)?`, "y");
    rest.lastIndex = eind.tekst.slice(0, eind.index).trimEnd().length;
    if (rest.lastIndex) rest.exec(eind.tekst);
    if (rest.lastIndex > eind.index) bereik.setEnd(...punt(eind.blok, rest.lastIndex));
  }
  const passage = passagetekst(bereik.cloneContents());
  return passage ? { beurt: antwoord.dataset.antwoord!, passage } : null;
}

/** Het antwoord waar een plek in staat. De onderbouwing die AIMM eronder zet, hoort daar niet bij. */
function van(knoop: Node) {
  const element = knoop instanceof Element ? knoop : knoop.parentElement;
  return element?.closest("[data-onderbouwing]") ? undefined : element?.closest<HTMLElement>("[data-antwoord]");
}

// Een bedrag is een teken, een munt en een getal, met of zonder spatie ertussen. Een munt is een code van drie hoofdletters of een
// valutateken. Een spatie in een getal scheidt duizendtallen: hoogstens drie cijfers en daarna groepen van precies drie. Een
// jaartal past daar niet in. De servercontrole in backend/aimm/duiding/vraag.py volgt dezelfde regels.
const CODE = "[A-Z]{3}";
const MUNT = String.raw`(?:[A-Z]{0,3}[$¢-¥₠-⃏]|${CODE})`;
const GROEPEN = String.raw`(?:(?<![\w.,'’])|(?<=${CODE}))[1-9]\d{0,2}(?:[^\S\n]\d{3})*`;
const EERDERE_GROEPEN = new RegExp(String.raw`\S*?${GROEPEN}[^\S\n]$`);
const GETAL = new RegExp(String.raw`^${MUNT}?\s?[.,]?\d`);
const TEKEN = new RegExp(String.raw`(?:(?:\S+\s+)?-|[+−–—‐‑~≈≤≥<>±])\s?(?:${MUNT}\s?)?$`);

/** De lengte van wat vóór dit woord nog bij het bedrag hoort: de eerdere duizendtallen of een los teken. Een min of plus telt
    alleen vóór een getal. Een streepje kan ook een opsomming openen; met het woord ervoor blijft het een teken. */
function hoortErvoor(voor: string, woord: string) {
  const deel = /^\d{3}(?!\d)/.test(woord) && EERDERE_GROEPEN.exec(voor);
  if (deel) return deel[0].length;
  const teken = /[~≈≤≥<>±]\s*$/.exec(voor) ?? (GETAL.test(woord) ? TEKEN.exec(voor) : null);
  return teken?.[0].length ?? 0;
}

/** Een grens van de selectie als plek in de tekst van haar alinea, punt of cel; een teken kan vóór een vet getal staan. */
function plaats(knoop: Node, plek: number) {
  const blok = (knoop instanceof Element ? knoop : knoop.parentElement)?.closest("p, li, td, th, h1, h2, h3, h4, h5, h6, pre");
  if (!blok) return undefined;
  const voor = document.createRange();
  voor.setStart(blok, 0);
  voor.setEnd(knoop, plek);
  return { blok, tekst: blok.textContent!, index: voor.toString().length };
}

/** De plek in het document bij een plek in de tekst van een blok. */
function punt(blok: Element, index: number): [Node, number] {
  const teksten = document.createTreeWalker(blok, NodeFilter.SHOW_TEXT);
  for (let knoop; (knoop = teksten.nextNode()); index -= knoop.textContent!.length)
    if (index <= knoop.textContent!.length) return [knoop, index];
  return [blok, blok.childNodes.length];
}

/** Elke zin uit de antwoorden, om zonder selecteren te citeren. */
export function zinnen(wortel: Element): Passage[] {
  const knip = new Intl.Segmenter("nl", { granularity: "sentence" });
  return [...wortel.querySelectorAll<HTMLElement>("[data-antwoord]")].reverse().flatMap(antwoord =>
    [...antwoord.querySelectorAll("p, li, tr, h1, h2, h3, h4, h5, h6, pre")].filter(blok => !blok.closest("[data-onderbouwing]") && !blok.querySelector(":is(p, li):not([data-onderbouwing] *)"))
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
