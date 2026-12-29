import type { Jaar, Kasmaat, Kaspost } from "./model";
import type { Kasnamen } from "./namen";
import { jarenreeks, klein, miljoen, opsomming } from "./notatie";

const CONCLUSIE = {
  minder: "Minder kas dan winst",
  meer: "Meer kas dan winst",
  gelijk: "Evenveel kas als winst",
} as const;

/** De groepswinst kan uit een andere publicatie komen dan de kasstroom en houdt dan haar eigen valuta. */
export const winstvaluta = (kas: Jaar["kas"]) => kas?.winstbron?.valuta ?? kas?.valuta;

/** Het bedrag van een kaspost, of de grens als alleen die vaststaat. */
export const kasbedrag = (kas: Jaar["kas"], veld: string) => kas?.bedragen?.[veld] ?? kas?.grenzen?.[veld]?.bedrag;

/** "minstens" of "hoogstens" bij een kaspost waarvan alleen een grens vaststaat. */
export const kasgrens = (kas: Jaar["kas"], veld: string) =>
  kas?.bedragen?.[veld] == null ? kas?.grenzen?.[veld]?.soort : undefined;

/** De conclusie uit de analyse in woorden, als zij standhoudt. */
export const conclusie = (maat?: Kasmaat) =>
  maat?.conclusie && maat.conclusie !== "open" ? CONCLUSIE[maat.conclusie] : undefined;

/** Welke jaren iets anders zeggen dan het totaal; de analyse bepaalt of dat zo is. */
export const perJaar = (jaren?: Partial<Record<keyof typeof CONCLUSIE | "open", number[]>>, metOpen = false) =>
  jaren && ([["minder", "minder kas"], ["meer", "meer kas"], ["gelijk", "evenveel kas"], ...metOpen ? [["open", "open"]] as const : []] as const)
    .flatMap(([oordeel, tekst]) => jaren[oordeel] ? `${tekst} in ${jarenreeks(jaren[oordeel])}` : []).join(", ");

/** Bij een open conclusie wat de vergelijking nog kan veranderen. */
export function openReden(maat: Kasmaat | undefined, valuta?: string, betalingen = maat?.voor ?? [], grensjaren?: number[]) {
  if (maat?.conclusie !== "open") return undefined;
  if (maat.reden === "grens") return `alleen een bovengrens is bekend${grensjaren ? ` (${jarenreeks(grensjaren)})` : ""}`;
  if (maat.reden === "ontvangsten") return `${ontvangsten(maat, valuta)} aan ontvangsten is niet in te delen`;
  if (maat.reden === "betalingen") return `de ${opsomming.format(betalingen)} ${
    maat.voor.length > 1 || maat.voor[0]?.endsWith("betalingen") ? "ontbreken" : "ontbreekt"}`;
  return maat.onzeker.map(klein).join("; ");
}

/** Wat het getal en het oordeel in een tegel begrenst, elk feit één keer: ontbreekt een betaling en blijft de conclusie
    daardoor open, dan staat zij alleen bij die conclusie. `perBetaling` noemt de jaren, `aantal` alle getoonde jaren. */
export function begrenzing(maat: Kasmaat | undefined, valuta: string | undefined, perBetaling: Record<string, number[]>,
  aantal: number, grensjaren?: number[]) {
  const naam = (n: string) => metJaren(n, perBetaling[n], aantal);
  const inReden = maat?.conclusie === "open" && maat.reden === "betalingen" ? maat.voor : [];
  const voor = Object.keys(perBetaling).filter(n => !inReden.includes(n)).map(naam);
  const reden = openReden(maat, valuta, inReden.map(naam), grensjaren);
  return [voor.length > 0 && `vóór ${opsomming.format(voor)}`, reden && `Conclusie open: ${reden}`,
    ...(maat?.conclusie ? [] : maat?.onzeker.map(klein) ?? [])];
}

const metJaren = (naam: string, jaren: number[] | undefined, aantal: number) =>
  jaren && jaren.length < aantal ? `${naam} (${jarenreeks(jaren)})` : naam;

/** `≈` staat vóór elk geschat getal en vóór elke uitkomst die erop rust. */
export const geschat = (lijst?: string[]) => !!lijst?.includes("geschat");
export const circa = (lijst?: string[]) => geschat(lijst) ? "≈ " : "";
/** `≈` vóór een kasrendement: de beurswaarde (`beurs` noemt waarom) of de kas is geschat. */
export const rendementteken = (beurs: string | undefined, maat?: Kasmaat) => beurs ? "≈ " : circa(maat?.markeringen);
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

/** Wat over een hele periode niet is in te delen en waarom de conclusie toch standhoudt. Hangt de conclusie ervan af, dan
    zegt `openReden` het al. */
export function periodeontvangsten(maat: Kasmaat | undefined, valuta: string | undefined, periode: string) {
  if (!maat || !(Number(maat.ontvangsten ?? 0) > 0) || maat.reden === "ontvangsten") return undefined;
  const waarom = maat.conclusie === "meer" ? "als ze meetellen, is de kas alleen hoger"
    : maat.conclusie === "minder" && "ook als ze allemaal meetellen, blijft de kas lager dan de winst";
  return `Over ${periode} is ${ontvangsten(maat, valuta)} aan ontvangsten niet in te delen${
    waarom ? `; die conclusie houdt stand: ${waarom}` : ""}.`;
}

/** Ontbrekende betalingen over een periode; jaren alleen als niet alle jaren meetellen. */
export const ontbrekendeBetalingen = (maat: Kasmaat | undefined, aantal: number) =>
  maat?.voor.length ? `vóór ${opsomming.format(maat.voor.map(n => metJaren(n, maat.voor_jaren?.[n], aantal)))}` : undefined;

export function ontvangsten(maat: Kasmaat, valuta?: string) {
  return `${miljoen(maat.ontvangsten)} miljoen${valuta ? ` ${valuta}` : ""}`;
}

/** Waarom een post niet of niet in elk jaar meetelt; een bekend nulbedrag geeft geen tekst. */
export function poststand(maat: Kasmaat | undefined, post: Kaspost, namen: Kasnamen) {
  const jaren = maat?.posten_jaren?.[post] ?? {};
  const alle = Object.values(jaren).flat().length;
  const bij = (lijst: number[]) => lijst.length < alle ? ` in ${jarenreeks(lijst)}` : "";
  return [
    jaren.ontbreekt && `ontbreekt${bij(jaren.ontbreekt)}`,
    jaren.verwerkt && `al verwerkt in de ${klein(namen.operationeel)}${bij(jaren.verwerkt)}`,
  ].filter((t): t is string => !!t);
}
