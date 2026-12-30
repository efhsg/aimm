import { type Splitsing } from "./prijshistorie";
import { Winststaven } from "./winststaven";
import { groot, perAandeel } from "./verdienkracht/notatie";
import { AlleenScherm } from "./tekstvorm";
import styles from "./verdienkracht.module.css";

/** `jaar`: het boekjaar waarin de periode valt. */
type Term<Feit> = { start: string; eind: string; waarde?: string | null; status?: string; jaar?: number; feit?: Feit };
type Verslagbewijs = { begrip: string; per_aandeel: boolean; jaar: number; valuta: string; esef: string; sec: string };
/** De winst per aandeel sinds het jaarverslag, uit het laatste tussentijdse bericht bij de SEC. */
export type Twaalfmaanden<Feit = unknown> = {
  gezocht_op?: string; bericht?: { soort: string; referentie: string; eind: string; bekend_op: string };
  /** Het SEC-jaarverslag waarmee de onderneming uit ESEF is herkend. */
  koppeling?: { soort: string; jaar: number; referentie?: string; bekend_op?: string; link?: string | null; link_reden?: string | null;
    bedragen?: Verslagbewijs[] };
  /** De naam van beide perioden, zodra hun bedragen bekend zijn. */
  periode?: string;
  eind?: string; valuta?: string; termen?: { lopend?: Term<Feit>; vorig?: Term<Feit> };
  /** De som, met de jaarwinst op de aandelenbasis van het bericht. */
  waarde?: string; geschat?: true; jaarwinst?: string; splitsingen?: Splitsing[]; leeftijd?: number;
  koers_winst?: { waarde?: string; geschat?: true; reden?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null;
    splitsingen?: Splitsing[] };
  /** Waarom de som ontbreekt. */
  reden?: string;
  /** Opnieuw ophalen van de jaarcijfers kan de reden wegnemen. */
  ophalen?: boolean;
};

/** "12 maanden t/m september 2026" */
export const twaalfTot = (eind: string) => `12 maanden t/m ${
  new Intl.DateTimeFormat("nl-NL", { month: "long", year: "numeric", timeZone: "UTC" }).format(new Date(`${eind}T00:00:00Z`))}`;

/** Het lopende boekjaar tot en met het laatste bericht en dezelfde periode een jaar eerder, als beide bekend zijn. */
export function tussentijds<Feit>(t: Twaalfmaanden<Feit> | null | undefined) {
  const { lopend, vorig } = t?.termen ?? {};
  if (!t?.periode || !lopend || !vorig) return undefined;
  return { naam: t.periode, lopend: { waarde: lopend.waarde!, jaar: lopend.jaar! }, vorig: { waarde: vorig.waarde!, jaar: vorig.jaar! }, valuta: t.valuta! };
}
type Tussentijds = NonNullable<ReturnType<typeof tussentijds>>;

/** Twee staven in een eigen vlak: een deel van een jaar staat zo niet naast een heel boekjaar. */
export function Tussenwinst({ winst: { naam, lopend, vorig, valuta } }: { winst: Tussentijds }) {
  return <figure className={styles.tussenwinst}>
    <AlleenScherm><figcaption>{groot(naam)}</figcaption></AlleenScherm>
    <Winststaven id="tussenwinst-verlies" staven={[vorig, lopend]} breed={132}
      label={`Verwaterde winst per aandeel, ${naam}. ${[vorig, lopend].map(s => `${s.jaar}: ${perAandeel(s.waarde, valuta)}`).join("; ")}.`}/>
  </figure>;
}
