import type { Maat, Uitkomst } from "./model";
import { klein } from "./notatie";

type Analyse = Uitkomst["analyse"];

/** Hoe de uitkomst een maat van het kapitaal noemt. */
export const maatnaam = (analyse: Analyse | undefined, maat: Maat) => analyse?.kapitaal?.maten.find(([veld]) => veld === maat)?.[1] ?? "";

/** Hoe de uitkomst de inkomsten en het resultaat noemt waarop marge en rendement rusten. Een verzekeraar heeft eigen posten. */
export const postnamen = ({ kapitaal }: Analyse) => kapitaal && "teller" in kapitaal
  ? { inkomsten: kapitaal.inkomsten, resultaat: kapitaal.teller } : { inkomsten: "", resultaat: "" };

/** Hoe de uitkomst elk bedrag van winst en kas noemt. */
export const kasnamen = (analyse?: Analyse): Record<string, string> => Object.fromEntries(analyse?.winstkwaliteit?.regels ?? []);

/** De maat die de kas tegenover de winst zet, met de namen van beide bedragen. */
export const kasPerWinstnaam = (namen: Record<string, string>) => `${namen.vrij} / ${klein(namen.groepswinst ?? "")}`;
