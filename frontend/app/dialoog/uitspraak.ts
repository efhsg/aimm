import type { ExtraProps } from "react-markdown";
import { isGeschat, waardetekst, type Cijfer } from "./cijfers";

/** Of een getal in een antwoord het vastgelegde cijfer toont waar het naar verwijst: waar elke verwijzing staat, wat er omheen staat
    en waarom zij niet te bevestigen is. Alleen hier staat die beslissing. */

type Element = NonNullable<ExtraProps["node"]>;
type Knoop = { type: string; value?: string; tagName?: string; properties?: Element["properties"]; children?: Knoop[] };
type Blok = { tekst: string };

/** Een verwijzing in een antwoord: van `begin` tot `eind` in de tekst van haar blok. In een tabel horen de `rij` en `kolom` erbij.
    `boven` is wat het blok inleidt, het dichtste eerst: een regel vóór een lijst of tabel en de laatste kop. */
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
const MUNTEN: Record<string, string> = { "€": "EUR", euro: "EUR", $: "USD", dollar: "USD", "£": "GBP", pond: "GBP", pence: "GBX", gbp: "GBP", keer: "keer", maal: "keer" };
const CODES = new Set([...Intl.supportedValuesOf("currency"), "GBX"]);
const MUNT = /(?<!\p{L})(?:GBp|[A-Z]{3}|eurocent|cent(?:en)?|pence|euro|dollar|pond|aandelen|keer|maal)(?!\p{L})|\p{Sc}/gu;
/** De eenheden in een tekst. Een onbekende munt of een cent is een andere eenheid, geen ontbrekende. */
const munten = (tekst: string): Vermelding[] => [...tekst.matchAll(MUNT)].flatMap(({ 0: m, index }) => /^[A-Z]{3}$/.test(m) && !CODES.has(m) ? []
  : [{ wat: m === "GBp" ? "GBX" : /cent/.test(m) ? "cent" : MUNTEN[m] ?? m, begin: index, eind: index + m.length }]);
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
  const erna = munten(rest).find(m => m.begin === 0), munt = erna ?? munten(ervoor).find(m => m.eind === ervoor.length && m.wat !== "aandelen");
  return {
    getal: Number(cijfers.replace(/[.\s]/g, "").replace(",", ".")), decimalen: cijfers.split(",")[1]?.length ?? 0,
    min: teken !== undefined && teken !== "+", circa: /[≈~]\s*[+\-−–]?\s*(?:[A-Z]{3}|\p{Sc})?\s*$/u.test(voor.slice(-6) + links),
    schaal, munt: munt?.wat, rest: erna ? rest.slice(erna.eind) : rest,
  };
}

/** Wat een tekst noemt: een begrip, jaar of munt, met zijn plek. */
type Vermelding = { wat: string; begin: number; eind: number };
/** Of vermeldingen bij een cijfer horen. Zonder uitsluitsel telt de ruimere omgeving. */
type Oordeel = (genoemd: string[], cijfer: Cijfer, tekst: string) => boolean | undefined;
type Omgeving = { vindplaatsen: Vindplaats[]; /** Het cijfer achter een link van deze beurt. */ cijferVan: (sleutel: string) => Cijfer | undefined;
  /** Alle begrippen uit de vastgelegde cijfers. */ begrippen: string[] };

const OPSOMMING = /^\s*(?:en|naar|tegen(?:over)?|versus|respectievelijk)\s*$/;
const BIJZIN = /;|,(?!\d)|\s[–—]\s|\n|[.!?](?=\s+[\p{Lu}"“(])/gu, ZIN = /\n|[.!?](?=\s+[\p{Lu}"“(])/gu;

/** Het deel van de tekst rond een getal, tot het eerste leesteken aan weerszijden. */
function rond({ blok: { tekst }, begin, eind }: Vindplaats, scheiding: RegExp) {
  const grenzen = [...tekst.matchAll(scheiding)];
  return { van: Math.max(0, ...grenzen.filter(g => g.index < begin).map(g => g.index + 1)), tot: Math.min(tekst.length, ...grenzen.filter(g => g.index >= eind).map(g => g.index)) };
}

/** Of de omgeving het cijfer tegenspreekt. Het dichtste deel dat iets noemt, beslist: bijzin, zin, tabel en wat erboven staat. Een eerdere zin
    in hetzelfde blok kan het cijfer alleen bevestigen. Een vermelding bij een ander gecontroleerd getal zegt niets over dit getal.
    `verbonden` herkent een opsomming; daar horen vermeldingen en getallen in dezelfde volgorde bij elkaar. */
function weerlegd(plek: Vindplaats, cijfer: Cijfer, noem: (tekst: string) => Vermelding[], oordeel: Oordeel, { vindplaatsen, cijferVan }: Omgeving, verbonden?: RegExp) {
  const { tekst } = plek.blok, buren = vindplaatsen.filter(v => v.blok === plek.blok);
  const afstand = (v: Vindplaats, m: Vermelding) => Math.max(v.begin - m.eind, m.begin - v.eind);
  const vanAnder = (m: Vermelding) => {
    const eigenaar = buren.reduce((a, b) => afstand(b, m) < afstand(a, m) ? b : a), ander = cijferVan(eigenaar.sleutel);
    return eigenaar !== plek && !!ander && oordeel([m.wat], ander, "") !== false;
  };
  const alle = noem(tekst);
  let open = false;
  const beslis = (deel: string, genoemd: Vermelding[], vrij = genoemd) => {
    if (!genoemd.length) return undefined;
    if (oordeel(genoemd.map(m => m.wat), cijfer, deel)) return true;
    if (!vrij.length) return undefined;
    const uitslag = oordeel(vrij.map(m => m.wat), cijfer, deel);
    open ||= uitslag === undefined;
    return uitslag;
  };
  for (const { van, tot } of [rond(plek, BIJZIN), rond(plek, ZIN)]) {
    const hier = alle.filter(m => m.begin >= van && m.eind <= tot), uitslag = beslis(tekst.slice(van, tot), hier, hier.filter(m => !vanAnder(m)));
    if (uitslag === undefined) continue;
    const getallen = buren.filter(v => v.begin >= van && v.eind <= tot);
    if (!uitslag || !verbonden || hier.length < 2 || getallen.length !== hier.length || !aaneen(hier, verbonden) || !aaneen(getallen, OPSOMMING)) return !uitslag;
    return oordeel([hier[getallen.indexOf(plek)]!.wat], cijfer, "") === false;
  }
  const eerder = rond(plek, ZIN).van, tabel = `${plek.rij} · ${plek.kolom}`;
  const inTabel = beslis(tabel, noem(tabel));
  if (inTabel !== undefined) return !inTabel;
  if (oordeel(alle.filter(m => m.eind <= eerder).map(m => m.wat), cijfer, tekst.slice(0, eerder))) return false;
  for (const deel of plek.boven) {
    const uitslag = beslis(deel, noem(deel));
    if (uitslag !== undefined) return !uitslag;
  }
  return open;

  function aaneen(delen: { begin: number; eind: number }[], tussen: RegExp) {
    return delen.every((d, i) => !i || tussen.test(tekst.slice(delen[i - 1]!.eind, d.begin)));
  }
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
  return andereEenheid(plek, cijfer, vast, zelf, omgeving) ?? andereStatus() ?? anderJaar(plek, cijfer, zelf.rest, omgeving) ?? anderBegrip(plek, cijfer, vast.munt === "aandelen" || zelf.munt === "keer", omgeving);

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

function andereEenheid(plek: Vindplaats, cijfer: Cijfer, vast: Getal, zelf: Getal, omgeving: Omgeving) {
  const { rij, kolom, boven } = plek, anders = `een andere eenheid; AIMM legde ${waardetekst(cijfer)} vast`;
  const schaalIn = (tekst: string) => tekst.split(/[\s()]+/).map(deel => SCHAAL.find(([vorm]) => vorm.test(deel))?.[1]).find(Boolean);
  // Een kaal bedrag krijgt zijn schaal uit de tabel. Wat AIMM zonder schaal vastlegde, kan daar niet in miljoenen staan.
  const uitTabel = vast.schaal ? [rij, kolom, ...boven].map(schaalIn).find(Boolean)
    : zelf.munt ? undefined : schaalIn([rij, kolom].find(t => munten(t).length || schaalIn(t)) ?? "");
  const schaal = zelf.schaal ?? uitTabel;
  if (schaal !== vast.schaal) return schaal ? anders : `de schaal ontbreekt; ${anders}`;
  if (/^per aandeel(?!\p{L})/iu.test(zelf.rest.trimStart()) && !/per aandeel/i.test(cijfer.begrip)) return anders;
  if (vast.schaal === "%") return undefined;
  if (zelf.munt) return zelf.munt !== vast.munt && (vast.munt || zelf.munt !== "keer") ? anders : undefined;
  if (!vast.munt) return undefined;
  const noem = (tekst: string) => munten(tekst).filter(m => m.wat !== "aandelen" && m.wat !== "keer");
  const oordeel: Oordeel = genoemd => genoemd.includes(vast.munt!);
  // De rij en de kolom gelden allebei.
  if ([rij, kolom].some(t => noem(t).length && !oordeel(noem(t).map(m => m.wat), cijfer, t))) return anders;
  return vast.munt !== "aandelen" && weerlegd(plek, cijfer, noem, (g, c, t) => c === cijfer ? oordeel(g, c, t) : g.includes(ontleed(waardetekst(c))?.munt ?? ""), omgeving) ? anders : undefined;
}

/** Elk jaartal, ook het tweede in 2022-25. */
const jaren = (tekst: string): Vermelding[] => [...tekst.matchAll(/(?<!\d)(?:19|20)\d{2}(?!\d)|(?<=(?<!\d)(?:19|20)\d{2}\s?[-–/]\s?)\d{2}(?![\d-])/g)]
  .map(({ 0: m, index }) => ({ wat: m.length === 2 ? `20${m}` : m, begin: index, eind: index + m.length }));
const TOT = String.raw`(?:[-–/]|naar|en|tot(?: en met)?|t\/m)`, REEKS = String.raw`(?:19|20)\d{2}(?:\s*${TOT}\s*(?:(?:19|20)\d{2}|\d{2}(?!\d)))?`;
const VOOR = new RegExp(`(${REEKS})\\s*:?\\s*\\(?$`), NA = new RegExp(`^\\s*\\(?(?:in |over |eind |van |tussen )?(${REEKS})(?!\\d)`), VERBONDEN = new RegExp(`^\\s*${TOT}\\s*$`);

/** Een cijfer over een periode heeft een begin- en eindjaar; één jaar noemt die periode alleen met "sinds" of "tot". */
function anderJaar(plek: Vindplaats, cijfer: Cijfer, rest: string, omgeving: Omgeving) {
  const eigenJaren = ({ begrip, jaar, tekst }: Cijfer) => {
    const periode = jaren(jaar).map(j => j.wat), reeks = periode.length > 1 && periode[0] !== periode.at(-1);
    // Een dividend of slotkoers heeft zelf een datum. De periode van de grafiek ernaast zegt daar niets over.
    const datum = [begrip, reeks ? tekst : ""].map(t => [...new Set(jaren(t).map(j => j.wat))]);
    const eigen = datum[0]!.length ? datum[0]! : datum[1]!.length === 1 ? datum[1]! : undefined;
    return eigen ? { jaren: eigen, reeks: false, los: jaar } : { jaren: periode, reeks, los: "" };
  };
  const oordeel: Oordeel = (genoemd, c, tekst) => {
    const { jaren: eigen, reeks } = eigenJaren(c);
    if (!eigen.length) return true;
    if (!reeks) return eigen.some(j => genoemd.includes(j));
    const [begin, eind] = [eigen[0]!, eigen.at(-1)!];
    if (genoemd.includes(begin) && genoemd.includes(eind)) return true;
    if (new Set(genoemd).size > 1 || !eigen.includes(genoemd[0]!)) return false;
    return new RegExp(`(?:(?:sinds|vanaf|ten opzichte van|t\\.o\\.v\\.|vergeleken met|dan in)\\s(?:\\p{L}+\\s)?${begin}|(?:tot(?: en met)?|t\\/m)\\s(?:\\p{L}+\\s)?${eind})`, "u").test(tekst) || undefined;
  };
  const { tekst } = plek.blok, { begrip, jaar } = cijfer, dekking = eigenJaren(cijfer);
  const schoon = (deel: string) => dekking.los ? deel.replaceAll(dekking.los, " ".repeat(dekking.los.length)) : deel;
  const direct = [VOOR.exec(schoon(tekst.slice(0, plek.begin)))?.[1], NA.exec(rest)?.[1]].flatMap(t => jaren(t ?? "").map(j => j.wat));
  // Een jaar of periode direct bij het getal gaat voor. Eén jaar zegt over een periode nog niets.
  const naast = direct.length > (dekking.reeks ? 1 : 0) ? oordeel(direct, cijfer, "") : undefined;
  if (naast ?? !weerlegd(plek, cijfer, t => jaren(schoon(t)), oordeel, omgeving, dekking.reeks ? undefined : VERBONDEN)) return undefined;
  return `de verwijzing gaat over ${jaar || begrip}, hier staat een ander jaar of een andere periode`;
}

/** Het begrip achter een cijfer, los van groei en datum. */
const kern = (begrip: string) => begrip.toLowerCase().replace(/^groei van (?:de |het )?/, "").replace(/^verwaterde /, "")
  .replace(/,? (?:\d{1,2} \p{L}+ )?(?:19|20)\d{2}(?!\d).*$/u, "");
/** Namen die in gewone zinnen iets anders betekenen. */
const GEWOON = new Set(["verschil", "gemiddelde", "koers"]);

/** Noemt de tekst alleen een ander begrip uit het pakket, dan hoort het getal daar niet. Wat het pakket niet kent, beoordeelt AIMM niet. */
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
    return [...namenHier.filter(m => !/^(winst|per aandeel)$/.test(m.wat) || /winst/.test(eigen)), ...over].sort((a, b) => a.begin - b.begin);
  };
  const hoort = (naam: string, van: string) => naam === "winst" ? /winst/.test(van) && !/per aandeel/.test(van) : van.includes(naam);
  const oordeel: Oordeel = (genoemd, c) => genoemd.some(n => hoort(n, kern(c.begrip)));
  return weerlegd(plek, cijfer, noem, oordeel, omgeving, /^\s*(?:en|tegenover|versus)(?:\s+(?:de|het))?\s*$/) ? `de verwijzing gaat over ${cijfer.begrip}, hier staat een ander begrip` : undefined;
}
