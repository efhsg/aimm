import { overPeriode } from "../verdienkracht";
import { uitBasis, type Basisinhoud } from "../cijferpakket";
import { bereik, dag, ophaaldatum } from "../verdienkracht/notatie";
import type { Basis } from "./gegevens";
import { KAARTEN, type Kaart } from "./kaarten";

/** Waaraan ik de cijfers van een gesprek herken: periode, boekjaren en peildatums. */
export function peiling(inhoud: Basisinhoud, periode: number) {
  const { cijfers: { volledig }, prijs } = uitBasis(inhoud, periode);
  const jaren = volledig ? overPeriode(volledig, periode).jaren.map(r => r.jaar) : [];
  const koers = prijs.passend?.analyse?.koers;
  return [
    `${periode} jaar`,
    jaren.length ? `boekjaren ${bereik(jaren)}` : "geen jaarcijfers",
    volledig && `jaarcijfers opgehaald op ${ophaaldatum(volledig.opgehaald_op, "short")}`,
    koers?.datum ? `koers van ${dag(koers.datum)} in ${koers.valuta ?? inhoud.aandeel.valuta}` : "geen prijsgegevens",
  ].filter(Boolean).join(" · ");
}

export const noteringstekst = ({ ticker, beursnaam, beurs, valuta }: Basisinhoud["aandeel"]) =>
  `${ticker} · ${beursnaam ?? beurs} · noteert in ${valuta}`;

/** Waarom deze kaart op het scherm niet bij de cijfers van het gesprek hoort, of niets als zij daar precies bij past. */
export function afwijking(kaart: Kaart, gesprek: Basis, periode: number, scherm: Basis, schermperiode: number) {
  const [tabblad] = KAARTEN[kaart];
  if (tabblad === "verdienkracht" && periode !== schermperiode)
    return `De kaart op het scherm gaat over ${schermperiode} jaar, dit gesprek over ${periode} jaar.`;
  if (gesprek.versie[tabblad] !== scherm.versie[tabblad])
    return `De kaart op het scherm gebruikt ${tabblad === "prijs" ? "andere prijsgegevens" : "andere jaarcijfers"} dan dit gesprek.`;
}
