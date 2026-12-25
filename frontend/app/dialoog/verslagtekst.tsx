import type { Gekozen } from "./kaarten";
import styles from "./dialoog.module.css";

/** Een letterlijke passage uit het jaarverslag met haar plaats. `voor` en `na` zijn de tekst eromheen; die gaat niet mee naar de specialist. */
export type Passage = {
  nummer: number; onderwerp: "klant" | "concurrentie"; koppen: string[]; plaats: string; blad: string | null;
  voor: string; tekst: string; na: string; link: string | null;
};
/** De tekst uit het nieuwste jaarverslag over klant en concurrentie, of waarom die ontbreekt. */
export type Verslagtekst = {
  passages: Passage[]; reden: string | null; naam?: string; jaar?: number; referentie?: string; publicatie?: string | null;
  link?: string | null; beperking?: string;
};
/** Een passage waarnaar een antwoord verwijst, zoals zij bij het versturen is vastgelegd. */
export type Aangehaald = Passage & { naam: string };

/** Alleen bij deze kaart gaat verslagtekst mee; dezelfde regel geldt bij het versturen (backend/aimm/dialoog.py). */
export const metVerslagtekst = (kaarten: Gekozen[]) => kaarten.some(k => k.id === "klant");

/** Wat er meegaat in één zin, of waarom er niets meegaat. */
export function meegaand(verslag?: Verslagtekst | null) {
  if (!verslag?.passages.length) return `Geen. ${verslag?.reden ?? "Bij deze cijfers is geen verslagtekst vastgelegd."}`;
  const aantal = verslag.passages.length;
  return `${aantal} ${aantal === 1 ? "passage" : "passages"} uit het ${verslag.naam}`;
}

/** Een verslagverwijzing in een antwoord: de specialist kreeg haar als link met een t. */
export const passageVan = (href: string) => /^aimm:([0-9a-f]{4}-t\d+)$/.exec(href)?.[1];
/** Waar een passage in de vastgelegde gegevens staat. */
export const passageplek = (nummer: number) => `passage-${nummer}`;
export const VERSLAGPLEK = "verslagtekst";

/** De passages met hun vindplaats, elk open te klappen met de tekst eromheen. */
export function Verslagpassages({ verslag }: { verslag?: Verslagtekst | null }) {
  return <section data-bewijs={VERSLAGPLEK} aria-label="Tekst uit het jaarverslag" className={`card ${styles.verslag}`}>
    <div className="card-h"><h2>Tekst uit het jaarverslag</h2></div>
    <div className="card-b">
      <p>{verslag?.passages.length ? <><strong>{meegaand(verslag)}</strong>, {verslag.publicatie ? `gepubliceerd op ${verslag.publicatie}` : "publicatiedatum onbekend in het ESEF-register"}. De specialist krijgt de tekst
        naast de streep letterlijk; de tekst eromheen staat er alleen voor jou.</> : meegaand(verslag).replace(/^Geen\. /, "")}</p>
      {!!verslag?.passages.length && verslag.beperking && <p className="muted">{verslag.beperking}</p>}
      {verslag?.link && <p><a href={verslag.link} target="_blank" rel="noreferrer">Open de publicatie</a> <span className="muted">{verslag.referentie}</span></p>}
      {verslag?.passages.map(p => <details key={p.nummer} data-bewijs={passageplek(p.nummer)} className={styles.passage}>
        <summary><strong>{p.plaats}</strong> · {p.onderwerp} · {p.koppen.slice(-2).join(" › ") || "zonder kop"}</summary>
        <p className="muted">{p.koppen.join(" › ")}{p.blad && ` · ${p.blad}`}</p>
        {p.voor && <p className="muted">… {p.voor}</p>}
        <blockquote>{p.tekst}</blockquote>
        {p.na && <p className="muted">{p.na} …</p>}
        {p.link && <p><a href={p.link} target="_blank" rel="noreferrer">Open op deze plaats in het {verslag.naam}</a></p>}
      </details>)}
    </div>
  </section>;
}
