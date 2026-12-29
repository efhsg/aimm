import type { ExtraProps } from "react-markdown";
import { passageVan } from "./verslagtekst";
import { isGeschat, waardenVan, waardetekst, type Cijfer } from "./cijfers";

/** Of een getal in een antwoord het vastgelegde cijfer toont waar het naar verwijst: waar elke verwijzing staat, wat er omheen staat
    en waarom zij niet te bevestigen is. Alleen hier staat die beslissing. */

type Element = NonNullable<ExtraProps["node"]>;
type Knoop = { type: string; value?: string; tagName?: string; properties?: Element["properties"]; children?: Knoop[] };
type Blok = { tekst: string };

/** Een cijferverwijzing in een antwoord, met haar `plek` onder alle verwijzingen: van `begin` tot `eind` in de tekst van haar blok. In een tabel horen de `rij` en `kolom` erbij.
    `boven` is wat het blok inleidt, het dichtste eerst: de hoek van een tabel, een regel vóór een lijst of tabel en de laatste kop. */
export type Vindplaats = { plek: number; sleutel: string; blok: Blok; begin: number; eind: number; rij: string; kolom: string; boven: string[] };

export const PLEK = "data-plek", PLEKKEN = "data-plekken";
const BLOKKEN = /^(p|li|td|th|h[1-6])$/;
/** Een kaart heeft alleen letters; een cijferverwijzing begint met het kenmerk van de cijfers van haar beurt. */
export const sleutelVan = (href: unknown) => /^aimm:([0-9a-f]{4}-\d+)$/.exec(String(href))?.[1];

/** Rehype-uitbreiding: nummert de verwijzingen in leesvolgorde en noemt bij elke alinea en tabel welke erin staan. */
export function verzamel(gevonden: Vindplaats[]) {
  return () => (boom: unknown) => {
    const afmaken: (() => void)[] = [];
    type Plaats = { blok: Blok; boven: Blok[]; houder?: Knoop; koppen?: Blok[]; rij?: { kop?: Blok; kolom: number } };
    let kop: Blok | undefined, vorige: Blok | undefined, aantal = 0;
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
      // Ook een kaart of passage krijgt een plek, want ook zo'n verwijzing kan mislukken.
      const plek = naam === "a" && String(properties?.href).startsWith("aimm:") ? aantal++ : undefined;
      if (plek !== undefined) {
        properties![PLEK] = plek;
        if (hier.houder) hier.houder.properties = { ...hier.houder.properties, [PLEKKEN]: [hier.houder.properties?.[PLEKKEN], plek].filter(d => d !== undefined).join(" ") };
      }
      // Het jaar en de pagina van een verslagverwijzing zeggen niets over een getal in dezelfde zin.
      if (naam === "a" && passageVan(String(properties?.href))) return;
      const [begin, kolom] = [hier.blok.tekst.length, hier.rij?.kolom];
      knoop.children?.forEach(kind => loop(kind, hier));
      if (!sleutel) return;
      const { blok, boven, koppen, rij } = hier;
      const vindplaats: Vindplaats = { plek: plek!, sleutel, blok, begin, eind: blok.tekst.length, rij: "", kolom: "",
        boven: [...boven, ...kop && kop !== blok ? [kop] : []].map(b => b.tekst) };
      gevonden.push(vindplaats);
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
const GRENZEN = { "≤": /≤|hoogstens|maximaal/i, "≥": /≥|minstens|minimaal/i };
const SCHATTING = /≈|~|\bcirca\b|\bca\.|\bongeveer\b|\brond\b|geschat|schatting/i;

const JAARTAL = /^(?:19|20)\d{2}$/;

/** Eén getal met wat er direct omheen staat. Zonder precies één getal in de tekst is er niets te vergelijken. */
function ontleed(tekst: string, voor = "", na = "") {
  // De maat "per 100" is geen tweede bedrag.
  tekst = tekst.replace(/\s+per 100\b/i, "");
  const alle = [...tekst.matchAll(GETAL)];
  // Een jaartal bij het getal is geen tweede bedrag.
  const getallen = alle.length > 1 ? alle.filter(([g]) => !JAARTAL.test(g)) : alle;
  const [treffer] = getallen;
  if (!treffer || getallen.length > 1) return undefined;
  const cijfers = treffer[0];
  const links = tekst.slice(0, treffer.index);
  const los = links.trim() ? null : /(?:^|[\s(≈~])([+\-−–])(\s?)(?:[A-Z]{3}|\p{Sc})?\s?$/u.exec(voor);
  // Een min met een spatie erna trekt af als er een bedrag vóór staat; anders is het het teken van dit getal.
  const teken = /([+\-−–])\s*(?:[A-Z]{3}|\p{Sc})?\s*$/u.exec(links)?.[1] ?? (los?.[2] && naBedrag(voor.slice(0, los.index + 1)) ? undefined : los?.[1]);
  let rest = (tekst.slice(treffer.index + cijfers.length) + na).trimStart();
  const [vorm, schaal] = SCHAAL.find(([vorm]) => vorm.test(rest)) ?? [];
  if (vorm) rest = rest.replace(vorm, "").trimStart();
  const ervoor = (links.trim() ? links : voor + links).trimEnd();
  const erna = munten(rest).find(m => m.begin === 0), munt = erna ?? munten(ervoor).find(m => m.eind === ervoor.length && m.wat !== "aandelen");
  return {
    getal: Number(cijfers.replace(/[.\s]/g, "").replace(",", ".")), decimalen: cijfers.split(",")[1]?.length ?? 0,
    min: teken !== undefined && teken !== "+", circa: /[≈~]\s*[+\-−–]?\s*(?:[A-Z]{3}|\p{Sc})?\s*$/u.test(voor.slice(-6) + links),
    schaal, munt: munt?.wat, rest: rest.slice(erna?.eind ?? 0),
  };
}

/** Wat er na een getal met zijn schaal en eenheid nog volgt. */
const naEenheid = (vanafGetal: string): string => (ontleed(vanafGetal)?.rest ?? vanafGetal).replace(/^\s*per aandeel(?!\p{L})/iu, "");
/** Of een regel eindigt op een bedrag, zelf tussen haakjes of met een toelichting erachter. Een jaartal is geen bedrag, ook niet met een bedrag
    als toelichting. */
function naBedrag(tekst: string): boolean {
  const regel = tekst.split("\n").at(-1)!, [, buiten = regel, binnen = ""] = /^(.*)\(([^()]*)\)\s+$/.exec(regel) ?? [];
  return [buiten, /(?<!\d)(?:19|20)\d{2}\s*$/.test(buiten) ? "" : binnen].some(deel => {
    const bedrag = [...deel.matchAll(LOS_GETAL)].filter(([g]) => !JAARTAL.test(g)).at(-1);
    return !!bedrag && !naEenheid(deel.slice(bedrag.index)).trim();
  });
}

/** Een stuk van een tekst. */
type Stuk = { begin: number; eind: number };
/** Wat een tekst noemt: een begrip, jaar of munt. */
type Vermelding = Stuk & { wat: string; /** De andere jaren van dezelfde periode. */ periode?: string[] };
type Omgeving = { vindplaatsen: Vindplaats[]; /** Het cijfer achter een link van deze beurt. */ cijferVan: (sleutel: string) => Cijfer | undefined;
  /** Alle begrippen uit de vastgelegde cijfers. */ begrippen: string[];
  /** De vastgelegde cijfers zelf, leeg als ze niet te lezen zijn. Alleen zij bewijzen wat AIMM niet kent. */ basis: Cijfer[] };
/** Hoe een begrip of periode in een tekst staat. */
type Lezing = {
  noem: (tekst: string) => Vermelding[];
  /** Of alle vermeldingen samen bij het cijfer passen. Zonder uitsluitsel telt de ruimere omgeving. */ past: (genoemd: Vermelding[]) => boolean | undefined;
  /** Of een begrip na het getal volgens het pakket niet bij dit getal kan horen. */ uitgesloten?: (m: Vermelding) => boolean;
  /** Of een jaar vóór het getal na het laatste vastgelegde jaar komt. */ komend?: (m: Vermelding) => boolean;
  /** Alle vermeldingen in de zin gelden samen, zoals bij de periode van een groei. */ heleZin?: boolean;
};

const ZIN = /[\n;]|[.!?](?=\s+[\p{Lu}"“(])/gu;
/** Andere getallen in de tekst; een dag of "per 100" telt niet. */
const LOS_GETAL = /(?<![\p{L}\d.,])(?<!per )\d+(?:[.,]\d+)*(?!\d|\s(?:jan|feb|maart|apr|mei|jun|jul|aug|sep|okt|nov|dec))/gu;

/** De zin rond een getal. */
function zinVan({ blok: { tekst }, begin, eind }: Vindplaats) {
  const grenzen = [...tekst.matchAll(ZIN)];
  return { van: Math.max(0, ...grenzen.filter(g => g.index < begin).map(g => g.index + 1)), tot: Math.min(tekst.length, ...grenzen.filter(g => g.index >= eind).map(g => g.index)) };
}
/** De getallen in een zin, ook die zonder verwijzing. */
function getallenIn(plek: Vindplaats, vindplaatsen: Vindplaats[], genoemd: Stuk[]): Stuk[] {
  const { tekst } = plek.blok, links = vindplaatsen.filter(v => v.blok === plek.blok);
  const los = [...tekst.matchAll(LOS_GETAL)].map(m => ({ begin: m.index, eind: m.index + m[0].length }))
    .filter(g => !JAARTAL.test(tekst.slice(g.begin, g.eind)) && ![...links, ...genoemd].some(d => g.begin < d.eind && d.begin < g.eind));
  return [...links, ...los].sort((a, b) => a.begin - b.begin);
}

/** Of de omgeving het cijfer tegenspreekt. AIMM leest geen zinnen: bij een getal hoort wat er sinds het vorige getal staat, anders wat er tot het
    volgende staat, en anders wat bij het vorige getal hoort. Dat moet allemaal passen. Alleen het pakket maakt daarop een uitzondering: een
    begrip erna dat het uitsluit telt niet, en na een jaar dat nog moet komen volstaat het eigen jaar direct naast het getal.
    Is er niets toe te wijzen, dan moet de hele zin passen. Pas zonder uitsluitsel in de zin tellen de tabel, een eerdere zin en wat erboven staat. */
function weerlegd(plek: Vindplaats, { noem, past, uitgesloten, komend, heleZin }: Lezing, vindplaatsen: Vindplaats[]) {
  const { tekst } = plek.blok, genoemd = noem(tekst), { van, tot } = zinVan(plek);
  const binnen = (d: Stuk) => d.begin >= van && d.eind <= tot, hier = genoemd.filter(binnen), getallen = getallenIn(plek, vindplaatsen, genoemd).filter(binnen);
  const koppen = [plek.rij, plek.kolom].map(noem).filter(m => m.length);
  if (koppen.some(m => past(m) === false)) return true;
  /** Direct naast dit getal, met hoogstens één woord ertussen. */
  const ernaast = (m: Vermelding) => m.begin < plek.begin ? /^\s+(?:\p{L}+\s+)?(?:[≈~]\s*)?$/u.test(tekst.slice(m.eind, plek.begin))
    : /^\s*\(?(?:\p{L}+\s+)?$/u.test(naEenheid(tekst.slice(plek.begin, m.begin)));
  let bij: Vermelding[] = [], vrij = hier, ervoor: Vermelding[] = [];
  if (!heleZin) for (const [i, g] of getallen.entries()) {
    // Na een dubbele punt of een sluitend haakje begint iets anders.
    const voor = vrij.filter(m => m.eind <= g.begin), na = vrij.filter(m => m.eind <= (getallen[i + 1]?.begin ?? tot) && !/^[^(]*[):]/.test(tekst.slice(g.eind, m.begin)));
    const nieuw = voor.length ? voor : g === plek ? na.filter(m => !uitgesloten?.(m) || ernaast(m)) : na;
    if (nieuw.length) bij = nieuw;
    vrij = vrij.filter(m => !nieuw.includes(m));
    if (g === plek) { ervoor = voor; break; }
  }
  // Een jaar na het getal telt hier alleen bij het laatste getal; anders kan het bij het volgende horen.
  if (komend && ervoor.some(komend) && ervoor.every(m => komend(m) || past([m]))
    && hier.some(m => !m.periode?.length && ernaast(m) && past([m]) && (m.begin < plek.begin || getallen.at(-1) === plek))) return false;
  const inZin = hier.length ? past(bij.length ? bij : hier) : undefined;
  if (inZin !== undefined) return !inZin;
  if (koppen.length && past(koppen.flat())) return false;
  // Een eerdere zin kan een open periode of begrip alleen bevestigen.
  const eerder = zinVan({ ...plek, begin: van - 1, eind: van - 1 }).van, daar = genoemd.filter(m => m.begin >= eerder && m.eind <= van);
  if (daar.length && past(daar)) return false;
  const boven = plek.boven.map(noem).filter(m => m.length).map(past).find(uitslag => uitslag !== undefined);
  return boven === undefined ? hier.length + koppen.length > 0 : !boven;
}

/** Waarom dit getal het vastgelegde cijfer niet aantoonbaar toont, of niets als getal, eenheid, status, jaar en begrip kloppen. */
export function afwijkendeWeergave(plek: Vindplaats, cijfer: Cijfer, omgeving: Omgeving) {
  const { blok: { tekst }, begin, eind, rij, kolom, boven } = plek;
  const getoond = tekst.slice(begin, eind), voor = tekst.slice(0, begin), na = tekst.slice(eind);
  const anders = `AIMM legde ${waardetekst(cijfer)} vast`;
  // Bij meer waarden onder één naam zegt het woord erachter welke het is, zoals "18,29 op winst 2024". Zonder dat hele stuk staat niet vast waar het getal bij hoort.
  const waarde = cijfer.waarden ? cijfer.waarden.find(w => tekst.startsWith(w, begin)) : waardetekst(cijfer);
  if (waarde === undefined) return anders;
  const vast = ontleed(waarde), zelf = ontleed(getoond, voor, na);
  if (!vast || !zelf) return "hier staat niet precies één getal";
  // Een percentage staat op de kaart ook korter afgerond, zoals 3,8% bij 3,84%.
  const afgerond = vast.schaal === "%" && zelf.decimalen > 0 && zelf.decimalen < vast.decimalen
    && Math.abs(zelf.getal - vast.getal) <= 0.5 * 10 ** -zelf.decimalen + 1e-9;
  if (zelf.getal !== vast.getal && !afgerond || zelf.min !== vast.min) return anders;
  return andereEenheid(plek, cijfer, vast, zelf) ?? andereStatus() ?? anderJaar(plek, cijfer, omgeving) ?? anderBegrip(plek, cijfer, vast.munt === "aandelen" || zelf.munt === "keer" || inBerekening(), omgeving);

  /** Een bedrag in een berekening, zoals 2.264 / 2,50, heeft zijn eigen betekenis; de zin gaat over de uitkomst. */
  function inBerekening() {
    return vast!.schaal !== "%" && (/\s[/−=×]\s(?:≈\s?)?(?:\p{Sc}|[A-Z]{3})?\s?$/u.test(voor) || /^(?:\s[A-Z]{3})?\s[/−=×]\s/.test(na));
  }

  function andereStatus() {
    const { van, tot } = zinVan(plek), status = [tekst.slice(van, tot), rij, kolom, ...boven].join(" ");
    if (isGeschat(cijfer) ? !SCHATTING.test(status) : zelf!.circa) return isGeschat(cijfer) ? "het is geschat, en dat staat er niet bij" : `${anders}, zonder schatting`;
    for (const vorm of Object.values(GRENZEN)) {
      if (vorm.test(waarde!) && !vorm.test(status)) return `het is een grens: ${waarde}`;
      if (!vorm.test(waarde!) && vorm.test(getoond + voor.slice(-12))) return `${anders}, geen grens`;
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
  if (!vast.munt || zelf.munt && vast.munt === "aandelen") return undefined;
  const eenheden = (deel: string) => munten(deel).filter(m => m.wat === "aandelen" ? vast.munt === "aandelen" : m.wat !== "keer");
  // Een eenheid die niet bij een ander bedrag staat, geldt voor de hele zin of inleiding. Een jaartal is geen bedrag.
  const { tekst } = plek.blok, { van, tot } = zinVan(plek);
  const inTekst = [tekst.slice(van, tot), ...boven].flatMap(deel => eenheden(deel).filter(m => !/^\s?[+−-]?\d/.test(deel.slice(m.eind))
    && !/(?<!(?<![\d.,])(?:19|20)\d{2})(?<=\d)(?:\s?(?:miljoen|miljard|mln|mld))?\s?$/.test(deel.slice(0, m.begin))));
  // De kop van een rij of kolom geldt helemaal, wat er ook naast de eenheid staat.
  const losse = [...inTekst, ...[rij, kolom].flatMap(eenheden)].map(m => m.wat);
  if (losse.some(wat => wat !== vast.munt)) return anders;
  return zelf.munt || losse.length ? undefined : `de eenheid ontbreekt of is onbekend; AIMM legde ${waardetekst(cijfer)} vast`;
}

/** Elk jaartal, ook het tweede in 2022-25. */
const jaren = (tekst: string): Vermelding[] => [...tekst.matchAll(/(?<!\d)(?:19|20)\d{2}(?!\d)|(?<=(?<!\d)(?:19|20)\d{2}\s?[-–/]\s?)\d{2}(?![\d-])/g)]
  .map(({ 0: m, index }) => ({ wat: m.length === 2 ? `20${m}` : m, begin: index, eind: index + m.length }));
/** Wat tussen de jaren van één periode of vergelijking staat. */
const PERIODE = /^\s*(?:[-–/→]|naar|en|tegen(?:over)?|tot(?: en met)?|t\/m)\s*$/;
/** Een cijfer over een periode heeft een begin- en eindjaar. Een los begin- of eindjaar geeft geen uitsluitsel. */
function anderJaar(plek: Vindplaats, cijfer: Cijfer, { vindplaatsen, cijferVan, basis }: Omgeving) {
  const { begrip, jaar, tekst } = cijfer;
  const periode = jaren(jaar).map(j => j.wat), reeks = periode.length > 1 && periode[0] !== periode.at(-1);
  // Een dividend of slotkoers heeft zelf een datum. De periode van de grafiek ernaast zegt daar niets over.
  const datum = [begrip, reeks ? tekst : ""].map(t => [...new Set(jaren(t).map(j => j.wat))]);
  const eigen = datum[0]!.length ? datum[0]! : datum[1]!.length === 1 ? datum[1]! : undefined;
  // Het jaar in zo'n waarde hoort bij haar en is al vergeleken.
  const terzijde = [...eigen ? [jaar] : [], ...cijfer.waarden ?? []];
  const noem = (deel: string) => jaren(terzijde.reduce((over, stuk) => over.replaceAll(stuk, " ".repeat(stuk.length)), deel)).map((m, i, alle) => ({
    ...m, periode: [alle[i - 1], alle[i + 1]].filter(d => d && PERIODE.test(deel.slice(Math.min(d.eind, m.eind), Math.max(d.begin, m.begin)))).map(d => d!.wat) }));
  const over = reeks && !eigen ? [periode[0]!, periode.at(-1)!] : undefined;
  const past = (genoemd: Vermelding[]) => {
    // Een jaarcijfer past bij zijn jaar of bij een periode die daarmee begint of eindigt.
    if (!over) return genoemd.every(m => [m.wat, ...m.periode ?? []].some(j => (eigen ?? periode).includes(j)));
    if (genoemd.some(m => !over.includes(m.wat))) return false;
    return over.every(j => genoemd.some(m => m.wat === j)) || undefined;
  };
  // Van een jaar na het laatste vastgelegde kan het bedrag niet zijn. Een eerder jaar kan buiten de gekozen periode vallen.
  const laatste = basis.filter(c => kern(c.begrip) === kern(begrip)).flatMap(c => jaren(`${c.begrip} ${c.jaar}`)).map(j => j.wat).sort().at(-1);
  const komend = (m: Vermelding) => laatste !== undefined && m.wat > laatste;
  // Delen jaarbedragen van één begrip een periode, dan staan ze in volgorde van tijd.
  const { van, tot } = zinVan(plek), inPeriode = noem(plek.blok.tekst).some(m => m.periode.length && m.begin >= van && m.eind <= tot);
  const jaarbedragen = vindplaatsen.filter(v => v.blok === plek.blok && v.begin >= van && v.eind <= tot).map(v => cijferVan(v.sleutel)).filter(c => c?.begrip === begrip).map(c => c!.jaar);
  const verwisseld = inPeriode && jaarbedragen.some((j, i) => i > 0 && j < jaarbedragen[i - 1]!);
  if (!(eigen ?? periode).length || !verwisseld && !weerlegd(plek, { noem, past, komend, heleZin: !!over }, vindplaatsen)) return undefined;
  return `de verwijzing gaat over ${jaar || begrip}, hier staat een ander jaar of een andere periode`;
}

/** Het begrip achter een cijfer, los van groei en datum. */
const kern = (begrip: string) => begrip.toLowerCase().replace(/^groei van (?:de |het )?/, "").replace(/^verwaterde /, "")
  .replace(/,? (?:\d{1,2} \p{L}+ )?(?:19|20)\d{2}(?!\d).*$/u, "");
/** Namen die in gewone zinnen iets anders betekenen. */
const GEWOON = new Set(["verschil", "gemiddelde", "koers"]);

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
  const past = (genoemd: Vermelding[]) => genoemd.every(m => hoort(m.wat, eigen));
  // Een begrip dat AIMM alleen in een andere maat kent, hoort niet bij dit getal, zoals aandelen naast een bedrag.
  const maat = (c: Cijfer) => {
    const { schaal, munt } = ontleed(waardenVan(c)[0]!) ?? {};
    return [schaal, munt && !/^(?:aandelen|keer)$/.test(munt) ? "geld" : munt].join(" ").trim();
  };
  const uitgesloten = (m: Vermelding) => {
    const maten = omgeving.basis.filter(c => kern(c.begrip) === m.wat).map(maat).filter(Boolean);
    return maten.length > 0 && !maten.includes(maat(cijfer));
  };
  return weerlegd(plek, { noem, past, uitgesloten }, omgeving.vindplaatsen) ? `de verwijzing gaat over ${cijfer.begrip}, hier staat een ander begrip` : undefined;
}
