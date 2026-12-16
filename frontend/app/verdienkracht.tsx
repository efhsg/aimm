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
  verdeling?: { kostprijs: string; overig: string; verschil: string } | null;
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
      <div className="card-h"><h2>Waar blijft {nieuwste?.valuta ? `elke 100 ${nieuwste.valuta}` : "de"} omzet?</h2>{nieuwste && <p className={styles.nieuwste}>
        <span className="muted">Operationele marge {nieuwste.jaar}</span> <strong>{procent(nieuwste) ?? "Ontbreekt"}</strong></p>}</div>
      {uitkomst && (uitkomst.analyse.reden
        ? <div className="card-b">{uitkomst.analyse.reden}</div>
        : <Rapport jaren={uitkomst.analyse.jaren}/>)}
      <div className={`card-note ${styles.bron}`}>
        {uitkomst && <div>EODHD · Opgehaald op <time dateTime={uitkomst.opgehaald_op}>
          {new Date(uitkomst.opgehaald_op).toLocaleString("nl-NL", { dateStyle: "long", timeStyle: "medium" })}
        </time><br/>Niet getoetst aan het jaarverslag.
          {nieuwste && <><br/><strong>Let op:</strong> EODHD kan jaren verschillend bepalen en eenmalige posten tellen mee.
            De trend kan zelfs omgekeerd zijn.</>}</div>}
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
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary><div className="table-box">
      <table className={`table ${styles.tabel}`}>
        <caption>Bedragen in miljoenen · Marge = bedrijfsresultaat / omzet · Overige kosten = brutowinst − bedrijfsresultaat</caption>
        <tbody>{rijen.map(([label, ...cellen], i) => <tr key={i}>
          <th scope="row">{label}</th>
          {cellen.map((cel, j) => i === 0 ? <th scope="col" key={j}>{cel}</th> : <td key={j}>{cel}</td>)}
        </tr>)}</tbody>
      </table>
      <table className={`table ${styles.smal}`}>
        <caption>Bedragen in miljoenen · Marge = bedrijfsresultaat / omzet · Overige kosten = brutowinst − bedrijfsresultaat</caption>
        <tbody>{reeks.map((r, i) => <tr key={r.jaar}>
          <th scope="row">{rijen[0]![i + 1]}</th>
          <td>{rijen.slice(1).map(([naam, ...waarden], j) =>
            <div key={j}><span className="muted">{naam}</span> {waarden[i]}</div>)}</td>
        </tr>)}</tbody>
      </table>
    </div></details>
  </>;
}

/** Per jaar een staaf van 100 omzet: kosten onderop, daarboven wat overblijft. Kosten boven 100 zijn het verlies. */
function Verdeling({ reeks }: { reeks: Jaar[] }) {
  const bekend = reeks.filter(r => r.marge != null);
  const max = Math.max(100, ...bekend.map(r => 100 - Number(r.marge)));
  const schaal = 240 / max;
  const legenda = [
    ["over", "Blijft over", bekend.some(r => Number(r.marge) > 0)],
    ["verlies", "Verlies", max > 100],
    ["verschil", "Sluit niet aan", bekend.some(r => Number(r.verdeling?.verschil) > 0)],
    ["overig", "Overige kosten", bekend.some(r => r.verdeling)],
    ["kostprijs", "Kostprijs", bekend.some(r => r.verdeling)],
    ["kosten", "Alle kosten", bekend.some(r => !r.verdeling)],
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

/** De omzet als staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje. */
function Staven({ staven }: {
  staven: { jaar: number; waarde?: string | null; tekst?: string }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(0, ...waarden);
  const hoogte = 64;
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
