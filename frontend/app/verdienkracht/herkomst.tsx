import type { Feit, Herkomst as Bron, Jaar } from "./model";
import { MIN, opsomming } from "./notatie";
import styles from "../verdienkracht.module.css";

/** De herkomst waar een pad in de jaarrij naar wijst: het laatste deel is de sleutel binnen `herkomst`. */
export function vind(rij: Jaar, pad: string[]): Bron | undefined {
  let deel: unknown = rij;
  for (const stap of pad.slice(0, -1)) deel = (deel as Record<string, unknown> | undefined)?.[stap];
  return (deel as { herkomst?: Record<string, Bron> } | undefined)?.herkomst?.[pad.at(-1)!];
}

const gerapporteerd = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 8 });
const inMiljoenen = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 3 });

/** De eenheid van een invoer: miljoenen in de valuta van zijn feiten, ook via een tussenliggende formule. */
function eenheidVan(rij: Jaar, h?: Bron, diepte = 0): string | undefined {
  if (!h || diepte > 5) return undefined;
  const valuta = h.feiten?.[0]?.valuta;
  if (valuta) return `miljoenen ${valuta}`;
  return h.invoer?.map(i => eenheidVan(rij, vind(rij, i.pad), diepte + 1)).find(Boolean);
}

/** Eén bedrag uitgeklapt tot zijn herkomst: begrip, vaststelling, feiten en links. */
export function Herkomst({ rij, pad, bron, naam, eenheid }: {
  rij: Jaar; pad?: string[]; bron?: Bron; naam: string; eenheid?: string;
}) {
  const h = bron ?? (pad && vind(rij, pad));
  if (!h) return null;
  return <details className={styles.uitklap}>
    <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <Inhoud rij={rij} h={h} naam={naam} eenheid={eenheid}/>
  </details>;
}

function Inhoud({ rij, h, naam, eenheid }: { rij: Jaar; h: Bron; naam: string; eenheid?: string }) {
  const feiten = h.feiten ?? [];
  const samen = feiten.length > 1 && feiten.every(f => f.teken == null);
  // Teken 0: het feit verklaart het bedrag, maar telt niet mee.
  const telt = feiten.filter(f => f.teken !== 0);
  return <div className={styles.herkomstblok}>
    <p><strong>{naam}</strong>{eenheid && <> · {eenheid}</>}</p>
    {h.reden != null && <p>Open · {h.reden}</p>}
    {h.formule && <>
      <p>Berekening · {h.formule}</p>
      <ul>{h.invoer?.map(i => {
        const invoer = vind(rij, i.pad);
        return <li key={i.pad.join(".")}>{invoer
          ? <details><summary>{i.naam}</summary>
            <Inhoud rij={rij} h={invoer} naam={i.naam} eenheid={eenheidVan(rij, invoer)}/></details>
          : <>{i.naam} · geen vastgelegde herkomst</>}</li>;
      })}</ul>
    </>}
    {h.strategie && <p>Strategie · {h.strategie}
      {telt.length > 0 && <><br/>Berekening · {term(telt, f => f.begrip)}
        <br/>In miljoenen · {term(telt, f => inMiljoenen.format(Number(f.waarde) / 1e6))}</>}
      {telt.length === 0 && <><br/>Berekening · 0{feiten.length > 0 && " · de feiten hieronder tellen niet mee"}</>}</p>}
    {h.uitleg && <p>Toelichting · {h.uitleg}</p>}
    {samen && <p>Elk begrip meldt hetzelfde bedrag.</p>}
    {feiten.length > 0 && <ol className={styles.feiten}>{feiten.map(f => <li key={`${f.begrip}-${f.lid ?? ""}-${f.referentie}`}><Regel f={f}/><Bronfeit f={f}/></li>)}</ol>}
    {h.bevestigd && h.bevestigd.length > 0 && <p>Ook bevestigd in {opsomming.format(h.bevestigd)}.</p>}
  </div>;
}

function term(feiten: Feit[], tekst: (f: Feit) => string) {
  return feiten.map((f, i) => `${f.teken != null && f.teken < 0 ? ` ${MIN} ` : i ? " + " : ""}${tekst(f)}`).join("");
}

/** Hoe AIMM het begrip vaststelt: de tabelregel, of het anker of de rekenrelatie uit de publicatie. */
function Regel({ f }: { f: Feit }) {
  if (f.regel) return <p>Tabelregel · <code>{f.regel.tabel} · {f.regel.pad}</code></p>;
  if (!f.bewijs) return null;
  return <p>Eigen begrip van de publicatie
    {f.bewijs.ankers.map(([breed, smal]) => <span key={`${breed}${smal}`}><br/>Anker · {breed} → {smal}</span>)}
    {f.bewijs.rekenrelaties.map(([post, totaal, gewicht]) =>
      <span key={`${post}${totaal}`}><br/>Rekenrelatie · {post} → {totaal} ({Number(gewicht) < 0 ? MIN : "+"}1)</span>)}
  </p>;
}

function Bronfeit({ f }: { f: Feit }) {
  const periode = f.start ? `${f.start} t/m ${f.eind}` : `per ${f.eind}`;
  const doel = f.link?.includes("filings.xbrl.org") ? "Open het feit in de iXBRL-viewer"
    : f.link?.includes("/ix?doc=") ? "Open het hoofddocument in de SEC-viewer"
    : f.link?.endsWith("-index.htm") ? "Open de indexpagina van de indiening" : "Open het hoofddocument";
  return <p>
    <code>{f.begrip}</code>{f.naam ? <> · {f.naam}</> : null}{f.lid && <> · lid <code>{f.lid}</code></>}
    {f.teken === 0 && <><br/>Telt niet mee</>}
    <br/>{periode} · {f.valuta} {gerapporteerd.format(Number(f.waarde))} zoals gerapporteerd
    <br/>Uit {f.referentie}{f.publicatie ? <> · gepubliceerd {f.publicatie.slice(0, 10)}</>
      : f.bekend_op && <> · bekend op {f.bekend_op.slice(0, 10)}</>}
    {f.link && <><br/><a href={f.link} target="_blank" rel="noopener noreferrer">{doel}</a></>}
    {f.link_reden && <><br/>{f.link_reden}</>}
  </p>;
}
