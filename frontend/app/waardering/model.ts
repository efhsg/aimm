import type { Feit } from "../prijstabel";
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

type Bronaanname = Record<"waarde" | "bron" | "datum" | "motivering", string>;
/** De invoer zoals de belegger haar typt: Nederlandse getallen, en per jaar gescheiden door een puntkomma. */
export type Invoer = {
  naam: string; soort: "rekenproef" | "eigen"; jaren: string; aanspraken: "" | "geen" | "wel"; vergelijkingsgroep: string;
  start: Record<keyof typeof START | "toelichting", string>; kapitaal: Record<Kapitaalveld, Bronaanname>;
  zoek: Record<"van" | "tot", string>; variant: Record<"schuld" | "verhouding", string>;
  paden: Record<Pad | "alle", Record<string, string>>; onderbouwing: Record<Pad, Record<keyof typeof ONDERBOUWING, string>>;
  oordeel: { label: "" | keyof typeof OORDELEN; voorkeur: "" | Pad; motivering: string; alternatief: "" | Pad; tegenargument: string; omslag: string; bij: string | null };
};

export type Grondslag = { tekst: string; bewijs: string };
/** Eén boekjaar in de vorm van Verdienkracht, met rente, kas en schuld van Weerbaarheid. */
export type Basisjaar = Jaar & { weerbaarheid: Partial<Pick<Weerbaarjaar, "eind" | "valuta" | "rente" | "kas" | "totaal" | "dekking" | "verslag" | "per_onderdeel">>;
  /** Wat het leasebedrag voor de aflossing betekent, en de winst die niet voor de gewone aandeelhouders is. */ leasebetekenis?: string | null; winst_anderen?: string | null };
export type Basis = {
  notering: { code: string; isin: string }; koersvaluta: string; rekenvaluta: string; ongeschikt: string | null; jaarcijfers: string; jaren: Basisjaar[];
  koers: { waarde?: string; datum?: string; opgehaald_op?: string; wisselkoers?: string; wisselreden?: string; reden?: string };
  aandelen: { waarde?: string; bron?: string; peildatum?: string | null; controle?: { datum: string; waarde: string } | null; opgehaald_op?: string; feit?: Feit | null; reden?: string };
  rente: VereisteGroei["rente"]; start: Partial<Record<keyof typeof START, string | null>>;
};
export type Padjaar = { jaar: number } & Record<"omzet" | "groei" | "marge" | "resultaat" | "rente" | "cashrente" | "belasting" | "winst" | "afschrijvingen" | "beloning"
  | "werkkapitaal" | "capex" | "leases" | "nieuwe_schuld" | "aflossing" | "herinvestering" | "eenmalig" | "kasstroom" | "emissie" | "inkoop" | "buffer", string>
  & Partial<Record<"kas_voor_uitkering" | "uitkering" | "kas" | "ruimte" | "schuld" | "aandelen" | "per_aandeel" | "contant", string>>
  & { herinvestering_deel: string | null; tussentijds: string | null };
export type Eindfase = Record<"marge" | "resultaat" | "rente" | "belasting" | "winst" | "aanvulling", string> & Record<"groei" | "rendement", string | null> & { dekking?: "gedekt" | "tekort" | "open" }
  & Partial<Record<"herinvestering_deel" | "winst_volgend" | "herinvestering" | "uitkering_volgend" | "eindwaarde" | "aanvulling_contant" | "per_aandeel" | "contant" | "deel", string>>;
export type Financiering = { jaar: number; moment: "start" | "eind" | "binnen"; kas: string; buffer: string | null; ruimte: string | null; stand: "tekort" | "buffertekort" | "open" | "voldoet"; getoetst_tot: number; tussentijds_open: number[] };
export type Plaats = "boven" | "onder" | "gelijk";
/** `ontbreekt` en `fout`: invoer die nog nodig is. `reden`: wat er met de bekende invoer niet kan. */
export type Paduitkomst = { waarde?: string; reden?: string; ontbreekt?: string[]; fout?: string[]; jaren?: Padjaar[]; financiering?: Financiering; eindfase?: Eindfase;
  uitkeringen_contant?: string; plaats?: Plaats; bij_kapitaalkosten?: { waarde?: string; reden?: string }; in_koersvaluta?: string; tegenover_koers?: string };
type Kapitaalkosten = { rente: string | null; beta?: string; eigen?: string; schuld?: string; ontbreekt?: string[]; fout?: string[] };
export type Vereist = { stand: "gevonden" | "open" | "geen" | "meerdere" | "onbruikbaar"; van: string | null; tot: string | null; reden?: string; marge?: string; marges?: string[];
  pad?: Paduitkomst; historie?: { jaar: number; marge: string; plaats: Plaats }[] };
export type Uitkomst = {
  rekenversie: number; kenmerk: string; kapitaal: Kapitaalkosten; paden: Record<Pad, Paduitkomst>; vereist: Vereist;
  /** Per pad elke aanname zoals zij geldt, ook die van alle paden. Eén waarde geldt voor elk jaar. */ aannames: Record<Pad, Record<string, (string | null)[]>>;
  variant: { kapitaal: Kapitaalkosten; pad: Paduitkomst; vereist: Vereist } | null; koers: { waarde?: string; genoteerd?: string; datum?: string; reden?: string }; schuld_op_beurswaarde: string | null;
  oordeel: { stand: "geen" | "open" | "geldig" | "te bevestigen"; redenen?: string[];
    /** De paden die anders tegenover de koers liggen dan de voorkeur, en de paden zonder waarde. */ omslag?: { keert: Pad[]; zonder: Pad[] } };
};

/** Een getal zoals het in een veld staat: komma voor decimalen, punten tussen duizendtallen. */
export function naarVeld(waarde?: string | null) {
  if (waarde == null) return "";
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

/** Een nieuwe berekening: bekende cijfers staan ingevuld, aannames zijn leeg. */
export function nieuw(b: Basis): Invoer {
  return {
    naam: "", soort: "rekenproef", jaren: "5", aanspraken: "", vergelijkingsgroep: "", start: { ...leeg(START), toelichting: "", ...uitBasis(b) },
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
  const namen = Object.fromEntries([...KERN, ...OVERIG].map(v => [v.veld, v.naam]));
  const invoer = {
    naam: i.naam, soort: i.soort, jaren, aanspraken: i.aanspraken || null, vergelijkingsgroep: i.vergelijkingsgroep,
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

/** Een bewaarde invoer terug in de vorm van het formulier. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function vanServer(b: any): Invoer {
  return {
    ...b, jaren: String(b.jaren), aanspraken: b.aanspraken ?? "",
    start: Object.fromEntries(Object.entries(b.start).map(([k, w]) => [k, DAGVELDEN.includes(k) || k === "toelichting" ? w ?? "" : naarVeld(w as string | null)])),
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
