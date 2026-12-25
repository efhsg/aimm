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
  : [{ wat: m === "GBp" ? "GBX" : MUNTEN.find(([vorm]) => vorm.test(m.toLowerCase()))?.[1] ?? m, begin: index, eind: index + m.length }]);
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

/** Een stuk van een tekst. */
type Stuk = { begin: number; eind: number };
/** Wat een tekst noemt: een begrip, jaar of munt. */
type Vermelding = Stuk & { wat: string };
type Omgeving = { vindplaatsen: Vindplaats[]; /** Het cijfer achter een link van deze beurt. */ cijferVan: (sleutel: string) => Cijfer | undefined;
  /** Alle begrippen uit de vastgelegde cijfers. */ begrippen: string[] };
/** Hoe een begrip of periode in een tekst staat. */
type Lezing = {
  noem: (tekst: string) => Vermelding[];
  /** Of vermeldingen bij een cijfer horen. Zonder uitsluitsel telt de ruimere omgeving. */ oordeel: (genoemd: string[], cijfer: Cijfer, tekst: string) => boolean | undefined;
  /** Wat tussen twee vermeldingen staat die samen gelden. */ samen: RegExp;
  /** Wat tussen een getal en een vermelding staat die er direct bij hoort. */ direct: RegExp;
  /** Alles rond het getal geldt samen, zoals het begin- en eindjaar van een groei. */ alles?: boolean;
  /** "Van x naar y" loopt van het vroegste naar het laatste. */ oplopend?: boolean;
};

const BIJZIN = /;|,(?!\d)|\s[–—]\s|\n|[.!?](?=\s+[\p{Lu}"“(])/gu, ZIN = /\n|[.!?](?=\s+[\p{Lu}"“(])/gu;
const OPSOMMING = /^\s*(?:en|naar|tegen(?:over)?|versus|respectievelijk)\s*$/;
/** Hierna volgt waarmee de zin vergelijkt, niet waar het getal over gaat. */
const VERGELEKEN = /(?:^|\s)(?:dan|naast|ondanks|zonder|tegen(?:over)?|versus|ten opzichte van|t\.o\.v\.|vergeleken met|boven|onder|door)\s+(?:in\s+)?(?:de\s+|het\s+)?$/i;
/** Andere getallen in de tekst; een dag of "per 100" telt niet. */
const LOS_GETAL = /(?<![\p{L}\d.,])(?<!per )\d+(?:[.,]\d+)*(?!\d|\s(?:jan|feb|maart|apr|mei|jun|jul|aug|sep|okt|nov|dec))/gu;

/** Het deel van de tekst rond een getal, tot het eerste leesteken aan weerszijden. */
function rond({ blok: { tekst }, begin, eind }: Vindplaats, scheiding: RegExp) {
  const grenzen = [...tekst.matchAll(scheiding)];
  return { van: Math.max(0, ...grenzen.filter(g => g.index < begin).map(g => g.index + 1)), tot: Math.min(tekst.length, ...grenzen.filter(g => g.index >= eind).map(g => g.index)) };
}

/** Of de omgeving het cijfer tegenspreekt. Elke vermelding hoort bij één getal: zij staat er direct achter, of is de laatste ervoor. Wat bij dit
    getal hoort, beslist, ook als het juiste begrip of jaar elders in de zin staat. Hoort er niets bij, dan telt de rest van de bijzin, de
    zin, de tabel en wat erboven staat. */
function weerlegd(plek: Vindplaats, cijfer: Cijfer, { noem, oordeel, samen, direct, alles, oplopend }: Lezing, { vindplaatsen, cijferVan }: Omgeving) {
  const { tekst } = plek.blok, links = vindplaatsen.filter(v => v.blok === plek.blok), genoemd = noem(tekst);
  const los = [...tekst.matchAll(LOS_GETAL)].map(m => ({ begin: m.index, eind: m.index + m[0].length }))
    .filter(g => !/^(?:19|20)\d{2}$/.test(tekst.slice(g.begin, g.eind)) && ![...links, ...genoemd].some(d => g.begin < d.eind && d.begin < g.eind));
  const getallen: (Stuk & { sleutel?: string })[] = [...links, ...los].sort((a, b) => a.begin - b.begin);
  const klopt = (g: Stuk & { sleutel?: string }, m: Vermelding[]) => {
    const c = g.sleutel ? cijferVan(g.sleutel) : undefined;
    return c && m.length ? oordeel(m.map(d => d.wat), c, "") : undefined;
  };
  const tussen = (a: Stuk, b: Stuk) => tekst.slice(a.eind, b.begin);
  const aaneen = (delen: Stuk[], vorm: RegExp) => delen.every((d, i) => !i || vorm.test(tussen(delen[i - 1]!, d)));
  /** De vermeldingen die samen gelden met die op plaats `i`. */
  const groep = (delen: Vermelding[], i: number) => {
    let [a, b] = [i, i];
    while (a > 0 && samen.test(tussen(delen[a - 1]!, delen[a]!))) a--;
    while (b < delen.length - 1 && samen.test(tussen(delen[b]!, delen[b + 1]!))) b++;
    return delen.slice(a, b + 1);
  };
  let open = false;

  for (const { van, tot } of [rond(plek, BIJZIN), rond(plek, ZIN)]) {
    const binnen = (d: Stuk) => d.begin >= van && d.eind <= tot;
    const hier = genoemd.filter(binnen), reeks = getallen.filter(binnen);
    if (!hier.length) continue;
    // "A en B groeiden met x en y": evenveel namen als getallen, dus in dezelfde volgorde.
    const vanNaar = oplopend && aaneen(reeks, /^\s*naar\s*$/);
    if (hier.length > 1 && hier.length === reeks.length && hier.at(-1)!.eind <= reeks[0]!.begin && aaneen(reeks, OPSOMMING)
      && (vanNaar || hier.every((m, i) => !i || samen.test(tussen(hier[i - 1]!, m)) || /\sdan (?:in |de |het )?$/.test(tussen(hier[i - 1]!, m))))) {
      const volgorde = vanNaar ? hier.toSorted((a, b) => a.wat.localeCompare(b.wat)) : hier;
      const bij = reeks.map(g => volgorde.findIndex(m => klopt(g, [m])));
      if (new Set(bij).size === hier.length && !bij.includes(-1)) return bij[reeks.indexOf(plek)] !== reeks.indexOf(plek);
    }
    const eigenaar = new Map<Vermelding, Stuk & { sleutel?: string }>();
    let bij: Vermelding[] = [];
    reeks.forEach((g, i) => {
      const vrij = hier.filter(m => !eigenaar.has(m));
      const voor = vrij.filter(m => m.eind <= g.begin && m.begin >= (reeks[i - 1]?.eind ?? van)), na = vrij.filter(m => m.begin >= g.eind && m.eind <= (reeks[i + 1]?.begin ?? tot)
        // Wat na een dubbele punt of na de haakjes om het getal volgt, hoort niet meer bij het getal.
        && !/^[^(]*[):]/.test(tussen(g, m)));
      const kies = () => {
        if (na[0] && direct.test(`${tussen(g, na[0])}|${tekst.slice(na[0].eind, na[0].eind + 1)}`)) {
          const erna = groep(na, 0);
          if (g !== plek || !alles || erna.length > 1) return erna;
        }
        if (g === plek && alles) {
          const paren = voor.map((_, n) => groep(voor, n)).filter(p => p.length > 1);
          return paren.at(-1) ?? [...voor, ...na];
        }
        if (voor.length) {
          const eigen = voor.findLastIndex(m => !VERGELEKEN.test(tekst.slice(van, m.begin)));
          return groep(voor, eigen < 0 ? voor.length - 1 : eigen);
        }
        return na.length ? groep(na, 0) : [];
      };
      const gekozen = kies();
      gekozen.forEach(m => eigenaar.set(m, g));
      if (g === plek) bij = gekozen;
    });
    const uitslag = bij.length ? oordeel(bij.map(m => m.wat), cijfer, tekst.slice(van, tot)) : undefined;
    if (uitslag !== undefined) return !uitslag;
    if (oordeel(hier.map(m => m.wat), cijfer, tekst.slice(van, tot))) return false;
    if (bij.length) open = true;
    // Wat aantoonbaar bij een ander gecontroleerd getal hoort, zegt niets over dit getal.
    else if (hier.some(m => !klopt(eigenaar.get(m) ?? m, [m]))) return true;
  }
  const lees = (delen: string[]) => delen.flatMap(noem).map(m => m.wat);
  // De rij en de kolom gelden allebei; een begin- en eindjaar mogen er verdeeld staan.
  const koppen = [plek.rij, plek.kolom].filter(t => noem(t).length).map(t => oordeel(lees([t]), cijfer, t));
  if (koppen.includes(false)) return true;
  if (koppen.includes(true) || koppen.length && oordeel(lees([plek.rij, plek.kolom]), cijfer, "")) return false;
  open ||= koppen.length > 0;
  // Een eerdere zin kan een open periode of begrip alleen bevestigen.
  const eerder = genoemd.filter(m => m.eind <= rond(plek, ZIN).van);
  if (eerder.length && oordeel(groep(eerder, eerder.length - 1).map(m => m.wat), cijfer, tekst.slice(0, plek.begin))) return false;
  for (const deel of plek.boven) {
    const uitslag = noem(deel).length ? oordeel(lees([deel]), cijfer, deel) : undefined;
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
  const koppen = [rij, kolom].map(noem).filter(m => m.length);
  if (!(zelf.munt && vast.munt === "aandelen") && koppen.some(m => !m.some(d => d.wat === vast.munt))) return anders;
  if (zelf.munt || koppen.length) return undefined;
  // Een kaal bedrag heeft de eenheid die erna komt, anders de laatste ervoor. Zonder leesbare eenheid blijft het open.
  const { tekst } = plek.blok;
  const [dichtst] = [...[BIJZIN, ZIN].map(scheiding => {
    const { van, tot } = rond(plek, scheiding), hier = noem(tekst).filter(m => m.begin >= van && m.eind <= tot);
    return hier.find(m => m.begin >= plek.eind) ?? hier.at(-1);
  }), ...boven.map(deel => noem(deel)[0])].filter(m => !!m);
  return !dichtst ? `de eenheid ontbreekt of is onbekend; AIMM legde ${waardetekst(cijfer)} vast` : dichtst.wat !== vast.munt ? anders : undefined;
}

/** Elk jaartal, ook het tweede in 2022-25. */
const jaren = (tekst: string): Vermelding[] => [...tekst.matchAll(/(?<!\d)(?:19|20)\d{2}(?!\d)|(?<=(?<!\d)(?:19|20)\d{2}\s?[-–/]\s?)\d{2}(?![\d-])/g)]
  .map(({ 0: m, index }) => ({ wat: m.length === 2 ? `20${m}` : m, begin: index, eind: index + m.length }));
const PERIODE = /^\s*(?:[-–/→]|naar|en|tot(?: en met)?|t\/m)\s*$/;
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
    if (!reeks) return eigen.some(j => genoemd.includes(j));
    const [begin, eind] = [eigen[0]!, eigen.at(-1)!];
    if (genoemd.includes(begin) && genoemd.includes(eind)) return true;
    if (new Set(genoemd).size > 1 || !eigen.includes(genoemd[0]!)) return false;
    return new RegExp(`(?:(?:sinds|vanaf|ten opzichte van|t\\.o\\.v\\.|vergeleken met|dan in)\\s(?:\\p{L}+\\s)?${begin}|(?:tot(?: en met)?|t\\/m)\\s(?:\\p{L}+\\s)?${eind})`, "u").test(tekst) || undefined;
  };
  const { begrip, jaar } = cijfer, { los, reeks } = eigenJaren(cijfer);
  const noem = (tekst: string) => jaren(los ? tekst.replaceAll(los, " ".repeat(los.length)) : tekst);
  if (!weerlegd(plek, cijfer, { noem, oordeel, samen: PERIODE, direct: BIJ_JAAR, alles: reeks, oplopend: true }, omgeving)) return undefined;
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
  const oordeel: Lezing["oordeel"] = (genoemd, c) => genoemd.some(n => hoort(n, kern(c.begrip)));
  return weerlegd(plek, cijfer, { noem, oordeel, samen: /^\s*(?:en|\/)?(?:\s*(?:de|het))?\s*$/, direct: BIJ_BEGRIP }, omgeving)
    ? `de verwijzing gaat over ${cijfer.begrip}, hier staat een ander begrip` : undefined;
}
