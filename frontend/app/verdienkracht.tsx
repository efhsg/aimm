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

  const nieuwste = uitkomst?.analyse.reden ? undefined : uitkomst?.analyse.jaren.at(-1);

  return <section className={styles.pagina}>
    <p><Link href="/">← Mijn aandelen</Link></p>
    <h1>Verdienkracht</h1>
    <p>{aandeel.naam} · {aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs}</p>
    {fout && <Melding soort="fout" kop="Ophalen mislukt.">{fout}</Melding>}
    <div className="card">
      <div className="card-h"><h2>Operationele marge volgens EODHD</h2>{nieuwste && <p className={styles.nieuwste}>
        <span className="muted">{nieuwste.jaar}</span> <strong>{procent(nieuwste) ?? "Ontbreekt"}</strong></p>}</div>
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

function procent({ marge }: Jaar) {
  return marge == null ? undefined : percentage.format(Number(marge)) + "%";
}

/** Kort voor in de grafiek; de tabel houdt het volledige bedrag. */
function afgerond(waarde?: string | null) {
  const miljoen = Number(waarde ?? 0) / 1e6;
  return miljoen.toLocaleString("nl-NL", { maximumFractionDigits: Math.abs(miljoen) < 100 ? 1 : 0 });
}

function Rapport({ jaren }: { jaren: Jaar[] }) {
  const laatste = jaren[jaren.length - 1]!.jaar;
  const eerste = Math.max(jaren[0]!.jaar, laatste - 4);
  const reeks: Jaar[] = Array.from({ length: laatste - eerste + 1 }, (_, i) =>
    jaren.find(r => r.jaar === eerste + i) ?? { jaar: eerste + i, reden: "Boekjaar ontbreekt" });
  // Omzet in een andere valuta past niet op dezelfde schaal.
  const valuta = reeks.map(r => r.valuta).filter(Boolean).at(-1);
  const zelfdeValuta = (r: Jaar) => !!valuta && r.valuta === valuta;
  const opmerkingen = reeks.flatMap(r => r.reden ? `${r.jaar}: ${r.reden}`
    : zelfdeValuta(r) ? [] : `${r.jaar}: Omzet in ${r.valuta}, niet op deze schaal`);
  const rijen = [
    ["Boekjaar", ...reeks.map(r => <span key={r.jaar} title={r.datum}>{r.jaar} {r.valuta}</span>)],
    ["Omzet", ...reeks.map(r => bedrag(r.omzet))],
    ["Bedrijfsresultaat", ...reeks.map(r => bedrag(r.resultaat))],
    ["Marge", ...reeks.map(r => r.reden ?? procent(r))],
  ];
  return <>
    <div className="card-b">
      <Staven kop="Marge" eenheid="% van de omzet" staven={reeks.map(r => ({
        jaar: r.jaar, waarde: r.marge, tekst: procent(r),
      }))}/>
      <Staven kop="Omzet" eenheid={`miljoenen ${valuta ?? ""}`} laag staven={reeks.map(r => ({
        jaar: r.jaar, waarde: zelfdeValuta(r) ? r.omzet : null, tekst: afgerond(r.omzet),
      }))}/>
      {opmerkingen.length > 0 && <ul>{opmerkingen.map(regel => <li key={regel}>{regel}</li>)}</ul>}
      <p><strong>Zelfs een volledige reeks kan de omgekeerde trend tonen.</strong> AIMM controleert niet
        of EODHD jaar- en kwartaalbedragen mengt of de omzet per jaar anders bepaalt
        (bijvoorbeeld met of zonder accijnzen). Ook eenmalige posten kunnen de trend vertekenen.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary><div className="table-box">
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
    </div></details>
  </>;
}

/** Eén staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje. */
function Staven({ kop, eenheid, laag, staven }: {
  kop: string;
  eenheid: string;
  laag?: boolean;
  staven: { jaar: number; waarde?: string | null; tekst?: string }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(0, ...waarden);
  const hoogte = laag ? 64 : 160;
  const min = Math.min(0, ...waarden);
  const schaal = hoogte / (max - min || 1);
  const nul = 28 + max * schaal;

  return <section className={laag ? styles.laag : undefined}>
    <h3>{kop} <small className="muted">{eenheid}</small></h3>
    <ol className={styles.staven}>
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
    </ol>
  </section>;
}
