import type { Jaar, Kasmaat } from "./model";
import { jarenreeks, klein, miljoen, opsomming } from "./notatie";

/** De groepswinst kan uit een andere publicatie komen dan de kasstroom en houdt dan haar eigen valuta. */
export const winstvaluta = (kas: Jaar["kas"]) => kas?.winstbron?.valuta ?? kas?.valuta;

/** Het bedrag van een kaspost, of de grens als alleen die vaststaat. */
export const kasbedrag = (kas: Jaar["kas"], veld: string) => kas?.bedragen?.[veld] ?? kas?.grenzen?.[veld]?.bedrag;

/** "minstens" of "hoogstens" bij een kaspost waarvan alleen een grens vaststaat. */
export const kasgrens = (kas: Jaar["kas"], veld: string) =>
  kas?.bedragen?.[veld] == null ? kas?.grenzen?.[veld]?.soort : undefined;

const metJaren = (naam: string, jaren: number[] | undefined, aantal: number) =>
  jaren && jaren.length < aantal ? `${naam} (${jarenreeks(jaren)})` : naam;

/** `≈` staat vóór elk kasbedrag dat volgens de uitkomst is geschat. */
export const geschat = (lijst?: string[]) => !!lijst?.includes("geschat");
export const circa = (lijst?: string[]) => geschat(lijst) ? "≈ " : "";
/** Waar een bedrag vandaan komt; dat zegt `≈` niet. */
export const afleiding = (lijst?: string[]) => lijst?.filter(m => m !== "geschat").join(" · ") || undefined;

/** Hoe een bedrag of uitkomst is vastgesteld, voluit: in de bedragen en in de tekst bij een grafiek. */
export const markering = (lijst?: string[]) => lijst?.length ? lijst.join(" · ") : undefined;

/** Wat ontbreekt en wat niet is in te delen, voluit voor de tekst bij een grafiek. */
export function voorbehoud(maat: Kasmaat | undefined, valuta?: string) {
  if (!maat) return [];
  return [
    maat.voor.length > 0 && `vóór ${opsomming.format(maat.voor)}`,
    ...maat.onzeker.map(klein),
    maat.ontvangsten != null && Number(maat.ontvangsten) > 0 && `${ontvangsten(maat, valuta)} aan ontvangsten niet in te delen`,
  ].filter((t): t is string => !!t);
}

/** Ontbrekende betalingen over een periode; jaren alleen als niet alle jaren meetellen. */
export const ontbrekendeBetalingen = (maat: Kasmaat | undefined, aantal: number) =>
  maat?.voor.length ? `vóór ${opsomming.format(maat.voor.map(n => metJaren(n, maat.voor_jaren?.[n], aantal)))}` : undefined;

function ontvangsten(maat: Kasmaat, valuta?: string) {
  return `${miljoen(maat.ontvangsten)} miljoen${valuta ? ` ${valuta}` : ""}`;
}
