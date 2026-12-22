import type { Feit, Herkomst as Bron, Jaar } from "./model";
import { MIN, opsomming } from "./notatie";
import styles from "../verdienkracht.module.css";

/** De herkomst waar een pad in de jaarrij naar wijst: het laatste deel is de sleutel binnen `herkomst`. */
export function vind(rij: Jaar, pad: string[]): Bron | undefined {
  let deel: unknown = rij;
  for (const stap of pad.slice(0, -1)) deel = (deel as Record<string, unknown> | undefined)?.[stap];
  return (deel as { herkomst?: Record<string, Bron> } | undefined)?.herkomst?.[pad.at(-1)!];
}

/** Hoe het bedrag erboven is vastgesteld, als dat niet rechtstreeks uit een XBRL-post komt. */
export function Status({ tekst }: { tekst?: string }) {
  return tekst ? <small className={styles.status}>{tekst}</small> : null;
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
export function Herkomst({ rij, pad, bron, naam, eenheid, uitkomst }: {
  rij: Jaar; pad?: string[]; bron?: Bron; naam: string; eenheid?: string; uitkomst?: string;
}) {
  const h = bron ?? (pad && vind(rij, pad));
  if (!h) return null;
  return <details className={styles.uitklap}>
    <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <Inhoud rij={rij} h={h} naam={naam} eenheid={eenheid} uitkomst={uitkomst}/>
  </details>;
}

function Inhoud({ rij, h, naam, eenheid, uitkomst }: { rij: Jaar; h: Bron; naam: string; eenheid?: string; uitkomst?: string }) {
  const feiten = h.feiten ?? [];
  const samen = feiten.length > 1 && feiten.every(f => f.teken == null);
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
    {h.strategie && <p>Strategie · {h.strategie}<Berekening feiten={feiten} uitkomst={uitkomst}/></p>}
    {h.uitleg && <p>Toelichting · {h.uitleg}</p>}
    {samen && <p>Elk begrip meldt hetzelfde bedrag.</p>}
    <Feiten feiten={feiten}/>
    {h.tegenproef && <>
      <p>Controle vanuit de gerapporteerde winst<Berekening feiten={h.tegenproef.feiten}
        uitkomst={h.tegenproef.uitkomst}/></p>
      <Feiten feiten={h.tegenproef.feiten}/>
    </>}
    {h.bevestigd && h.bevestigd.length > 0 && <p>Ook bevestigd in {opsomming.format(h.bevestigd)}.</p>}
  </div>;
}

/** Rekentermen: teken +1 of −1. Teken 0 verklaart een nul; geen teken bevestigt een getelde term. */
function rekentermen(feiten: Feit[]) {
  const telt = feiten.filter(f => f.teken != null && f.teken !== 0);
  return telt.length || !feiten.some(f => f.teken == null) ? telt : feiten.slice(0, 1);
}

function Berekening({ feiten, uitkomst }: { feiten: Feit[]; uitkomst?: string }) {
  const telt = rekentermen(feiten);
  const som = uitkomst != null ? ` = ${miljoenen(uitkomst)}` : "";
  if (!telt.length) return <><br/>Berekening · 0{feiten.length > 0 && " · de feiten hieronder tellen niet mee"}</>;
  return <><br/>Berekening · {term(telt, f => f.tabel ? `${f.tabel.regel}${f.tabel.voetnoot ? " (voetnoot)" : ""}` : f.begrip)}
    <br/>In miljoenen · {term(telt, f => miljoenen(f.waarde, true))}{som}</>;
}

/** Een bedrag in miljoenen; als term staat een negatief bedrag tussen haakjes. */
function miljoenen(waarde: string, term = false) {
  const n = Number(waarde) / 1e6;
  const tekst = inMiljoenen.format(Math.abs(n));
  return n < 0 ? (term ? `(${MIN}${tekst})` : `${MIN}${tekst}`) : tekst;
}

function Feiten({ feiten }: { feiten: Feit[] }) {
  if (!feiten.length) return null;
  // Alleen naast een getelde term met teken is een feit zonder teken een bevestiging.
  const gemengd = feiten.some(f => f.teken != null && f.teken !== 0);
  return <ol className={styles.feiten}>{feiten.map((f, i) => <li key={`${f.begrip}-${f.lid ?? ""}-${f.referentie}-${f.tabel ? i : ""}`}>
    <Regel f={f}/><Bronfeit f={f} bevestigt={f.teken == null && gemengd}/></li>)}</ol>;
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

function Bronfeit({ f, bevestigt }: { f: Feit; bevestigt: boolean }) {
  const periode = f.start ? `${f.start} t/m ${f.eind}` : `per ${f.eind}`;
  const doel = f.link?.includes("filings.xbrl.org") ? "Open het feit in de iXBRL-viewer"
    : f.link?.includes("/ix?doc=") ? "Open het hoofddocument in de SEC-viewer"
    : f.link?.endsWith("-index.htm") ? "Open de indexpagina van de indiening" : "Open het hoofddocument";
  return <p>
    <code>{f.begrip}</code>{f.naam ? <> · {f.naam}</> : null}{f.lid && <> · lid <code>{f.lid}</code></>}
    {f.tabel && <><br/>{f.tabel.zin != null ? <>Zin in het tekstblok · {f.tabel.status} · “{f.tabel.zin}”</>
      : <>Tabel in het tekstblok · {f.tabel.status} · regel “{f.tabel.regel}” · kolom {f.tabel.kolom} · {f.tabel.eenheid}</>}
      <br/>{f.tabel.voetnoot ? <>Voetnoot · {f.tabel.voetnoot}</> : <>Gedrukt als {f.tabel.gedrukt}</>}</>}
    {f.teken === 0 && <><br/>Telt niet mee</>}
    {bevestigt && <><br/>Bevestigt hetzelfde bedrag · telt niet mee</>}
    <br/>{periode} · {f.valuta} {gerapporteerd.format(Number(f.waarde))} {f.tabel ? `volgens de schaal van de ${f.tabel.zin != null ? "zin" : "tabel"}` : "zoals gerapporteerd"}
    <br/>Uit {f.referentie}{f.publicatie ? <> · gepubliceerd {f.publicatie.slice(0, 10)}</>
      : f.bekend_op && <> · bekend op {f.bekend_op.slice(0, 10)}</>}
    {f.link && <><br/><a href={f.link} target="_blank" rel="noopener noreferrer">{doel}</a></>}
    {f.link_reden && <><br/>{f.link_reden}</>}
  </p>;
}
