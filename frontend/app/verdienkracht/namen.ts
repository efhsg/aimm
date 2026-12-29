import type { Maat, Uitkomst } from "./model";
import { klein } from "./notatie";

type Analyse = Uitkomst["analyse"];

/** Hoe de uitkomst een maat van het kapitaal noemt. */
export const maatnaam = (analyse: Analyse | undefined, maat: Maat) => analyse?.kapitaal?.maten.find(([veld]) => veld === maat)?.[1] ?? "";

/** Hoe de uitkomst elk bedrag van winst en kas noemt. */
export const kasnamen = (analyse?: Analyse): Record<string, string> => Object.fromEntries(analyse?.winstkwaliteit?.regels ?? []);

/** De maat die de kas tegenover de winst zet, met de namen van beide bedragen. */
export const kasPerWinstnaam = (namen: Record<string, string>) => `${namen.vrij} / ${klein(namen.groepswinst ?? "")}`;

/** Hoe de uitkomst de inkomsten, het resultaat en de groepswinst noemt, op elke kaart die ze toont. Een verzekeraar heeft eigen posten. */
export function postnamen(analyse?: Analyse) {
  const kaart = analyse?.kapitaal && "teller" in analyse.kapitaal ? analyse.kapitaal : undefined;
  return { inkomsten: kaart?.inkomsten ?? "", resultaat: kaart?.teller ?? "", groepswinst: kasnamen(analyse).groepswinst ?? "" };
}
