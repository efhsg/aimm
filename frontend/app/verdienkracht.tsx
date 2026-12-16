import Link from "next/link";
import { useEffect, useState } from "react";
import { Melding } from "./melding";
import { haal } from "./toegang";
import styles from "./verdienkracht.module.css";

type Jaar = {
  jaar: number;
  datum?: string;
  valuta?: string;
  omzet?: string | null;
  resultaat?: string | null;
  kostprijs?: string | null;
  brutowinst?: string | null;
  marge?: string;
  rente?: string | null;
  overig?: string | null;
  inkomsten?: string | null;
  kosten?: string | null;
  ratio?: string;
  start?: string;
  publicatie?: string;
  referentie?: string;
  waarschuwing?: string;
  verdeling?: { kostprijs: string; overig: string; verschil: string } | null;
  reden?: string;
};
type Uitkomst = { analyse: {
  bron: string; opgehaald_op: string; grondslag?: string; verslag?: string;
  toelichting?: string; waarschuwing?: string | null;
  model: string | null; reden: string | null; jaren: Jaar[];
} };
type Aandeel = { id: number; code: string; naam: string; ticker: string; beurs: string; beursnaam: string | null };

export function Verdienkracht({ aandeel }: { aandeel: Aandeel }) {
  const [uitkomst, toon] = useState<Uitkomst>();
  const [poging, probeer] = useState(0);
  const [laden, zetLaden] = useState(true);
  const [fout, meld] = useState("");
  const { id, code } = aandeel;

  useEffect(() => {
    const controller = new AbortController();
    const signal = controller.signal;
    const query = new URLSearchParams({ code, ververs: String(poging > 0) });
    async function open() {
      zetLaden(true);
      meld("");
      try {
        const antwoord = await haal(`/api/v1/aandelen/${id}/verdienkracht?${query}`, { method: "POST", signal });
        const data = await antwoord.json();
        if (signal.aborted) return;
        if (antwoord.ok) toon(data);
        else meld(typeof data.detail === "string" ? data.detail : "Probeer het opnieuw.");
      } catch {
        if (!signal.aborted) meld("Probeer het opnieuw.");
      } finally {
        if (!signal.aborted) zetLaden(false);
      }
    }
    open();
    return () => controller.abort();
  }, [id, code, poging]);

  const bank = uitkomst?.analyse.model === "bank";
  const nieuwste = uitkomst?.analyse.reden ? undefined : uitkomst?.analyse.jaren.at(-1);

  return <section className={styles.pagina}>
    <p><Link href="/">← Mijn aandelen</Link></p>
    <h1>Verdienkracht</h1>
    <p>{aandeel.naam} · {aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs}</p>
    {fout && <Melding soort="fout" kop={uitkomst ? "Verversen mislukt." : "Ophalen mislukt."}>{fout}</Melding>}
    <div className="card">
      <div className="card-h"><h2>{bank ? "Hoeveel kost de bedrijfsvoering per 100 aan inkomsten?"
        : <>Waar blijft {nieuwste?.valuta ? `elke 100 ${nieuwste.valuta}` : "de"} omzet?</>}</h2>{nieuwste && <p className={styles.nieuwste}>
        <span className="muted">{bank ? "Kostenratio" : "Operationele marge"} {nieuwste.jaar}</span> <strong>{procent(nieuwste) ?? "Ontbreekt"}</strong></p>}</div>
      {uitkomst && (uitkomst.analyse.reden
        ? <div className="card-b">{uitkomst.analyse.reden}</div>
        : <Rapport analyse={uitkomst.analyse}/>)}
      <div className={`card-note ${styles.bron}`}>
        {uitkomst && <div>{[uitkomst.analyse.bron, uitkomst.analyse.grondslag].filter(Boolean).join(" · ")} · Opgehaald op <time dateTime={uitkomst.analyse.opgehaald_op}>
          {new Date(uitkomst.analyse.opgehaald_op).toLocaleString("nl-NL", { dateStyle: "long", timeStyle: "medium" })}
        </time>
          {uitkomst.analyse.toelichting && <><br/>{uitkomst.analyse.toelichting}</>}
          {uitkomst.analyse.waarschuwing && <><br/><strong>Let op:</strong> {uitkomst.analyse.waarschuwing}</>}
        </div>}
        {laden && <span role="status">Jaarcijfers ophalen…</span>}
        <button disabled={laden} onClick={() => probeer(poging + 1)}>Opnieuw ophalen</button>
      </div>
    </div>
  </section>;
}

const percentage = new Intl.NumberFormat("nl-NL", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const miljoenen = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 6 });

function bedrag(waarde?: string | null) {
  return waarde == null ? "—" : miljoenen.format(Number(waarde) / 1e6);
}

const ratioPercentage = new Intl.NumberFormat("nl-NL", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function procent({ marge, ratio }: Jaar) {
  if (ratio != null) return ratioPercentage.format(Number(ratio)) + "%";
  return marge == null ? undefined : percentage.format(Number(marge)) + "%";
}

/** Kort voor in de grafiek; de tabel houdt het volledige bedrag. */
function afgerond(waarde?: string | null) {
  const miljoen = Number(waarde ?? 0) / 1e6;
  return miljoen.toLocaleString("nl-NL", { maximumFractionDigits: Math.abs(miljoen) < 100 ? 1 : 0 });
}

function Rapport({ analyse }: Uitkomst) {
  const { jaren, model, verslag } = analyse;
  const laatste = jaren[jaren.length - 1]!.jaar;
  const eerste = Math.max(jaren[0]!.jaar, laatste - 4);
  const reeks: Jaar[] = Array.from({ length: laatste - eerste + 1 }, (_, i) =>
    jaren.find(r => r.jaar === eerste + i) ?? { jaar: eerste + i, reden: "Boekjaar ontbreekt" });
  if (model === "bank") return <Bankrapport reeks={reeks} verslag={verslag}/>;
  // Omzet in een andere valuta past niet op dezelfde schaal.
  const valuta = reeks.map(r => r.valuta).filter(Boolean).at(-1);
  const zelfdeValuta = (r: Jaar) => !!valuta && r.valuta === valuta;
  const opmerkingen = reeks.flatMap(r => r.reden ? `${r.jaar}: ${r.reden}` : [
    ...(r.verdeling ? [] : [`${r.jaar}: Geen bruikbare verdeling van de kosten`]),
    ...(zelfdeValuta(r) ? [] : [`${r.jaar}: Omzet in ${r.valuta}, niet op deze schaal`]),
  ]);
  const rijen = [
    ["Boekjaar", ...reeks.map(r => <span key={r.jaar} title={r.datum}>{r.jaar} {r.valuta}</span>)],
    ["Omzet", ...reeks.map(r => bedrag(r.omzet))],
    ["Kostprijs", ...reeks.map(r => bedrag(r.kostprijs))],
    ["Brutowinst", ...reeks.map(r => bedrag(r.brutowinst))],
    ["Bedrijfsresultaat", ...reeks.map(r => bedrag(r.resultaat))],
    ["Marge", ...reeks.map(r => r.reden ?? procent(r))],
  ];
  return <>
    <div className="card-b">
      <Verdeling reeks={reeks}/>
      <h3>Omzet <small className="muted">miljoenen {valuta}</small></h3>
      <Staven staven={reeks.map(r => ({
        jaar: r.jaar, waarde: zelfdeValuta(r) ? r.omzet : null, tekst: afgerond(r.omzet),
      }))}/>
      {opmerkingen.length > 0 && <ul>{opmerkingen.map(regel => <li key={regel}>{regel}</li>)}</ul>}
    </div>
    <Bedragen reeks={reeks} rijen={rijen}
      uitleg="Bedragen in miljoenen · Marge = bedrijfsresultaat / omzet · Overige kosten = brutowinst − bedrijfsresultaat"/>
  </>;
}

function Bankrapport({ reeks, verslag }: { reeks: Jaar[]; verslag?: string }) {
  const rijen = [
    ["Boekjaar", ...reeks.map(r => [r.jaar, r.valuta].join(" "))],
    ["Periode", ...reeks.map(r => r.start ? `${r.start} t/m ${r.datum}` : "—")],
    [verslag ?? "Publicatie", ...reeks.map(r => r.referentie ? <span key={r.jaar}>{r.publicatie}<br/>{r.referentie}</span> : "—")],
    ["Netto rentebaten", ...reeks.map(r => bedrag(r.rente))],
    ["Overige baten", ...reeks.map(r => bedrag(r.overig))],
    ["Totale inkomsten", ...reeks.map(r => bedrag(r.inkomsten))],
    ["Bedrijfskosten", ...reeks.map(r => bedrag(r.kosten))],
    ["Kostenratio", ...reeks.map(r => r.reden ?? procent(r))],
  ];
  return <>
    <div className="card-b">
      <p>Een lagere kostenratio betekent minder bedrijfskosten per 100 aan inkomsten.
        Wat resteert is nog geen winst.</p>
      <Staven hoogte={200} staven={reeks.map(r => ({ jaar: r.jaar, waarde: r.ratio, tekst: procent(r) }))}/>
      {reeks.slice(1).map(r => r.waarschuwing && <p key={r.jaar}>{r.waarschuwing}</p>)}
    </div>
    <Bedragen reeks={reeks} rijen={rijen}
      uitleg="Bedragen in miljoenen · Kostenratio = bedrijfskosten / totale inkomsten × 100%"/>
  </>;
}

function Bedragen({ reeks, rijen, uitleg }: {
  reeks: Jaar[]; rijen: React.ReactNode[][]; uitleg: string;
}) {
  return <details className={styles.bedragen}><summary>Bekijk bedragen</summary><div className="table-box">
      <table className={`table ${styles.tabel}`}>
        <caption>{uitleg}</caption>
        <tbody>{rijen.map(([label, ...cellen], i) => <tr key={i}>
          <th scope="row">{label}</th>
          {cellen.map((cel, j) => i === 0 ? <th scope="col" key={j}>{cel}</th> : <td key={j}>{cel}</td>)}
        </tr>)}</tbody>
      </table>
      <table className={`table ${styles.smal}`}>
        <caption>{uitleg}</caption>
        <tbody>{reeks.map((r, i) => <tr key={r.jaar}>
          <th scope="row">{rijen[0]![i + 1]}</th>
          <td>{rijen.slice(1).map(([naam, ...waarden], j) =>
            <div key={j}><span className="muted">{naam}</span> {waarden[i]}</div>)}</td>
        </tr>)}</tbody>
      </table>
    </div></details>;

}

/** Per jaar een staaf van 100 omzet: kosten onderop, daarboven wat overblijft. Kosten boven 100 zijn het verlies. */
function Verdeling({ reeks }: { reeks: Jaar[] }) {
  const bekend = reeks.filter(r => r.marge != null);
  const max = Math.max(100, ...bekend.map(r => 100 - Number(r.marge)));
  const schaal = 240 / max;
  const legenda = [
    ["kostprijs", "Kostprijs", bekend.some(r => r.verdeling)],
    ["overig", "Overige kosten", bekend.some(r => r.verdeling)],
    ["kosten", "Alle kosten", bekend.some(r => !r.verdeling)],
    ["verschil", "Sluit niet aan", bekend.some(r => Number(r.verdeling?.verschil) > 0)],
    ["over", "Blijft over", bekend.some(r => Number(r.marge) > 0)],
    ["verlies", "Verlies", max > 100],
  ] as const;

  return <>
    <p className={styles.legenda}>{legenda.map(([soort, naam, zichtbaar]) => zichtbaar &&
      <span key={soort}><i className={styles[soort]}/>{naam}</span>)}</p>
    <ol className={styles.staven}>{reeks.map(r => {
      const marge = Number(r.marge);
      const delen: [keyof typeof styles, string, number][] = r.verdeling
        ? [["kostprijs", "Kostprijs", Number(r.verdeling.kostprijs)], ["overig", "Overige kosten", Number(r.verdeling.overig)],
          ["verschil", "Sluit niet aan", Number(r.verdeling.verschil)]]
        : [["kosten", "Alle kosten", Math.max(0, 100 - marge)]];
      let hoogte = 0;
      return <li key={r.jaar}>
        <div className={styles.vak} style={{ height: 272 }}>
          {r.marge != null && delen.map(([soort, naam, deel]) => {
            const van = hoogte;
            const tot = hoogte += deel;
            return deel > 0 && <span key={soort} className={`${styles.deel} ${styles[soort]}`}
              style={{ top: 28 + (max - tot) * schaal, height: (tot - van) * schaal }}>
              <span className="visually-hidden">{naam} </span>
              <span className={(tot - van) * schaal < 18 ? "visually-hidden" : styles.getal}>{percentage.format(deel)}</span>
            </span>;
          })}
          {r.marge != null && marge !== 0 && <span className={`${styles.deel} ${marge > 0 ? styles.over : styles.verlies}`}
            style={{ top: 28 + (max - Math.max(100, 100 - marge)) * schaal, height: (marge > 0 ? Math.min(100, marge) : -marge) * schaal }}/>}
          {max > 100 && <i className={styles.nul} style={{ top: 28 + (max - 100) * schaal }}/>}
          <i className={styles.nul} style={{ top: 268 }}/>
          <strong style={{ top: r.marge == null ? 243 : 3 + (max - Math.max(100, 100 - marge)) * schaal }}>
            {procent(r) ?? "—"}</strong>
        </div>
        <span className="visually-hidden">{r.jaar}</span>
      </li>;
    })}</ol>
  </>;
}

/** Eén staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje. */
function Staven({ staven, hoogte = 64 }: {
  hoogte?: number;
  staven: { jaar: number; waarde?: string | null; tekst?: string }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(0, ...waarden);
  const min = Math.min(0, ...waarden);
  const schaal = hoogte / (max - min || 1);
  const nul = 28 + max * schaal;

  return <ol className={styles.staven}>
    {staven.map(({ jaar, waarde, tekst }) => {
      const getal = waarde == null ? undefined : Number(waarde);
      const lengte = Math.abs(getal ?? 0) * schaal;
      const onder = getal != null && getal < 0;
      return <li key={jaar}>
        <div className={styles.vak} style={{ height: hoogte + (min < 0 ? 56 : 32) }}>
          <i className={styles.nul} style={{ top: nul }}/>
          {getal != null && <i className={styles.staaf}
            style={{ top: onder ? nul : nul - lengte, height: Math.max(lengte, 1) }}/>}
          <span style={{ top: onder ? nul + lengte + 4 : nul - lengte - 25 }}>{getal == null ? "—" : tekst}</span>
        </div>
        {jaar}
      </li>;
    })}
  </ol>;
}
