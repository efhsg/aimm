import type { Herkomst } from "./verdienkracht/model";

/** De periode van een cijfer: een boekjaar, de jaren van een gemiddelde, of begin en eind van een verandering. */
export type Periode = { jaar?: number; start?: string; eind?: string; jaren?: number[]; van?: Periode; tot?: Periode };
/** Eén getoond cijfer met zijn betekenis, zoals Analyse het levert; `backend/aimm/analyse/cijfer.py` beschrijft elk veld. Elke lezer toont
    wat erin staat en vult niets aan. Zonder `waarde`, `bereik` en `woorden` is het open en zegt `reden` waarom. */
export type Uitkomstcijfer = {
  begrip: string; voluit?: string; periode: Periode; peildatum?: string; basis?: string;
  waarde?: string; /** De laagste en hoogste waarde; een lezer noemt altijd beide. */ bereik?: [laag: string, hoog: string]; eenheid?: string; per?: string; woorden?: string; grens?: string; reden?: string;
  /** De rendementseis in procenten waarbij de waarde geldt. */ eis?: number; /** Wat vaststaat als de waarde naast een andere ligt. */ toets?: { woorden: string; uitleg?: string };
  status?: string; geschat?: string; opbouw?: string | true; betekenis?: string; herkomst?: Herkomst; voorbehoud?: string[];
  /** De uitkomst of het voorbehoud in enkele woorden, voor een regel naast het getal of in een grafiek. */ kort?: string[];
  /** In welk ander bedrag dit al zit. */ inbegrepen?: string; /** Velden van dezelfde kaart die niet in de waarde tellen, maar haar of de conclusie nog kunnen raken. */ buiten?: string[];
  /** Wat de vergelijking met andere jaren of de som begrenst. */ vergelijking?: string[];
  /** Wat oudere verslagen voor hetzelfde bedrag meldden. */ eerder?: string;
};
/** Wat voor elk punt van een reeks geldt. `status` gaat over de reeks als geheel en `reden` zegt waarom zij geen punten heeft. */
export type Reeks = { begrip: string; voluit?: string; eenheid?: string; per?: string; status?: string; formule?: string; reden?: string; voorbehoud?: string[]; herkomst?: Herkomst };
/** Een punt van een reeks: het cijfer zonder wat de reeks deelt. */
export type Punt = Omit<Uitkomstcijfer, "begrip">;

/** Het hele cijfer: het punt met wat zijn reeks deelt. De status van de reeks is niet die van een punt; haar voorbehoud geldt wel voor elk punt. */
export const uitReeks = ({ begrip, eenheid, voorbehoud = [] }: Reeks, punt: Punt): Uitkomstcijfer => {
  const samen = [...voorbehoud, ...punt.voorbehoud ?? []];
  return { begrip, ...eenheid && { eenheid }, ...punt, ...samen.length > 0 && { voorbehoud: samen } };
};

export const isOpen = (c: Pick<Uitkomstcijfer, "waarde" | "bereik" | "woorden">) => c.waarde == null && !c.bereik && c.woorden == null;

/** Het woord vóór een bedrag dat een grens is. */
export const grenswoord = ({ grens }: Pick<Uitkomstcijfer, "grens">) => grens ? `${grens} ` : "";
/** Hetzelfde als teken, voor in een grafiek. */
export const GRENSTEKEN: Record<string, string> = { minstens: "≥ ", hoogstens: "≤ " };
/** Een bedrag in miljoenen met zijn eenheid. De kaart kiest alleen hoeveel cijfers zij toont. */
export const inMiljoenen = (bedrag: string, { eenheid, per }: Pick<Uitkomstcijfer, "eenheid" | "per">) =>
  `${bedrag} miljoen ${eenheid}${per ? ` per ${per}` : ""}`;
/** Hoe AIMM het bedrag uit posten samenstelde, in de woorden van het cijfer. */
export const samenstelling = ({ opbouw, status }: Pick<Uitkomstcijfer, "opbouw" | "status">) => opbouw === true ? status : opbouw;
/** De waarde met hoe zij is vastgesteld. */
export const metStatus = (waarde: string, { status, geschat }: Pick<Uitkomstcijfer, "status" | "geschat">) =>
  [waarde, status, geschat].filter(Boolean).join(" · ");
