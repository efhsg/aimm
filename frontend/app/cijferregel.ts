import type { Punt } from "./cijfer";
import { plaats, type Uit } from "./cijferkenmerk";
import type { Lijstcijfer } from "./dialoog/cijfers";
import { KAARTEN, type Kaart } from "./dialoog/kaarten";

/** Eén regel met een cijfer: de kaart toont haar en de cijferlijst van het gesprek leest haar. */
export type Cijferregel = {
  id: string; naam: string; cijfer: Pick<Punt, "status" | "geschat">;
  /** De periode, als de naam haar niet noemt. */ jaar?: string;
  /** Wat onder de naam staat. */ bij?: string;
  /** Ontbreekt bij een open cijfer. */ bedrag?: string; /** De bedragen als er meer onder deze naam staan; `bedrag` noemt ze samen. */ bedragen?: string[];
  /** Waarom het cijfer openblijft, wat het begrenst en hoe het is berekend, in deze volgorde. */ regels: string[];
  /** Wat elders op de kaart staat, zoals de herkomst: alleen voor de lijst. */ uitleg?: string[];
  /** De cijfers waaruit het volgt. */ uit?: Uit;
};

/** De regel als cijfer in de lijst. Bij een open cijfer staan de reden en de berekening vooraan in de toelichting. */
export function lijstcijfer(kaart: Kaart, { id, naam, jaar = "", bij, bedrag, bedragen, regels, uitleg = [], uit, cijfer: { status, geschat } }: Cijferregel): Lijstcijfer {
  const tekst = [...bedrag ? [bedrag, ...regels] : ["open"], bij].filter(Boolean).join(" · ");
  const delen = [tekst, bedrag && status && !tekst.includes(status) && status].filter(Boolean).join(" · ");
  return { id, kaart: KAARTEN[kaart][1], begrip: naam, jaar, geschat: !!geschat, ...bedragen && { waarden: bedragen }, uit, vooraan: bedrag ? [] : regels,
    tekst: geschat && !delen.includes(geschat) ? `${delen} · ${geschat}` : delen, toelichting: [...new Set(uitleg)] };
}
/** De voorbehouden van een cijfer als regel in zijn toelichting. */
export const voorbehoudregel = (zinnen: string[] = []) => zinnen.length ? [`Voorbehoud · ${zinnen.join("; ")}`] : [];
/** Waar de regel op de kaart staat. */
export const plek = ({ id, bedrag, bedragen }: Pick<Cijferregel, "id" | "bedrag" | "bedragen">) => plaats(id, bedragen?.join(" · ") ?? bedrag?.split(" · ")[0] ?? "open");
