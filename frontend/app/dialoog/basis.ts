import { overPeriode } from "../verdienkracht";
import { uitBasis, type Basisinhoud } from "../cijferpakket";
import { bereik, dag, ophaaldatum } from "../verdienkracht/notatie";
import { achterstand } from "../verslagmelding";
import type { Basis, Scherm } from "./gegevens";
import { KAARTEN, type Gekozen, type Kaart } from "./kaarten";

/** De boekjaren die deze cijfers over de gekozen periode tonen, of niets als er geen zijn. */
export function boekjaren(inhoud: Basisinhoud, periode: number) {
  const { volledig } = uitBasis(inhoud, periode).cijfers;
  const jaren = volledig ? overPeriode(volledig, periode).jaren.map(r => r.jaar) : [];
  return jaren.length ? `boekjaren ${bereik(jaren)}` : undefined;
}

/** Waaraan ik de cijfers van een gesprek herken: de periode met haar boekjaren en een ontbrekend jaarverslag, en apart
    de peildatums. */
export function bestek(inhoud: Basisinhoud, periode: number) {
  const { cijfers: { volledig }, prijs } = uitBasis(inhoud, periode), jaren = boekjaren(inhoud, periode);
  const koers = prijs.passend?.analyse?.koers;
  return {
    periode: samen(`${periode} jaar`, jaren ?? "geen jaarcijfers", achterstand(volledig?.jaarverslag)?.replace(/\.$/, "")),
    peildata: samen(ophaalmoment(inhoud), koers?.datum ? `koers van ${dag(koers.datum)} in ${koers.valuta ?? inhoud.aandeel.valuta}` : "geen prijsgegevens"),
  };
}

const samen = (...delen: (string | false | undefined)[]) => delen.filter(Boolean).join(" · ");
const ophaalmoment = ({ verdienkracht }: Basisinhoud) => verdienkracht ? `jaarcijfers opgehaald op ${ophaaldatum(verdienkracht.opgehaald_op, "short")}` : undefined;

/** De peildatum van een cijfer op deze kaart. */
export const peildatum = (inhoud: Basisinhoud, periode: number, kaart: Kaart) =>
  KAARTEN[kaart][0] === "prijs" ? bestek(inhoud, periode).peildata : ophaalmoment(inhoud);

export const noteringstekst = ({ ticker, beursnaam, beurs, valuta }: Basisinhoud["aandeel"]) =>
  `${ticker} · ${beursnaam ?? beurs} · noteert in ${valuta}`;

/** Of het scherm andere cijfers of waarschuwingen toont dan dit gesprek gebruikt. Prijs rekent met de jaarcijfers en toont
    ook hun waarschuwingen; Verdienkracht staat los van de prijs. */
export function wijktAf({ versie, inhoud }: Basis, scherm: Scherm, tabblad: "verdienkracht" | "prijs" = "prijs") {
  const kenmerk = (v: Basis["versie"], { fout, opmerking, prijsfout, fouten }: Basis["inhoud"]) => JSON.stringify([v.verdienkracht, fout, opmerking,
    ...(tabblad === "prijs" ? [v.prijs, prijsfout, Object.entries(fouten ?? {}).sort()] : [])]);
  return kenmerk(versie, inhoud) !== kenmerk(scherm.versie, scherm.inhoud);
}

/** Wat het scherm toont naast de cijfers van toen. */
export function opScherm(gesprek: Basis, periode: number, scherm: Scherm) {
  if (!scherm.klaar) return "cijfers laden…";
  const [toen, nu] = [[gesprek.inhoud, periode] as const, [scherm.inhoud, scherm.periode] as const].map(([inhoud, jaren]) => Object.values(bestek(inhoud, jaren)).join(" · "));
  return nu !== toen ? nu : "een andere versie van de cijfers of waarschuwingen, met dezelfde datums";
}

/** Waarom deze kaart op het scherm niet bij de cijfers van het gesprek hoort, of niets als zij daar precies bij past. */
export function afwijking({ id }: Gekozen, gesprek: Basis, periode: number, scherm: Scherm) {
  const [tabblad] = KAARTEN[id];
  if (tabblad === "verdienkracht" && periode !== scherm.periode)
    return `De kaart op het scherm gaat over ${scherm.periode} jaar, dit gesprek over ${periode} jaar.`;
  if (wijktAf(gesprek, scherm, tabblad))
    return `De kaart op het scherm heeft andere cijfers of waarschuwingen dan dit gesprek.`;
}
