import type { Jaar, Kasvergelijking, Uitkomst } from "./model";
import { MIN, afgerond, bedragNotatie, bereik, jarenreeks, miljoen, perTekst, percentage } from "./notatie";
import { useBreedte } from "./grafieken";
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
      <Kasjaren reeks={reeks} vergelijking={operationeel}/>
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
      <p>Aandelenbeloning kan het verschil tussen operationele kasstroom en groepswinst deels verklaren
        en wordt niet opnieuw afgetrokken. Hogere investeringen kunnen de vrije kasstroom verlagen.
        De cijfers alleen laten niet zien hoeveel daarvan voor groei is.</p>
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
            {r.kas && <Herkomst rij={r} pad={["kas", veld]} naam={`${naam} ${r.jaar}`}
              eenheid={`miljoenen ${(veld === "groepswinst" && r.kas.winstbron ? r.kas.winstbron.valuta : r.kas.valuta) ?? r.valuta ?? ""}`}/>}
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
              {<Herkomst rij={rij} pad={["kas", veld]} naam={`${naam} ${jaar}`}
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
          <span className={styles.wnaam} style={{ top: 24 + hoogte + 6 }}>{naam}</span>
        </li>;
      })}
    </ol>
    <p>{miljoen(op)} {MIN} {miljoen(inv).replace(MIN, "")} = {miljoen(vrij)} miljoen {kas?.valuta}</p>
    {stand.uitleg && <p>{stand.uitleg}</p>}
    {beloning}
  </div>;
}

/** Per jaar: de operationele kasstroom, wat daarvan na investeringen overblijft en de groepswinst, vanaf één nullijn. */
function Kasjaren({ reeks, vergelijking }: { reeks: Jaar[]; vergelijking: Partial<Kasvergelijking> }) {
  const mee = new Set(vergelijking.jaren ?? []);
  const uitgesloten = vergelijking.uitgesloten ?? {};
  const valuta = reeks.findLast(r => r.kas?.bedragen && r.kas.valuta)?.kas?.valuta;
  const getal = (w?: string) => w == null ? undefined : Number(w);
  // Een andere valuta past niet op dezelfde schaal; de winst telt alleen in vergelijkbare jaren.
  const kolommen = reeks.map(({ jaar, kas }) => {
    const b = (kas?.valuta === valuta && kas?.bedragen) || {};
    return { jaar, op: getal(b.operationeel), vrij: getal(b.na_investeringen), winst: mee.has(jaar) ? getal(b.groepswinst) : undefined };
  });
  const waarden = kolommen.flatMap(k => [k.op, k.vrij, k.winst]).filter((w): w is number => w != null);
  const [svg, breed] = useBreedte(520);
  const hoog = Math.max(0, ...waarden);
  const laag = Math.min(0, ...waarden);
  const kolom = breed / kolommen.length;
  // Beide bedragen staan boven de kolom, zodat geen bedrag wegvalt; in een smalle kolom staan ze verticaal.
  const staand = kolom < 84;
  const [kop, plot] = [staand ? 70 : 40, 150];
  const hoogte = kop + plot + 30;
  const y = (w: number) => kop + (hoog - w) / (hoog - laag || 1) * plot;
  const bedrag = (w?: number) => w == null ? "—" : miljoen(w);
  const zin = (naam: string, w?: number) => w == null ? `${naam} onbekend` : `${naam} ${miljoen(w)}`;
  const perJaar = kolommen.map(({ jaar, op, vrij, winst }) =>
    `${jaar}: ${zin("operationele kasstroom", op)}, ${zin("vrije kasstroom", vrij)}, ${zin("groepswinst", winst)}`);

  return <div>
    <h3>Kas en groepswinst per jaar {valuta && <small className="muted">miljoenen {valuta}</small>}</h3>
    {waarden.length > 0 && <>
      <p className={styles.legenda}>
        <span><i className={styles.kasstroom}/>Operationele kasstroom</span>
        <span><i className={styles.vrijekas}/><strong>Vrije kasstroom</strong></span>
        {kolommen.some(k => (k.vrij ?? 0) < 0) && <span><i className={styles.investering}/>Negatieve vrije kasstroom</span>}
        {kolommen.some(k => k.winst != null) && <span><i className={styles.winstmerk}/>Groepswinst</span>}
      </p>
      <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.kasjaren} role="img"
        aria-label={`Kas en groepswinst per jaar in miljoenen ${valuta}. ${perJaar.join(". ")}.`}>
        <defs><pattern id="kas-negatief" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
        </pattern></defs>
        {kolommen.map(({ jaar, op, vrij, winst }, i) => {
          const midden = (i + 0.5) * kolom;
          const nieuwste = i === kolommen.length - 1;
          const [breedOp, breedVrij] = [kolom * 0.6, kolom * 0.3];
          return <g key={jaar}>
            <title>{perJaar[i]}</title>
            {nieuwste && <rect x={i * kolom} y={0} width={kolom} height={hoogte} rx={8} className={styles.nieuwstejaar}/>}
            {staand ? <>
              <text transform={`translate(${midden - 3} ${kop - 8}) rotate(-90)`}>{bedrag(op)}</text>
              <text transform={`translate(${midden + 11} ${kop - 8}) rotate(-90)`} className={styles.vet}>{bedrag(vrij)}</text>
            </> : <>
              <text x={midden} y={14} textAnchor="middle">{bedrag(op)}</text>
              <text x={midden} y={30} textAnchor="middle" className={styles.vet}>{bedrag(vrij)}</text>
            </>}
            {op != null && <rect x={midden - breedOp / 2} y={y(Math.max(0, op))} width={breedOp}
              height={Math.max(1, Math.abs(y(op) - y(0)))} className={styles.kas_op}/>}
            {vrij != null && <rect x={midden - breedVrij / 2} y={y(Math.max(0, vrij))} width={breedVrij}
              height={Math.max(1, Math.abs(y(vrij) - y(0)))} className={vrij < 0 ? styles.kas_negatief : styles.kas_vrij}/>}
            {winst != null && <>
              <line x1={midden - kolom * 0.42} x2={midden + kolom * 0.42} y1={y(winst)} y2={y(winst)} className={styles.winstrand}/>
              <line x1={midden - kolom * 0.42} x2={midden + kolom * 0.42} y1={y(winst)} y2={y(winst)} className={styles.winstlijn}/>
            </>}
            <text x={midden} y={hoogte - 7} textAnchor="middle" className={nieuwste ? styles.vet : undefined}>{jaar}</text>
          </g>;
        })}
        <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
      </svg>
    </>}
    {perTekst(reeks.flatMap(({ jaar }) => uitgesloten[jaar] ? [[String(jaar), uitgesloten[jaar]] as [string, string]] : []))
      .map(([jaren, reden]) => <p key={reden}>{jaren} · Groepswinst niet getoond · {reden}</p>)}
  </div>;
}
