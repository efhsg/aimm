import { useState } from "react";
import styles from "./aandelen.module.css";
import type { Notering } from "./overzicht";

export type Optie = { notering: Notering; beursnaam: string | null; bewijs: string | null; /** De notering die de applicatie voorstelt. */ voorstel: boolean; primair: boolean; ontbreekt: string[] };
export type Groep = { naam: string; isin: string; opties: Optie[]; uitleg: string | null };

const landen = new Intl.DisplayNames("nl", { type: "region", fallback: "none" });

/** Het land uit de eerste twee letters van de ISIN. */
function land(isin: string) {
  return /^[A-Z]{2}/.test(isin) ? landen.of(isin.slice(0, 2)) : undefined;
}

/** De beursnaam met de broncode erachter, tenzij die hetzelfde zegt; zonder bekende naam alleen de code. */
export function Beurs({ naam, code }: { naam: string | null; code: string }) {
  if (!naam || naam.toUpperCase() === code) return <>{naam ?? code}</>;
  return <>{naam} <small className={`muted ${styles.code}`}>{code}</small></>;
}

/** De noteringen van één ISIN: eerst de primaire en anders de eerste die te kiezen is, de rest na een klik. */
export function Noteringen({ groep, alles, bezig, keuze, kies }: {
  groep: Groep;
  alles: boolean;
  bezig: boolean;
  keuze?: Optie;
  kies: (optie: Optie) => void;
}) {
  const [open, zetOpen] = useState(alles);
  const eerste = groep.opties.findIndex(o => o.bewijs);
  const compact = eerste < 0 ? groep.opties : groep.opties.filter((o, i) => i <= eerste || o.primair || o === keuze);
  const meer = groep.opties.length - compact.length;

  return (
    <fieldset disabled={bezig}>
      <legend>{[groep.naam, groep.isin, land(groep.isin)].filter(Boolean).join(" · ")}</legend>
      <div className={`${styles.regel} muted`}>
        <span/><span>Ticker</span><span>Beurs</span><span>Valuta</span>
      </div>
      {(open ? groep.opties : compact).map((optie) => (
        <label className={styles.regel} key={groep.opties.indexOf(optie)}>
          {optie.bewijs ? <input type="radio" name="notering" checked={keuze === optie}
            onChange={() => kies(optie)}/> : <span/>}
          <span>{optie.notering.ticker}</span>
          <span><Beurs naam={optie.beursnaam} code={optie.notering.beurs}/></span>
          <span>{optie.notering.valuta}</span>
          {optie.primair && <strong>Primair</strong>}
          {optie.ontbreekt.map(veld => <small key={veld} className={styles.ontbreekt}>{veld} ontbreekt</small>)}
        </label>
      ))}
      {!alles && meer > 0 && <button type="button" className={styles.meer} aria-expanded={open}
        onClick={() => zetOpen(!open)}>
        {open ? "Andere noteringen verbergen"
          : `${meer} andere ${meer === 1 ? "notering" : "noteringen"} tonen`}
        <span className="visually-hidden"> van {groep.naam || groep.isin}</span>
      </button>}
    </fieldset>
  );
}
