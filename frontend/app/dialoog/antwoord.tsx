import { createContext, Fragment, useContext, type ComponentProps, type ReactNode } from "react";
import Markdown, { type Components, type ExtraProps, type Options } from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Gekozen } from "./kaarten";
import { PLEK, PLEKKEN, verzamel, type Vindplaats } from "./uitspraak";
import { passageVan, type Aangehaald } from "./verslagtekst";
import { eersteZin, knipZinnen, type Zindeel } from "./zin";
import styles from "./dialoog.module.css";

// Eén ~ betekent ongeveer en blijft staan; alleen ~~ streept door. Zo leest ook backend/aimm/duiding/vraag.py het antwoord.
const UITBREIDINGEN = [[remarkGfm, { singleTilde: false }]] satisfies Options["remarkPlugins"];
/** Wat AIMM aan het antwoord toevoegt, hoort niet in een citaat. */
const Toevoeging = ({ children }: { children: React.ReactNode }) => <span data-toevoeging=""> ({children})</span>;

/** Wat een antwoord van zijn beurt moet weten. `cijfer` geeft per plek het gecontroleerde gegeven of de reden waarom dat ontbreekt; zolang het
    antwoord binnenkomt of de controle loopt, geen van beide. */
export type Omgeving = {
  kaarten: readonly Gekozen[]; openKaart: (kaart: string) => void;
  cijfer: (plek: number) => { naam: string; reden?: undefined } | { naam?: undefined; reden: string } | undefined;
  /** De aangehaalde passages; zolang het antwoord binnenkomt nog niet bekend. */ passages?: Record<string, Aangehaald>; openPassage: (nummer: number) => void;
  gekozen?: number; kies: (plek: number, knop: HTMLElement) => void;
  /** De onderbouwing onder de alinea of tabel met het gekozen getal, als zij niet naast het gesprek staat. */ blok?: ReactNode;
};
const Beurtbron = createContext<Omgeving | undefined>(undefined);

/** Een link in een antwoord met haar tekst; `plek` alleen bij een cijferverwijzing. */
export type Link = { href: string; tekst: string; plek?: number };
/** Wat een link betekent, volgt alleen uit wat bij deze beurt hoort. */
export type Betekenis = Pick<Omgeving, "kaarten" | "passages" | "cijfer">;
const kaartVan = (href: string, kaarten: readonly Gekozen[]) => kaarten.find(k => href === `aimm:${k.id}`);

/** Wat AIMM achter een link zet, op het scherm en in de kopie. `kort`: zonder de reden en zonder webadres, voor de rij van een beurt. */
function toevoeging({ href, tekst, plek }: Link, { kaarten, passages, cijfer }: Betekenis, kort?: boolean) {
  const verslag = passageVan(href);
  if (verslag) {
    const passage = passages?.[verslag];
    if (!passage) return passages && "geen meegegeven passage";
    // De vindplaats komt uit het vastgelegde, ook als de specialist andere woorden tussen de haken zette.
    const bron = `${passage.naam}, ${passage.plaats}`;
    return tekst.includes(bron) ? undefined : bron;
  }
  if (plek !== undefined) {
    const reden = cijfer(plek)?.reden;
    return reden && `niet te controleren${kort ? "" : `: ${reden}`}`;
  }
  if (!href.startsWith("aimm:")) return kort ? undefined : href;
  return kaartVan(href, kaarten) ? undefined : "geen meegegeven kaart of cijfer";
}

type Deel<Naam extends "a" | "p" | "li" | "table" | "h1"> = ComponentProps<Naam> & ExtraProps;
const plekVan = (node: ExtraProps["node"], naam: string) => node?.properties[naam];

/** Alleen een verwijzing naar een meegegeven kaart of een gecontroleerd gegeven is te openen; elke andere link blijft tekst, want de
    specialist kon haar niet openen en AIMM heeft haar niet gecontroleerd. */
function Verwijzing({ node, href = "", children }: Deel<"a">) {
  const omgeving = useContext(Beurtbron)!;
  const { kaarten, openKaart, passages, openPassage, cijfer, gekozen, kies } = omgeving;
  const plek = plekVan(node, PLEK) as number | undefined, tekst = tekstVan(node!);
  const bij = toevoeging({ href, tekst, plek }, omgeving), erachter = bij && <Toevoeging>{bij}</Toevoeging>;
  const passage = passages?.[passageVan(href) ?? ""], kaart = kaartVan(href, kaarten);
  if (passage) return <><button type="button" className={styles.verwijzing} title={passage.koppen.join(" › ")} aria-label={`${tekst}, open de passage: ${passage.naam}, ${passage.plaats}`}
    onClick={() => openPassage(passage.nummer)}>{children}</button>{erachter}</>;
  if (kaart) return <button type="button" className={styles.verwijzing} onClick={() => openKaart(kaart.id)}>{children}</button>;
  const naam = plek === undefined ? undefined : cijfer(plek)?.naam;
  if (naam === undefined) return <>{children}{erachter}</>;
  return <button type="button" className={`${styles.verwijzing} ${styles.getal}`} data-plek={plek} aria-pressed={plek === gekozen}
    aria-label={`${tekst}, controleer ${naam}`} title={naam}
    // Een cijfer controleren laat mijn tekstselectie voor een citaat staan.
    onMouseDown={event => event.preventDefault()} onClick={event => {
      event.currentTarget.focus({ preventScroll: true });
      kies(plek!, event.currentTarget);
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

type Boom = { type: string; tagName?: string; properties?: Record<string, unknown>; children?: Boom[]; position?: { start: { offset?: number }; end: { offset?: number } } };
const alle = (knoop: Boom): Boom[] => [knoop, ...(knoop.children ?? []).flatMap(alle)];
/** Waar een knoop in de Markdown staat; wat de lezer zelf toevoegt, zoals een voetnootnummer, heeft geen plaats. */
const plaatsVan = (knoop?: Boom) => {
  const [begin, eind] = [knoop?.position?.start.offset, knoop?.position?.end.offset];
  return begin === undefined || eind === undefined ? undefined : { begin, eind };
};

/** Elke link wordt haar tekst en elk beeld zijn beschrijving, zoals op het scherm. */
const wisselLinks = (wissels: Wissel[]) => () => (boom: unknown) => {
  for (const knoop of alle(boom as Boom)) {
    const geheel = plaatsVan(knoop), { href, alt, [PLEK]: plek } = knoop.properties ?? {};
    if (!geheel) continue;
    if (knoop.tagName === "img") wissels.push({ ...geheel, door: String(alt ?? "") });
    if (knoop.tagName !== "a") continue;
    const link: Link = { href: String(href ?? ""), tekst: tekstVan(knoop), plek: plek as number | undefined };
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

/** Het antwoord als Markdown, zonder HTML of beelden, met de plek van elke cijferverwijzing in leesvolgorde. `alsMarkdown` geeft
    de opgeslagen tekst met dezelfde toevoegingen als het scherm, leesbaar zonder AIMM. */
export function leesAntwoord(tekst: string) {
  const vindplaatsen: Vindplaats[] = [], wissels: Wissel[] = [], begin: Zindeel[] = [];
  const inhoud = Markdown({ children: tekst, remarkPlugins: [...UITBREIDINGEN, wisselRest(wissels, tekst)], rehypePlugins: [verzamel(vindplaatsen), wisselLinks(wissels),
    () => (boom: unknown) => { begin.push(...eersteZin((boom as Boom).children ?? []) ?? []); }],
    urlTransform: url => url, components: DELEN });
  const alsMarkdown = (betekenis: Betekenis) => {
    /** Buiten het scherm is een kaart niet te openen; dan zegt haar naam welke het is. */
    const erachter = (link: Link) => {
      const kaart = kaartVan(link.href, betekenis.kaarten), bij = toevoeging(link, betekenis) ?? (kaart && !link.tekst.includes(kaart.naam) ? `kaart ${kaart.naam}` : undefined);
      return bij ? ` (${bij})` : "";
    };
    return vervang(tekst, wissels.map(w => ({ ...w, door: typeof w.door === "string" ? w.door : erachter(w.door) }))).trim();
  };
  return { inhoud, vindplaatsen, begin, alsMarkdown };
}

/** De eerste zin van een antwoord zonder nadruk, met doorhalingen en wat AIMM bij een getal opmerkt. */
export const Zin = ({ delen, betekenis }: { delen: Zindeel[]; betekenis: Betekenis }) => <>{delen.map(({ tekst, link, weg }, i) => {
  // Een link kan uit meer stukken bestaan; de opmerking volgt op het laatste dat zichtbaar is.
  const bij = link && link !== delen[i + 1]?.link && toevoeging(link, betekenis, true);
  return <Fragment key={i}>{weg ? <del>{tekst}</del> : tekst}{bij && <Toevoeging>{bij}</Toevoeging>}</Fragment>;
})}</>;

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
  return [...wortel.querySelectorAll<HTMLElement>("[data-antwoord]")].reverse().flatMap(antwoord =>
    [...antwoord.querySelectorAll("p, li, tr, h1, h2, h3, h4, h5, h6, pre")].filter(blok => !blok.closest("[data-onderbouwing]") && !blok.querySelector(":is(p, li):not([data-onderbouwing] *)"))
      .flatMap(blok => knipZinnen(passagetekst(blok).replace(/^- /, "")).map(zin => ({ beurt: antwoord.dataset.antwoord!, passage: zin.trim() })))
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
