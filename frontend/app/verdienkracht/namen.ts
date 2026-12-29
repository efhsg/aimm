import { vind } from "./herkomst";
import type { Jaar, Maat, Uitkomst } from "./model";
import { klein } from "./notatie";

type Analyse = Uitkomst["analyse"];

/** Hoe de uitkomst een maat van het kapitaal noemt. */
export const maatnaam = (analyse: Analyse | undefined, maat: Maat) => analyse?.kapitaal?.maten.find(([veld]) => veld === maat)?.[1] ?? "";

/** Hoe de uitkomst elk bedrag van winst en kas noemt. */
export const kasnamen = (analyse?: Analyse): Record<string, string> => Object.fromEntries(analyse?.winstkwaliteit?.regels ?? []);

/** De maat die de kas tegenover de winst zet, met de namen van beide bedragen. */
export const kasPerWinstnaam = (namen: Record<string, string>) => `${namen.vrij} / ${klein(namen.groepswinst ?? "")}`;

/** De berekening achter een uitkomst in het recentste jaar dat haar heeft; een open jaar heeft er geen. */
const berekening = (reeks: Jaar[], pad: string[]) => reeks.map(r => vind(r, pad)).findLast(h => h?.formule);
/** De formule waarmee de uitkomst is berekend. */
export const formuleVan = (reeks: Jaar[], pad: string[]) => berekening(reeks, pad)?.formule;
/** Hoe die berekening de post op `plek` noemt. Is geen enkel jaar berekend, dan noemt de uitkomst haar niet en geldt `anders`. */
export const invoernaam = (reeks: Jaar[], pad: string[], plek: string, anders: string) =>
  berekening(reeks, pad)?.invoer?.find(i => i.pad.join(".").endsWith(plek))?.naam ?? anders;

/** Hoe de uitkomst de inkomsten, het resultaat en de groepswinst noemt, op elke kaart die ze toont. Een verzekeraar heeft eigen posten. */
export function postnamen(analyse?: Analyse) {
  const kaart = analyse?.kapitaal && "teller" in analyse.kapitaal ? analyse.kapitaal : undefined;
  return { inkomsten: kaart?.inkomsten ?? "", resultaat: kaart?.teller ?? "", groepswinst: kasnamen(analyse).groepswinst ?? "" };
}
