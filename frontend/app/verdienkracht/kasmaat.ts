import type { Jaar, Kasmaat, Kaspost } from "./model";
import { jarenreeks, miljoen, opsomming } from "./notatie";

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

/** De conclusie uit de analyse in woorden; bij een open conclusie wat de vergelijking nog kan veranderen. */
export function conclusie(maat: Kasmaat | undefined, valuta?: string) {
  if (!maat?.conclusie) return undefined;
  if (maat.conclusie !== "open") return CONCLUSIE[maat.conclusie];
  const reden = maat.reden === "grens" ? "alleen een bovengrens is bekend"
    : maat.reden === "ontvangsten"
    ? `${ontvangsten(maat, valuta)} aan ontvangsten is niet in te delen`
    : maat.reden === "betalingen" ? `de ${opsomming.format(maat.voor)} ontbreken`
    : maat.onzeker[0]?.replace(/^./, c => c.toLowerCase());
  return `Conclusie open: ${reden}`;
}

/** Hoe een bedrag of uitkomst is vastgesteld, overal met dezelfde woorden. */
export const markering = (lijst?: string[]) => lijst?.length ? lijst.join(" · ") : undefined;

/** Wat ontbreekt en wat niet is in te delen, bij elk getal hetzelfde. Jaren alleen als niet alle jaren meetellen. */
export function voorbehoud(maat: Kasmaat | undefined, valuta?: string, jaren?: number[]) {
  if (!maat) return [];
  const voor = maat.voor.map(naam => {
    const bij = maat.voor_jaren?.[naam];
    return bij && jaren && bij.length < jaren.length ? `${naam} (${jarenreeks(bij)})` : naam;
  });
  return [
    voor.length > 0 && `vóór ${opsomming.format(voor)}`,
    ...maat.onzeker.map(t => t.replace(/^./, c => c.toLowerCase())),
    maat.ontvangsten != null && Number(maat.ontvangsten) > 0 && `${ontvangsten(maat, valuta)} aan ontvangsten niet in te delen`,
  ].filter((t): t is string => !!t);
}

function ontvangsten(maat: Kasmaat, valuta?: string) {
  return `${miljoen(maat.ontvangsten)} miljoen${valuta ? ` ${valuta}` : ""}`;
}

/** Waarom een post niet of niet in elk jaar meetelt; een bekend nulbedrag geeft geen tekst. */
export function poststand(maat: Kasmaat | undefined, post: Kaspost) {
  const jaren = maat?.posten_jaren?.[post] ?? {};
  const alle = Object.values(jaren).flat().length;
  const bij = (lijst: number[]) => lijst.length < alle ? ` in ${jarenreeks(lijst)}` : "";
  return [
    jaren.ontbreekt && `ontbreekt${bij(jaren.ontbreekt)}`,
    jaren.verwerkt && `al verwerkt in de operationele kasstroom${bij(jaren.verwerkt)}`,
  ].filter((t): t is string => !!t);
}
