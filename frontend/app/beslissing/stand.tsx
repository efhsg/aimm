import Link from "next/link";
import { ophaaldatum } from "../verdienkracht/notatie";
import { achterstand } from "../verslagmelding";
import type { Uitkomst } from "../verdienkracht/model";
import { KEUZES, type Getoetst, type Keuze, type Stand } from "./gegevens";

export const STAND: Record<Stand, string> = { geen: "Nog geen nieuw jaarverslag", binnen: "Binnen je grens", buiten: "Buiten je grens · bekijk je reden opnieuw", open: "Open" };
type Kort = Pick<Getoetst, "stand" | "laatste" | "bijgewerkt_met" | "achter"> & { keuze: Keuze; op_rij: number; mislukt: boolean; jaarverslag?: Uitkomst["analyse"]["jaarverslag"] };
type Notering = { id: number; isin: string; code: string };
/** Per aandeel zijn notering op de server en de korte stand van haar besluit, of null zonder besluit. */
export type Standen = Record<number, Omit<Notering, "id"> & { besluit: Kort | null }>;

const hoortBij = (a: Notering, s?: Standen[number]) => s?.isin === a.isin && s.code === a.code;
/** Een besluit hoort bij een notering. Wisselt een aandeel van notering, dan geldt de stand van de vorige niet meer. */
export const standVan = (standen: Standen, a: Notering) => hoortBij(a, standen[a.id]) ? standen[a.id]!.besluit : null;
/** Noemt de server dezelfde aandelen met dezelfde noteringen? Zo niet, dan is de lijst elders gewijzigd. */
export const zelfdeLijst = (standen: Standen, lijst: Notering[]) => Object.keys(standen).length === lijst.length && lijst.every(a => hoortBij(a, standen[a.id]));

export const opRij = (n: number) => n === 1 ? "1 jaar buiten je grens" : `${n} jaar op rij buiten je grens`;

/** Wat er in Mijn aandelen over het besluit staat. Alleen de laatst bekende stand: de lijst vraagt geen bron. */
export function KorteStand({ s, naam, adres }: { s: Kort; naam: string; adres: string }) {
  const melding = s.achter ? "De jaarcijfers van nu bevatten dit boekjaar niet. Dit is de laatste bekende stand." : s.mislukt ? "Jaarcijfers vernieuwen mislukt." : achterstand(s.jaarverslag);
  return <>
    <Link href={adres}>{STAND[s.stand]}<span className="visually-hidden"> bij {naam}</span></Link>
    <small className="muted">{KEUZES[s.keuze]}{s.stand === "buiten" && ` · ${opRij(s.op_rij)}`} · cijfers t/m {s.laatste}, opgehaald op {ophaaldatum(s.bijgewerkt_met)}</small>
    {melding && <small>{melding}</small>}
  </>;
}
