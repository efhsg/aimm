import { grenswoord, inMiljoenen, metStatus, type Uitkomstcijfer } from "../cijfer";
import { jaargrens, plaats } from "../cijferkenmerk";
import { KAARTEN, type Kaart } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { herkomstVan, toelichting, vind } from "./herkomst";
import type { Jaar, Jaarveld, Uitkomst } from "./model";
import { bedragNotatie, percentage } from "./notatie";

/** De jaarcijfers die een kaart toont. Naam, status, reden en herkomst staan in de uitkomst; de kaart kiest welke velden en de afronding. */
export type Jaarkaart = { kaart: Kaart; velden: readonly Jaarveld[] };

export const isOpen = (c: Uitkomstcijfer) => c.waarde == null && c.woorden == null;
/** Een bedrag staat in de uitkomst in de valuta zelf, een maat in haar eigen eenheid. */
const isBedrag = ({ eenheid = "" }: Uitkomstcijfer) => /^[A-Z]{3}$/.test(eenheid);
const cijfersVan = (jaren: Jaar[], velden: readonly Jaarveld[]) => jaren.flatMap(r => velden.flatMap(veld => r.cijfers?.[veld] ?? []));

/** De boekjaren waarin de uitkomst elk van deze velden levert. */
export const metVelden = <V extends Jaarveld>(jaren: Jaar[], velden: readonly V[]) =>
  jaren.filter((r): r is Jaar & { cijfers: Record<V, Uitkomstcijfer> } => velden.every(veld => r.cijfers?.[veld]));

/** De waarde zoals de kaart haar in een tabel zet: alle bedragen met evenveel decimalen, elke maat met twee. */
export function getalnotatie(jaren: Jaar[], velden: readonly Jaarveld[]) {
  const bedrag = bedragNotatie(cijfersVan(jaren, velden).filter(isBedrag).map(c => c.waarde));
  return (c: Uitkomstcijfer) => c.woorden ?? (c.waarde == null ? undefined
    : isBedrag(c) ? bedrag(c.waarde) : percentage(Number(c.waarde), 2));
}

/** De waarde voluit, met grenswoord en eenheid. */
export function voluit(jaren: Jaar[], velden: readonly Jaarveld[]) {
  const notatie = getalnotatie(jaren, velden);
  return (c: Uitkomstcijfer) => {
    const getal = notatie(c);
    return getal === undefined || c.woorden ? getal ?? "open" : grenswoord(c) + (isBedrag(c) ? inMiljoenen(getal, c) : c.eenheid === "%" ? `${getal}%` : `${getal} ${c.eenheid}`);
  };
}

const sleutel = (kaart: Kaart, veld: Jaarveld, jaar: number) => `${kaart}|${veld}|${jaar}`;
/** Waar de kaart dit cijfer toont. */
export const plaatsVan = ({ kaart, velden }: Jaarkaart, jaren: Jaar[]) => {
  const waarde = voluit(jaren, velden);
  return (veld: Jaarveld, { jaar, cijfers }: Jaar) => cijfers?.[veld] ? plaats(sleutel(kaart, veld, jaar), waarde(cijfers[veld])) : {};
};

/** Gemeld over een andere periode of in een andere valuta dan de rest van het jaar. */
const afwijkend = ({ eenheid, periode: { start, eind } }: Uitkomstcijfer, r: Jaar) =>
  start && (eenheid !== r.valuta || start !== r.start || eind !== r.datum) ? `${eenheid} · ${start} t/m ${eind}` : undefined;

/** Wat de herkomst van een open cijfer naast zijn reden zegt. */
const openregels = (h: NonNullable<ReturnType<typeof herkomstVan>>) => toelichting({} as Jaar, { ...h, reden: undefined, formule: undefined }, "", undefined).filter(Boolean);

/** De posten waaruit een balansstand volgt: hun bedrag naast de stand, en waar elk vandaan komt. */
const balansposten = (rij: Jaar, c: Uitkomstcijfer, notatie: (w: string) => string) => !c.peildatum || isOpen(c) ? [] : c.herkomst?.invoer?.flatMap(({ naam, pad }) => {
  const waarde = pad.reduce<unknown>((deel, stap) => (deel as Record<string, unknown> | undefined)?.[stap], rij), herkomst = vind(rij, pad);
  return typeof waarde === "string" ? [{ tekst: `${naam} ${notatie(waarde)}`, uitleg: herkomst?.rechtstreeks ? toelichting(rij, herkomst, naam, `miljoenen ${c.eenheid}`) : [] }] : [];
}) ?? [];

/** De cijfers van de kaart in woorden, voor het cijferpakket en het gesprek: rechtstreeks uit de uitkomst. */
export function jaarcijferlijst(analyse: Uitkomst["analyse"], { kaart, velden }: Jaarkaart): Lijstcijfer[] {
  const waarde = voluit(analyse.jaren, velden), notatie = getalnotatie(analyse.jaren, velden);
  return analyse.jaren.toReversed().flatMap(rij => velden.flatMap((veld): Lijstcijfer[] => {
    const c = rij.cijfers?.[veld];
    if (!c) return [];
    const herkomst = c.herkomst && herkomstVan(c), grens = jaargrens(analyse, veld, rij.jaar);
    const posten = balansposten(rij, c, bedrag => notatie({ ...c, waarde: bedrag, woorden: undefined })!);
    return [{ id: sleutel(kaart, veld, rij.jaar), kaart: KAARTEN[kaart][1], begrip: c.begrip, jaar: String(rij.jaar), geschat: !!c.geschat,
      tekst: isOpen(c) ? "open" : [waarde(c), c.peildatum, ...posten.map(p => p.tekst), c.basis, afwijkend(c, rij), c.herkomst?.voorbehoud && "met voorbehoud", metStatus("", c).replace(/^ · /, "")].filter(Boolean).join(" · "),
      vooraan: isOpen(c) && c.reden ? [c.reden] : undefined,
      toelichting: [...isOpen(c) && c.peildatum ? [c.peildatum] : [], ...herkomst ? isOpen(c) ? openregels(herkomst)
        : toelichting(rij, herkomst, c.begrip, isBedrag(c) ? `miljoenen ${c.eenheid}` : c.eenheid) : [], ...posten.flatMap(p => p.uitleg),
        ...[...new Set([...c.voorbehoud ?? [], ...grens?.split("\n") ?? []])].filter(Boolean).map(zin => `Voorbehoud · ${zin}`)] }];
  }));
}
