import type { Feit } from "../prijstabel";
import { opsomming } from "../verdienkracht/notatie";
import type { VereisteGroei } from "../vereistegroei";
import type { Jaar, Weerbaarjaar } from "../verdienkracht/model";

export const PADEN = { negatief: "Negatief", tegenvaller: "Bescheiden tegenvaller", basis: "Basis", positief: "Positief" } as const;
export type Pad = keyof typeof PADEN;
export const PADNAMEN = Object.entries(PADEN) as [Pad, string][];
export const OORDELEN = { goedkoop: "Goedkoop", fair: "Fair", duur: "Duur", onzeker: "Onzeker" } as const;

/** Per veld de naam, de eenheid, een korte uitleg en of er per jaar een getal mag staan. De analyse bewaakt bereik en volledigheid. */
export type Veld = { veld: string; naam: string; eenheid: "%" | "bedrag" | "aandelen" | "koers"; uitleg?: string; eenmaal?: true };
export const KERN: Veld[] = [
  { veld: "groei", naam: "Omzetgroei", eenheid: "%" },
  { veld: "marge", naam: "Operationele marge", eenheid: "%", uitleg: "na afschrijvingen en alle beloning" },
  { veld: "capex", naam: "Investeringen", eenheid: "%", uitleg: "van de omzet" },
  { veld: "eindmarge", naam: "Duurzame marge na de laatste jaren", eenheid: "%", uitleg: "leeg: de marge van het laatste jaar", eenmaal: true },
  { veld: "eindgroei", naam: "Duurzame groei van de winst", eenheid: "%", uitleg: "vanaf het jaar na het jaarpad", eenmaal: true },
  { veld: "rendement", naam: "Rendement op nieuw eigen vermogen", eenheid: "%", uitleg: "in de duurzame fase", eenmaal: true },
];
export const OVERIG: Veld[] = [
  { veld: "afschrijvingen", naam: "Afschrijvingen", eenheid: "%", uitleg: "van de omzet, inclusief gebruiksrechten" },
  { veld: "leases", naam: "Aflossing van leases", eenheid: "%", uitleg: "van de omzet, alleen de hoofdsom: de rente zit in de rentelast" },
  { veld: "werkkapitaal", naam: "Extra werkkapitaal", eenheid: "%", uitleg: "van de extra omzet" },
  { veld: "belasting", naam: "Belasting", eenheid: "%", uitleg: "van de winst voor belasting" },
  { veld: "schuldrente", naam: "Rente op schuld", eenheid: "%", uitleg: "leeg: risicovrije rente plus kredietopslag" },
  { veld: "cashrente", naam: "Rente op kas", eenheid: "%" },
  { veld: "buffer", naam: "Vereiste kasbuffer", eenheid: "bedrag" },
  { veld: "kasbehoefte", naam: "Grootste kasbehoefte binnen het jaar", eenheid: "bedrag", uitleg: "ten opzichte van de kas aan het begin; leeg: niet getoetst" },
  { veld: "eenmalig", naam: "Eenmalige kasuitgave", eenheid: "bedrag", uitleg: "zonder extra opbrengst of belastingvoordeel" },
  { veld: "nieuwe_schuld", naam: "Nieuwe schuld", eenheid: "bedrag", uitleg: "bovenop het doorrollen van bestaande schuld" },
  { veld: "aflossing", naam: "Aflossing van schuld", eenheid: "bedrag", uitleg: "die niet wordt doorgerold" },
  { veld: "beloning", naam: "Beloning in aandelen", eenheid: "%", uitleg: "van de omzet, zit al in de marge; telt terug in de kas" },
  { veld: "uitgegeven", naam: "Uitgegeven aandelen voor beloning", eenheid: "aandelen", uitleg: "nodig bij beloning in aandelen" },
  { veld: "emissie", naam: "Opbrengst van een emissie", eenheid: "bedrag" },
  { veld: "emissieprijs", naam: "Emissieprijs per aandeel", eenheid: "koers", uitleg: "in de rekenvaluta, nodig bij een emissie" },
  { veld: "inkoop", naam: "Inkoop van aandelen", eenheid: "bedrag" },
  { veld: "inkoopprijs", naam: "Inkoopprijs per aandeel", eenheid: "koers", uitleg: "in de rekenvaluta, alleen bij inkoop" },
];
/** Zichtbaar op nul in een nieuwe berekening: gebeurtenissen die er pas zijn als de belegger ze invult. */
const NUL = ["eenmalig", "nieuwe_schuld", "aflossing", "beloning", "uitgegeven", "emissie", "inkoop"];

export const KAPITAAL = {
  rente: ["Risicovrije rente", "%, tien jaar, in de rekenvaluta"], premie: ["Marktpremie", "%, vergoeding voor aandelenrisico"],
  beta: ["Sectorbèta zonder schuld", ""], verhouding: ["Schuld ÷ eigen vermogen", "%, op marktwaarde"],
  opslag: ["Kredietopslag", "procentpunt boven de risicovrije rente"], voordeel: ["Benutbaar belastingvoordeel op rente", "%"],
} as const;
export type Kapitaalveld = keyof typeof KAPITAAL;
export const START = { koers: "Toetskoers", koersdatum: "Koersdatum", wisselkoers: "Wisselkoers", wisseldatum: "Datum van de wisselkoers", aandelen: "Gewone aandelen", omzet: "Omzet", kas: "Kas", schuld: "Schuld, inclusief leases" } as const;
/** Een dag, geen getal. */
export const DAGVELDEN: readonly string[] = ["koersdatum", "wisseldatum"];
export const ONDERBOUWING = {
  waarneming: ["Waarneming", "Welk feit of patroon draagt dit pad, met bron en periode?"], mechanisme: ["Mechanisme", "Hoe werkt dat door in vraag, prijs, kosten en investeringen?"],
  bereik: ["Bereik", "Waarom niet hoger of lager?"], timing: ["Timing", "Vanaf wanneer en hoe lang?"], tegenbewijs: ["Tegenbewijs", "Wat spreekt dit pad tegen?"],
  toetsmoment: ["Toetsmoment", "Welk signaal laat zien of het klopt, en wanneer?"],
} as const;

export const VERKOOP = { vervolgwaarde: "Economische vervolgwaarde", verhouding: "Huidige waarderingsverhouding", eigen: "Eigen verkoopprijs" } as const;
/** Bij welke horizon en padversie de belegger een aanname onderbouwde. De analyse zegt of die nog gelden. */
export type Moment = { horizon: number; versie: string } | null;
export type Sleutel = Pad | "alle";
export type Verkoopprijs = { prijs: string; motivering: string; bij: Moment };
/** Elke keuze houdt haar eigen bedragen, onderbouwing en vastlegging, zodat wisselen of bevestigen geen andere keuze raakt. */
export type Verkoopaanname = { wijze: "" | keyof typeof VERKOOP; keuzes: Partial<Record<keyof typeof VERKOOP, Verkoopprijs>> };
export type Kredietvoorwaarde = { definitie: string; soort: "hoogstens" | "minstens"; grens: string; uitkomst: string; moment: string };
export type Kredietbewijs = { voorwaarden: Kredietvoorwaarde[]; motivering: string; bij: Moment };
export type Krediettoets = { stand: "" | "geen" | "getoetst"; keuzes: Partial<Record<"geen" | "getoetst", Kredietbewijs>> };
/** De persoonlijke keuzes. Een leeg pad volgt "alle"; een lege horizon of norm volgt de standaard. */
export type Persoonlijk = {
  horizon: string; koopnorm: string; houdnorm: string; houdnorm_uit: boolean; normmotivering: string;
  gewichten: { waarden: Record<Pad, string>; motivering: string; bij: Moment }; ontvangst: { motivering: string; bij: Moment };
  verkoop: Record<Sleutel, Verkoopaanname>; realisatie: string; peil: Record<Peilveld, string>; krediet: Record<Sleutel, Krediettoets>;
  positie: Positiekeuze;
};
/** Waarop een stresskeuze rust: ook de verkoop en de uitkeringen van toen, zoals de analyse ze gaf. */
export type Stressmoment = NonNullable<Moment> & { wijze: keyof typeof VERKOOP | null; verkoop: string | null; uitkeringen: string | null; grondslag: Record<string, (string | null)[]> };
/** Een lege grens volgt de standaard; een leeg belang wordt niet vergeleken. Elk pad houdt zijn eigen onderbouwing. */
export type Positiekeuze = { pad: "" | Pad; keuzes: Partial<Record<Pad, { motivering: string; bij: Stressmoment | null }>>; budget: string; concentratie: string; belang: string; normmotivering: string };
const PEIL = ["koers", "koersdatum", "wisselkoers", "wisseldatum"] as const;
type Peilveld = typeof PEIL[number];

type Bronaanname = Record<"waarde" | "bron" | "datum" | "motivering", string>;
/** De invoer zoals de belegger haar typt: Nederlandse getallen, en per jaar gescheiden door een puntkomma. */
export type Invoer = {
  naam: string; /** Leeg als zij bij een bewaarde berekening niet te lezen is. */ soort: "" | "rekenproef" | "eigen"; jaren: string; aanspraken: "" | "geen" | "wel"; vergelijkingsgroep: string;
  start: Record<keyof typeof START | "toelichting", string>; kapitaal: Record<Kapitaalveld, Bronaanname>;
  zoek: Record<"van" | "tot", string>; variant: Record<"schuld" | "verhouding", string>;
  paden: Record<Pad | "alle", Record<string, string>>; onderbouwing: Record<Pad, Record<keyof typeof ONDERBOUWING, string>>;
  oordeel: { label: "" | keyof typeof OORDELEN; voorkeur: "" | Pad; motivering: string; alternatief: "" | Pad; tegenargument: string; omslag: string; bij: string | null };
  persoonlijk: Persoonlijk;
};

export type Grondslag = { tekst: string; bewijs: string };
/** Eén boekjaar in de vorm van Verdienkracht, met rente, kas en schuld van Weerbaarheid. */
export type Basisjaar = Jaar & { weerbaarheid: Partial<Pick<Weerbaarjaar, "eind" | "valuta" | "rente" | "kas" | "totaal" | "dekking" | "verslag" | "per_onderdeel">>;
  /** Wat het leasebedrag voor de aflossing betekent, en de winst die niet voor de gewone aandeelhouders is. */ leasebetekenis?: string | null; winst_anderen?: string | null };
export type Basis = {
  notering: { code: string; isin: string }; koersvaluta: string; rekenvaluta: string; ongeschikt: string | null; jaarcijfers: string; jaren: Basisjaar[];
  /** Voor welke jaren kas of financiële verplichtingen een grens zijn, en waarom. */ balansregels?: string[];
  koers: { waarde?: string; datum?: string; opgehaald_op?: string; wisselkoers?: string; wisselreden?: string; reden?: string };
  aandelen: { waarde?: string; bron?: string; peildatum?: string | null; feit?: Feit | null; reden?: string };
  rente: VereisteGroei["rente"]; start: Partial<Record<keyof typeof START, string | null>>;
};
export type Padjaar = { jaar: number } & Record<"omzet" | "groei" | "marge" | "resultaat" | "rente" | "cashrente" | "belasting" | "winst" | "afschrijvingen" | "beloning"
  | "werkkapitaal" | "capex" | "leases" | "nieuwe_schuld" | "aflossing" | "herinvestering" | "eenmalig" | "kasstroom" | "emissie" | "inkoop" | "buffer", string>
  & Partial<Record<"kas_voor_uitkering" | "uitkering" | "kas" | "ruimte" | "schuld" | "aandelen" | "per_aandeel" | "contant", string>>
  & { herinvestering_deel: string | null; tussentijds: string | null };
export type Eindfase = Record<"marge" | "resultaat" | "rente" | "belasting" | "winst" | "aanvulling", string> & Record<"groei" | "rendement", string | null> & { dekking?: "gedekt" | "tekort" | "open" }
  & Partial<Record<"herinvestering_deel" | "winst_volgend" | "herinvestering" | "uitkering_volgend" | "eindwaarde" | "aanvulling_contant" | "per_aandeel" | "contant" | "deel", string>>;
export type Financiering = { jaar: number; moment: "start" | "eind" | "binnen"; kas: string; buffer: string | null; ruimte: string | null; stand: "tekort" | "buffertekort" | "open" | "voldoet"; getoetst_tot: number; tussentijds_open: number[];
  /** Na een onvolledig jaar zijn kas en ruimte een bovengrens: het tekort is minstens zo groot. */ hoogstens?: boolean;
  /** Momenten waarop het tekort vaststaat en het bedrag alleen een ondergrens is. */ begrensd?: Pick<Financiering, "jaar" | "moment">[] };
export type Plaats = "boven" | "onder" | "gelijk";
/** `ontbreekt` en `fout`: invoer die nog nodig is. `reden`: wat er met de bekende invoer niet kan. */
export type Paduitkomst = { waarde?: string; reden?: string; ontbreekt?: string[]; fout?: string[]; jaren?: Padjaar[]; financiering?: Financiering; eindfase?: Eindfase;
  uitkeringen_contant?: string; plaats?: Plaats; bij_kapitaalkosten?: { waarde?: string; reden?: string }; in_koersvaluta?: string; tegenover_koers?: string };
type Kapitaalkosten = { rente: string | null; beta?: string; eigen?: string; schuld?: string; ontbreekt?: string[]; fout?: string[] };
export type Vereist = { stand: "gevonden" | "open" | "geen" | "meerdere" | "onbruikbaar"; van: string | null; tot: string | null; reden?: string; marge?: string; marges?: string[];
  pad?: Paduitkomst; historie?: { jaar: number; marge: string; plaats: Plaats }[] };
/** Een grens per aandeel in de rekenvaluta en, bij een andere beursvaluta, omgerekend. */
export type Grens = { waarde: string; in_koersvaluta: string | null; afstand: string | null };
type Norm = "koop" | "houd";
/** `haalt`: welke norm de koers haalt, onafgerond. */
export type Weging = { verkoop?: string | null; rendement?: string | null; koopgrens?: Grens; houdgrens?: Grens; haalt?: Norm | "geen";
  /** Rust op een pad waarvan de financiering of het krediet nog niet volledig is getoetst. */ voorwaardelijk?: boolean };
export type Reden = { paden: Pad[]; tekst: string };
export type Zone = "KOPEN" | "HOUDEN" | "VERKOPEN" | "voorwaardelijk" | "onbekend" | "geblokkeerd" | "niet van toepassing";
export type Persoonlijkpad = { gewicht: string | null; ontvangsten: string[] | null; verkoop: string | null; wijze: keyof typeof VERKOOP | null; sleutel: Sleutel; vervolgwaarde: string | null;
  bij_verhouding: string | null; verkoopverhouding?: string | null; modelprijs?: string; bijdrage?: string | null; geblokkeerd: boolean;
  krediet: { stand: "onbekend" | "schending" | "voldoet"; reden?: string; sleutel?: Sleutel; voorwaarden?: (Record<"definitie" | "grens" | "uitkomst" | "moment" | "ruimte", string> & { soort: Kredietvoorwaarde["soort"] })[] } };
/** Zonder bruikbare horizon zijn er alleen `versies`, `normen` en `redenen`. */
export type Prijsgrenzen = Weging & {
  versies: Record<Sleutel, string>; stand: "open" | "geblokkeerd" | "voorwaardelijk" | "bruikbaar"; redenen: Reden[];
  normen: { koop: string; houd: string | null; standaard: Record<Norm, string>; wijkt_af: boolean; reden?: string };
  horizon?: number; voorbehouden?: Reden[]; paden?: Record<Pad, Persoonlijkpad>; uitkeringen?: string[] | null; rendementreden?: string | null; zone?: Zone;
  /** Contante waarde per jaar en als laatste die van de verkoop. */ opbouw?: Partial<Record<Norm, string[]>>;
  verhouding?: { koers: string | null; datum: string | null; koers_rekenvaluta?: string; aandelen?: string; overtollig?: string; kasstroom?: string; waarde?: string; reden?: string };
  standaard?: Weging & { zone: Zone }; varianten?: (Weging & { soort: "realisatie" | "vervolgwaarde" | "verhouding"; deel?: string })[];
  vereist?: Partial<Record<"koop" | "quitte", { norm: string; verkoop: string; nodig: boolean; verhouding?: string; verhouding_paden?: Pad[]; tegenover: string | null }>>;
  herzien?: { deel: "gewichten" | "ontvangst" | "verkoop" | "krediet"; sleutel: Sleutel | null; door: "horizon" | "pad" | "wijziging" }[];
  onderbouwing?: { deel: "gewichten" | "ontvangst" | "verkoop" | "normen"; sleutel: Sleutel | null }[];
};
type Positienorm = "budget" | "concentratie";
/** Percentages van de portefeuille. Wat niet vaststaat, ontbreekt of is null; `redenen` zegt waarom. */
export type Positie = {
  pad: Pad | null; stand: "open" | "geblokkeerd" | "voorwaardelijk" | "bruikbaar"; redenen: string[]; voorbehouden?: string[]; fout: Partial<Record<Positienorm | "belang", string>>;
  normen: Record<Positienorm, string | null> & { standaard: Record<Positienorm, string>; wijkt_af: boolean }; normmotivering: string; belang: string | null; boven_concentratie: string | null;
  /** Per pad de grondslag die een stresskeuze van nu vastlegt. */ momenten: Partial<Record<Pad, Stressmoment>>;
  veranderd?: { wat: "horizon" | "pad" | "verkoop"; toen: Stressmoment; nu: Stressmoment; /** Alleen bij het pad. */ aannames?: { veld: string; toen: (string | null)[]; nu: (string | null)[] }[] }[]; te_bevestigen?: boolean;
  onderbouwing?: { pad_mist: string[]; verkoop: string; verkoop_verouderd: boolean };
  horizon?: number; ontvangsten?: string[] | null; verkoop?: string | null; wijze?: keyof typeof VERKOOP | null; koers?: string | null; totaal?: string; verlies?: string; verliesdeel?: string;
  verliesgrens?: string | null; maximum?: string | null; bindend?: Positienorm[]; ruimte?: string; plaats?: Plaats; portefeuilleverlies?: string; boven_budget?: string | null; standaardmaximum?: string;
};
export type Uitkomst = {
  persoonlijk: Prijsgrenzen; positie: Positie;
  rekenversie: number; kenmerk: string; kapitaal: Kapitaalkosten; paden: Record<Pad, Paduitkomst>; vereist: Vereist;
  /** Per pad elke aanname zoals zij geldt, ook die van alle paden. Eén waarde geldt voor elk jaar. */ aannames: Record<Pad, Record<string, (string | null)[]>>;
  variant: { kapitaal: Kapitaalkosten; pad: Paduitkomst; vereist: Vereist } | null; koers: { waarde?: string; genoteerd?: string; datum?: string; reden?: string }; schuld_op_beurswaarde: string | null;
  oordeel: { stand: "geen" | "open" | "geldig" | "te bevestigen"; redenen?: string[];
    /** De paden die anders tegenover de koers liggen dan de voorkeur, en de paden zonder waarde. */ omslag?: { keert: Pad[]; zonder: Pad[] } };
};

/** Een getal met exponent, zoals 1E-8, met al zijn cijfers uitgeschreven. Andere tekst blijft zoals zij is. */
function voluit(waarde: string) {
  const [, min, heel, deel, macht] = /^(-?)(\d+)\.?(\d*)E([-+]?\d+)$/i.exec(waarde) ?? [];
  if (!heel) return waarde;
  const cijfers = heel + deel, komma = heel.length + Number(macht);
  return komma > 0 ? `${min}${cijfers.slice(0, komma).padEnd(komma, "0").replace(/^0+(?=\d)/, "")}.${cijfers.slice(komma)}` : `${min}0.${"0".repeat(-komma)}${cijfers}`;
}

/** Een getal zoals het in een veld staat: komma voor decimalen, punten tussen duizendtallen. */
export function naarVeld(getal?: string | null) {
  if (getal == null) return "";
  const waarde = voluit(getal);
  const [heel, rest] = waarde.replace("-", "").split(".") as [string, string?];
  return `${waarde.startsWith("-") ? "-" : ""}${heel.replace(/\B(?=(\d{3})+$)/g, ".")}${rest ? `,${rest}` : ""}`;
}

/** Het getal uit een veld, null als het leeg is en undefined als het niet eenduidig te lezen is. */
export function uitVeld(tekst: string): string | null | undefined {
  const t = tekst.trim().replace(/^\u2212/, "-");
  if (!t) return null;
  // Een punt telt alleen als scheiding tussen duizendtallen: 3.8 kan ook 38 of 3,8 betekenen.
  return /^-?(\d{1,15}|\d{1,3}(\.\d{3})+)(,\d{1,20})?$/.test(t) ? t.replaceAll(".", "").replace(",", ".") : undefined;
}
export const reeksUitVeld = (tekst: string) => tekst.trim() ? tekst.split(";").map(uitVeld) : [];

const leeg = <K extends string>(velden: Record<K, unknown>) => Object.fromEntries(Object.keys(velden).map(k => [k, ""])) as Record<K, string>;
const perPad = <T,>(maak: () => T) => Object.fromEntries(PADNAMEN.map(([pad]) => [pad, maak()])) as Record<Pad, T>;

const SLEUTELS: Sleutel[] = ["alle", ...PADNAMEN.map(([pad]) => pad)];
const perSleutel = <T,>(maak: (s: Sleutel) => T) => Object.fromEntries(SLEUTELS.map(s => [s, maak(s)])) as Record<Sleutel, T>;
const perKeuze = <T, U>(keuzes: Partial<Record<string, T>>, maak: (k: T) => U) => Object.fromEntries(Object.entries(keuzes).map(([naam, k]) => [naam, maak(k!)]));
/** De toetskoers als vaste peilkoers voor de waarderingsverhouding. */
export const peilUit = (start: Invoer["start"]) => Object.fromEntries(PEIL.map(k => [k, start[k]])) as Persoonlijk["peil"];
/** AIMM kiest geen stresspad, ook niet bij een oudere berekening. */
const NIEUWE_POSITIE: Positiekeuze = { pad: "", keuzes: {}, budget: "", concentratie: "", belang: "", normmotivering: "" };
/** Geen verzonnen gewichten, verkoop of krediettoets. De realisatie is alleen een vergelijking. */
const nieuwPersoonlijk = (start: Invoer["start"]): Persoonlijk => ({
  horizon: "", koopnorm: "", houdnorm: "", houdnorm_uit: false, normmotivering: "", gewichten: { waarden: leeg(PADEN), motivering: "", bij: null }, ontvangst: { motivering: "", bij: null },
  verkoop: perSleutel(() => ({ wijze: "", keuzes: {} })), realisatie: "90", peil: peilUit(start), krediet: perSleutel(() => ({ stand: "", keuzes: {} })), positie: NIEUWE_POSITIE,
});

/** Een nieuwe berekening: bekende cijfers staan ingevuld, aannames zijn leeg. */
export function nieuw(b: Basis): Invoer {
  const start = { ...leeg(START), toelichting: "", ...uitBasis(b) };
  return {
    naam: "", soort: "rekenproef", jaren: "5", aanspraken: "", vergelijkingsgroep: "", start, persoonlijk: nieuwPersoonlijk(start),
    kapitaal: { ...Object.fromEntries(Object.keys(KAPITAAL).map(k => [k, { waarde: "", bron: "", datum: "", motivering: "" }])) as Invoer["kapitaal"], rente: renteUit(b) },
    zoek: { van: "0", tot: "100" }, variant: { schuld: "", verhouding: "" },
    paden: { alle: Object.fromEntries(NUL.map(v => [v, "0"])), ...perPad(() => ({})) }, onderbouwing: perPad(() => leeg(ONDERBOUWING)),
    oordeel: { label: "", voorkeur: "", motivering: "", alternatief: "", tegenargument: "", omslag: "", bij: null },
  };
}
const uitBasis = (b: Basis) => Object.fromEntries((Object.keys(START) as (keyof typeof START)[]).map(k =>
  [k, DAGVELDEN.includes(k) ? b.start[k] ?? "" : naarVeld(b.start[k])])) as Record<keyof typeof START, string>;
const renteUit = ({ rente }: Basis): Bronaanname => rente?.waarde
  ? { waarde: naarVeld(rente.waarde), bron: rente.bron!, datum: rente.datum!, motivering: `Tienjaars ${rente.meting}, dezelfde rente als bij de vereiste groei.` }
  : { waarde: "", bron: "", datum: "", motivering: "" };

/** Wat samen één bronwaarde is: een koers zonder haar eigen dag en wisselkoers zegt iets anders. */
const SAMEN: (keyof typeof START)[][] = [["koers", "koersdatum", "wisselkoers", "wisseldatum"], ["aandelen"], ["omzet"], ["kas"], ["schuld"]];

/** Dezelfde aannames op een nieuwe grondslag. Wat nog gelijk is aan de oude bronwaarde volgt de nieuwe; wat de belegger zelf invulde,
    blijft staan. Vergelijkt per veld: de opslag bewaart geen volgorde van velden. */
export function opNieuweBasis(invoer: Invoer, oud: Basis, nu: Basis): Invoer {
  const volg = <T extends Record<string, string>>(eigen: T, was: Record<string, string>, wordt: Record<string, string>, groepen: string[][]) =>
    ({ ...eigen, ...Object.fromEntries(groepen.filter(g => g.every(k => eigen[k] === was[k])).flat().map(k => [k, wordt[k]])) }) as T;
  return { ...invoer, start: volg(invoer.start, uitBasis(oud), uitBasis(nu), SAMEN),
    kapitaal: { ...invoer.kapitaal, rente: volg(invoer.kapitaal.rente, renteUit(oud), renteUit(nu), [["waarde", "bron", "datum"], ["motivering"]]) } };
}

/** De invoer voor de server, of de velden die niet te lezen zijn. */
export function naarServer(i: Invoer): { fouten: string[]; invoer?: unknown } {
  const fouten: string[] = [];
  const getal = (naam: string, tekst: string) => {
    const w = uitVeld(tekst);
    if (w === undefined) fouten.push(naam);
    return w ?? null;
  };
  const { koersdatum, wisseldatum, toelichting, ...bedragen } = i.start;
  const jaren = /^\d+$/.test(i.jaren.trim()) ? Number(i.jaren) : 0;
  if (jaren < 1 || jaren > 15) fouten.push("Aantal jaren (1 tot en met 15)");
  if (!i.soort) fouten.push("Soort");
  const namen = Object.fromEntries([...KERN, ...OVERIG].map(v => [v.veld, v.naam]));
  const { persoonlijk: p } = i;
  const horizon = p.horizon.trim();
  if (horizon && !(/^\d{1,2}$/.test(horizon) && Number(horizon) >= 1 && Number(horizon) <= 15)) fouten.push("Horizon (hele jaren, 1 tot en met 15)");
  const naamVan = (s: Sleutel) => s === "alle" ? "alle paden" : PADEN[s];
  const persoonlijk = {
    ...p, horizon: horizon ? Number(horizon) : null, koopnorm: getal("Koopnorm", p.koopnorm), houdnorm: getal("Houdnorm", p.houdnorm), realisatie: getal("Realisatie van de verkoopprijs", p.realisatie),
    gewichten: { ...p.gewichten, waarden: Object.fromEntries(PADNAMEN.map(([pad, naam]) => [pad, getal(`Gewicht van ${naam}`, p.gewichten.waarden[pad])])) },
    verkoop: perSleutel(s => ({ wijze: p.verkoop[s].wijze || null, keuzes: perKeuze(p.verkoop[s].keuzes, k => ({ ...k, prijs: getal(`Verkoopprijs bij ${naamVan(s)}`, k.prijs) })) })),
    peil: { koers: getal("Peilkoers", p.peil.koers), koersdatum: p.peil.koersdatum || null, wisselkoers: getal("Wisselkoers van de peilkoers", p.peil.wisselkoers), wisseldatum: p.peil.wisseldatum || null },
    krediet: perSleutel(s => ({ stand: p.krediet[s].stand || null, keuzes: perKeuze(p.krediet[s].keuzes, k => ({ ...k, voorwaarden: k.voorwaarden.map(v =>
      ({ ...v, grens: getal(`Grens van een kredietvoorwaarde bij ${naamVan(s)}`, v.grens), uitkomst: getal(`Uitkomst van een kredietvoorwaarde bij ${naamVan(s)}`, v.uitkomst) })) })) })),
    positie: { ...p.positie, pad: p.positie.pad || null, budget: getal("Verliesbudget", p.positie.budget), concentratie: getal("Concentratiegrens", p.positie.concentratie), belang: getal("Huidig belang", p.positie.belang) },
  };
  const invoer = {
    persoonlijk, naam: i.naam, soort: i.soort, jaren, aanspraken: i.aanspraken || null, vergelijkingsgroep: i.vergelijkingsgroep,
    start: { ...Object.fromEntries(Object.entries(bedragen).map(([k, t]) => [k, getal(START[k as keyof typeof START], t)])), koersdatum: koersdatum || null, wisseldatum: wisseldatum || null, toelichting },
    kapitaal: Object.fromEntries(Object.entries(i.kapitaal).map(([k, p]) => [k, { ...p, waarde: getal(KAPITAAL[k as Kapitaalveld][0], p.waarde) }])),
    zoek: { van: getal("Zoekinterval van", i.zoek.van), tot: getal("Zoekinterval tot", i.zoek.tot) },
    variant: { schuld: getal("Andere schuld", i.variant.schuld), verhouding: getal("Andere financieringsverhouding", i.variant.verhouding) },
    paden: Object.fromEntries(Object.entries(i.paden).map(([pad, velden]) => [pad, Object.fromEntries(Object.entries(velden).flatMap(([veld, t]) => {
      const reeks = reeksUitVeld(t);
      if (reeks.includes(undefined)) fouten.push(`${namen[veld]} bij ${pad === "alle" ? "alle paden" : PADEN[pad as Pad]}`);
      return reeks.length ? [[veld, reeks.map(w => w ?? null)]] : [];
    }))])),
    onderbouwing: i.onderbouwing,
    oordeel: { ...i.oordeel, label: i.oordeel.label || null, voorkeur: i.oordeel.voorkeur || null, alternatief: i.oordeel.alternatief || null },
  };
  return fouten.length ? { fouten } : { fouten, invoer };
}

/** Zonder deze gegevens is een bewaarde berekening niet te tonen: per deel de velden die erin horen. Een leeg veld mag. */
type Vorm = Record<string, readonly string[]>;
const INVOER: Vorm = { start: Object.keys(START).filter(k => k !== "wisseldatum"), kapitaal: Object.keys(KAPITAAL), zoek: ["van", "tot"],
  variant: ["schuld", "verhouding"], paden: SLEUTELS, onderbouwing: PADNAMEN.map(([pad]) => pad), oordeel: [] };
const GRONDSLAG: Vorm = { start: ["koers", "koersdatum", "wisselkoers", "aandelen", "omzet", "kas"], koers: [], aandelen: [], jaren: [], jaarcijfers: [], koersvaluta: [], rekenvaluta: [] };
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const gemis = (b: any, vorm: Vorm) => Object.entries(vorm).flatMap(([deel, velden]) => !b[deel] ? [deel] : velden.filter(v => !(v in b[deel])).map(v => `${v} bij ${deel}`));

/** Een bewaarde berekening zoals de server haar gaf, in de vorm van het scherm, of een fout die noemt wat ontbreekt. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function heropend(b: any): { invoer: Invoer; uitkomst: Uitkomst; basis: Basis } {
  let mist: string[] = [];
  try {
    const basis = JSON.parse(b.basis.tekst);
    mist = [...gemis(b.invoer, INVOER), ...gemis(basis, GRONDSLAG).map(v => `${v} in de grondslag`)];
    if (!mist.length) return { invoer: zetOm(b.invoer), uitkomst: b.uitkomst, basis };
  } catch { /* Een ander gebrek geeft dezelfde melding, zonder naam. */ }
  throw new Error(`Deze bewaarde berekening is niet volledig te lezen${mist.length ? `; ontbreekt: ${opsomming.format(mist)}` : ""}. Zij is niet gewijzigd.`);
}

/** Een bewaarde invoer terug in de vorm van het formulier. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
function zetOm(b: any): Invoer {
  const start = Object.fromEntries(Object.entries(b.start).map(([k, w]) => [k, DAGVELDEN.includes(k) || k === "toelichting" ? w ?? "" : naarVeld(w as string | null)])) as Invoer["start"];
  const p = b.persoonlijk;
  return {
    ...b, soort: ["rekenproef", "eigen"].includes(b.soort) ? b.soort : "", jaren: String(b.jaren), aanspraken: b.aanspraken ?? "", start,
    // Een berekening van vóór de prijsgrenzen begint zonder eigen keuzes, met haar eigen toetskoers als peilkoers.
    persoonlijk: p ? {
      ...p, horizon: p.horizon === null ? "" : String(p.horizon), koopnorm: naarVeld(p.koopnorm), houdnorm: naarVeld(p.houdnorm), realisatie: naarVeld(p.realisatie),
      gewichten: { ...p.gewichten, waarden: Object.fromEntries(PADNAMEN.map(([pad]) => [pad, naarVeld(p.gewichten.waarden[pad])])) as Record<Pad, string> },
      verkoop: perSleutel(s => ({ wijze: p.verkoop[s].wijze ?? "", keuzes: perKeuze(p.verkoop[s].keuzes, (k: Verkoopprijs) => ({ ...k, prijs: naarVeld(k.prijs) })) })),
      peil: { koers: naarVeld(p.peil.koers), koersdatum: p.peil.koersdatum ?? "", wisselkoers: naarVeld(p.peil.wisselkoers), wisseldatum: p.peil.wisseldatum ?? "" },
      krediet: perSleutel(s => ({ stand: p.krediet[s].stand ?? "", keuzes: perKeuze(p.krediet[s].keuzes, (k: Kredietbewijs) => ({ ...k, voorwaarden: k.voorwaarden.map(v => ({ ...v, grens: naarVeld(v.grens), uitkomst: naarVeld(v.uitkomst) })) })) })),
      positie: p.positie ? { ...p.positie, pad: p.positie.pad ?? "", budget: naarVeld(p.positie.budget), concentratie: naarVeld(p.positie.concentratie), belang: naarVeld(p.positie.belang) } : NIEUWE_POSITIE,
    } : nieuwPersoonlijk(start),
    kapitaal: Object.fromEntries(Object.entries(b.kapitaal).map(([k, p]) => [k, { ...p as Bronaanname, waarde: naarVeld((p as Bronaanname).waarde) }])),
    zoek: { van: naarVeld(b.zoek.van), tot: naarVeld(b.zoek.tot) }, variant: { schuld: naarVeld(b.variant.schuld), verhouding: naarVeld(b.variant.verhouding) },
    paden: Object.fromEntries(Object.entries(b.paden).map(([pad, velden]) =>
      [pad, Object.fromEntries(Object.entries(velden as Record<string, (string | null)[]>).map(([veld, reeks]) => [veld, reeks.map(naarVeld).join("; ")]))])),
    oordeel: { ...b.oordeel, label: b.oordeel.label ?? "", voorkeur: b.oordeel.voorkeur ?? "", alternatief: b.oordeel.alternatief ?? "" },
  } as Invoer;
}

/** Wat er tussen twee grondslagen veranderde: naam, oud en nieuw. Leeg als alleen het ophaalmoment verschilt. */
export function verschillen(oud: Basis, nu: Basis): [naam: string, oud: string, nieuw: string][] {
  const [was, wordt] = [uitBasis(oud), uitBasis(nu)];
  const uit = (Object.keys(was) as (keyof typeof START)[]).filter(k => was[k] !== wordt[k]).map((k): [string, string, string] => [START[k], was[k] || "leeg", wordt[k] || "leeg"]);
  const [r, s] = [renteUit(oud), renteUit(nu)];
  if (r.waarde !== s.waarde || r.datum !== s.datum) uit.push(["Rente", r.waarde ? `${r.waarde}% van ${r.datum}` : "leeg", s.waarde ? `${s.waarde}% van ${s.datum}` : "leeg"]);
  if (JSON.stringify(oud.jaren) !== JSON.stringify(nu.jaren)) {
    const reeks = (b: Basis) => b.jaren.length ? `${b.jaren[0]!.jaar}–${b.jaren.at(-1)!.jaar}, opgehaald op ${b.jaarcijfers.slice(0, 10)}` : "geen";
    uit.push(["Jaarcijfers", reeks(oud), reeks(nu)]);
  }
  return uit;
}
