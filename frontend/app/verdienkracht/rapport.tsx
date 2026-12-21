import type { Jaar, Periodecijfers, Uitkomst } from "./model";
import { afgerond, bedragNotatie, bereik, perTekst, percentage, procent } from "./notatie";
import { Bedragen, Breuken, Bronpost, type Kolom } from "./bronverantwoording";
import { Staven } from "./grafieken";
import styles from "../verdienkracht.module.css";

export function Rapport({ analyse, gemiddeld }: Uitkomst & { gemiddeld?: Periodecijfers["marge"] }) {
  const { jaren: reeks, model, eenheid } = analyse;
  if (model === "bank") return <Bankrapport reeks={reeks} analyse={analyse}/>;
  // Omzet in een andere valuta past niet op dezelfde schaal.
  const valuta = reeks.filter(r => r.omzet != null).map(r => r.omloopbasis?.valuta ?? r.valuta).filter(Boolean).at(-1);
  const zelfdeValuta = (r: Jaar) => !!valuta && (r.omloopbasis?.valuta ?? r.valuta) === valuta;
  const toonMarge = reeks.some(r => r.marge != null);
  const toonOmzet = reeks.some(r => r.omzet != null);
  const opmerkingen = perTekst(reeks.flatMap(r => [
    ...(r.reden ? [[String(r.jaar), r.reden] as [string, string]] : []),
    ...(r.omzet != null && !zelfdeValuta(r)
      ? [[String(r.jaar), `Omzet in ${r.omloopbasis?.valuta ?? r.valuta}, niet op deze schaal`] as [string, string]] : []),
  ]));
  const bedrag = bedragNotatie(reeks.flatMap(r => [r.omzet, r.kostprijs, r.brutowinst, r.resultaat]));
  const kolommen: Kolom[] = [
    ["Netto-omzet", r => <>{bedrag(r.omzet)}<Bronpost rij={r} veld="omzet" naam="Netto-omzet"/></>],
  ];
  if (reeks.some(r => r.brutowinst != null)) {
    kolommen.push(
      ["Kostprijs", r => <>{bedrag(r.kostprijs)}<Bronpost rij={r} veld="kostprijs" naam="Kostprijs"/></>],
      ["Brutowinst", r => <>{bedrag(r.brutowinst)}<Bronpost rij={r} veld="brutowinst" naam="Brutowinst"/></>],
    );
  }
  kolommen.push(["Bedrijfsresultaat", r => <>{bedrag(r.resultaat)}<Bronpost rij={r} veld="resultaat" naam="Bedrijfsresultaat"/></>]);
  return <>
    <div className="card-b">
      {toonMarge && <Verdeling reeks={reeks} eenheid={eenheid} gemiddeld={gemiddeld}/>}
      {toonOmzet && <>
        <h3>Omzet <small className="muted">miljoenen {valuta}</small></h3>
        <Staven hoogte={36} staven={reeks.map((r, i) => ({
          jaar: r.jaar, waarde: zelfdeValuta(r) ? r.omzet : null, tekst: afgerond(r.omzet), breuk: i > 0 && !!r.breuk,
        }))}/>
      </>}
      <Breuken reeks={reeks}/>
      {opmerkingen.length > 0 && <ul>{opmerkingen.map(([jaren, tekst]) => <li key={tekst}>{jaren}: {tekst}</li>)}</ul>}
    </div>
    <Bedragen reeks={reeks} kolommen={kolommen} analyse={analyse}/>
  </>;
}

function Bankrapport({ reeks, analyse }: Uitkomst & { reeks: Jaar[] }) {
  const { eenheid } = analyse;
  const toonGrafiek = reeks.some(r => r.ratio != null);
  const bedrag = bedragNotatie(reeks.flatMap(r => [r.rente, r.overig, r.inkomsten, r.kosten]));
  const kolommen: Kolom[] = [
    ["Netto rentebaten", r => <>{bedrag(r.rente)}<Bronpost rij={r} veld="rente" naam="Netto rentebaten"/></>],
    ["Overige baten", r => <>{bedrag(r.overig)}<Bronpost rij={r} veld="overig" naam="Overige baten"/></>],
    ["Totale inkomsten", r => <>{bedrag(r.inkomsten)}<Bronpost rij={r} veld="inkomsten" naam="Totale inkomsten"/></>],
    ["Bedrijfskosten", r => <>{bedrag(r.kosten)}<Bronpost rij={r} veld="kosten" naam="Bedrijfskosten"/></>],
  ];
  return <>
    <div className="card-b">
      <p>{analyse.duiding}</p>
      {toonGrafiek && <>
        <p className={styles.legenda}>
          <span><i className={styles.staaf}/>Bedrijfskosten</span>
          <span><i className={styles.geheel}/>Totale inkomsten = 100</span>
        </p>
        <Staven hoogte={200} geheel={100} staven={reeks.map((r, i) => ({
          jaar: r.jaar, waarde: r.ratio, tekst: procent(r, eenheid), breuk: i > 0 && !!r.breuk,
        }))}/>
      </>}
      <Breuken reeks={reeks}/>
    </div>
    <Bedragen reeks={reeks} kolommen={kolommen} analyse={analyse} open={!toonGrafiek}/>
  </>;
}

/** Per jaar een staaf van 100 omzet: kosten onderop, daarboven wat overblijft. Kosten boven 100 zijn het verlies. */
function Verdeling({ reeks, eenheid, gemiddeld }: { reeks: Jaar[]; eenheid: string; gemiddeld?: Periodecijfers["marge"] }) {
  const bekend = reeks.filter(r => r.marge != null);
  const max = Math.max(100, ...bekend.map(r => Number(r.kostenpercentage)));
  const schaal = 240 / max;
  const legenda = [
    ["kostprijs", "Kostprijs", bekend.some(r => r.verdeling)],
    ["overig", "Overige kosten per saldo", bekend.some(r => r.verdeling)],
    ["kosten", "Alle kosten", bekend.some(r => !r.verdeling)],
    ["verschil", "Sluit niet aan", bekend.some(r => Number(r.verdeling?.verschil) > 0)],
    ["over", "Blijft over", bekend.some(r => Number(r.marge) > 0)],
    ["verlies", "Verlies", max > 100],
  ] as const;
  // Het vergelijkingspunt in de grafiek: bij een gemiddelde marge begint "blijft over" op deze hoogte.
  // Een gemiddeld verlies krijgt geen lijn: die zou door de percentages boven de staven lopen.
  const lijn = Number(gemiddeld?.gemiddeld) > 0 ? Number(gemiddeld?.gemiddeld) : undefined;

  return <>
    <p className={styles.legenda}>{legenda.map(([soort, naam, zichtbaar]) => zichtbaar &&
      <span key={soort}><i className={styles[soort]}/>{naam}</span>)}
      {lijn != null && <span><i className={styles.gemiddeld}/>Gemiddeld blijft {percentage(lijn)}{eenheid} over
        {" "}({bereik(gemiddeld?.gemiddeld_jaren)})</span>}</p>
    <ol className={styles.staven}>{reeks.map((r, i) => {
      const marge = Number(r.marge);
      const delen: [keyof typeof styles, string, number][] = r.verdeling
        ? [["kostprijs", "Kostprijs", Number(r.verdeling.kostprijs)], ["overig", "Overige kosten per saldo", Number(r.verdeling.overig)],
          ["verschil", "Sluit niet aan", Number(r.verdeling.verschil)]]
        : [["kosten", "Alle kosten", Math.max(0, Number(r.kostenpercentage))]];
      let hoogte = 0;
      return <li key={r.jaar} className={i > 0 && r.breuk ? styles.breuk : undefined}>
        <div className={styles.vak} style={{ height: 272 }}>
          {r.marge != null && delen.map(([soort, naam, deel]) => {
            const van = hoogte;
            const tot = hoogte += deel;
            return deel > 0 && <span key={soort} className={`${styles.deel} ${styles[soort]}`}
              style={{ top: 28 + (max - tot) * schaal, height: (tot - van) * schaal }}>
              <span className="visually-hidden">{naam} </span>
              <span className={(tot - van) * schaal < 18 ? "visually-hidden" : styles.getal}>{percentage(deel)}</span>
            </span>;
          })}
          {r.marge != null && marge !== 0 && <span className={`${styles.deel} ${marge > 0 ? styles.over : styles.verlies}`}
            style={{ top: 28 + (max - Math.max(100, Number(r.kostenpercentage))) * schaal, height: (marge > 0 ? Math.min(100, marge) : -marge) * schaal }}/>}
          {max > 100 && <i className={styles.nul} style={{ top: 28 + (max - 100) * schaal }}/>}
          <i className={styles.nul} style={{ top: 268 }}/>
          {lijn != null && <i className={styles.gemiddeld} style={{ top: 28 + (max - 100 + lijn) * schaal }}/>}
          <strong style={{ top: r.marge == null ? 243 : 3 + (max - Math.max(100, Number(r.kostenpercentage))) * schaal }}>
            {procent(r, eenheid) ?? "—"}</strong>
        </div>
        <span>{r.jaar}</span>
      </li>;
    })}</ol>
  </>;
}
