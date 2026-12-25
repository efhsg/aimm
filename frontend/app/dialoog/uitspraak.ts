import type { ExtraProps } from "react-markdown";
import { isGeschat, waardetekst, type Cijfer } from "./cijfers";

/** Of een getal in een antwoord het vastgelegde cijfer toont waar het naar verwijst: waar elke verwijzing staat, wat er omheen staat
    en waarom zij niet te bevestigen is. Alleen hier staat die beslissing. */

type Element = NonNullable<ExtraProps["node"]>;
type Knoop = { type: string; value?: string; tagName?: string; properties?: Element["properties"]; children?: Knoop[] };
type Blok = { tekst: string };

/** Een verwijzing in een antwoord, met haar plek in leesvolgorde en de tekst waarin zij staat. `kop` is de tekst van de kolom en de rij
    in een tabel. */
export type Vindplaats = { sleutel: string; getoond: string; voor: string; na: string; kop: string };

export const PLEK = "data-plek", PLEKKEN = "data-plekken";
const BLOKKEN = /^(p|li|td|th|h[1-6])$/;
/** Een kaart heeft alleen letters; een cijferverwijzing begint met het kenmerk van de cijfers van haar beurt. */
export const sleutelVan = (href: unknown) => /^aimm:([0-9a-f]{4}-\d+)$/.exec(String(href))?.[1];

/** Rehype-uitbreiding: nummert de verwijzingen in leesvolgorde en noemt bij elke alinea en tabel welke erin staan. */
export function verzamel(gevonden: Vindplaats[]) {
  return () => (boom: unknown) => {
    const afmaken: (() => void)[] = [];
    type Plaats = { blok: Blok; houder?: Knoop; koppen?: Blok[]; rij?: { kop?: Blok; kolom: number } };
    const loop = (knoop: Knoop, plaats: Plaats) => {
      const { tagName: naam, properties } = knoop;
      if (knoop.type === "text") plaats.blok.tekst += knoop.value;
      if (naam === "br") plaats.blok.tekst += "\n";
      let hier = plaats;
      if (naam === "table") hier = { ...plaats, houder: knoop, koppen: [] };
      if (naam === "tr") hier = { ...plaats, rij: { kolom: -1 } };
      if (naam && BLOKKEN.test(naam)) {
        hier = { ...hier, blok: { tekst: "" }, houder: hier.koppen ? hier.houder : knoop };
        if (hier.rij) {
          hier.rij.kolom++;
          if (naam === "th") hier.koppen![hier.rij.kolom] = hier.blok;
          else hier.rij.kop ??= hier.blok;
        }
      }
      const sleutel = naam === "a" ? sleutelVan(properties?.href) : undefined;
      const [begin, kolom] = [hier.blok.tekst.length, hier.rij?.kolom];
      knoop.children?.forEach(kind => loop(kind, hier));
      if (!sleutel) return;
      const { blok, houder, koppen, rij } = hier;
      const eind = blok.tekst.length, plek = gevonden.length;
      const vindplaats: Vindplaats = { sleutel, getoond: blok.tekst.slice(begin, eind), voor: blok.tekst.slice(0, begin), na: "", kop: "" };
      gevonden.push(vindplaats);
      properties![PLEK] = plek;
      if (houder) houder.properties = { ...houder.properties, [PLEKKEN]: [houder.properties?.[PLEKKEN], plek].filter(d => d !== undefined).join(" ") };
      // Wat volgt, is pas bekend als de hele boom is gelezen.
      afmaken.push(() => {
        vindplaats.na = blok.tekst.slice(eind);
        vindplaats.kop = kolom === undefined ? "" : [koppen?.[kolom]?.tekst, rij?.kop !== blok && rij?.kop?.tekst].filter(Boolean).join(" · ");
      });
    };
    loop(boom as Knoop, { blok: { tekst: "" } });
    afmaken.forEach(doe => doe());
  };
}

const JAAR = /\b(?:19|20)\d{2}\b/g;
const GETAL = /\d{1,3}(?:[.\s]\d{3})+(?!\d)(?:,\d+)?|\d+(?:,\d+)?/g;
const SCHAAL: [RegExp, string][] = [[/^(?:%|procent\b(?!punt))/i, "%"], [/^procentpunt(?:en)?\b/i, "procentpunt"], [/^(?:miljoen(?:en)?|mln|mio)\b\.?/i, "miljoen"],
  [/^(?:miljard|mld)\b\.?/i, "miljard"], [/^duizend\b/i, "duizend"]];
const MUNTEN = new Map(Object.entries({ "€": "EUR", euro: "EUR", $: "USD", dollar: "USD", "£": "GBP", pond: "GBP", aandelen: "aandelen" }));
const MUNT = /^(?:[A-Z]{3}\b|€|\$|£|(?:euro|dollar|pond|aandelen)\b)/;
const munt = (tekst?: string) => tekst && (MUNTEN.get(tekst) ?? tekst);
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
  const teken = /([+\-−–])\s*(?:[A-Z]{3}|[€$£])?\s*$/.exec(links)?.[1] ?? (links.trim() ? undefined : /(?:^|[\s(≈~])([+\-−–])(?:[A-Z]{3}|[€$£])?\s?$/.exec(voor)?.[1]);
  let rest = (tekst.slice(treffer.index + cijfers.length) + na).trimStart();
  const [vorm, schaal] = SCHAAL.find(([vorm]) => vorm.test(rest)) ?? [];
  if (vorm) rest = rest.replace(vorm, "").trimStart();
  const erna = MUNT.exec(rest)?.[0], ervoor = /(?:([A-Z]{3})|([€$£]))\s*$/.exec(links.trim() ? links : voor + links);
  return {
    getal: Number(cijfers.replace(/[.\s]/g, "").replace(",", ".")), decimalen: cijfers.split(",")[1]?.length ?? 0,
    min: teken !== undefined && teken !== "+", circa: /[≈~]\s*[+\-−–]?\s*(?:[A-Z]{3}|[€$£])?\s*$/.test(voor.slice(-6) + links),
    schaal, munt: munt(erna ?? ervoor?.[1] ?? ervoor?.[2]), rest: erna ? rest.slice(erna.length) : rest,
  };
}

/** Waarom dit getal het vastgelegde cijfer niet aantoonbaar toont, of niets als teken, getal, schaal, eenheid, status en jaar kloppen. */
export function afwijkendeWeergave({ getoond, voor, na, kop }: Vindplaats, cijfer: Cijfer) {
  const waarde = waardetekst(cijfer), vast = ontleed(waarde), zelf = ontleed(getoond, voor, na);
  const anders = `AIMM legde ${waarde} vast`;
  if (!vast || !zelf) return "hier staat niet precies één getal";
  // Een percentage staat op de kaart ook korter afgerond, zoals 3,8% bij 3,84%.
  const afgerond = vast.schaal === "%" && zelf.decimalen > 0 && zelf.decimalen < vast.decimalen
    && Math.abs(zelf.getal - vast.getal) <= 0.5 * 10 ** -zelf.decimalen + 1e-9;
  if (zelf.getal !== vast.getal && !afgerond || zelf.min !== vast.min) return anders;
  const zin = `${voor.split(/[.;!?]\s|\n/).at(-1)}${getoond}${na.split(/[.;!?](?:\s|$)|\n/)[0]}`;
  const omgeving = `${zin} ${kop}`;
  const kopschaal = kop.split(/[\s()]+/).map(deel => SCHAAL.find(([vorm]) => vorm.test(deel))?.[1]).find(Boolean);
  const schaal = zelf.schaal ?? (vast.schaal ? kopschaal : undefined);
  if (schaal !== vast.schaal) return schaal ? anders : `de schaal ontbreekt; ${anders}`;
  const eenheid = zelf.munt ?? munt(kop.split(/[\s(),]+/).find(deel => MUNTEN.has(deel) || deel === vast.munt));
  if (vast.schaal !== "%" && eenheid && vast.munt && eenheid !== vast.munt) return anders;
  if (isGeschat(cijfer) ? !SCHATTING.test(omgeving) : zelf.circa) return isGeschat(cijfer) ? "het is geschat, en dat staat er niet bij" : `${anders}, zonder schatting`;
  for (const vorm of Object.values(GRENZEN)) {
    if (vorm.test(waarde) && !vorm.test(omgeving)) return `het is een grens: ${waarde}`;
    if (!vorm.test(waarde) && vorm.test(getoond + voor.slice(-12))) return `${anders}, geen grens`;
  }
  return anderJaar(cijfer, zelf.rest, voor, zin, kop);
}

/** Noemt de zin of de tabel een ander jaar dan het cijfer, dan wijst het getal iets anders aan dan er staat. */
function anderJaar({ begrip, jaar }: Cijfer, rest: string, voor: string, zin: string, kop: string) {
  const jaren = (tekst: string) => [...new Set(tekst.match(JAAR) ?? [])];
  const datum = jaren(begrip).length > 0, eigen = jaren(datum ? begrip : jaar);
  // Noemt het begrip zelf zijn datum, zoals bij een dividend, dan zegt de periode van de grafiek ernaast daar niets over.
  if (datum && jaar) [voor, zin, kop] = [voor, zin, kop].map(t => t.replaceAll(jaar, "")) as [string, string, string];
  if (!eigen.length) return undefined;
  // Een jaar direct bij het getal gaat voor; dan de tabel en dan de zin.
  const naast = jaren([/((?:19|20)\d{2})\s*:?\s*\(?$/.exec(voor)?.[1], /^\s*\(?(?:in |over |eind |van )?((?:19|20)\d{2}(?:\s*[-–]\s*(?:19|20)\d{2})?)\b/.exec(rest)?.[1]].join(" "));
  const genoemd = [naast, jaren(kop), jaren(zin)].find(j => j.length) ?? [];
  const past = !genoemd.length || (eigen.length > 1 && genoemd.length > 1 ? [eigen[0]!, eigen.at(-1)!].every(j => genoemd.includes(j)) : genoemd.some(j => eigen.includes(j)));
  return past ? undefined : `de verwijzing gaat over ${jaar || eigen.join(" en ")}, hier staat ${genoemd.join(" en ")}`;
}
