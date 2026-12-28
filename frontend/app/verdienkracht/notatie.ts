import type { Jaar, Lengte, Vergeleken } from "./model";

export const miljoenen = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 8 });
export const opsomming = new Intl.ListFormat("nl");

/** Een ophaalmoment in Nederlandse tijd, ongeacht de browser: de datumregel (TIJDZONE in app.py) rekent daar ook mee. */
export function ophaaldatum(moment: string, tijd?: "short") {
  return new Intl.DateTimeFormat("nl-NL", { dateStyle: "long", timeStyle: tijd, timeZone: "Europe/Amsterdam" })
    .format(new Date(moment));
}

/** Of `ophaaldatum` dit moment kan tonen. Een ontbrekende datum mag de rest van het scherm niet meenemen. */
export const isMoment = (waarde?: string | null): waarde is string => !!waarde && !Number.isNaN(Date.parse(waarde));

const middernacht = (datum: string) => `${datum}T00:00:00Z`;
/** Of `dag` deze datum kan tonen: precies wat zij leest. */
export const isDag = (datum?: string | null): datum is string => !!datum && isMoment(middernacht(datum));

/** Een kalenderdag voluit: 21 december 2026. */
export function dag(datum: string) {
  return new Intl.DateTimeFormat("nl-NL", { dateStyle: "long", timeZone: "UTC" }).format(new Date(middernacht(datum)));
}

/** Waarom een prijsmaatstaf met een eerdere koersdag rekent. */
export const terugvalzin = (datum: string, koersdag: string) => `Berekend op ${dag(datum)}; voor ${dag(koersdag)} ontbreekt nog de wisselkoers`;

/** Een periode voluit: 1 januari t/m 31 december 2025. Het jaartal staat er één keer als begin en einde in hetzelfde jaar vallen. */
export function dagen(start: string, eind: string) {
  const van = dag(start);
  return `${start.slice(0, 4) === eind.slice(0, 4) ? van.replace(/ \d+$/, "") : van} t/m ${dag(eind)}`;
}

/** Een bedrag zoals de bron het meldt: met al haar decimalen en minstens twee. */
export function gemeld(waarde: string, valuta: string) {
  return perAandeel(waarde, valuta, Math.max(2, waarde.split(".")[1]?.length ?? 0));
}

/** Een bedrag per aandeel: twee decimalen en de valutacode, in de tabel met alle decimalen uit de bron. */
export function perAandeel(waarde: string | number, valuta: string, decimalen = 2) {
  const getal = Number(waarde).toLocaleString("nl-NL", { minimumFractionDigits: 2, maximumFractionDigits: decimalen });
  return `${getal.replace(/^-/, MIN)} ${valuta}`;
}

/** Volledige bedragen met overal evenveel decimalen, zodat de cijfers recht onder elkaar staan. */
export function bedragNotatie(waarden: (string | null | undefined)[]) {
  const decimalen = Math.max(0, ...waarden.map(w =>
    w == null ? 0 : miljoenen.format(Number(w) / 1e6).split(",")[1]?.length ?? 0));
  const notatie = new Intl.NumberFormat("nl-NL", { minimumFractionDigits: decimalen, maximumFractionDigits: decimalen });
  return (waarde?: string | null) => waarde == null ? "—" : notatie.format(Number(waarde) / 1e6);
}

export function percentage(waarde: number, decimalen = 1) {
  return waarde.toLocaleString("nl-NL", { minimumFractionDigits: decimalen, maximumFractionDigits: decimalen });
}

/** Het verschil in tienden dat ontstaat doordat `som` en `delen` elk apart op één decimaal staan. */
export function afrondingsverschil(som: number, delen: number[]) {
  const tienden = (w: number) => Math.round(10 * Number(w.toLocaleString("en-US", { maximumFractionDigits: 1, useGrouping: false })));
  return Math.abs(tienden(som) - delen.reduce((t, w) => t + tienden(w), 0));
}

/** Kop en grafiek tonen één decimaal, de tabel twee. */
export function procent({ marge, ratio }: Jaar, eenheid: string, decimalen?: number) {
  const waarde = ratio ?? marge;
  return waarde == null ? undefined : percentage(Number(waarde), decimalen) + eenheid;
}

/** Voegt jaren met dezelfde tekst samen tot één regel. */
export function perTekst(regels: [string, string][]) {
  const groepen = new Map<string, string[]>();
  for (const [jaar, tekst] of regels) groepen.set(tekst, [...groepen.get(tekst) ?? [], jaar]);
  return [...groepen].map(([tekst, jaren]) => [jarenreeks(jaren), tekst] as const);
}

/** Eén tekst als zij voor elk jaar geldt; anders noemt elke tekst haar jaren. */
export function samenOfPerJaar(regels: [jaar: number, tekst: string | undefined][]) {
  const bekend = regels.flatMap(([jaar, tekst]) => tekst ? [[String(jaar), tekst] as [string, string]] : []);
  const delen = perTekst(bekend);
  return delen.length === 1 && bekend.length === regels.length ? delen[0]![1] : opsomming.format(delen.map(([jaren, tekst]) => `${tekst} (${jaren})`));
}

/** Opeenvolgende boekjaren als bereik: 2017–2019 en 2021. */
export function jarenreeks(jaren: (number | string)[]) {
  const reeks = jaren.map(Number).toSorted((a, b) => a - b);
  const delen: string[] = [];
  for (let i = 0; i < reeks.length; i++) {
    const begin = reeks[i]!;
    while (reeks[i + 1] === reeks[i]! + 1) i++;
    delen.push(reeks[i] === begin ? String(begin) : `${begin}–${reeks[i]}`);
  }
  return opsomming.format(delen);
}

/** Beide lengtes van twee boekjaren die minstens een week verschillen; `tot` mag meer jaren met dezelfde lengte noemen. */
export const lengtetekst = (van: number, tot: number | string, lengte: Lengte) =>
  `${van} telt ${lengte.van} weken, ${tot} ${/^\d+$/.test(String(tot)) ? "telt" : "tellen"} er ${lengte.tot}`;

/** Hoe het bedrijfsresultaat van twee boekjaren verschillend is vastgesteld. */
export const vaststellingzin = (van: number, tot: number | string, { van: was, tot: nu }: NonNullable<Vergeleken["vaststelling"]>) => {
  const naam = (s: string) => s === "afgeleid" ? "afgeleid volgens AIMM" : s;
  return `${van} is ${naam(was)}, ${tot} ${naam(nu)}. Andere baten en lasten kunnen meetellen.`;
};

/** De eerste letter klein of groot, voor een tekst uit de analyse binnen of aan het begin van een zin. */
export const klein = (tekst: string) => tekst.charAt(0).toLowerCase() + tekst.slice(1);
export const groot = (tekst: string) => tekst.charAt(0).toUpperCase() + tekst.slice(1);

/** In miljoenen, zo kort als de grafiek het toont. */
export function kort(waarde?: string | null) {
  const miljoen = Number(waarde ?? 0) / 1e6;
  return Number(miljoen.toLocaleString("en-US", { maximumFractionDigits: Math.abs(miljoen) < 100 ? 1 : 0, useGrouping: false }));
}

/** Kort voor in de grafiek; de tabel houdt het volledige bedrag. */
export const afgerond = (waarde?: string | null) => kort(waarde).toLocaleString("nl-NL");

export const MIN = "\u2212";

/** Een richting staat in tekens, niet alleen in kleur. */
export function metTeken(waarde: number, tekst: string) {
  return waarde > 0 ? `+${tekst}` : waarde < 0 ? `${MIN}${tekst.replace(/^-/, "")}` : tekst;
}

/** Een verandering in procenten met haar richting. */
export const verschil = (w: string, decimalen?: number) => `${metTeken(Number(w), percentage(Math.abs(Number(w)), decimalen))}%`;
export const getalOfDeel = (w: string) => Number(w).toLocaleString("nl-NL", { maximumFractionDigits: 6 });

export function bereik(jaren?: number[]) {
  if (!jaren?.length) return "";
  const [laag, hoog] = [Math.min(...jaren), Math.max(...jaren)];
  return laag === hoog ? String(laag) : `${laag}–${hoog}`;
}

/** Een percentage met een echt minteken. */
export function punt(waarde: string | number, decimalen = 1) {
  return percentage(Number(waarde), decimalen).replace(/^-/, MIN);
}

export function miljoen(waarde?: string | number) {
  return afgerond(String(waarde)).replace(/^-/, MIN);
}
