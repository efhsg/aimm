import Link from "next/link";
import { klein } from "../verdienkracht/notatie";
import { KEUZES, type Getoetst, type Keuze, type Stand } from "./gegevens";

export const STAND: Record<Stand, string> = { geen: "Nog geen nieuw jaarverslag", binnen: "Binnen je grens", buiten: "Buiten je grens · bekijk je reden opnieuw", open: "Open" };
/** De korte stand van het actieve besluit bij een notering. */
export type Kort = Pick<Getoetst, "stand" | "achter"> & { keuze: Keuze; op_rij: number };

export const opRij = (n: number) => n === 1 ? "1 jaar buiten je grens" : `${n} jaar op rij buiten je grens`;

/** Wat er in Mijn aandelen over het besluit staat. Alleen de laatst bekende stand: de lijst vraagt geen bron.
    Wat de jaarcijfers zelf mankeert, meldt het aandeel al. */
export function KorteStand({ s, naam, adres, className }: { s: Kort; naam: string; adres: string; className?: string }) {
  return <Link href={adres} className={className}>
    <span>{KEUZES[s.keuze]} · {klein(STAND[s.stand])}<span className="visually-hidden"> bij {naam}</span></span>
    {s.stand === "buiten" && <small>{opRij(s.op_rij)}</small>}
    {s.achter && <small>Dit is de laatste bekende stand.</small>}
  </Link>;
}
