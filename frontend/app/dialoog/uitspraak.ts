import type { ExtraProps } from "react-markdown";
import { isGeschat, waardetekst, type Cijfer } from "./cijfers";

/** Of een getal in een antwoord het vastgelegde cijfer toont waar het naar verwijst: waar elke verwijzing staat, wat er omheen staat
    en waarom zij niet te bevestigen is. Alleen hier staat die beslissing. */

type Element = NonNullable<ExtraProps["node"]>;
type Knoop = { type: string; value?: string; tagName?: string; properties?: Element["properties"]; children?: Knoop[] };
type Blok = { tekst: string };

/** Een verwijzing in een antwoord: van `begin` tot `eind` in de tekst van haar blok. In een tabel horen de `rij` en `kolom` erbij.
    `boven` is wat het blok inleidt, het dichtste eerst: de hoek van een tabel, een regel vóór een lijst of tabel en de laatste kop. */
export type Vindplaats = { sleutel: string; blok: Blok; begin: number; eind: number; rij: string; kolom: string; boven: string[] };

export const PLEK = "data-plek", PLEKKEN = "data-plekken";
const BLOKKEN = /^(p|li|td|th|h[1-6])$/;
/** Een kaart heeft alleen letters; een cijferverwijzing begint met het kenmerk van de cijfers van haar beurt. */
export const sleutelVan = (href: unknown) => /^aimm:([0-9a-f]{4}-\d+)$/.exec(String(href))?.[1];

/** Rehype-uitbreiding: nummert de verwijzingen in leesvolgorde en noemt bij elke alinea en tabel welke erin staan. */
export function verzamel(gevonden: Vindplaats[]) {
  return () => (boom: unknown) => {
    const afmaken: (() => void)[] = [];
    type Plaats = { blok: Blok; boven: Blok[]; houder?: Knoop; koppen?: Blok[]; rij?: { kop?: Blok; kolom: number } };
    let kop: Blok | undefined, vorige: Blok | undefined;
    const loop = (knoop: Knoop, plaats: Plaats) => {
      const { tagName: naam, properties } = knoop;
      if (knoop.type === "text") plaats.blok.tekst += knoop.value;
      if (naam === "br") plaats.blok.tekst += "\n";
      let hier = plaats;
      if (naam && /^(ul|ol|table)$/.test(naam)) {
        // Een lijst in een punt hoort bij dat punt; anders leidt alleen een regel met een dubbele punt haar in.
        const inleiding = plaats.blok.tekst.trim() ? plaats.blok : vorige && /:\s*$/.test(vorige.tekst) ? vorige : undefined;
        hier = { ...plaats, boven: inleiding ? [inleiding, ...plaats.boven] : plaats.boven };
      }
      if (naam === "table") hier = { ...hier, houder: knoop, koppen: [] };
      if (naam === "tr") hier = { ...plaats, rij: { kolom: -1 } };
      if (naam && BLOKKEN.test(naam)) {
        hier = { ...hier, blok: { tekst: "" }, houder: hier.koppen ? hier.houder : knoop };
        if (hier.rij) {
          hier.rij.kolom++;
          if (naam === "th") hier.koppen![hier.rij.kolom] = hier.blok;
          else hier.rij.kop ??= hier.blok;
        }
        vorige = hier.blok;
        if (/^h/.test(naam)) kop = hier.blok;
      }
      const sleutel = naam === "a" ? sleutelVan(properties?.href) : undefined;
      const [begin, kolom] = [hier.blok.tekst.length, hier.rij?.kolom];
      knoop.children?.forEach(kind => loop(kind, hier));
      if (!sleutel) return;
      const { blok, boven, houder, koppen, rij } = hier, plek = gevonden.length;
      const vindplaats: Vindplaats = { sleutel, blok, begin, eind: blok.tekst.length, rij: "", kolom: "",
        boven: [...boven, ...kop && kop !== blok ? [kop] : []].map(b => b.tekst) };
      gevonden.push(vindplaats);
      properties![PLEK] = plek;
      if (houder) houder.properties = { ...houder.properties, [PLEKKEN]: [houder.properties?.[PLEKKEN], plek].filter(d => d !== undefined).join(" ") };
      // De kop van een rij kan zelf nog een verwijzing bevatten en is pas bekend als de hele boom is gelezen.
      if (kolom !== undefined) afmaken.push(() => {
        vindplaats.kolom = koppen?.[kolom]?.tekst ?? "";
        vindplaats.rij = rij?.kop && rij.kop !== blok ? rij.kop.tekst : "";
        if (koppen?.[0]?.tekst && kolom) vindplaats.boven.unshift(koppen[0].tekst);
      });
    };
    loop(boom as Knoop, { blok: { tekst: "" }, boven: [] });
    afmaken.forEach(doe => doe());
  };
}

const GETAL = /\d{1,3}(?:[.\s]\d{3})+(?!\d)(?:,\d+)?|\d+(?:,\d+)?/g;
const SCHAAL: [RegExp, string][] = [[/^(?:%|procent(?!\p{L}))/iu, "%"], [/^procentpunt(?:en)?(?!\p{L})/iu, "procentpunt"], [/^(?:‰|promille(?!\p{L}))/iu, "promille"],
  [/^(?:basispunt(?:en)?|bps?)(?!\p{L})/iu, "basispunt"], [/^(?:miljoen(?:en)?|mln|mio|mn)(?!\p{L})\.?/iu, "miljoen"],
  [/^(?:miljard(?:en)?|mld|mrd|bn)(?!\p{L})\.?/iu, "miljard"], [/^(?:duizend(?:en)?|k)(?!\p{L})/iu, "duizend"]];
const CODES = new Set([...Intl.supportedValuesOf("currency"), "GBX"]);
const MUNTEN: [RegExp, string][] = [[/cent|^ct$|¢/, "cent"], [/^(?:€|euro)/, "EUR"], [/^(?:\$|dollar)/, "USD"], [/^(?:£|pond)/, "GBP"], [/^pence$/, "GBX"], [/^(?:keer|maal)$/, "keer"], [/^aandelen$/, "aandelen"]];
const MUNT = /(?<!\p{L})(?:[A-Z]{3}|GBp|(?:[Ee]uro|[Dd]ollar)?-?[Cc]ent(?:en|s)?|ct|[Pp]ence|[Ee]uro(?:['’]?s)?|[Dd]ollars?|[Pp]ond(?:en)?|aandelen|keer|maal)(?!\p{L})|\p{Sc}/gu;
/** De eenheden in een tekst. */
const munten = (tekst: string): Vermelding[] => [...tekst.matchAll(MUNT)].flatMap(({ 0: m, index }) => /^[A-Z]{3}$/.test(m) && !CODES.has(m) ? []
  // Een onbekend deel, zoals in EUR-mille, maakt de hele eenheid onbekend.
  : /^-(?!cent|\p{Lu}{3}(?!\p{L}))\p{L}/iu.test(tekst.slice(index + m.length)) ? [{ wat: "onbekend", begin: index, eind: index + m.length }]
  : [{ wat: m === "GBp" ? "GBX" : MUNTEN.find(([vorm]) => vorm.test(m.toLowerCase()))?.[1] ?? m, begin: index, eind: index + m.length }]);
/** De munten die vanaf plaats `i` samen één eenheid vormen, zoals EUR-cent of "EUR, in centen". Een munt vlak voor een getal hoort daarbij. */
function eenheid(tekst: string, delen: Vermelding[], i: number) {
  const geheel = delen.slice(i, i + 1);
  for (const deel of delen.slice(i + 1)) {
    if (/^(?:keer|aandelen)$/.test(deel.wat) || /^\s?\d/.test(tekst.slice(deel.eind)) || !/^[^\p{L}\d.;:!?]*(?:in\s+)?$/u.test(tekst.slice(geheel.at(-1)!.eind, deel.begin))) break;
    geheel.push(deel);
  }
  return geheel;
}
const GRENZEN = { "≤": /≤|hoogstens|maximaal/i, "≥": /≥|minstens|minimaal/i };
const SCHATTING = /≈|~|\bcirca\b|\bca\.|\bongeveer\b|\brond\b|geschat|schatting/i;

/** Eén getal met wat er direct omheen staat. Zonder precies één getal in de tekst is er niets te vergelijken. */
function ontleed(tekst: string, voor = "", na = "") {
  // De maat "per 100" is geen tweede bedrag.
  tekst = tekst.replace(/\s+per 100\b/i, "");
  const alle = [...tekst.matchAll(GETAL)];
  // Een jaartal bij het getal is geen tweede bedrag.
  const getallen = alle.length > 1 ? alle.filter(([g]) => !/^(?:19|20)\d{2}$/.test(g)) : alle;
  const [treffer] = getallen;
  if (!treffer || getallen.length > 1) return undefined;
  const cijfers = treffer[0];
  const links = tekst.slice(0, treffer.index);
  // Een min met een spatie vóór de verwijzing is een gedachtestreep.
  const teken = /([+\-−–])\s*(?:[A-Z]{3}|\p{Sc})?\s*$/u.exec(links)?.[1] ?? (links.trim() ? undefined : /(?:^|[\s(≈~])([+\-−–])(?:[A-Z]{3}|\p{Sc})?\s?$/u.exec(voor)?.[1]);
  let rest = (tekst.slice(treffer.index + cijfers.length) + na).trimStart();
  const [vorm, schaal] = SCHAAL.find(([vorm]) => vorm.test(rest)) ?? [];
  if (vorm) rest = rest.replace(vorm, "").trimStart();
  const ervoor = (links.trim() ? links : voor + links).trimEnd();
  const volgend = munten(rest), erna = volgend[0]?.begin === 0 ? eenheid(rest, volgend, 0) : [];
  const eigen = [...munten(ervoor).filter(m => m.eind === ervoor.length && !/^(?:aandelen|keer)$/.test(m.wat)), ...erna].map(m => m.wat);
  return {
    getal: Number(cijfers.replace(/[.\s]/g, "").replace(",", ".")), decimalen: cijfers.split(",")[1]?.length ?? 0,
    min: teken !== undefined && teken !== "+", circa: /[≈~]\s*[+\-−–]?\s*(?:[A-Z]{3}|\p{Sc})?\s*$/u.test(voor.slice(-6) + links),
    schaal, munt: new Set(eigen).size > 1 ? "tegenstrijdig" : eigen[0], rest: rest.slice(erna.at(-1)?.eind ?? 0),
  };
}

/** Een stuk van een tekst. */
type Stuk = { begin: number; eind: number };
/** Wat een tekst noemt: een begrip, jaar of munt. */
type Vermelding = Stuk & { wat: string; /** De andere jaren van dezelfde periode. */ periode?: string[] };
type Omgeving = { vindplaatsen: Vindplaats[]; /** Het cijfer achter een link van deze beurt. */ cijferVan: (sleutel: string) => Cijfer | undefined;
  /** Alle begrippen uit de vastgelegde cijfers. */ begrippen: string[] };
/** Hoe een begrip of periode in een tekst staat. */
type Lezing = {
  noem: (tekst: string) => Vermelding[];
  /** Of alle vermeldingen samen bij een cijfer passen. Zonder uitsluitsel telt de ruimere omgeving. */ oordeel: (genoemd: Vermelding[], cijfer: Cijfer, tekst: string) => boolean | undefined;
  /** Wat tussen een getal en een vermelding staat die er direct bij hoort. */ direct: RegExp;
  /** Bij jaren: of een cijfer over een periode gaat. */ periode?: (cijfer: Cijfer) => boolean;
};

/** Wat tussen vermeldingen staat die samen na een getal horen. */
const SAMEN = /^\s*(?:[-–/→]|naar|en|tot(?: en met)?|t\/m)?(?:\s*(?:de|het))?\s*$/;
const BIJZIN = /;|,(?!\d)|\s[–—]\s|\n|[.!?](?=\s+[\p{Lu}"“(])/gu, ZIN = /\n|[.!?](?=\s+[\p{Lu}"“(])/gu;
/** Hierna volgt waarmee de zin vergelijkt, niet waar het getal over gaat. */
const VERGELEKEN = /(?:^|\s)(?:dan|naast|ondanks|zonder|tegen(?:over)?|versus|ten opzichte van|t\.o\.v\.|vergeleken met|boven|onder|door)\s+(?:in\s+)?(?:de\s+|het\s+)?$/i;
/** Andere getallen in de tekst; een dag of "per 100" telt niet. */
const LOS_GETAL = /(?<![\p{L}\d.,])(?<!per )\d+(?:[.,]\d+)*(?!\d|\s(?:jan|feb|maart|apr|mei|jun|jul|aug|sep|okt|nov|dec))/gu;

/** Het deel van de tekst rond een getal, tot het eerste leesteken aan weerszijden. */
function rond({ blok: { tekst }, begin, eind }: Vindplaats, scheiding: RegExp) {
  const grenzen = [...tekst.matchAll(scheiding)];
  return { van: Math.max(0, ...grenzen.filter(g => g.index < begin).map(g => g.index + 1)), tot: Math.min(tekst.length, ...grenzen.filter(g => g.index >= eind).map(g => g.index)) };
}

/** Of de omgeving het cijfer tegenspreekt. Alles wat bij het getal hoort, moet samen bij het cijfer passen: de vermeldingen tussen het vorige
    getal en dit getal, en anders wat erop volgt. Staan er evenveel vermeldingen als getallen op rij, dan geldt de volgorde. Is de zin
    niet eenduidig, dan blijft de verwijzing onbevestigd. Pas als de zin niets noemt, telt wat eromheen staat. */
function weerlegd(plek: Vindplaats, cijfer: Cijfer, { noem, oordeel, direct, periode }: Lezing, { vindplaatsen, cijferVan }: Omgeving) {
  const { tekst } = plek.blok, links = vindplaatsen.filter(v => v.blok === plek.blok), genoemd = noem(tekst);
  type Getal = Stuk & { sleutel?: string };
  const los = [...tekst.matchAll(LOS_GETAL)].map(m => ({ begin: m.index, eind: m.index + m[0].length }))
    .filter(g => !/^(?:19|20)\d{2}$/.test(tekst.slice(g.begin, g.eind)) && ![...links, ...genoemd].some(d => g.begin < d.eind && d.begin < g.eind));
  const getallen: Getal[] = [...links, ...los].sort((a, b) => a.begin - b.begin);
  const vast = (g: Getal) => g.sleutel ? cijferVan(g.sleutel) : undefined;
  const past = (g: Getal, m: Vermelding[]) => { const c = vast(g); return !!c && oordeel(m, c, "") === true; };
  const tussen = (a: Stuk, b: Stuk) => tekst.slice(a.eind, b.begin);
  /** Bedragen in een berekening, zoals "(2.264 / 2,50)", hebben niet hetzelfde onderwerp. */
  const inSom = !/%/.test(tekst.slice(plek.begin, plek.eind)) && (/\s[/−=×]\s(?:≈\s?)?(?:\p{Sc}|[A-Z]{3})?\s?$/u.test(tekst.slice(0, plek.begin)) || /^(?:\s[A-Z]{3})?\s[/−=×]\s/.test(tekst.slice(plek.eind)));
  const alleen = (m: Vermelding): Vermelding => ({ ...m, periode: undefined });
  const overPeriode = (g: Getal) => { const c = vast(g); return !!c && !!periode?.(c); };

  /** Wat in dit deel van de tekst bij het getal hoort, en bij het laatste getal ervoor waar iets bij hoort (`vorig`). */
  const toewijzing = ({ van, tot }: { van: number; tot: number }) => {
    const binnen = (d: Stuk) => d.begin >= van && d.eind <= tot, hier = genoemd.filter(binnen), reeks = getallen.filter(binnen);
    const bezet = new Set<Vermelding>();
    let vorig: { g: Getal; bij: Vermelding[] } | undefined;
    for (const [i, g] of reeks.entries()) {
      const vrij = hier.filter(m => !bezet.has(m)), volgende = reeks[i + 1];
      const voor = vrij.filter(m => m.eind <= g.begin);
      // Wat na een dubbele punt of na de haakjes om het getal volgt, hoort niet meer bij het getal.
      const na = vrij.filter(m => m.begin >= g.eind && m.eind <= (volgende?.begin ?? tot) && !/^[^(]*[):]/.test(tussen(g, m)));
      const erna = na.slice(0, na.findIndex((m, n) => na[n + 1] && !SAMEN.test(tussen(m, na[n + 1]!))) + 1 || na.length);
      const directErna = erna[0] && direct.test(`${tussen(g, erna[0])}|${tekst.slice(erna[0].eind, erna[0].eind + 1)}`) ? erna : [];
      // Getallen op rij, zonder vermelding ertussen. Een groei telt niet mee in een rij jaarbedragen.
      const eind = reeks.findIndex((d, n) => n > i && hier.some(m => m.begin >= reeks[n - 1]!.eind && m.eind <= d.begin));
      const rij = reeks.slice(i, eind < 0 ? undefined : eind).filter(d => !overPeriode(d));
      let bij: Vermelding[];
      if (overPeriode(g)) bij = [...voor, ...volgende && voor.length ? directErna : na];
      else if (directErna.length) bij = directErna;
      else if (voor.length > 1 && voor.length === rij.length && !voor.some(m => rij.every(d => past(d, [alleen(m)])))) {
        // "Van x naar y" loopt van het vroegste naar het laatste jaar.
        const volgorde = periode && rij.every((d, n) => !n || /^\s*naar\s*$/.test(tussen(rij[n - 1]!, d))) ? voor.toSorted((a, b) => a.wat.localeCompare(b.wat)) : voor;
        if (rij.includes(plek)) return { bij: [alleen(volgorde[rij.indexOf(plek)]!)], hier, opRij: true };
        bij = voor;
      } else if (voor.length) {
        // Een vergelijking telt niet als onderwerp, tenzij het getal er direct op volgt.
        const eigen = voor.filter((m, n) => !VERGELEKEN.test(tekst.slice(van, m.begin)) || !voor[n + 1] && !/[,:;(]/.test(tussen(m, g)));
        bij = eigen.length ? eigen : voor;
      } else bij = erna.filter(m => !VERGELEKEN.test(tekst.slice(van, m.begin)));
      bij.forEach(m => bezet.add(m));
      voor.forEach(m => bezet.add(m));
      if (g === plek) return { bij, hier, vorig };
      if (bij.length) vorig = { g, bij };
    }
    return { bij: [], hier };
  };

  const zin = rond(plek, ZIN), inZin = tekst.slice(zin.van, zin.tot);
  // De rij en de kolom gelden altijd; een begin- en eindjaar mogen er verdeeld staan.
  const koppen = [plek.rij, plek.kolom].filter(t => noem(t).length).map(t => oordeel(noem(t), cijfer, t));
  if (koppen.includes(false)) return true;
  // Een bijzin kan een eigen onderwerp hebben, maar de jaren in een zin gelden samen.
  const heel = toewijzing(zin), deel = periode ? heel : toewijzing(rond(plek, BIJZIN));
  const { bij, hier, vorig } = deel.bij.length && !heel.opRij ? deel : heel;
  const open = bij.length > 0 || koppen.length > 0;
  if (bij.length) {
    const uitslag = oordeel(bij, cijfer, inZin);
    if (uitslag !== undefined) return !uitslag;
  }
  if (hier.length && oordeel(hier, cijfer, inZin)) return false;
  if (!bij.length && vorig) {
    // Een begrip loopt door tot het volgende; een jaar bij een ander, kloppend getal zegt niets over dit getal.
    if (oordeel(vorig.bij, cijfer, "")) return false;
    if (!(periode || inSom) || !past(vorig.g, vorig.bij)) return true;
  }
  if (koppen.includes(true) || koppen.length && oordeel([plek.rij, plek.kolom].flatMap(noem), cijfer, "")) return false;
  // Een eerdere zin kan een open periode of begrip alleen bevestigen.
  const eerder = rond({ ...plek, begin: zin.van - 1, eind: zin.van - 1 }, ZIN), daar = genoemd.filter(m => m.begin >= eerder.van && m.eind <= zin.van);
  if (daar.length && oordeel(daar, cijfer, tekst.slice(eerder.van, zin.tot))) return false;
  for (const deel of plek.boven) {
    const uitslag = noem(deel).length ? oordeel(noem(deel), cijfer, deel) : undefined;
    if (uitslag !== undefined) return !uitslag;
  }
  return open;
}

/** Waarom dit getal het vastgelegde cijfer niet aantoonbaar toont, of niets als getal, eenheid, status, jaar en begrip kloppen. */
export function afwijkendeWeergave(plek: Vindplaats, cijfer: Cijfer, omgeving: Omgeving) {
  const { blok: { tekst }, begin, eind, rij, kolom, boven } = plek;
  const getoond = tekst.slice(begin, eind), voor = tekst.slice(0, begin), na = tekst.slice(eind);
  const waarde = waardetekst(cijfer), vast = ontleed(waarde), zelf = ontleed(getoond, voor, na);
  const anders = `AIMM legde ${waarde} vast`;
  if (!vast || !zelf) return "hier staat niet precies één getal";
  // Een percentage staat op de kaart ook korter afgerond, zoals 3,8% bij 3,84%.
  const afgerond = vast.schaal === "%" && zelf.decimalen > 0 && zelf.decimalen < vast.decimalen
    && Math.abs(zelf.getal - vast.getal) <= 0.5 * 10 ** -zelf.decimalen + 1e-9;
  if (zelf.getal !== vast.getal && !afgerond || zelf.min !== vast.min) return anders;
  return andereEenheid(plek, cijfer, vast, zelf) ?? andereStatus() ?? anderJaar(plek, cijfer, omgeving) ?? anderBegrip(plek, cijfer, vast.munt === "aandelen" || zelf.munt === "keer", omgeving);

  function andereStatus() {
    const { van, tot } = rond(plek, ZIN), status = [tekst.slice(van, tot), rij, kolom, ...boven].join(" ");
    if (isGeschat(cijfer) ? !SCHATTING.test(status) : zelf!.circa) return isGeschat(cijfer) ? "het is geschat, en dat staat er niet bij" : `${anders}, zonder schatting`;
    for (const vorm of Object.values(GRENZEN)) {
      if (vorm.test(waarde) && !vorm.test(status)) return `het is een grens: ${waarde}`;
      if (!vorm.test(waarde) && vorm.test(getoond + voor.slice(-12))) return `${anders}, geen grens`;
    }
  }
}

type Getal = NonNullable<ReturnType<typeof ontleed>>;

function andereEenheid(plek: Vindplaats, cijfer: Cijfer, vast: Getal, zelf: Getal) {
  const { rij, kolom, boven } = plek, anders = `een andere eenheid; AIMM legde ${waardetekst(cijfer)} vast`;
  const schaalIn = (tekst: string) => tekst.split(/[\s()]+/).map(deel => SCHAAL.find(([vorm]) => vorm.test(deel))?.[1]).find(Boolean);
  // Een kaal bedrag krijgt zijn schaal uit de tabel. Wat AIMM zonder schaal vastlegde, kan daar niet in miljoenen staan.
  const uitTabel = vast.schaal ? [rij, kolom, ...boven].map(schaalIn).find(Boolean)
    : zelf.munt ? undefined : schaalIn([rij, kolom].find(t => munten(t).length || schaalIn(t)) ?? "");
  const schaal = zelf.schaal ?? uitTabel;
  if (schaal !== vast.schaal) return schaal ? anders : `de schaal ontbreekt; ${anders}`;
  if (/^per aandeel(?!\p{L})/iu.test(zelf.rest.trimStart()) && !/per aandeel/i.test(cijfer.begrip)) return anders;
  if (vast.schaal === "%") return undefined;
  if (zelf.munt && zelf.munt !== vast.munt) return vast.munt || zelf.munt !== "keer" ? anders : undefined;
  if (!vast.munt) return undefined;
  const noem = (tekst: string) => munten(tekst).filter(m => m.wat !== "keer" && (m.wat !== "aandelen" || vast.munt === "aandelen"));
  // De rij en de kolom gelden allebei, ook als het bedrag zelf een munt noemt.
  const strijdig = (delen: Vermelding[]) => delen.some(d => d.wat !== vast.munt);
  const koppen = [rij, kolom].map(noem).filter(m => m.length);
  if (!(zelf.munt && vast.munt === "aandelen") && koppen.some(strijdig)) return anders;
  if (zelf.munt || koppen.length) return undefined;
  // Een kaal bedrag heeft de eenheid die erna komt, anders de laatste ervoor. Zonder leesbare eenheid blijft het open.
  const { tekst } = plek.blok;
  const [dichtst] = [...[BIJZIN, ZIN].map(scheiding => {
    const { van, tot } = rond(plek, scheiding), hier = noem(tekst).filter(m => m.begin >= van && m.eind <= tot);
    const erna = hier.findIndex(m => m.begin >= plek.eind);
    // De laatste eenheid ervoor kan uit meer delen bestaan.
    return erna < 0 ? hier.map((_, i) => eenheid(tekst, hier, i)).find(m => m.at(-1) === hier.at(-1)) ?? [] : eenheid(tekst, hier, erna);
  }), ...boven.map(noem)].filter(m => m.length);
  return !dichtst ? `de eenheid ontbreekt of is onbekend; AIMM legde ${waardetekst(cijfer)} vast` : strijdig(dichtst) ? anders : undefined;
}

/** Elk jaartal, ook het tweede in 2022-25. */
const jaren = (tekst: string): Vermelding[] => [...tekst.matchAll(/(?<!\d)(?:19|20)\d{2}(?!\d)|(?<=(?<!\d)(?:19|20)\d{2}\s?[-–/]\s?)\d{2}(?![\d-])/g)]
  .map(({ 0: m, index }) => ({ wat: m.length === 2 ? `20${m}` : m, begin: index, eind: index + m.length }));
/** Wat tussen de jaren van één periode of vergelijking staat. */
const PERIODE = /^\s*(?:[-–/→]|naar|en|tegen(?:over)?|tot(?: en met)?|t\/m)\s*$/;
/** "in 2025", "(2021–2025)" of "over 2025", direct na een getal en zijn eenheid. */
const BIJ_JAAR = /^(?:\s*(?:%|\p{Sc}|[A-Z]{3}|miljoen|miljard|euro|aandelen|per aandeel))*\s*\(?(?:(?:in|over|van|tussen|eind|sinds|vanaf)\s+)?(?:boekjaar\s+)?\|/u;

/** Een cijfer over een periode heeft een begin- en eindjaar; één jaar noemt die periode alleen met "sinds" of "tot". */
function anderJaar(plek: Vindplaats, cijfer: Cijfer, omgeving: Omgeving) {
  const eigenJaren = ({ begrip, jaar, tekst }: Cijfer) => {
    const periode = jaren(jaar).map(j => j.wat), reeks = periode.length > 1 && periode[0] !== periode.at(-1);
    // Een dividend of slotkoers heeft zelf een datum. De periode van de grafiek ernaast zegt daar niets over.
    const datum = [begrip, reeks ? tekst : ""].map(t => [...new Set(jaren(t).map(j => j.wat))]);
    const eigen = datum[0]!.length ? datum[0]! : datum[1]!.length === 1 ? datum[1]! : undefined;
    return eigen ? { jaren: eigen, reeks: false, los: jaar } : { jaren: periode, reeks, los: "" };
  };
  const oordeel: Lezing["oordeel"] = (genoemd, c, tekst) => {
    const { jaren: eigen, reeks } = eigenJaren(c);
    if (!eigen.length) return true;
    // Een jaarcijfer past bij zijn jaar of bij een periode die daarmee begint of eindigt.
    if (!reeks) return genoemd.every(m => [m.wat, ...m.periode ?? []].some(j => eigen.includes(j)));
    const [begin, eind] = [eigen[0]!, eigen.at(-1)!], jarenHier = new Set(genoemd.map(m => m.wat));
    // Elk ander jaar kan een ander begin of einde zijn, ook naast de volledige periode.
    if ([...jarenHier].some(j => j !== begin && j !== eind)) return false;
    if (jarenHier.size > 1) return true;
    return new RegExp(`(?:(?:sinds|vanaf|ten opzichte van|t\\.o\\.v\\.|vergeleken met|dan in)\\s(?:\\p{L}+\\s)?${begin}|(?:tot(?: en met)?|t\\/m)\\s(?:\\p{L}+\\s)?${eind})`, "u").test(tekst) || undefined;
  };
  const { begrip, jaar } = cijfer, { los } = eigenJaren(cijfer);
  const noem = (tekst: string) => jaren(los ? tekst.replaceAll(los, " ".repeat(los.length)) : tekst).map((m, i, alle) => ({
    ...m, periode: [alle[i - 1], alle[i + 1]].filter(d => d && PERIODE.test(tekst.slice(Math.min(d.eind, m.eind), Math.max(d.begin, m.begin)))).map(d => d!.wat) }));
  if (!weerlegd(plek, cijfer, { noem, oordeel, direct: BIJ_JAAR, periode: c => eigenJaren(c).reeks }, omgeving)) return undefined;
  return `de verwijzing gaat over ${jaar || begrip}, hier staat een ander jaar of een andere periode`;
}

/** Het begrip achter een cijfer, los van groei en datum. */
const kern = (begrip: string) => begrip.toLowerCase().replace(/^groei van (?:de |het )?/, "").replace(/^verwaterde /, "")
  .replace(/,? (?:\d{1,2} \p{L}+ )?(?:19|20)\d{2}(?!\d).*$/u, "");
/** Namen die in gewone zinnen iets anders betekenen. */
const GEWOON = new Set(["verschil", "gemiddelde", "koers"]);

/** "+0,8% voor de groepswinst" of "+0,8% (groepswinst)". */
const BIJ_BEGRIP = /^(?:\s*(?:%|\p{Sc}|[A-Z]{3}|miljoen|miljard|euro))*(?:\s+(?:voor|aan|van|naar|in|bij)\s+(?:de\s+|het\s+)?\||\s*\(\s*(?:de\s+)?\|\))/u;

/** Hoort bij het getal een ander begrip uit het pakket, dan klopt de uitspraak niet. Wat het pakket niet kent, beoordeelt AIMM niet. */
function anderBegrip(plek: Vindplaats, cijfer: Cijfer, eenheidZegtGenoeg: boolean, omgeving: Omgeving) {
  if (eenheidZegtGenoeg) return undefined;
  const eigen = kern(cijfer.begrip);
  const namen = [...new Set(omgeving.begrippen.map(kern))].filter(n => n === eigen || !GEWOON.has(n)).sort((a, b) => b.length - a.length);
  const vorm = (naam: string) => naam.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s*\/\s*/g, "\\s*\\/\\s*").replace(/[\s-]+/g, "[\\s-]+").replace(/^netto\[\\s-\]\+/, "(?:netto[\\s-]*)?").replace(/^winst\b/, "(?:verwaterde\\s+)?winst");
  const zoek = new RegExp(`(?<!\\p{L})(?:${[...namen.map(n => `(${vorm(n)})`), "(wpa|winst\\s*/\\s*aandeel)", "((?:netto)?winst)", "(per aandeel)"].join("|")})(?!\\p{L})`, "giu");
  const wat = [...namen, "winst per aandeel", "winst", "per aandeel"];
  // Een deel van de eigen naam volstaat, zoals inkoop bij Betaald voor inkoop.
  const delen = eigen.split(/[^\p{L}]+/u).filter(w => w.length > 4 && !/^(winst|aandeel)$/.test(w));
  const deel = delen.length ? new RegExp(`(?<!\\p{L})(?:${delen.join("|")})\\p{L}*`, "giu") : undefined;
  const noem = (tekst: string) => {
    const namenHier = [...tekst.matchAll(zoek)].map(m => ({ wat: wat[m.slice(1).findIndex(Boolean)]!, begin: m.index, eind: m.index + m[0].length }));
    const over = deel ? [...tekst.replace(zoek, m => " ".repeat(m.length)).matchAll(deel)].map(m => ({ wat: eigen, begin: m.index, eind: m.index + m[0].length })) : [];
    // "Winst" en "per aandeel" zijn geen eigen begrip; zij onderscheiden alleen winst van winst per aandeel.
    const los = (m?: Vermelding) => /^(winst|per aandeel)$/.test(m?.wat ?? "");
    return [...namenHier, ...over].sort((a, b) => a.begin - b.begin).filter(m => !los(m) || /winst/.test(eigen))
      // "Per aandeel groeide de winst" gaat over de winst per aandeel.
      .reduce<Vermelding[]>((delen, m) => {
        const vorige = delen.at(-1);
        return los(m) && vorige && los(vorige) && vorige.wat !== m.wat && !/[\d,;]/.test(tekst.slice(vorige.eind, m.begin))
          ? [...delen.slice(0, -1), { wat: "winst per aandeel", begin: vorige.begin, eind: m.eind }] : [...delen, m];
      }, []);
  };
  const hoort = (naam: string, van: string) => naam === "winst" ? /winst/.test(van) && !/per aandeel/.test(van) : van.includes(naam);
  const oordeel: Lezing["oordeel"] = (genoemd, c) => genoemd.every(m => hoort(m.wat, kern(c.begrip)));
  return weerlegd(plek, cijfer, { noem, oordeel, direct: BIJ_BEGRIP }, omgeving)
    ? `de verwijzing gaat over ${cijfer.begrip}, hier staat een ander begrip` : undefined;
}
