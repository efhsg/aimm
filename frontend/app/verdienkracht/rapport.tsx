import type { Jaar, Periodecijfers, Uitkomst } from "./model";
import { afgerond, bedragNotatie, jarenreeks, metTeken, miljoen, perTekst, procent, punt } from "./notatie";
import { Bedragen, Breuken, Bronpost, type Kolom } from "./bronverantwoording";
import { Staven, rondeStap } from "./grafieken";
import styles from "../verdienkracht.module.css";

export function Rapport({ analyse, cijfers }: Uitkomst & { cijfers?: Periodecijfers }) {
  const { jaren: reeks, model } = analyse;
  if (model === "bank") return <Bankrapport reeks={reeks} analyse={analyse}/>;
  // Omzet in een andere valuta past niet op dezelfde schaal.
  const valuta = reeks.filter(r => r.omzet != null).map(r => r.omloopbasis?.valuta ?? r.valuta).filter(Boolean).at(-1);
  const zelfdeValuta = (r: Jaar) => !!valuta && munt(r, "omzet") === valuta;
  const groei = cijfers?.omzet;
  const opmerkingen = perTekst(reeks.flatMap(r => [
    ...(r.reden ? [[String(r.jaar), r.reden] as [string, string]] : []),
    ...(r.omzet != null && !zelfdeValuta(r)
      ? [[String(r.jaar), `Omzet in ${munt(r, "omzet")}, niet op deze schaal`] as [string, string]] : []),
    ...Object.entries(cijfers?.omzet.redenen ?? {}).filter(([jaar]) => Number(jaar) === r.jaar)
      .map(([, reden]) => [String(r.jaar), `Omzetgroei niet vast te stellen: ${reden}`] as [string, string]),
  ]));
  const status = perTekst(reeks.flatMap(r => {
    const keuze = r.onderbouwing?.resultaat?.status;
    return keuze && keuze !== "onbekend"
      ? [[String(r.jaar), `bedrijfsresultaat ${keuze === "afgeleid" ? "afgeleid volgens AIMM" : keuze}`] as [string, string]] : [];
  }));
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
      <Marge reeks={reeks} cijfers={cijfers} valuta={valuta} zelfdeValuta={zelfdeValuta}/>
      <Breuken reeks={reeks}/>
      {opmerkingen.length > 0 && <ul>{opmerkingen.map(([jaren, tekst]) => <li key={tekst}>{jaren}: {tekst}</li>)}</ul>}
      {perTekst(reeks.flatMap(r => r.voorbehoud ? [[String(r.jaar), r.voorbehoud] as [string, string]] : [])).map(([jaren, tekst]) =>
        <p key={tekst}><strong>Voorbehoud</strong> bij de omzet en de marge van {jaren}{groei?.voorbehoud && ` en bij de omzetgroei in ${jarenreeks(groei.voorbehoud.jaren)}`}
          {groei?.periode?.voorbehoud && ` en over ${groei.periode.van}–${groei.periode.tot}`} · {tekst}.</p>)}
      <p className="muted">{status.map(([jaren, tekst]) => `${jaren}: ${tekst}`).join(" · ")}{status.length > 0 && ". "}
        Operationele marge = bedrijfsresultaat / netto-omzet × 100%. In de staaf: marge en bedrijfsresultaat in miljoenen {valuta}; een bedrag in een andere valuta noemt die valuta.</p>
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

const PLOT = 200;
/** Ruimte voor marge en bedrijfsresultaat, in of naast een staaf. */
const LABEL = 44;

/** Per jaar de marge als staaf vanaf nul met het gemiddelde als streeplijn, daaronder de kostensplitsing en de omzet. */
function Marge({ reeks, cijfers, valuta, zelfdeValuta }: {
  reeks: Jaar[]; cijfers?: Periodecijfers; valuta?: string; zelfdeValuta: (r: Jaar) => boolean;
}) {
  const marges = reeks.flatMap(r => r.marge == null ? [] : [Number(r.marge)]);
  const gemiddeld = cijfers?.marge.gemiddeld == null ? undefined : Number(cijfers.marge.gemiddeld);
  const hoog = Math.max(0, ...marges, gemiddeld ?? 0);
  const laag = Math.min(0, ...marges, gemiddeld ?? 0);
  // Rasterlijnen op een ronde stap; ze delen de schaal met de staven.
  const stap = rondeStap((hoog - laag) / 4);
  const raster = Array.from({ length: Math.floor(hoog / stap) - Math.ceil(laag / stap) + 1 },
    (_, i) => (Math.ceil(laag / stap) + i) * stap);
  const y = (w: number) => (hoog - w) / (hoog - laag || 1) * PLOT;
  // De tekst staat in de staaf als zij daar past en de gemiddelde lijn (2 pixels met een rand van 2 erboven)
  // haar niet raakt. Anders staat zij erboven of, bij verlies, eronder, en wijkt zij uit voor de lijn.
  // Het vak maakt ruimte voor elk label.
  const lijn = gemiddeld == null ? undefined : y(gemiddeld);
  const vrij = (van: number, tot: number) => lijn == null || lijn - 3 >= tot || lijn + 1 <= van;
  const vorm = reeks.map(r => {
    const marge = r.marge == null ? undefined : Number(r.marge);
    const lengte = marge == null ? 0 : Math.abs(y(marge) - y(0));
    const top = y(Math.max(0, marge ?? 0));
    const onder = marge != null && marge < 0;
    // In de staaf staat de tekst onderaan, bij verlies bovenaan.
    const binnen = lengte >= LABEL && (onder ? vrij(top, top + LABEL) : vrij(top + lengte - LABEL, top + lengte));
    // Bij een label erboven is dit de onderkant, bij een label eronder de bovenkant.
    let rand = onder ? top + lengte + 4 : top - 2;
    if (!onder && !vrij(rand - LABEL, rand)) rand = Math.min(rand, lijn! - 5);
    if (onder && !vrij(rand, rand + LABEL)) rand = Math.max(rand, lijn! + 3);
    return { marge, lengte, top, onder, rand, binnen };
  });
  const buiten = vorm.filter(v => !v.binnen);
  const boven = Math.max(12, ...buiten.filter(v => !v.onder).map(v => LABEL - v.rand));
  const vak = boven + PLOT + Math.max(12, ...buiten.filter(v => v.onder).map(v => v.rand + LABEL - PLOT));
  // Een bedrag in een andere valuta dan de kop draagt zijn eigen valuta.
  const eenheid = (r: Jaar, veld: "omzet" | "resultaat") => munt(r, veld) === valuta ? "" : ` ${munt(r, veld) ?? ""}`.trimEnd();
  const omzetten = reeks.flatMap(r => r.omzet != null && zelfdeValuta(r) ? [Number(r.omzet)] : []);
  const maxOmzet = Math.max(1, ...omzetten);
  const splitsing = reeks.some(r => r.verdeling);
  const groei = cijfers?.omzet;
  const nieuwste = reeks.at(-1)?.jaar;
  const legenda = [
    [styles.margeNieuw, "Blijft over · nieuwste jaar", marges.length > 0],
    [styles.margeEerder, "Blijft over · eerdere jaren", reeks.length > 1 && marges.length > 0],
    [styles.verlies, "Verlies", marges.some(m => m < 0)],
    [styles.kostprijs, "Kostprijs", splitsing],
    [styles.overig, "Overige kosten per saldo", splitsing],
    [styles.verschil, "Sluit niet aan", reeks.some(r => Number(r.verdeling?.verschil) > 0)],
  ] as const;

  return <>
    <p className={styles.legenda}>{legenda.map(([soort, naam, zichtbaar]) => zichtbaar &&
      <span key={naam}><i className={soort}/>{naam}</span>)}
      {gemiddeld != null && <span><i className={styles.gemiddeld}/>Gemiddelde marge <strong>{punt(gemiddeld)}%</strong>
        {" "}({jarenreeks(cijfers?.marge.gemiddeld_jaren ?? [])})</span>}</p>
    <div className={styles.margegrafiek}>
    {/* De as heeft een eigen strook, zodat staaflabels en de gemiddelde lijn haar niet raken. */}
    <div className={styles.as} style={{ height: vak }}>
      {raster.map(w => <small key={w} style={{ top: boven + y(w) }}>{punt(w, stap < 1 ? 1 : 0)}%</small>)}
    </div>
    <ol className={`${styles.staven} ${styles.margestaven}`}>{reeks.map((r, i) => {
      const { marge, lengte, top, binnen, onder, rand } = vorm[i]!;
      const nieuw = r.jaar === nieuwste;
      const tekst = <span className={styles.margetekst}>
        <strong>{marge == null ? "—" : `${punt(marge)}%`}</strong>
        {r.resultaat != null && <small>{miljoen(r.resultaat)}{eenheid(r, "resultaat")}</small>}</span>;
      const delen = r.verdeling && [["kostprijs", "Kostprijs", r.verdeling.kostprijs],
        ["overig", "Overige kosten per saldo", r.verdeling.overig], ["verschil", "Sluit niet aan", r.verdeling.verschil]] as const;
      const totaal = Math.max(100, ...(delen ? [delen.reduce((som, [, , w]) => som + Number(w), 0)] : []));
      const omzet = r.omzet != null && zelfdeValuta(r) ? Number(r.omzet) : undefined;
      return <li key={r.jaar} className={i > 0 && r.breuk ? styles.breuk : undefined}>
        <div className={styles.vak} style={{ height: vak }}>
          {raster.map(w => <i key={w} className={w === 0 ? styles.nul : styles.rasterlijn} style={{ top: boven + y(w) }}/>)}
          {marge != null && <span className={`${styles.margestaaf} ${onder ? styles.verlies : nieuw ? styles.margeNieuw : styles.margeEerder}`}
            style={{ top: boven + top, height: Math.max(1, lengte) }}>{binnen && tekst}</span>}
          {!binnen && <span className={styles.margelabel}
            style={{ top: boven + rand, transform: onder ? undefined : "translateY(-100%)" }}>
            {marge == null ? <span className={styles.ontbreekt}>Ontbreekt</span> : tekst}</span>}
          {gemiddeld != null && <i className={styles.gemiddeld} style={{ top: boven + y(gemiddeld) - 1 }}/>}
        </div>
        {splitsing && <div className={styles.splitsing}>
          {delen ? <>
            <span className={styles.strook} role="img" aria-label={`Per 100 omzet: ${delen.map(([, naam, w]) => `${naam} ${punt(w)}`).join(", ")}`}>
              {delen.map(([soort, naam, w]) => Number(w) > 0 &&
                <i key={soort} className={styles[soort]} title={naam} style={{ width: `${Number(w) / totaal * 100}%` }}/>)}
              {marge != null && marge > 0 && <i className={nieuw ? styles.margeNieuw : styles.margeEerder}
                style={{ width: `${marge / totaal * 100}%` }}/>}
            </span>
            <small>{punt(r.verdeling!.kostprijs)} · {punt(r.verdeling!.overig)}</small>
          </> : <small>{marge == null ? "—" : "Geen splitsing"}</small>}
        </div>}
        <div className={styles.omzetvak}>
          {omzet != null && <i className={nieuw ? styles.margeNieuw : styles.margeEerder} style={{ height: Math.max(1, omzet / maxOmzet * 48) }}/>}
          <small>{r.omzet == null ? "—" : `${afgerond(r.omzet)}${eenheid(r, "omzet")}`}</small>
        </div>
        <span className={styles.jaarlabel}>{r.jaar}</span>
        <small className={styles.groei}>{groei?.jaren[r.jaar] != null ? `${metTeken(Number(groei.jaren[r.jaar]), punt(Math.abs(Number(groei.jaren[r.jaar]))))}%` : "\u00a0"}</small>
      </li>;
    })}</ol>
    </div>
    <p className={styles.omzetkop}>
      <span>Omzet in miljoenen {valuta} · onder het jaar de groei ten opzichte van het jaar ervoor</span>
      {groei?.periode && <span>{groei.periode.groei != null
        ? <><strong>{metTeken(Number(groei.periode.groei), punt(Math.abs(Number(groei.periode.groei))))}%</strong> {groei.periode.van} → {groei.periode.tot}</>
        : <>Groei {groei.periode.van} → {groei.periode.tot} niet vast te stellen: {groei.periode.reden}</>}</span>}
    </p>
  </>;
}

/** De valuta van een bronbedrag; de omzet kan een eigen basis hebben. */
function munt(r: Jaar, veld: "omzet" | "resultaat") {
  return r.perioden?.[veld]?.valuta ?? (veld === "omzet" ? r.omloopbasis?.valuta : undefined) ?? r.valuta;
}
