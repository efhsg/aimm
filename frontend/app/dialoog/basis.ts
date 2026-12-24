import { overPeriode } from "../verdienkracht";
import { uitBasis, type Basisinhoud } from "../cijferpakket";
import { bereik, dag, ophaaldatum } from "../verdienkracht/notatie";
import type { Basis, Scherm } from "./gegevens";
import { KAARTEN, type Gekozen } from "./kaarten";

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

/** Of dit deel van het gesprek dezelfde cijfers en waarschuwingen heeft als het scherm. */
function gelijk(deel: "verdienkracht" | "prijs", { versie, inhoud }: Basis, scherm: Scherm) {
  const meldingen = ({ fout, opmerking, prijsfout, fouten }: Basis["inhoud"]) => JSON.stringify(deel === "verdienkracht" ? [fout, opmerking]
    : [prijsfout, Object.entries(fouten ?? {}).sort()]);
  return versie[deel] === scherm.versie[deel] && meldingen(inhoud) === meldingen(scherm.inhoud);
}

/** Of het scherm andere cijfers of waarschuwingen toont dan dit gesprek gebruikt. */
export const andereCijfers = (basis: Basis, scherm: Scherm) => !gelijk("verdienkracht", basis, scherm) || !gelijk("prijs", basis, scherm);

/** Waarom deze kaart op het scherm niet bij de cijfers van het gesprek hoort, of niets als zij daar precies bij past. */
export function afwijking({ id }: Gekozen, gesprek: Basis, periode: number, scherm: Scherm) {
  const [tabblad] = KAARTEN[id];
  if (tabblad === "verdienkracht" && periode !== scherm.periode)
    return `De kaart op het scherm gaat over ${scherm.periode} jaar, dit gesprek over ${periode} jaar.`;
  if (!gelijk(tabblad, gesprek, scherm))
    return `De kaart op het scherm heeft andere ${tabblad === "prijs" ? "prijsgegevens" : "jaarcijfers"} of waarschuwingen dan dit gesprek.`;
}
