import { grenswoord, inMiljoenen, metStatus, type Uitkomstcijfer } from "../cijfer";
import { jaargrens, plaats } from "../cijferkenmerk";
import { KAARTEN, type Kaart } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { herkomstVan, toelichting } from "./herkomst";
import type { Jaar, Jaarveld, Uitkomst } from "./model";
import { MIN, bedragNotatie, percentage } from "./notatie";

/** De jaarcijfers die een kaart toont. Naam, status, reden en herkomst staan in de uitkomst; de kaart kiest welke velden en de afronding. */
export type Jaarkaart = { kaart: Kaart; velden: readonly Jaarveld[] };

export const isOpen = (c: Uitkomstcijfer) => c.waarde == null && c.woorden == null;
/** Een bedrag staat in de uitkomst in de valuta zelf, een maat in haar eigen eenheid. */
const isBedrag = ({ eenheid = "" }: Uitkomstcijfer) => /^[A-Z]{3}$/.test(eenheid);
const cijfersVan = (jaren: Jaar[], velden: readonly Jaarveld[]) => jaren.flatMap(r => velden.flatMap(veld => r.cijfers?.[veld] ?? []));

/** De waarde zoals de kaart haar in een tabel zet: alle bedragen met evenveel decimalen, elke maat met twee. */
export function getalnotatie(jaren: Jaar[], velden: readonly Jaarveld[]) {
  const bedrag = bedragNotatie(cijfersVan(jaren, velden).filter(isBedrag).map(c => c.waarde));
  return (c: Uitkomstcijfer) => c.woorden ?? (c.waarde == null ? undefined
    : isBedrag(c) ? bedrag(c.waarde).replace(/^-/, MIN) : percentage(Number(c.waarde), 2).replace(/^-/, MIN));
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
  return (veld: Jaarveld, { jaar, cijfers }: Jaar) => cijfers ? plaats(sleutel(kaart, veld, jaar), waarde(cijfers[veld])) : {};
};

/** Gemeld over een andere periode of in een andere valuta dan de rest van het jaar. */
const afwijkend = ({ eenheid, periode: { start, eind } }: Uitkomstcijfer, r: Jaar) =>
  start && (eenheid !== r.valuta || start !== r.start || eind !== r.datum) ? `${eenheid} · ${start} t/m ${eind}` : undefined;

/** De cijfers van de kaart in woorden, voor het cijferpakket en het gesprek: rechtstreeks uit de uitkomst. */
export function jaarcijferlijst(analyse: Uitkomst["analyse"], { kaart, velden }: Jaarkaart): Lijstcijfer[] {
  const waarde = voluit(analyse.jaren, velden);
  return analyse.jaren.toReversed().flatMap(rij => velden.flatMap((veld): Lijstcijfer[] => {
    const c = rij.cijfers?.[veld];
    if (!c) return [];
    const herkomst = herkomstVan(c), grens = jaargrens(analyse, veld, rij.jaar);
    return [{ id: sleutel(kaart, veld, rij.jaar), kaart: KAARTEN[kaart][1], begrip: c.begrip, jaar: String(rij.jaar), geschat: !!c.geschat,
      tekst: isOpen(c) ? "open" : [waarde(c), afwijkend(c, rij), c.herkomst?.voorbehoud && "met voorbehoud", metStatus("", c).replace(/^ · /, "")].filter(Boolean).join(" · "),
      vooraan: isOpen(c) && c.reden ? [c.reden] : undefined,
      toelichting: [...herkomst && !isOpen(c) ? toelichting(rij, herkomst, c.begrip, isBedrag(c) ? `miljoenen ${c.eenheid}` : c.eenheid) : [],
        ...grens ? grens.split("\n").map(zin => `Voorbehoud · ${zin}`) : []] }];
  }));
}
