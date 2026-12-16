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
  marge?: string;
  reden?: string;
};
type Uitkomst = { opgehaald_op: string; analyse: { reden: string | null; jaren: Jaar[] } };
type Aandeel = { id: number; code: string; naam: string; ticker: string; beurs: string };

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

  return <section className={styles.pagina}>
    <p><Link href="/">← Mijn aandelen</Link></p>
    <h1>Verdienkracht</h1>
    <p>{aandeel.naam} · {aandeel.ticker} · {aandeel.beurs}</p>
    {fout && <Melding soort="fout" kop="Ophalen mislukt.">{fout}</Melding>}
    <div className="card">
      <div className="card-h"><h2>Operationele marge volgens EODHD</h2></div>
      {uitkomst && (uitkomst.analyse.reden
        ? <div className="card-b">{uitkomst.analyse.reden}</div>
        : <Rapport jaren={uitkomst.analyse.jaren}/>)}
      <div className={`card-note ${styles.bron}`}>
        {uitkomst && <div>EODHD · Opgehaald op <time dateTime={uitkomst.opgehaald_op}>
          {new Date(uitkomst.opgehaald_op).toLocaleString("nl-NL", { dateStyle: "long", timeStyle: "medium" })}
        </time><br/>Niet getoetst aan het jaarverslag.</div>}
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

function Rapport({ jaren }: { jaren: Jaar[] }) {
  const laatste = jaren[jaren.length - 1]!.jaar;
  const eerste = Math.max(jaren[0]!.jaar, laatste - 4);
  const reeks: Jaar[] = Array.from({ length: laatste - eerste + 1 }, (_, i) =>
    jaren.find(r => r.jaar === eerste + i) ?? { jaar: eerste + i, reden: "Boekjaar ontbreekt" });
  const rijen = [
    ["Boekjaar", ...reeks.map(r => <span key={r.jaar} title={r.datum}>{r.jaar} {r.valuta}</span>)],
    ["Omzet", ...reeks.map(r => bedrag(r.omzet))],
    ["Bedrijfsresultaat", ...reeks.map(r => bedrag(r.resultaat))],
    ["Marge", ...reeks.map(r => r.reden ?? percentage.format(Number(r.marge)) + "%")],
  ];
  return <>
    <div className="card-b">
      <Grafiek reeks={reeks}/>
      <p><strong>Zelfs een volledige reeks kan de omgekeerde trend tonen.</strong> AIMM controleert niet
        of EODHD jaar- en kwartaalbedragen mengt of de omzet per jaar anders bepaalt
        (bijvoorbeeld met of zonder accijnzen). Ook eenmalige posten kunnen de trend vertekenen.</p>
    </div>
    <div className="table-box">
      <table className={`table ${styles.tabel}`}>
        <caption>Bedragen in miljoenen · Bedrijfsresultaat / omzet × 100%</caption>
        <tbody>{rijen.map(([label, ...cellen], i) => <tr key={i}>
          <th scope="row">{label}</th>
          {cellen.map((cel, j) => i === 0 ? <th scope="col" key={j}>{cel}</th> : <td key={j}>{cel}</td>)}
        </tr>)}</tbody>
      </table>
      <table className={`table ${styles.smal}`}>
        <caption>Bedragen in miljoenen · Bedrijfsresultaat / omzet × 100%</caption>
        <tbody>{reeks.map((r, i) => <tr key={r.jaar}>
          <th scope="row">{rijen[0]![i + 1]}</th>
          <td>{rijen.slice(1).map(([naam, ...waarden], j) =>
            <div key={j}><span className="muted">{naam}</span> {waarden[i]}</div>)}</td>
        </tr>)}</tbody>
      </table>
    </div>
  </>;
}

function Grafiek({ reeks }: { reeks: Jaar[] }) {
  const waarden = reeks.flatMap(r => r.marge == null ? [] : [Number(r.marge)]);
  if (!waarden.length) return <p>Geen berekenbare marge in deze periode.</p>;
  const min = Math.min(...waarden);
  const max = Math.max(...waarden);
  const bereik = Math.max(max - min, 0.4);
  const midden = (max + min) / 2;
  const y = (waarde: number) => 100 - (waarde - midden) / bereik * 160;
  const x = (i: number) => `${(i + 0.5) * 100 / reeks.length}%`;
  return <div className={styles.grafiek} aria-hidden="true">
    <svg width="100%" height="220">
      {[-0.5, 0, 0.5].map(stap => {
        const waarde = midden + stap * bereik;
        return <g key={stap}>
          <line className="price-grid" x2="100%" y1={y(waarde)} y2={y(waarde)}/>
          <text className="price-axis" x="-4" y={y(waarde) + 4} textAnchor="end">{percentage.format(waarde)}%</text>
        </g>;
      })}
      {reeks.map((r, i) => {
        const vorige = reeks[i - 1]?.marge;
        return <g key={r.jaar}>
          {r.marge != null && <>
            {vorige != null && <line className="price-path" x1={x(i - 1)} y1={y(Number(vorige))}
              x2={x(i)} y2={y(Number(r.marge))}/>}
            <circle className="price-dot" cx={x(i)} cy={y(Number(r.marge))} r="4"/>
          </>}
          <text className="price-axis" x={x(i)} y="208" textAnchor="middle">{r.jaar}</text>
        </g>;
      })}
    </svg>
  </div>;
}
