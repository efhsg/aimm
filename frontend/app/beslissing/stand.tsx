import Link from "next/link";
import { klein } from "../verdienkracht/notatie";
import { KEUZES, type Getoetst, type Keuze, type Stand } from "./gegevens";

export const STAND: Record<Stand, string> = { geen: "Nog geen nieuw jaarverslag", binnen: "Binnen je grens", buiten: "Buiten je grens · bekijk je reden opnieuw", open: "Open" };
/** De korte stand van het actieve besluit bij een notering. */
export type Kort = Pick<Getoetst, "stand" | "achter"> & { keuze: Keuze; op_rij: number };

export const opRij = (n: number) => n === 1 ? "1 jaar buiten je grens" : `${n} jaar op rij buiten je grens`;

/** De stand in één woordgroep, voor een regel in een lijst. Zonder nieuw jaarverslag valt er niets te melden. */
const KORT: Record<Stand, string | undefined> = { ...STAND, geen: undefined, buiten: "Buiten je grens" };

/** Wat er in Mijn aandelen over het besluit staat. Alleen de laatst bekende stand: de lijst vraagt geen bron.
    Wat de jaarcijfers zelf mankeert, meldt het aandeel al. */
export function KorteStand({ s, naam, adres, className, kort }: { s: Kort; naam: string; adres: string; className?: string; kort?: boolean }) {
  const stand = (kort ? KORT : STAND)[s.stand];
  return <Link href={adres} className={className}>
    <span>{KEUZES[s.keuze]}{stand && ` · ${klein(stand)}`}<span className="visually-hidden"> bij {naam}</span></span>
    {s.stand === "buiten" && <small>{opRij(s.op_rij)}</small>}
    {s.achter && <small>Dit is de laatste bekende stand.</small>}
  </Link>;
}
