import type { Jaar, Jaarveld, Periodecijfers, Uitkomst } from "./model";
import { metVelden, plaatsVan, type Jaarkaart } from "./jaarkaart";
import { Herkomst, herkomstVan } from "./herkomst";
import { afgerond, bedragNotatie, jarenreeks, klein, lengtetekst, metTeken, miljoen, perTekst, percentage, punt } from "./notatie";
import { Bedragen, Grenzen, kolompaden, postkolom, type Kolom } from "./bronverantwoording";
import { isOpen, type Uitkomstcijfer } from "../cijfer";
import { Staven, rondeStap } from "./grafieken";
import { Sluiting, procentsom } from "./optelsom";
import { AlleenScherm, AlleenTekst, openTekst, reeksregel } from "../tekstvorm";
import { voorbehoudregels } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

const VELDEN = ["omzet", "kostprijs", "brutowinst", "resultaat", "marge"] as const;
const BANKVELDEN = ["rente", "overig", "inkomsten", "kosten", "ratio"] as const;
type Cijferjaar = Jaar & { cijfers: Record<typeof VELDEN[number], Uitkomstcijfer> };

/** De cijfers van deze kaart bij het rekenmodel. Een verzekeraar heeft haar niet; een post zonder één bedrag krijgt geen kolom. */
export function margekaart({ model, jaren }: Uitkomst["analyse"]): Omit<Jaarkaart, "velden"> & { velden: readonly (typeof VELDEN[number] | typeof BANKVELDEN[number])[] } {
  const bekend = (veld: "kostprijs" | "brutowinst") => jaren.some(({ cijfers }) => cijfers?.[veld] && !isOpen(cijfers[veld]));
  return { kaart: "marge", velden: model === "bank" ? BANKVELDEN : model === "onderneming"
    ? VELDEN.filter(veld => veld !== "kostprijs" && veld !== "brutowinst" || bekend(veld)) : [] };
}

/** De kolommen van de kaart: de bedragen, en de maat die er altijd staat. */
function kolommenVan(analyse: Uitkomst["analyse"], reeks: Jaar[], maatveld: "marge" | "ratio"): { kolommen: Kolom[]; maat: Kolom } {
  const kaart = margekaart(analyse), plek = plaatsVan(kaart, reeks);
  const cijfer = (r: Jaar, veld: Jaarveld) => r.cijfers![veld]!;
  const naam = (veld: Jaarveld) => cijfer(reeks.at(-1)!, veld).begrip;
  const posten = kaart.velden.flatMap(veld => veld === "marge" || veld === "ratio" ? [] : [veld]);
  const bedrag = bedragNotatie(reeks.flatMap(r => posten.map(veld => cijfer(r, veld).waarde)));
  return {
    kolommen: posten.map(veld => postkolom(veld, naam(veld), bedrag, r => plek(veld, r))),
    maat: [naam(maatveld), r => {
      const c = cijfer(r, maatveld);
      return <div className={styles.uitkomst}>{isOpen(c) ? <><span className={styles.ontbreekt}>Ontbreekt</span><small>{c.reden}</small></>
        : <strong>{percentage(Number(c.waarde), 2)}{c.eenheid}</strong>}
        <Herkomst rij={r} bron={c.herkomst && herkomstVan(c)} naam={c.begrip} eenheid={c.eenheid}/></div>;
    }, r => maattekst(cijfer(r, maatveld)) ?? openTekst(cijfer(r, maatveld).reden), maatveld, r => plek(maatveld, r)],
  };
}
/** De maat zoals de grafiek haar toont, met één decimaal. */
const maattekst = (c: Uitkomstcijfer) => c.waarde == null ? undefined : percentage(Number(c.waarde)) + c.eenheid;

export function Rapport({ analyse, cijfers }: Uitkomst & { cijfers?: Periodecijfers }) {
  if (analyse.model === "bank") return <Bankrapport analyse={analyse}/>;
  const reeks = metVelden(analyse.jaren, VELDEN);
  const namen = reeks.at(-1)?.cijfers;
  if (!namen) return null;
  // Omzet in een andere valuta past niet op dezelfde schaal.
  const valuta = reeks.filter(r => !isOpen(r.cijfers.omzet)).map(r => r.cijfers.omzet.eenheid).filter(Boolean).at(-1);
  const zelfdeValuta = (r: Cijferjaar) => !!valuta && r.cijfers.omzet.eenheid === valuta;
  const groei = cijfers?.omzet;
  const { omzet: { begrip: omzetnaam }, resultaat: { begrip: resultaatnaam }, marge: { begrip: margenaam } } = namen;
  const opmerkingen = perTekst(reeks.flatMap(r => [
    ...(r.cijfers.marge.reden ? [[String(r.jaar), r.cijfers.marge.reden] as [string, string]] : []),
    ...(!isOpen(r.cijfers.omzet) && !zelfdeValuta(r)
      ? [[String(r.jaar), `${omzetnaam} in ${r.cijfers.omzet.eenheid}, niet op deze schaal`] as [string, string]] : []),
    ...Object.entries(cijfers?.omzet.redenen ?? {}).filter(([jaar]) => Number(jaar) === r.jaar)
      .map(([, reden]) => [String(r.jaar), `Groei van de ${klein(omzetnaam)} niet vast te stellen: ${reden}`] as [string, string]),
  ]));
  // Bij jaargroei gaat het om het boekjaar en zijn voorganger, bij periodegroei om begin- en eindjaar.
  const lengtes = [...new Set([...Object.entries(groei?.lengtes ?? {}).map(([jaar, l]) => lengtetekst(Number(jaar) - 1, jaar, l)),
    ...(groei?.periode?.lengte ? [lengtetekst(groei.periode.van, groei.periode.tot, groei.periode.lengte)] : [])])];
  const status = perTekst(reeks.flatMap(r => {
    const { status } = r.cijfers.resultaat;
    return status ? [[String(r.jaar), `${klein(resultaatnaam)} ${status}`] as [string, string]] : [];
  }));
  const { kolommen, maat } = kolommenVan(analyse, reeks, "marge");
  return <>
    <div className="card-b">
      <Marge namen={{ omzet: omzetnaam, marge: margenaam }} reeks={reeks} cijfers={cijfers} valuta={valuta} zelfdeValuta={zelfdeValuta}/>
      {/* Van elke 100 omzet: de kosten en wat overblijft. */}
      <Sluiting sommen={reeks.flatMap(r => {
        const delen = kostendelen(r);
        return delen ? [procentsom(100, [...delen.map(([, c]) => c.waarde!), r.cijfers.marge.waarde!])] : [];
      })}/>
      <Grenzen regels={voorbehoudregels(analyse, reeks.map(r => r.jaar), kolompaden([...kolommen, maat]))} genoemd={reeks.map(r => r.voorbehoud)}/>
      {lengtes.length > 0 && <p><strong>Groei van de {klein(omzetnaam)} beperkt vergelijkbaar:</strong> {lengtes.join("; ")}. De groei is niet omgerekend.</p>}
      {opmerkingen.length > 0 && <ul>{opmerkingen.map(([jaren, tekst]) => <li key={tekst}>{jaren}: {tekst}</li>)}</ul>}
      {perTekst(reeks.flatMap(r => r.voorbehoud ? [[String(r.jaar), r.voorbehoud] as [string, string]] : [])).map(([jaren, tekst]) =>
        <p key={tekst}><strong>Voorbehoud</strong> bij de {klein(omzetnaam)} en de {klein(margenaam)} van {jaren}{groei?.voorbehoud && ` en bij de groei van de ${klein(omzetnaam)} in ${jarenreeks(groei.voorbehoud.jaren)}`}
          {groei?.periode?.voorbehoud && ` en over ${groei.periode.van}–${groei.periode.tot}`} · {tekst}.</p>)}
      <p className="muted">{status.map(([jaren, tekst]) => `${jaren}: ${tekst}`).join(" · ")}{status.length > 0 && ". "}
        {analyse.uitleg}.<AlleenScherm> In de staaf: {klein(margenaam)} en {klein(resultaatnaam)} in miljoenen {valuta}; een bedrag in een andere valuta noemt die valuta.</AlleenScherm></p>
    </div>
    <Bedragen reeks={reeks} kolommen={kolommen} maat={maat} analyse={analyse}/>
  </>;
}

function Bankrapport({ analyse }: Uitkomst) {
  const reeks = metVelden(analyse.jaren, BANKVELDEN);
  const namen = reeks.at(-1)?.cijfers;
  if (!namen) return null;
  const toonGrafiek = reeks.some(r => !isOpen(r.cijfers.ratio));
  const { kolommen, maat } = kolommenVan(analyse, reeks, "ratio");
  return <>
    <div className="card-b">
      <p>{analyse.duiding}</p>
      {toonGrafiek && <AlleenScherm>
        <p className={styles.legenda}>
          <span><i className={styles.staaf}/>{namen.kosten.begrip}</span>
          <span><i className={styles.geheel}/>{namen.inkomsten.begrip} = 100</span>
        </p>
        <Staven hoogte={200} geheel={100} staven={reeks.map((r, i) => ({
          jaar: r.jaar, waarde: r.cijfers.ratio.waarde, tekst: maattekst(r.cijfers.ratio), breuk: i > 0 && !!r.breuk,
        }))}/>
      </AlleenScherm>}
      <Grenzen regels={voorbehoudregels(analyse, reeks.map(r => r.jaar), kolompaden([...kolommen, maat]))}/>
    </div>
    <Bedragen reeks={reeks} kolommen={kolommen} maat={maat} analyse={analyse} open={!toonGrafiek}/>
  </>;
}

/** Kostprijs, overige kosten en wat niet aansluit per 100 omzet, of niets als de kosten niet te splitsen zijn. */
function kostendelen({ cijfers }: Jaar) {
  const { "verdeling.kostprijs": kostprijs, "verdeling.overig": overig, "verdeling.verschil": verschil } = cijfers ?? {};
  return kostprijs && overig && verschil && ([["kostprijs", kostprijs], ["overig", overig], ["verschil", verschil]] as const);
}

const PLOT = 200;
/** Ruimte voor marge en bedrijfsresultaat, in of naast een staaf. */
const LABEL = 44;

/** Per jaar de marge als staaf vanaf nul met het gemiddelde als streeplijn, daaronder de kostensplitsing en de omzet. */
function Marge({ namen, reeks, cijfers, valuta, zelfdeValuta }: {
  namen: Record<"omzet" | "marge", string>; reeks: Cijferjaar[]; cijfers?: Periodecijfers; valuta?: string; zelfdeValuta: (r: Cijferjaar) => boolean;
}) {
  const marges = reeks.flatMap(({ cijfers: { marge } }) => marge.waarde == null ? [] : [Number(marge.waarde)]);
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
    const marge = r.cijfers.marge.waarde == null ? undefined : Number(r.cijfers.marge.waarde);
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
  const eenheid = ({ eenheid: munt = "" }: Uitkomstcijfer) => munt === valuta ? "" : ` ${munt}`.trimEnd();
  const omzetten = reeks.flatMap(r => r.cijfers.omzet.waarde != null && zelfdeValuta(r) ? [Number(r.cijfers.omzet.waarde)] : []);
  const maxOmzet = Math.max(1, ...omzetten);
  const verdeeld = reeks.flatMap(r => kostendelen(r) ?? []), splitsing = verdeeld.length > 0;
  const deelnaam = (deel: "kostprijs" | "overig" | "verschil") => verdeeld.find(([soort]) => soort === deel)?.[1].begrip ?? "";
  const groei = cijfers?.omzet;
  const groeitekst = (jaar: number) => { const g = groei?.jaren[jaar]; return g == null ? undefined : `${metTeken(Number(g), punt(Math.abs(Number(g))))}%`; };
  const kostentekst = (delen: NonNullable<ReturnType<typeof kostendelen>>) => delen.filter(([soort, c]) => soort !== "verschil" || Number(c.waarde) > 0)
    .map(([, c]) => `${c.begrip} ${punt(c.waarde!)}`).join(", ");
  const nieuwste = reeks.at(-1)?.jaar;
  const legenda = [
    [styles.margeNieuw, "Blijft over · nieuwste jaar", marges.length > 0],
    [styles.margeEerder, "Blijft over · eerdere jaren", reeks.length > 1 && marges.length > 0],
    [styles.verlies, "Verlies", marges.some(m => m < 0)],
    [styles.kostprijs, deelnaam("kostprijs"), splitsing],
    [styles.overig, deelnaam("overig"), splitsing],
    [styles.verschil, deelnaam("verschil"), verdeeld.some(([soort, c]) => soort === "verschil" && Number(c.waarde) > 0)],
  ] as const;

  return <>
    <AlleenTekst><ul>
      {groei && <li>Groei van de {klein(namen.omzet)} ten opzichte van het jaar ervoor · {reeksregel(reeks.flatMap(r => {
        // Het eerste jaar heeft geen voorganger om mee te vergelijken; dat is geen open uitkomst.
        const bij = groei.lengtes[r.jaar] ? ", beperkt vergelijkbaar" : "";
        const tekst = groeitekst(r.jaar)?.concat(bij) ?? (groei.redenen[r.jaar] && "open");
        return tekst ? [[r.jaar, tekst] as const] : [];
      }))}</li>}
      {splitsing && <li>Kosten per 100 {klein(namen.omzet)} · {reeksregel(reeks.map(r => { const delen = kostendelen(r); return [r.jaar, delen ? kostentekst(delen) : "geen splitsing"]; }))}</li>}
    </ul></AlleenTekst>
    <AlleenScherm>
    <p className={styles.legenda}>{legenda.map(([soort, naam, zichtbaar]) => zichtbaar &&
      <span key={naam}><i className={soort}/>{naam}</span>)}
      {gemiddeld != null && <span><i className={styles.gemiddeld}/>Gemiddelde {klein(namen.marge)} <strong>{punt(gemiddeld)}%</strong>
        {" "}({jarenreeks(cijfers?.marge.gemiddeld_jaren ?? [])})</span>}</p>
    <div className={styles.margegrafiek}>
    {/* De as heeft een eigen strook, zodat staaflabels en de gemiddelde lijn haar niet raken. */}
    <div className={styles.as} style={{ height: vak }}>
      {raster.map(w => <small key={w} style={{ top: boven + y(w) }}>{punt(w, stap < 1 ? 1 : 0)}%</small>)}
    </div>
    <ol className={`${styles.staven} ${styles.margestaven}`}>{reeks.map((r, i) => {
      const { marge, lengte, top, binnen, onder, rand } = vorm[i]!;
      const nieuw = r.jaar === nieuwste, { omzet: omzetcijfer, resultaat } = r.cijfers;
      const tekst = <span className={styles.margetekst}>
        <strong>{marge == null ? "—" : `${punt(marge)}%`}</strong>
        {resultaat.waarde != null && <small>{miljoen(resultaat.waarde)}{eenheid(resultaat)}</small>}</span>;
      const delen = kostendelen(r);
      const totaal = Math.max(100, ...(delen ? [delen.reduce((som, [, c]) => som + Number(c.waarde), 0)] : []));
      const omzet = omzetcijfer.waarde != null && zelfdeValuta(r) ? Number(omzetcijfer.waarde) : undefined;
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
            <span className={styles.strook} role="img" aria-label={`Per 100 ${klein(namen.omzet)}: ${kostentekst(delen)}`}>
              {delen.map(([soort, c]) => Number(c.waarde) > 0 &&
                <i key={soort} className={styles[soort]} title={c.begrip} style={{ width: `${Number(c.waarde) / totaal * 100}%` }}/>)}
              {marge != null && marge > 0 && <i className={nieuw ? styles.margeNieuw : styles.margeEerder}
                style={{ width: `${marge / totaal * 100}%` }}/>}
            </span>
            <small>{punt(delen[0][1].waarde!)} · {punt(delen[1][1].waarde!)}</small>
          </> : <small>{marge == null ? "—" : "Geen splitsing"}</small>}
        </div>}
        <div className={styles.omzetvak}>
          {omzet != null && <i className={nieuw ? styles.margeNieuw : styles.margeEerder} style={{ height: Math.max(1, omzet / maxOmzet * 48) }}/>}
          <small>{omzetcijfer.waarde == null ? "—" : `${afgerond(omzetcijfer.waarde)}${eenheid(omzetcijfer)}`}</small>
        </div>
        <span className={styles.jaarlabel}>{r.jaar}</span>
        <small className={styles.groei}>{groeitekst(r.jaar) ?? "\u00a0"}
          {groei?.lengtes[r.jaar] && <><br/>beperkt vergelijk&shy;baar</>}</small>
      </li>;
    })}</ol>
    </div>
    </AlleenScherm>
    <p className={styles.omzetkop}>
      <AlleenScherm><span>{namen.omzet} in miljoenen {valuta} · onder het jaar de groei ten opzichte van het jaar ervoor</span></AlleenScherm>
      {groei?.periode && <span><AlleenTekst>Groei van de {klein(namen.omzet)} over de periode: </AlleenTekst>{groei.periode.groei != null
        ? <><strong>{metTeken(Number(groei.periode.groei), punt(Math.abs(Number(groei.periode.groei))))}%</strong> {groei.periode.van} → {groei.periode.tot}{groei.periode.lengte && ", beperkt vergelijkbaar"}</>
        : <>Groei {groei.periode.van} → {groei.periode.tot} niet vast te stellen: {groei.periode.reden}</>}</span>}
    </p>
  </>;
}
