import type { Kaart } from "./dialoog/kaarten";

/** Andere cijfers, elk met de kaart die het toont. */
export type Uit = (readonly [kaart: Kaart, begrip: string, jaar?: number | string])[];

/** Waaraan een getoond cijfer te herkennen is, zodat een gesprek ernaar kan verwijzen. De kaart die het cijfer toont, wijst het aan;
    `leesCijfers` (dialoog/cijfers.tsx) leest waarde, eenheid, status en herkomst uit dezelfde weergave. */
export const cijfer = (begrip: string, jaar: number | string = "", bij: {
  /** De waarde met haar status, als de tekst van het element zelf daar niet voor volstaat. */ tekst?: string;
  /** Hoe het bedrag is vastgesteld, als dat niet bij het bedrag staat. */ status?: string | false;
  /** Of het cijfer volgens de uitkomst is geschat. */ geschat?: boolean;
  /** De cijfers waaruit dit cijfer volgt. Hun herkomst en voorbehoud gelden dan ook hier. */ uit?: Uit;
  /** Hoe het cijfer is berekend, als dat niet bij het cijfer staat. */ uitleg?: string | false;
  /** Wat het cijfer begrenst, met elke zin op een eigen regel. De kaart toont elk van die zinnen zelf ook, zoals met `Grenzen`. */ voorbehoud?: string | false;
} = {}) => ({ "data-cijfer": begrip, "data-jaar": String(jaar), "data-tekst": bij.tekst, "data-status": bij.status || undefined, "data-geschat": bij.geschat ? "" : undefined,
  "data-uitleg": bij.uitleg || undefined, "data-voorbehoud": bij.voorbehoud || undefined, "data-uit": bij.uit && JSON.stringify(bij.uit) });
/** Per plaats van een cijfer in de jaarrij, zoals `kapitaal.marge`: voor welke jaren de vergelijking begrensd is en waarom. Analyse beslist dat. */
export type Jaargrenzen = Record<string, { jaren: number[]; tekst: string }[]>;
/** Wat Analyse bij dit cijfer in dit jaar voorbehoudt: wat voor het bedrag zelf geldt en wat van de gekozen periode afhangt. */
export const jaargrens = ({ grenzen }: { grenzen?: Jaargrenzen[] }, pad: string, jaar: number) =>
  grenzen?.flatMap(per => per[pad] ?? []).filter(g => g.jaren.includes(jaar)).map(g => g.tekst).join("\n");
/** Dezelfde grenzen van elk getoond jaarbedrag van een kaart, per jaar elke zin één keer. */
export const voorbehoudregels = (analyse: { grenzen?: Jaargrenzen[] }, jaren: number[], paden: string[]) =>
  jaren.flatMap(jaar => [...new Set(paden.flatMap(pad => jaargrens(analyse, pad, jaar)?.split("\n") ?? []))].flatMap((tekst): [number, string][] => tekst ? [[jaar, tekst]] : []));
/** De plek van een cijfer dat elke lezer rechtstreeks uit de uitkomst haalt: alleen om het op de kaart aan te wijzen. */
export const plaats = (id: string, waarde: string) => ({ "data-cijfer-id": id, "data-waarde": waarde });
/** Een balk of waarde in een grafiek die dit cijfer toont; zijn herkomst staat elders op dezelfde kaart. */
export const beeld = (begrip: string, jaar: number | string) => ({ "data-beeld": `${begrip}|${jaar}` });
/** Technisch bewijs: het staat bij de herkomst op het scherm, niet in de korte toelichting bij een cijfer. */
export const BEWIJS = { "data-bewijspost": "" };
