import Link from "next/link";
import { ophaaldatum } from "../verdienkracht/notatie";
import { achterstand } from "../verslagmelding";
import type { Uitkomst } from "../verdienkracht/model";
import { KEUZES, type Getoetst, type Keuze, type Stand } from "./gegevens";

export const STAND: Record<Stand, string> = { geen: "Nog geen nieuw jaarverslag", binnen: "Binnen je grens", buiten: "Buiten je grens · bekijk je reden opnieuw", open: "Open" };
/** Per aandeel met een besluit de korte stand, met wat er aan de jaarcijfers mankeert. */
export type Standen = Record<number, Pick<Getoetst, "stand" | "laatste" | "bijgewerkt_met" | "achter"> & {
  keuze: Keuze; op_rij: number; mislukt: boolean; jaarverslag?: Uitkomst["analyse"]["jaarverslag"] }>;

export const opRij = (n: number) => n === 1 ? "1 jaar buiten je grens" : `${n} jaar op rij buiten je grens`;

/** Wat er in Mijn aandelen over het besluit staat. Alleen de laatst bekende stand: de lijst vraagt geen bron. */
export function KorteStand({ s, naam, adres }: { s: Standen[number]; naam: string; adres: string }) {
  const melding = s.achter ? "De jaarcijfers van nu bevatten dit boekjaar niet. Dit is de laatste bekende stand." : s.mislukt ? "Jaarcijfers vernieuwen mislukt." : achterstand(s.jaarverslag);
  return <>
    <Link href={adres}>{STAND[s.stand]}<span className="visually-hidden"> bij {naam}</span></Link>
    <small className="muted">{KEUZES[s.keuze]}{s.stand === "buiten" && ` · ${opRij(s.op_rij)}`} · cijfers t/m {s.laatste}, opgehaald op {ophaaldatum(s.bijgewerkt_met)}</small>
    {melding && <small>{melding}</small>}
  </>;
}
