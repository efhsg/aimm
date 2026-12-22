import type { Jaar, Uitkomst } from "./model";
import { MIN, bedragNotatie, jarenreeks, miljoen, perTekst } from "./notatie";
import { Herkomst } from "./herkomst";
import styles from "../verdienkracht.module.css";

/** Hoe het bedrag erboven is vastgesteld, als dat niet rechtstreeks uit een XBRL-post komt. */
function Status({ tekst }: { tekst?: string }) {
  return tekst ? <small className={styles.status}>{tekst}</small> : null;
}

/** Bruto kasinvesteringen tegenover de geschatte vervangingsbehoefte, per jaar en gemiddeld over de periode. */
export function Herinvestering({ analyse, periode }: Uitkomst & { periode: number }) {
  const { regels, perioden } = analyse.herinvestering ?? {};
  const selectie = perioden?.[periode];
  if (!regels || !selectie) return null;
  const reeks = analyse.jaren;
  const waarde = ({ kas, herinvestering }: Jaar, veld: string) =>
    veld === "verschil" ? herinvestering?.verschil : kas?.bedragen?.[veld];
  const notatie = bedragNotatie(reeks.flatMap(r => regels.map(([veld]) => waarde(r, veld))));
  const bedrag = (w?: string) => notatie(w).replace(/^-/, MIN);
  const grens = ({ herinvestering }: Jaar, veld: string) => !herinvestering?.grens ? ""
    : veld === "vervanging" ? "hoogstens " : veld === "verschil" ? "minstens " : "";
  const valutas = [...new Set(reeks.flatMap(r => r.kas?.bedragen && r.kas.valuta ? [r.kas.valuta] : []))];
  const { gemiddelden, jaren } = selectie;
  return <div className="card" id="herinvestering">
    <div className="card-h"><h2>Groei en herinvestering</h2></div>
    <div className="table-box">
      <table className={`table ${styles.kas}`}>
        <caption>Bedragen in miljoenen{valutas.length === 1 && ` ${valutas[0]}`}</caption>
        <thead><tr><th scope="col">Boekjaar</th>
          {reeks.map(({ jaar, kas }) => <th className="num" scope="col" key={jaar}>{jaar}{valutas.length > 1 && ` ${kas?.valuta ?? ""}`}</th>)}
          {gemiddelden && <th className="num" scope="col">Gemiddeld{valutas.length > 1 && ` ${selectie.valuta}`}<br/>{jarenreeks(jaren)}</th>}
        </tr></thead>
        <tbody>{regels.map(([veld, naam]) => <tr key={veld} className={veld === "verschil" ? styles.vrij : undefined}>
          <th scope="row">{naam.replace("vervangings", "vervangings\u00AD")}</th>
          {reeks.map(r => <td className="num" key={r.jaar}>
            {waarde(r, veld) != null && grens(r, veld) && <><small>{grens(r, veld)}</small><br/></>}{bedrag(waarde(r, veld))}
            <Status tekst={r.herinvestering?.status?.[veld]}/></td>)}
          {gemiddelden && <td className="num">{miljoen(gemiddelden[veld])}<Status tekst={selectie.status?.[veld]}/></td>}
        </tr>)}</tbody>
      </table>
    </div>
    <div className="card-b">
      <p>Een positief verschil kan op uitbreiding wijzen, maar ook op duurdere vervanging. Een tekort kan tijdelijk zijn.
        Het verschil bewijst geen groei of onderinvestering.</p>
      {selectie.voorbehoud && <p><strong>Let op:</strong> {selectie.voorbehoud}</p>}
      {selectie.grens_uitleg && <p>{selectie.grens_uitleg}</p>}
      {selectie.reden && <p>{selectie.reden}</p>}
      {perTekst(Object.entries(selectie.uitgesloten)).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Telt niet mee in de gemiddelden · {reden}</p>)}
      <p className="muted">Geschatte vervangingsbehoefte = afschrijvingen op dezelfde soorten activa als de bruto
        kasinvesteringen, zonder bijzondere waardeverminderingen. Verschil = bruto kasinvesteringen − geschatte
        vervangingsbehoefte. Door inflatie en veroudering is dit een ruwe schatting: vervanging kan meer kosten dan de
        afschrijving. De aankoop van hele ondernemingen telt niet mee.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
      <div className="card-b">{reeks.toReversed().map(rij => <section key={rij.jaar} className={styles.kasbron}>
        <h3>{[rij.jaar, ...(rij.kas?.bedragen ? [rij.kas.basis, rij.kas.valuta, `${rij.kas.start} t/m ${rij.kas.datum}`] : [])].join(" · ")}</h3>
        <ul>{regels.map(([veld, naam]) => <li key={veld}>{naam} · {waarde(rij, veld) == null ? "—"
          : `${grens(rij, veld)}${bedrag(waarde(rij, veld))} miljoen ${rij.kas?.valuta}`}{rij.herinvestering?.status?.[veld] && ` · ${rij.herinvestering.status[veld]}`}
          <Herkomst rij={rij} pad={veld === "verschil" ? ["herinvestering", veld] : ["kas", veld]} naam={`${naam} ${rij.jaar}`}
            eenheid={rij.kas?.valuta && `miljoenen ${rij.kas.valuta}`}/></li>)}</ul>
      </section>)}</div>
    </details>
  </div>;
}
