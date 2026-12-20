import type { Jaar, Kasvergelijking, Uitkomst } from "./model";
import { MIN, afgerond, bedragNotatie, bereik, jarenreeks, miljoen, perTekst, percentage } from "./notatie";
import { Smal, Staven } from "./grafieken";
import { Herkomst } from "./herkomst";
import styles from "../verdienkracht.module.css";

export function Winstkwaliteit({ analyse, periode }: Uitkomst & { periode: number }) {
  const tabel = analyse.winstkwaliteit;
  const selectie = tabel?.perioden[periode];
  if (!tabel || !selectie) return null;
  const { regels } = tabel;
  const namen = Object.fromEntries(regels);
  const reeks = analyse.jaren;
  const naLeases = selectie.na_leases_bekend;
  const zichtbaar = naLeases ? regels : regels.filter(([veld]) => !["leases", "na_leases", "rente", "vrij"].includes(veld));
  const vergelijkingen: [string, Kasvergelijking][] = [["na_investeringen", selectie]];
  if (naLeases) vergelijkingen.push(["vrij", selectie.aanvullend]);
  const bedrag = bedragNotatie([...reeks.flatMap(r => Object.values(r.kas?.bedragen ?? {})),
    ...vergelijkingen.flatMap(([, paar]) => Object.values(paar.totalen ?? {}))]);
  const operationeel = analyse.kerncijfers?.perioden[periode]?.kas_per_winst;
  const nieuwste = reeks.at(-1);
  return <div className="card">
    <div className="card-h"><h2>Van winst naar kas</h2>
      {operationeel && <p className={styles.nieuwste}>
        <span className="muted">Operationele kasstroom / groepswinst {bereik(operationeel.jaren)}</span>{" "}
        {operationeel.verhouding ? <strong>{percentage(Number(operationeel.verhouding))}%</strong>
          : <span className={styles.ontbreekt}>Ontbreekt</span>}
        {operationeel.totalen && <><br/><small>{afgerond(operationeel.totalen.operationeel)} tegenover
          {" "}{afgerond(operationeel.totalen.groepswinst)} miljoen {operationeel.valuta}</small></>}
      </p>}
    </div>
    {operationeel && nieuwste && <div className={`card-b ${styles.kaskaart}`}>
      <Waterval rij={nieuwste}/>
      <Kasverschil reeks={reeks} vergelijking={operationeel}/>
    </div>}
    <div className="card-b">
      {vergelijkingen.map(([maat, { jaren, uitgesloten, totalen, valuta }]) => <div key={maat}>
        <p><strong>{maat === "vrij" && "Aanvullend · "}{namen[maat]}</strong> · {totalen
          ? <>Totaal {bedrag(totalen[maat])} tegenover {bedrag(totalen.groepswinst)} miljoen {valuta} groepswinst
            {" "}({jarenreeks(jaren)}).</>
          : <>Geen totalen. {jaren.length ? `Alleen ${jaren[0]} is vergelijkbaar.` : "Geen vergelijkbare jaren."}</>}</p>
        {perTekst(Object.entries(uitgesloten)).map(([jaar, reden]) =>
          <p key={reden}>{jaar} · Uitgesloten · {reden}</p>)}
      </div>)}
      {selectie.lease_uitleg && <p>{selectie.lease_uitleg}</p>}
      {selectie.tussenstand_uitleg && <p>{selectie.tussenstand_uitleg}</p>}
      <p>Vrije kasstroom is de operationele kasstroom min de bruto investeringen.
        Betalingen onder financiering zijn daar nog niet van afgetrokken.</p>
      <p>Het verschil is de operationele kasstroom min de groepswinst. Aandelenbeloning kan dit verschil
        deels verklaren en wordt niet opnieuw afgetrokken. Hogere investeringen kunnen de vrije kasstroom
        verlagen. De cijfers alleen laten niet zien hoeveel daarvan voor groei is.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box">
      <table className={`table ${styles.kas}`}>
        <caption>Bedragen in miljoenen · Uitgaven positief weergegeven</caption>
        <thead><tr><th scope="col">Boekjaar</th>
          {reeks.map(({ jaar, kas }) => <th className="num" scope="col" key={jaar}>{jaar} {kas?.valuta}</th>)}
        </tr></thead>
        <tbody>{zichtbaar.map(([veld, naam]) => <tr key={veld} className={veld === "na_investeringen" ? styles.vrij : undefined}>
          <th scope="row">{naam}</th>
          {reeks.map(r => <td className="num" key={r.jaar}>{bedrag(r.kas?.bedragen?.[veld])}
            {veld === "groepswinst" && r.kas?.winstbron && r.kas.winstbron.valuta !== r.kas.valuta && ` ${r.kas.winstbron.valuta}`}
            {r.kas?.bedragen?.[veld] != null && <Herkomst rij={r} pad={["kas", veld]} naam={`${naam} ${r.jaar}`}
              eenheid={`miljoenen ${veld === "groepswinst" && r.kas.winstbron ? r.kas.winstbron.valuta : r.kas.valuta}`}/>}
          </td>)}
        </tr>)}</tbody>
      </table>
    </div>
      <div className="card-b">{reeks.toReversed().map(rij => [rij, rij.jaar, rij.kas] as const).map(([rij, jaar, kas]) => kas?.bedragen &&
        <section key={jaar} className={styles.kasbron}>
          <h3>{jaar} · {kas.basis} · {kas.valuta} · {kas.start} t/m {kas.datum}</h3>
          <p>{analyse.bron} · {analyse.grondslag} · {kas.publicatie} · {kas.referentie}</p>
          <ul>{regels.map(([veld, naam]) => {
            const bron = veld === "groepswinst" && kas.winstbron;
            const posten = kas.bronnen?.[veld];
            const reden = kas.ontbreekt?.[veld];
            if (!posten && !reden && !kas.uitleg?.[veld]) return null;
            return <li key={veld}>{naam}{veld === "groepswinst" && ` (${kas.winstbasis})`} · {reden && `${reden}. `}
              {bron && <span>{bron.publicatie} · {bron.referentie} · {bron.start} t/m {bron.datum} · </span>}
              {Object.entries(posten ?? {}).map(([tag, waarde]) =>
                <span key={tag}>{tag} · {bedrag(waarde)} miljoen {bron ? bron.valuta : kas.valuta} </span>)}
              {kas.uitleg?.[veld]}
              {posten && Object.keys(posten).length > 0 && <Herkomst rij={rij} pad={["kas", veld]} naam={`${naam} ${jaar}`}
                eenheid={`miljoenen ${bron ? bron.valuta : kas.valuta}`}/>}
            </li>;
          })}</ul>
        </section>)}</div>
    </details>
  </div>;
}

/** Van operationele kasstroom via bruto investeringen naar vrije kasstroom voor het nieuwste jaar. */
function Waterval({ rij }: { rij: Jaar }) {
  const kas = rij.kas;
  const b = kas?.bedragen ?? {};
  const stand = kas?.na_aankopen;
  const beloning = b.beloning != null && <p className={styles.beloning}>
    <strong>Aandelenbeloning {miljoen(b.beloning)} miljoen {kas?.valuta}</strong>
    {" "}drukt de winst zonder dezelfde kasuitgave. Dit bedrag is niet opnieuw afgetrokken.</p>;
  if (!stand) return null;
  if (stand.status === "onbekend") return <div>
    <h3>{stand.titel} {rij.jaar}</h3>
    <p>Geen waterval voor {rij.jaar}: {stand.uitleg}.</p>
    {beloning}
  </div>;
  const [op, inv, vrij] = [b.operationeel, b[stand.uitgave], b[stand.saldo]];
  const getallen = [Number(op), Number(vrij)];
  const hoog = Math.max(0, ...getallen);
  const laag = Math.min(0, ...getallen);
  const hoogte = 140;
  const y = (w: number) => 24 + (hoog - w) / (hoog - laag || 1) * hoogte;
  const staven: [string, number, number, string | undefined, string][] = [
    ["Operationele kasstroom", 0, Number(op), styles.kasstroom, miljoen(op)],
    [stand.aftrek, Number(vrij), Number(op), styles.investering, `${MIN}${miljoen(inv).replace(MIN, "")}`],
    [stand.naam, 0, Number(vrij), styles.vrijekas, miljoen(vrij)],
  ];
  return <div>
    <h3>{stand.titel} {rij.jaar} <small className="muted">miljoenen {kas?.valuta}</small></h3>
    <ol className={styles.waterval} style={{ height: hoogte + 72 }}>
      {staven.map(([naam, van, tot, soort, tekst]) => {
        const boven = y(Math.max(van, tot));
        return <li key={naam}>
          <span className={styles.wbedrag} style={{ top: boven - 20 }}>{tekst}</span>
          <i className={soort} style={{ top: boven, height: Math.max(1, Math.abs(y(van) - y(tot))) }}/>
          <i className={styles.nul} style={{ top: y(0) }}/>
          <span className={styles.wnaam}>{naam}</span>
        </li>;
      })}
    </ol>
    <p>{miljoen(op)} {MIN} {miljoen(inv).replace(MIN, "")} = {miljoen(vrij)} miljoen {kas?.valuta}</p>
    {stand.uitleg && <p>{stand.uitleg}</p>}
    {beloning}
  </div>;
}

/** Operationele kasstroom min groepswinst per meegeteld jaar, vanaf één nullijn. */
function Kasverschil({ reeks, vergelijking }: { reeks: Jaar[]; vergelijking: Partial<Kasvergelijking> }) {
  const mee = new Set(vergelijking.jaren ?? []);
  const uitgesloten = vergelijking.uitgesloten ?? {};
  const staven = reeks.map(({ jaar, kas }) => {
    const waarde = mee.has(jaar) ? kas?.bedragen?.verschil : undefined;
    const getal = Number(waarde);
    return { jaar, waarde, klasse: waarde == null ? undefined : getal < 0 ? styles.negatief : styles.positief,
      tekst: waarde == null ? undefined : getal < 0 ? `▼ ${miljoen(waarde)}` : miljoen(waarde) };
  });
  // Bedraglabels vragen ongeveer 44 pixels per staaf; daaronder liggen de staven.
  return <div className={`${styles.kasverschil}${staven.length > 5 ? ` ${styles.veel}` : ""}`}>
    <h3>Kasstroom min groepswinst <small className="muted">miljoenen {vergelijking.valuta}</small></h3>
    {staven.some(s => s.waarde != null) && <>
      <div className={styles.staand}><Staven hoogte={80} eenRij staven={staven}/></div>
      <Smal staven={staven}/>
    </>}
    {perTekst(reeks.flatMap(({ jaar }) => uitgesloten[jaar] ? [[String(jaar), uitgesloten[jaar]] as [string, string]] : []))
      .map(([jaren, reden]) => <p key={reden}>{jaren} · Telt niet mee · {reden}</p>)}
  </div>;
}
