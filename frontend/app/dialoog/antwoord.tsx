import { createContext, Fragment, useContext, type ComponentProps, type ReactNode } from "react";
import Markdown, { type Components, type ExtraProps, type Options } from "react-markdown";
import remarkGfm from "remark-gfm";
import { Minireeks, type Reeks } from "./jaarreeks";
import type { Gekozen } from "./kaarten";
import { geopendAdres, type Geopend } from "./raadpleging";
import { PLEK, PLEKKEN, sleutelVan, verzamel, type Vindplaats } from "./uitspraak";
import { passageVan, type Aangehaald } from "./verslagtekst";
import { eersteZin, formuleRond, knipZinnen, plat, type Zindeel } from "./zin";
import styles from "./dialoog.module.css";

// Eén ~ betekent ongeveer en blijft staan; alleen ~~ streept door.
const UITBREIDINGEN = [[remarkGfm, { singleTilde: false }]] satisfies Options["remarkPlugins"];
/** Wat AIMM aan het antwoord toevoegt, hoort niet in een citaat. */
const Toevoeging = ({ children }: { children: React.ReactNode }) => <span data-toevoeging=""> ({children})</span>;
/** De naam die AIMM achter een bevestigd getal zet: welke post en periode het volgens het vastgelegde cijfer is. */
export const Post = ({ children }: { children: ReactNode }) => <span className={styles.post} data-toevoeging=""> ({children})</span>;

/** Een link in een antwoord met haar tekst; `plek` alleen bij een verwijzing binnen AIMM. */
export type Link = { href: string; tekst: string; plek?: number };
/** Waaruit volgt wat een link betekent. `cijfer` geeft per plek het gecontroleerde gegeven of de reden waarom dat ontbreekt; zolang het
    antwoord binnenkomt of de controle loopt, geen van beide. */
export type Betekenis = {
  kaarten: readonly Gekozen[]; cijfer: (plek: number) => { naam: string; waarde: string; reden?: undefined } | { naam?: undefined; waarde?: undefined; reden: string } | undefined;
  /** De aangehaalde passages; zolang het antwoord binnenkomt nog niet bekend. */ passages?: Record<string, Aangehaald>;
  /** De adressen van de pagina's die de specialist tot en met deze beurt opende. */ geopend: Geopend;
};
/** Wat een antwoord van zijn beurt moet weten. */
export type Omgeving = Betekenis & {
  openKaart: (kaart: string) => void; openPassage: (nummer: number) => void;
  /** Of deze plek het teken krijgt. */ twijfel: (plek?: number) => boolean;
  gekozen?: number; kies: (plek: number, knop: HTMLElement) => void;
  /** De onderbouwing of reden, direct onder de alinea of tabel met de gekozen plek. */ blok?: ReactNode;
  /** De jaarreeks als de bevestigde cijfers op deze plekken van één begrip zijn, met de jaren die er staan. */ reeks: (plekken: number[]) => { reeks: Reeks; jaren: string[] } | undefined;
};
const Beurtbron = createContext<Omgeving | undefined>(undefined);

/** Wat een link aanwijst, of waarom AIMM haar niet bevestigt. Dat volgt alleen uit wat bij deze beurt hoort. */
export function duid({ href, plek }: Link, { kaarten, passages, cijfer }: Betekenis): { passage?: Aangehaald; kaart?: Gekozen; naam?: string; waarde?: string; reden?: string } {
  const verslag = passageVan(href);
  if (verslag) return !passages ? {} : passages[verslag] ? { passage: passages[verslag] } : { reden: "geen meegegeven passage" };
  if (sleutelVan(href)) return cijfer(plek!) ?? {};
  if (!href.startsWith("aimm:")) return {};
  const kaart = kaarten.find(k => href === `aimm:${k.id}`);
  return kaart ? { kaart } : { reden: "geen meegegeven kaart of cijfer" };
}

/** Wat AIMM achter een link zet: het webadres, met erbij of de specialist die pagina niet opende, of de vindplaats uit het vastgelegde
    als de specialist die wegliet. */
function vindplaats({ href, tekst }: Link, geopend: Geopend, passage?: Aangehaald) {
  if (!href.startsWith("aimm:")) return geopendAdres(href, geopend) ?? `niet geopend: ${href}`;
  const bron = passage && `${passage.naam}, ${passage.plaats}`;
  return bron && !tekst.includes(bron) ? bron : undefined;
}

/** Het teken bij een vermelding die AIMM niet kon controleren. De vorm komt uit de stijl, zodat zij niet meegaat in een selectie of citaat. */
export const Teken = () => <span className={styles.teken} role="img" aria-label="niet te controleren" title="Niet te controleren" data-toevoeging=""/>;

type Deel<Naam extends "a" | "p" | "li" | "table" | "tr" | "td" | "h1"> = ComponentProps<Naam> & ExtraProps;
const plekVan = (node: ExtraProps["node"], naam: string) => node?.properties[naam];

/** Te openen zijn een meegegeven kaart, een gecontroleerd gegeven en een webpagina die de specialist zelf opende. Elke andere link blijft
    tekst: niemand heeft gelezen wat erachter staat. Een mislukte verwijzing krijgt het teken, dat de reden opent.
    Alleen een gecontroleerd gegeven is onderstreept: ook in een andere link kan een getal staan. */
function Verwijzing({ node, href = "", children }: Deel<"a">) {
  const omgeving = useContext(Beurtbron)!, { gekozen, kies, twijfel } = omgeving;
  const link: Link = { href, tekst: tekstVan(node!), plek: plekVan(node, PLEK) as number | undefined }, { tekst, plek } = link;
  const { passage, kaart, naam, waarde } = duid(link, omgeving), bij = vindplaats(link, omgeving.geopend, passage), erachter = bij && <Toevoeging>{bij}</Toevoeging>;
  /** Een knop die toont wat er achter deze plek zit. Mijn tekstselectie voor een citaat blijft staan. */
  const controle: ComponentProps<"button"> = { type: "button", "aria-pressed": plek === gekozen, onMouseDown: event => event.preventDefault(), onClick: event => {
    event.currentTarget.focus({ preventScroll: true });
    kies(plek!, event.currentTarget);
  } };
  if (passage) return <><button type="button" className={`${styles.verwijzing} ${styles.naarBron}`} title={passage.koppen.join(" › ")} aria-label={`${tekst}, open de passage: ${passage.naam}, ${passage.plaats}`}
    onClick={() => omgeving.openPassage(passage.nummer)}>{children}</button>{erachter}</>;
  const adres = geopendAdres(href, omgeving.geopend);
  if (adres) return <a className={styles.naarWeb} href={adres} target="_blank" rel="noreferrer" title={adres}>{children}</a>;
  if (kaart) return <button type="button" className={`${styles.verwijzing} ${styles.naarBron}`} onClick={() => omgeving.openKaart(kaart.id)}>{children}</button>;
  if (naam !== undefined) return <><button {...controle} className={`${styles.verwijzing} ${styles.getal}`} data-plek={plek}
    aria-label={`${tekst}, controleer ${naam}: ${waarde}`} title={`${naam}: ${waarde}`}>{children}</button><Post>{naam}</Post></>;
  if (twijfel(plek)) return <><span className={styles.twijfel}>{children}</span><button {...controle} className={styles.teken} data-plek={plek} data-toevoeging=""
    aria-label={`niet te controleren: ${tekst}, toon de reden`} title="Niet te controleren"/></>;
  return <>{children}{erachter}</>;
}

const tekstVan = (knoop: { value?: unknown; children?: unknown[] }): string =>
  typeof knoop.value === "string" ? knoop.value : (knoop.children ?? []).map(k => tekstVan(k as typeof knoop)).join("");

/** De onderbouwing of reden als dit het tekstdeel met de gekozen plek is. */
function useBlok(node: ExtraProps["node"]) {
  const { gekozen, blok } = useContext(Beurtbron)!;
  return gekozen !== undefined && blok && String(plekVan(node, PLEKKEN) ?? "").split(" ").includes(String(gekozen)) ? blok : null;
}
const metBlok = (Naam: "p" | "h1" | "h2" | "h3" | "h4" | "h5" | "h6") => function Tekstdeel({ node, children }: Deel<"p">) {
  return <><Naam>{children}</Naam>{useBlok(node)}</>;
};
const Punt = ({ node, children }: Deel<"li">) => <li>{children}{useBlok(node)}</li>;
const Tabel = ({ node, children }: Deel<"table">) => <><div className={`table-box ${styles.tabelvak}`}><table className="table" data-lijst={plekVan(node, LIJST) as string | undefined}>{children}</table></div>{useBlok(node)}</>;
/** Een tabelrij met bevestigde cijfers van één begrip krijgt een klein beeld van de jaarreeks, in haar eerste cel. */
function Rij({ node, children }: Deel<"tr">) {
  const { reeks } = useContext(Beurtbron)!;
  const beeld = reeks(alle(node as Boom).flatMap(k => typeof k.properties?.[PLEK] === "number" ? [k.properties[PLEK]] : []));
  return <tr><Rijbeeld value={beeld && <Minireeks {...beeld}/>}>{children}</Rijbeeld></tr>;
}
const Rijbeeld = createContext<ReactNode>(undefined);
function Cel({ node, children, style }: Deel<"td">) {
  const beeld = useContext(Rijbeeld), omgeving = useContext(Beurtbron)!, kop = plekVan(node, KOP) as Zindeel[] | undefined;
  return <td style={style}>{kop && <span className={styles.celkop} data-toevoeging=""><Zin delen={kop} omgeving={omgeving}/></span>}
    {kop ? <span>{children}</span> : children}{plekVan(node, EERSTE) ? beeld : null}</td>;
}

// Vast, zodat een keuze de tekst en mijn selectie daarin laat staan.
const DELEN: Components = { a: Verwijzing, img: ({ alt }) => <>{alt}</>, table: Tabel, tr: Rij, td: Cel, li: Punt, p: metBlok("p"),
  h1: metBlok("h1"), h2: metBlok("h2"), h3: metBlok("h3"), h4: metBlok("h4"), h5: metBlok("h5"), h6: metBlok("h6") };

/** Een stuk Markdown dat de kopie vervangt: door vaste tekst of door wat AIMM achter de link zet. */
type Wissel<Door = string | Link> = { begin: number; eind: number; door: Door };
/** Wat vooraan een regel een lijst, kop of citaat begint, en waar een regel binnen zo'n blok begint. */
const MARKERING = /^(?:(?:[-+*]|#{1,6}|\d{1,9}[.)])(?:\s|$)|>)/, OMLIJSTING = /^(?:\s|>|(?:[-+*]|\d{1,9}[.)])\s)*/;

/** Vervang stukken Markdown zonder dat tekst opmaak wordt: het minteken in `[- 103](…)` opent zonder haken een lijst en krijgt dan een `\`. */
export function vervang(tekst: string, wissels: Wissel<string>[]) {
  const plekken: number[] = [];
  let uit = "", tot = 0;
  for (const { begin, eind, door } of wissels.toSorted((a, b) => a.begin - b.begin || a.eind - b.eind)) {
    uit += tekst.slice(tot, begin);
    plekken.push(uit.length);
    uit += door;
    tot = eind;
  }
  uit += tekst.slice(tot);
  for (const plek of plekken.reverse()) {
    const regel = plek && uit.lastIndexOf("\n", plek - 1) + 1, begin = regel + OMLIJSTING.exec(uit.slice(regel, plek))![0].length;
    // Witruimte vooraan een linktekst ziet niemand, maar verbergt hier het teken of laat de regel inspringen.
    if (begin === plek) uit = uit.slice(0, plek) + uit.slice(plek).replace(/^[ \t]+/, "");
    const teken = MARKERING.exec(uit.slice(begin))?.[0];
    // Een markering die al vóór de wissel stond, is van de specialist.
    if (!teken || begin + teken.length <= plek) continue;
    const punt = begin + teken.search(/\D/);
    uit = `${uit.slice(0, punt)}\\${uit.slice(punt)}`;
  }
  return uit;
}

type Boom = { type: string; value?: string; tagName?: string; properties?: Record<string, unknown>; children?: Boom[]; position?: { start: { offset?: number }; end: { offset?: number } } };
const alle = (knoop: Boom): Boom[] => [knoop, ...(knoop.children ?? []).flatMap(alle)];
/** Waar een knoop in de Markdown staat; wat de lezer zelf toevoegt, zoals een voetnootnummer, heeft geen plaats. */
const plaatsVan = (knoop?: Boom) => {
  const [begin, eind] = [knoop?.position?.start.offset, knoop?.position?.end.offset];
  return begin === undefined || eind === undefined ? undefined : { begin, eind };
};

/** Waar een lijstpunt begint, los van een streepje dat in de tekst zelf staat. backend/aimm/duiding/vraag.py kent hetzelfde teken. */
const PUNT = "\u0001";
/** De grens tussen twee cellen, los van een | dat in de tekst zelf staat. Ook dit teken kent backend/aimm/duiding/vraag.py. */
const CEL = "\u0002";
const alsPunt = (tekst: string) => `\n${PUNT} ${tekst.trim()}\n`;
/** Of een punt eigen tekst heeft vóór wat eronder hangt; na een doorhaling kan die ontbreken. */
function heeftTekst<K>(kinderen: K[], naam: (kind: K) => string | undefined, lees: (kind: K) => string) {
  const lijst = kinderen.findIndex(k => /^[uo]l$/i.test(naam(k) ?? ""));
  return kinderen.slice(0, lijst < 0 ? undefined : lijst).some(k => lees(k).trim());
}
/** De tekst van een tabelrij: een | alleen tussen cellen met tekst, dus niet aan een rand of naast een lege cel aan het eind. */
const alsRij = (cellen: string[], tussen: string) =>
  cellen.slice(cellen.findIndex(c => c.trim()), cellen.findLastIndex(c => c.trim()) + 1).join(tussen);
const zonderWit = (tekst: string) => tekst.replace(/[\s\u0001\u0002]+/g, " ");
const regels = (tekst: string) => tekst.split("\n").map(r => r.replace(/ +/g, " ").trim().replace(/^(?:\u0001 ?)+/, `${PUNT} `)).filter(Boolean);

const BLOK = /^(?:p|h[1-6]|ul|ol|pre|blockquote|section|table)$/;
/** De tekst die op het scherm staat, zonder opmaak, wat is doorgehaald en wat AIMM toevoegt. Een alinea, punt en cel staan op een eigen
    regel, met CEL tussen de cellen en PUNT vóór een punt. Hieraan toetst backend/aimm/duiding/vraag.py een citaat, zodat server en scherm één lezer delen. */
function leestekst(boom: Boom) {
  const lees = ({ type, value = "", tagName = "", properties, children = [] }: Boom): string => {
    if (type === "text" || type === "raw") return zonderWit(value);
    if (tagName === DOORGEHAALD) return "";
    if (tagName === "br") return " ";
    if (tagName === "img") return zonderWit(String(properties?.alt ?? ""));
    if (tagName === "tr") return `\n${alsRij(children.filter(k => k.tagName).map(lees), `\n${CEL}\n`)}\n`;
    const tekst = children.map(lees).join("");
    if (tagName === "li") return heeftTekst(children, k => k.tagName, lees) ? alsPunt(tekst) : tekst;
    return BLOK.test(tagName) ? `\n${tekst}\n` : tekst;
  };
  return regels(lees(boom)).join("\n");
}

const LIJST = "aimmLijst", KOP = "aimmKop", EERSTE = "aimmEerste";
/** Geef elke cel de kop van haar kolom mee, met haar links, zodat ook daar staat wat AIMM bij een getal zet en een brede tabel op een smal vak rij voor rij leesbaar blijft. De koprij zelf blijft dan staan
    voor de eerste kop, zoals de eenheid, en voor elke kop met een verwijzing. */
const benoemCellen = () => (boom: unknown) => {
  for (const tabel of alle(boom as Boom).filter(k => k.tagName === "table")) {
    const rijen = alle(tabel).filter(k => k.tagName === "tr").map(rij => rij.children!.filter(k => k.tagName));
    const koppen = rijen[0]?.map(cel => plat(cel)) ?? [];
    tabel.properties = { ...tabel.properties, [LIJST]: koppen.length > 6 ? "lang" : koppen.length > 3 ? "kort" : undefined };
    for (const rij of rijen.slice(1)) rij.forEach((cel, i) => { cel.properties = { ...cel.properties, ...i ? { [KOP]: koppen[i] } : { [EERSTE]: true } }; });
  }
};

/** Elke link wordt haar tekst en elk beeld zijn beschrijving, zoals op het scherm. */
const wisselLinks = (wissels: Wissel[], links: Link[]) => () => (boom: unknown) => {
  for (const knoop of alle(boom as Boom)) {
    const geheel = plaatsVan(knoop), { href, alt, [PLEK]: plek } = knoop.properties ?? {};
    if (!geheel) continue;
    if (knoop.tagName === "img") wissels.push({ ...geheel, door: String(alt ?? "") });
    if (knoop.tagName !== "a") continue;
    const link: Link = { href: String(href ?? ""), tekst: tekstVan(knoop), plek: plek as number | undefined };
    if (link.plek !== undefined) links.push(link);
    const eerste = plaatsVan(knoop.children?.[0]), laatste = plaatsVan(knoop.children?.at(-1));
    if (eerste && laatste) wissels.push({ begin: geheel.begin, eind: eerste.begin, door: "" }, { begin: laatste.eind, eind: geheel.eind, door: link });
    else if (!knoop.children?.length) wissels.push({ ...geheel, door: link });
  }
};
/** Het adres van een link kan los van haar staan. Een afgebroken codeblok zou alles erna in de kopie opslokken. */
const wisselRest = (wissels: Wissel[], bron: string) => () => (boom: unknown) => {
  const { children = [] } = boom as Boom;
  for (const knoop of children.flatMap(alle)) if (knoop.type === "definition") wissels.push({ ...plaatsVan(knoop)!, door: "" });
  const code = children.at(-1)?.type === "code" ? bron.slice(plaatsVan(children.at(-1))!.begin) : "";
  const hek = /^(`{3,}|~{3,})/.exec(code)?.[1];
  if (hek && !new RegExp(`\\n {0,3}${hek}+\\s*$`).test(code)) wissels.push({ begin: bron.length, eind: bron.length, door: `\n${hek}` });
};

/** Het antwoord als Markdown, zonder HTML of beelden, met elke verwijzing binnen AIMM in leesvolgorde. `alsMarkdown` geeft de opgeslagen
    tekst met de toevoegingen van het scherm en bij een mislukte verwijzing de reden zelf, leesbaar zonder AIMM. */
export function leesAntwoord(tekst: string) {
  const vindplaatsen: Vindplaats[] = [], wissels: Wissel[] = [], begin: Zindeel[] = [], links: Link[] = [];
  let boom: Boom;
  const inhoud = Markdown({ children: tekst, remarkPlugins: [...UITBREIDINGEN, wisselRest(wissels, tekst)], rehypePlugins: [verzamel(vindplaatsen), wisselLinks(wissels, links), benoemCellen,
    () => (gelezen: unknown) => { boom = gelezen as Boom; begin.push(...eersteZin(boom.children ?? []) ?? []); }],
    urlTransform: url => url, components: DELEN });
  const alsMarkdown = (betekenis: Betekenis) => {
    /** Buiten het scherm is een kaart niet te openen; dan zegt haar naam welke het is. */
    const erachter = (link: Link) => {
      const { passage, kaart, naam, reden } = duid(link, betekenis);
      const bij = reden ? `${sleutelVan(link.href) ? "niet te controleren: " : ""}${reden}`
        : naam !== undefined ? `AIMM: ${naam}` : vindplaats(link, betekenis.geopend, passage) ?? (kaart && !link.tekst.includes(kaart.naam) ? `kaart ${kaart.naam}` : undefined);
      return bij ? ` (${bij})` : "";
    };
    return vervang(tekst, wissels.map(w => ({ ...w, door: typeof w.door === "string" ? w.door : erachter(w.door) }))).trim();
  };
  return { inhoud, vindplaatsen, links, begin, alsMarkdown, leestekst: () => leestekst(boom) };
}

/** De eerste zin van een antwoord zonder nadruk, met doorhalingen, de naam bij een bevestigd getal, de vindplaats van een passage en het teken. */
export const Zin = ({ delen, omgeving }: { delen: Zindeel[]; omgeving: Omgeving }) => <>{delen.map(({ tekst, link, weg }, i) => {
  // Een link kan uit meer stukken bestaan; wat AIMM erachter zet, volgt op het laatste dat zichtbaar is.
  const einde = link && link !== delen[i + 1]?.link ? link : undefined, twijfel = einde && omgeving.twijfel(einde.plek);
  const { passage, naam } = einde ? duid(einde, omgeving) : {}, bij = einde?.plek !== undefined && vindplaats(einde, omgeving.geopend, passage);
  const zichtbaar = weg ? <del>{tekst}</del> : tekst;
  return <Fragment key={i}>{twijfel ? <><span className={styles.twijfel}>{zichtbaar}</span><Teken/></> : <>{zichtbaar}{naam !== undefined && <Post>{naam}</Post>}{bij && <Toevoeging>{bij}</Toevoeging>}</>}</Fragment>;
})}</>;

/** `citeerbaar` is de beurt waaruit ik kan citeren. */
export function Antwoord({ inhoud, omgeving, citeerbaar }: { inhoud: ReactNode; omgeving: Omgeving; citeerbaar?: string }) {
  return <div className={styles.antwoord} data-antwoord={citeerbaar}><Beurtbron value={omgeving}>{inhoud}</Beurtbron></div>;
}

/** Een aangewezen deel van een antwoord. */
export type Passage = { beurt: string; passage: string };

/** De geselecteerde passage uit één antwoord, tot hele woorden en formules aangevuld, met het teken dat bij het getal hoort, zoals ≈ of −. `null` na een klik
    zonder selectie in een antwoord, of als alles wat ik koos is doorgehaald. */
export function geselecteerd(): Passage | null | undefined {
  const selectie = getSelection();
  if (!selectie?.rangeCount) return undefined;
  const heel = selectie.getRangeAt(0), bereik = heel.cloneRange();
  if (selectie.isCollapsed || !begrens(bereik)) return van(heel.startContainer) ? null : undefined;
  const antwoord = van(bereik.startContainer);
  if (!antwoord || van(bereik.endContainer) !== antwoord) return undefined;
  const keuze = heel.cloneContents();
  if (keuze.querySelector(DOORGEHAALD) && !WOORD.test(passagetekst(keuze))) return null;
  const begin = plaats(bereik.startContainer, bereik.startOffset), eind = plaats(bereik.endContainer, bereik.endOffset);
  if (begin) {
    /** Het begin van het woord en van elke formule waar dat in valt; ook een teken ervoor kan in een formule uitkomen. */
    const naarBegin = (plek: number, woord: RegExp): number => {
      const nieuw = begin.tekst.slice(0, plek).search(woord), formule = formuleRond(begin.tekst, nieuw);
      return formule ? naarBegin(formule.begin, /\S*$/) : nieuw;
    };
    let woord = naarBegin(begin.index, /\S*$/);
    // Het teken kan vastzitten aan een woord of streep, zoals bij letterlijke tildes.
    for (let deel; (deel = hoortErvoor(begin.tekst.slice(0, woord), begin.tekst.slice(woord)));)
      woord = naarBegin(woord - deel, /[\p{L}\p{N}_~|]*$/u);
    if (woord < begin.index) bereik.setStart(...punt(begin.blok, woord));
  }
  if (eind) {
    const rest = new RegExp(String.raw`\S*(?:(?<=${GROEPEN})(?:[^\S\n]+\d{3})+(?!\d)\S*)?(?:(?<=\d)\s+%)?`, "y");
    for (let grens: number | undefined = eind.index; grens !== undefined; grens = formuleRond(eind.tekst, rest.lastIndex)?.eind) {
      rest.lastIndex = grens;
      rest.exec(eind.tekst);
    }
    if (rest.lastIndex > eind.index) bereik.setEnd(...punt(eind.blok, rest.lastIndex));
  }
  const passage = alsCitaat(passagetekst(gekozenDeel(bereik)));
  // Een | alleen zegt niets; de server weigert het ook.
  return /[^|\s]/.test(passage) ? { beurt: antwoord.dataset.antwoord!, passage } : null;
}

/** Zet beide grenzen op de tekst die ik koos. Een selectie kan ook eindigen op een celrand, voorbij het antwoord, in een doorhaling of in
    wat AIMM toevoegt. `false` als er dan niets overblijft. */
function begrens(bereik: Range) {
  const { startContainer, startOffset, endContainer, endOffset } = bereik;
  const teksten = leesbareTeksten(elementVan(bereik.commonAncestorContainer)!);
  let begin: [Node, number] | undefined, eind = begin;
  for (let knoop; (knoop = teksten.nextNode());) {
    if (!bereik.intersectsNode(knoop)) continue;
    const van = knoop === startContainer ? startOffset : 0;
    const gekozen = knoop.textContent!.slice(van, knoop === endContainer ? endOffset : undefined);
    if (!gekozen.trim()) continue;
    begin ??= [knoop, van + gekozen.search(/\S/)];
    eind = [knoop, van + gekozen.trimEnd().length];
  }
  if (!begin || !eind) return false;
  bereik.setStart(...begin);
  bereik.setEnd(...eind);
  return true;
}

const elementVan = (knoop: Node) => knoop instanceof Element ? knoop : knoop.parentElement;
const WOORD = /[\p{L}\p{N}]/u;
/** Wat de specialist doorhaalde, zegt het antwoord niet meer, en wat AIMM toevoegt heeft het nooit gezegd. Beide tellen nergens in een
    citaat mee, ook niet bij het aanvullen tot hele woorden. */
const DOORGEHAALD = "del", GEEN_CITAAT = `${DOORGEHAALD}, [data-toevoeging]`;
function citeerbareTekst<T extends Node>(deel: T): T {
  const kopie = deel.cloneNode(true) as T & ParentNode;
  kopie.querySelectorAll(GEEN_CITAAT).forEach(d => d.remove());
  return kopie;
}
const leesbareTeksten = (wortel: Node) => document.createTreeWalker(wortel, NodeFilter.SHOW_TEXT,
  knoop => knoop.parentElement!.closest(GEEN_CITAAT) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT);

/** Het antwoord waar een plek in staat. De onderbouwing die AIMM eronder zet, hoort daar niet bij. */
function van(knoop: Node) {
  const element = elementVan(knoop);
  return element?.closest("[data-onderbouwing]") ? undefined : element?.closest<HTMLElement>("[data-antwoord]");
}

// Een bedrag is een teken, een munt en een getal, met of zonder spatie ertussen. Een munt is een code van drie hoofdletters of een
// valutateken. Een spatie in een getal scheidt duizendtallen: hoogstens drie cijfers en daarna groepen van precies drie. Een
// jaartal past daar niet in. Wat een formule is, staat in zin.ts. Rond een doorhaling staan
// soms twee spaties; die tellen als één. De servercontrole in backend/aimm/duiding/vraag.py volgt dezelfde regels.
const CODE = "[A-Z]{3}";
const MUNT = String.raw`(?:[A-Z]{0,3}[$¢-¥₠-⃏]|${CODE})`;
const GROEPEN = String.raw`(?:(?<![\w.,'’])|(?<=${CODE}))[1-9]\d{0,2}(?:[^\S\n]+\d{3})*`;
const EERDERE_GROEPEN = new RegExp(String.raw`\S*?${GROEPEN}[^\S\n]+$`);
const GETAL = new RegExp(String.raw`^${MUNT}?\s*[.,]?\d`);
const TEKEN = new RegExp(String.raw`(?:(?:\S+\s+)?-|[+−–—‐‑~≈≤≥<>±])\s*(?:${MUNT}\s*)?$`);

/** De lengte van wat vóór dit woord nog bij het bedrag hoort: de eerdere duizendtallen of een los teken. Een min of plus telt
    alleen vóór een getal. Een streepje kan ook een opsomming openen; met het woord ervoor blijft het een teken. */
function hoortErvoor(voor: string, woord: string) {
  const deel = /^\d{3}(?!\d)/.test(woord) && EERDERE_GROEPEN.exec(voor);
  if (deel) return deel[0].length;
  const teken = /[~≈≤≥<>±]\s*$/.exec(voor) ?? (GETAL.test(woord) ? TEKEN.exec(voor) : null);
  return teken?.[0].length ?? 0;
}

/** Wat er in een blok nog te lezen staat vóór deze plek. */
function tekstVoor(blok: Element, knoop: Node, plek: number) {
  const voor = document.createRange();
  voor.setStart(blok, 0);
  voor.setEnd(knoop, plek);
  return citeerbareTekst(voor.cloneContents()).textContent!;
}

/** Een kopie van de selectie. Een punt waarvan het begin buiten de selectie valt, krijgt `data-vervolg`: het begint hier niet. */
function gekozenDeel(bereik: Range) {
  const deel = bereik.cloneContents(), { startContainer, startOffset, commonAncestorContainer } = bereik, punten: Element[] = [];
  for (let e = elementVan(startContainer); e && !e.contains(commonAncestorContainer); e = e.parentElement) if (e.nodeName === "LI") punten.unshift(e);
  // In de kopie is het afgesneden deel op elk niveau het eerste kind.
  let kopie: Node | null = deel;
  for (const punt of punten) {
    do kopie = kopie!.firstChild; while (kopie && kopie.nodeName !== "LI");
    if (tekstVoor(punt, startContainer, startOffset).trim()) (kopie as HTMLElement | null)?.setAttribute("data-vervolg", "");
  }
  return deel;
}

/** Een grens van de selectie als plek in de tekst van haar alinea, punt of cel; een teken kan vóór een vet getal staan. */
function plaats(knoop: Node, plek: number) {
  const blok = elementVan(knoop)?.closest("p, li, td, th, h1, h2, h3, h4, h5, h6, pre");
  if (!blok) return undefined;
  return { blok, tekst: citeerbareTekst(blok).textContent!, index: tekstVoor(blok, knoop, plek).length };
}

/** De plek in het document bij een plek in de tekst van een blok. */
function punt(blok: Element, index: number): [Node, number] {
  const teksten = leesbareTeksten(blok);
  for (let knoop; (knoop = teksten.nextNode()); index -= knoop.textContent!.length)
    if (index <= knoop.textContent!.length) return [knoop, index];
  return [blok, blok.childNodes.length];
}

/** Elke zin uit de antwoorden, om zonder selecteren te citeren. */
export function zinnen(wortel: Element): Passage[] {
  return [...wortel.querySelectorAll<HTMLElement>("[data-antwoord]")].flatMap(antwoord =>
    [...antwoord.querySelectorAll("p, li, tr, h1, h2, h3, h4, h5, h6, pre")].filter(blok => !blok.closest("[data-onderbouwing]") && !blok.querySelector(":is(p, li):not([data-onderbouwing] *)"))
      .flatMap(blok => knipZinnen(passagetekst(blok)).map(zin => ({ beurt: antwoord.dataset.antwoord!, passage: alsCitaat(zin) })))
      .filter(({ passage }) => WOORD.test(passage)));
}

/** Knipt een zin een rij bij een cel, dan hoort de celscheiding bij geen van beide. Een | dat de specialist schreef, blijft staan. */
const alsCitaat = (tekst: string) => tekst.replace(/^[\s\u0002]+|[\s\u0002]+$/g, "").replaceAll(CEL, "|");

/** De leesbare tekst, met een regel per alinea of punt en een streepje vóór elk punt. Eén los punt vooraan krijgt er geen: dat zou een
    minteken lijken. Tussen twee cellen staat CEL; `alsCitaat` maakt er een | van. */
function passagetekst(wortel: Node) {
  const lees = (knoop: Node): string => {
    if (knoop.nodeType === Node.TEXT_NODE) return zonderWit(knoop.textContent!);
    if (knoop.nodeName === "BR") return "\n";
    const kinderen = [...knoop.childNodes], cellen = kinderen.filter(k => /^T[DH]$/.test(k.nodeName));
    // Kies ik alleen cellen uit één rij, dan staat hun rij niet in de kopie.
    if (cellen.length) return `\n${alsRij(cellen.map(lees), ` ${CEL} `)}\n`;
    const tekst = kinderen.map(lees).join("");
    if (knoop.nodeName === "LI") return !heeftTekst(kinderen, k => k.nodeName, lees) ? tekst
      : (knoop as HTMLElement).dataset.vervolg === undefined ? alsPunt(tekst) : `\n${tekst}\n`;
    return ["P", "PRE", "BLOCKQUOTE", "UL", "OL"].includes(knoop.nodeName) || /^H\d$/.test(knoop.nodeName) ? `\n${tekst}\n` : tekst;
  };
  const tekst = regels(lees(citeerbareTekst(wortel))).join("\n");
  return (tekst.lastIndexOf(PUNT) ? tekst : tekst.slice(2)).replaceAll(PUNT, "-");
}
