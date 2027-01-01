import styles from "./bezit.module.css";
import type { Aandeel, Keuze } from "./overzicht";
import { MIN } from "./verdienkracht/notatie";
import { naarVeld } from "./waardering/model";

/** Een aantal stukken zoals Analyse het geeft: `waarde` om te tonen, `exact` om mee te boeken. Een breuk zonder einde staat in `exact` als 100/3. */
export type Aantal = { waarde: string; exact: string };
/** Wat de belegger volgens zijn boekingen van één aandeel bezit. Zonder `totaal` staat dat niet vast; `bekend` is het deel dat wel zeker is. */
export type Positie = {
  volgen: boolean; /** Het aantal boekingen. */ geboekt: number; status: "geen" | "open" | "gesloten" | "onbekend"; bekend: Aantal; totaal: Aantal | null;
  /** Elke broker met een rekening in de registratie; zonder `aantal` staat zijn stand niet vast. */ brokers: { broker: string; aantal: Aantal | null; bekend: Aantal }[]; verkocht_op: string | null; redenen: string[];
};
export type Posities = {
  brokers: string[]; rekeningen: { id: number; broker: string; naam: string }[];
  /** Per rekening de bronregels van een import die nog te controleren zijn. `zonder_aandeel`: het deel dat aan geen aandeel is toe te wijzen. */
  open: { id: number; broker: string; naam: string; open: number; zonder_aandeel: number;
    /** Per omschrijving zonder ISIN de aandelen die het kunnen zijn. */ kandidaten: { tekst: string; aandelen: { isin: string; naam: string | null; code: string | null }[]; volledig: boolean }[] }[];
  /** Per rekening de dagen waarover tussen de bevestigde exports een export ontbreekt. */
  gaten: { id: number; broker: string; naam: string; teksten: string[] }[];
  aandelen: Record<number, Positie>;
};

/** Een aantal zonder eenheid; “≈” als het een breuk zonder einde is. */
export const aantalTekst = ({ waarde, exact }: Aantal) => `${exact.includes("/") ? "≈ " : ""}${naarVeld(waarde)}`;
export const stuks = (a: Aantal) => `${aantalTekst(a)} ${a.exact === "1" ? "stuk" : "stuks"}`;
export const isNul = (a: Aantal) => a.exact === "0";
/** Een bedrag in zijn eigen valuta, met al zijn decimalen en minstens twee. */
export function geldTekst(bedrag: string, valuta: string | null) {
  const [heel, deel = ""] = bedrag.split(".") as [string, string?];
  return `${naarVeld(`${heel}.${deel.replace(/0+$/, "").padEnd(2, "0")}`).replace("-", MIN)} ${valuta ?? ""}`;
}
/** Een stand met wat er zeker van is: “150 st.”, “onbekend, 100 st. zeker” of “onbekend”. */
export const standTekst = ({ totaal, bekend }: Pick<Positie, "totaal" | "bekend">) => totaal ? `${aantalTekst(totaal)} st.` : isNul(bekend) ? "onbekend" : `onbekend, ${aantalTekst(bekend)} st. zeker`;
export const metStukken = (p: Positie) => p.brokers.filter(b => !isNul(b.bekend));

const kort = new Intl.DateTimeFormat("nl-NL", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
/** Een dag in de historie: 2 jan 2026. */
export const korteDag = (datum: string) => kort.format(new Date(`${datum}T00:00:00Z`));

/** Het aantal of de stand van een aandeel, dat zijn transacties opent. Zonder boekingen staat er niets. Bij een gekozen broker staat diens deel voorop. */
export function Positieknop({ aandeel: { naam }, positie: p, filter, open }: { aandeel: Aandeel; positie?: Positie; /** De gekozen positie. */ filter: Keuze; open: () => void }) {
  // Een open bronregel kan ook een aandeel zonder boekingen raken.
  if (!p || !p.geboekt && p.status !== "onbekend") return null;
  const deel = filter.broker && metStukken(p).find(b => b.broker === filter.broker);
  const namen = metStukken(p).map(b => b.broker).join(" + ");
  const [tekst, eronder] = p.status === "gesloten" ? ["Verkocht", korteDag(p.verkocht_op!)]
    : p.status === "onbekend" ? ["Positie onbekend", isNul(p.bekend) ? "zie transacties" : `${aantalTekst(p.bekend)} st. zeker · ${namen}`]
      : p.status === "geen" ? ["Geen stukken", ""]
        : deel ? [`${aantalTekst(deel.bekend)} van ${aantalTekst(p.bekend)} st.`, deel.broker] : [`${aantalTekst(p.bekend)} st.`, namen];
  return <button type="button" className={`${styles.positie} ${p.status === "open" ? "" : p.status === "onbekend" ? styles.onzeker : styles.stil}`} onClick={open}>
    <span className="visually-hidden">Transacties van {naam}: </span><span>{tekst}</span> {eronder && <small>{eronder}</small>}
  </button>;
}
