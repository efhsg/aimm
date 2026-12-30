import { Fragment } from "react";
import type { Brugregel, Jaar, Kasbrug as Brug, Uitkomst } from "./model";
import { bedragNotatie, jarenreeks, klein, metTeken, miljoen, perTekst } from "./notatie";
import { Herkomst, postnaam } from "./herkomst";
import { formuleVan, kasnamen, type Kasnamen } from "./namen";
import { Sluiting, bedragsom } from "./optelsom";
import { reeksregel, useTekstvorm } from "../tekstvorm";
import tabel from "../verdienkracht.module.css";
import { Bespreek } from "../dialoog/kaarten";
import { cijfer, voorbehoudregels, jaargrens, type Jaargrenzen } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import styles from "../kasbrug.module.css";

type Metbrug = Brug & Required<Pick<Brug, "regels" | "posten" | "per_jaar">>;
type Reeks = [jaar: number, waarde: number][];

const effect = (w: string | number) => metTeken(Number(w), miljoen(Math.abs(Number(w))));
const getallen = (jaren: number[], bedragen: Record<string, string>): Reeks =>
  jaren.flatMap(j => bedragen[j] == null ? [] : [[j, Number(bedragen[j])]]);
const verschillen = (brug: Metbrug): Reeks => brug.jaren.map(j => [j, Number(brug.per_jaar[j]!.verschil)]);
const perJaar = (reeks: Reeks) => reeksregel(reeks.map(([j, w]) => [j, effect(w)]));

const TEKENS: Partial<Record<Brugregel["soort"], string>> = { eigen: "◇", afgeleid: "△" };
/** Elk teken dat bij deze posten staat, met wat het betekent. */
const legenda = (posten: Brugregel[]) => Object.entries(TEKENS).flatMap(([soort, teken]) => {
  const status = posten.find(p => p.soort === soort)?.status;
  return status ? [[teken, status] as const] : [];
});
/** Normalisatie geeft elke post haar naam. Alleen een oudere uitkomst, waarvan een bronbestand onleesbaar is, kan die missen. */
const naamtekst = ({ naam, begrip = "" }: Brugregel) => postnaam({ naam, begrip });
const Merk = ({ post: { soort, status } }: { post: Brugregel }) => status ? <i className={styles.merk} title={status}>{TEKENS[soort]}</i> : null;

/** De posten van het verslag tussen de groepswinst en de operationele kasstroom, opgeteld en per jaar. */
export function Kasbrug({ analyse, periode }: Uitkomst & { periode: number }) {
  const alsTekst = useTekstvorm();
  const brug = analyse.kasbrug?.perioden[periode];
  if (!brug) return null;
  const metPosten = brug.regels ? brug as Metbrug : undefined;
  const namen = kasnamen(analyse);
  // Het verschil heet zoals de uitkomst het berekent.
  const formule = formuleVan(analyse.jaren, ["kas", "verschil"]) ?? "";
  const redenen = perTekst(Object.entries(brug.redenen));
  return <div className="card" id="kasbrug">
    <div className="card-h"><h2>{metPosten ? "Waardoor verschilt de kas van de winst?" : `Van winst naar ${klein(namen.operationeel)}`}</h2><Bespreek kaart="kasbrug"/></div>
    <div className="card-b">
      <div className="muted">{jarenreeks(brug.jaren)} · miljoenen {brug.valuta}</div>
      <Antwoord brug={brug} namen={namen}/>
      {metPosten && (alsTekst ? <Tekst brug={metPosten} namen={namen} formule={formule}/> : <>
        <Posten brug={metPosten} namen={namen} formule={formule}/>
        <Jaren brug={metPosten} formule={formule}/>
      </>)}
      <Sluiting sommen={sommen(brug, metPosten)}/>
      <Grenzen regels={voorbehoudregels(analyse, brug.jaren, ["kas.groepswinst", "kas.operationeel", "kas.brug"])}/>
      {metPosten ? <>
        {redenen.length > 0 && <p>Alleen {jarenreeks(brug.jaren)} {brug.jaren.length === 1 ? "telt" : "tellen"} mee.
          {redenen.map(([jaren, reden]) => <Fragment key={reden}><br/>{jaren} · Telt niet mee · {reden}</Fragment>)}</p>}
        <p className={styles.letop}><strong>Let op.</strong> Dit verklaart de cijfers, niet de oorzaken.</p>
      </> : <p className={styles.letop}><strong>Niet uitgesplitst.</strong>{" "}
        {redenen.length === 1 ? redenen[0]![1] : redenen.map(([jaren, reden]) => <Fragment key={reden}><br/>{jaren} · {reden}</Fragment>)}</p>}
    </div>
    {metPosten && <Bedragen grenzen={analyse.grenzen} brug={metPosten} reeks={analyse.jaren} namen={namen}/>}
  </div>;
}

/** De sommen op de kaart: winst en verschil, de posten, en per jaar de plussen, de minnen en de posten. De tekstvorm noemt de posten van elk
    jaar en het scherm die van een ouder jaar bij aanwijzen; daarom telt elk jaar mee. */
function sommen({ valuta, totalen: t }: Brug, metPosten?: Metbrug) {
  const som = (totaal: string, delen: string[]) => bedragsom(valuta, totaal, delen);
  const alle = [som(t.operationeel, [t.groepswinst, t.verschil])];
  if (!metPosten) return alle;
  const { regels, jaren, per_jaar } = metPosten;
  return [...alle, som(t.verschil, regels.map(r => r.totaal)), ...jaren.flatMap(jaar => {
    const { verschil, meer, minder } = per_jaar[jaar]!;
    const posten = regels.flatMap(r => r.bedragen[jaar] ?? []);
    return [som(verschil, [meer, minder]), som(verschil, posten),
      som(meer, posten.filter(w => Number(w) > 0)), som(minder, posten.filter(w => Number(w) < 0))];
  })];
}

const voor = (namen: Kasnamen) => `vóór investeringen, leases en rente, voor zover die niet in de ${klein(namen.operationeel)} zitten`;

/** Winst, verschil en kas onder elkaar op één schaal vanaf nul. */
function Antwoord({ brug, namen }: { brug: Brug; namen: Kasnamen }) {
  const alsTekst = useTekstvorm();
  const [winst, kas, verschil] = [brug.totalen.groepswinst, brug.totalen.operationeel, brug.totalen.verschil].map(Number) as [number, number, number];
  const naam = `${verschil < 0 ? "Minder" : verschil > 0 ? "Meer" : "Evenveel"} ${klein(namen.operationeel)} ${verschil === 0 ? "als" : "dan"} ${klein(namen.groepswinst)}`;
  if (alsTekst) return <ul>
    <li>{namen.groepswinst}: {miljoen(winst)}</li>
    <li>{naam}: {effect(verschil)} ({voor(namen)})</li>
    <li>{namen.operationeel}: {miljoen(kas)}</li>
  </ul>;
  const laag = Math.min(0, winst, kas);
  const bereik = Math.max(0, winst, kas) - laag || 1;
  const x = (w: number) => (w - laag) / bereik * 100;
  const Spoor = ({ van, tot, soort, boven, onder }: { van: number; tot: number; soort?: string; boven?: number; onder?: number }) =>
    <span className={styles.spoor}>
      <i className={styles.nul} style={{ left: `${x(0)}%` }}/>
      <Staaf van={x(van)} tot={x(tot)} soort={soort}/>
      <Lijnen boven={boven == null ? undefined : x(boven)} onder={onder == null ? undefined : x(onder)}/>
    </span>;
  return <ol className={`${styles.waterval} ${styles.vergelijk}`}>
    <li><span className={styles.wnaam}>{namen.groepswinst}</span><span className={styles.wbedrag}>{miljoen(winst)}</span>
      <Spoor van={0} tot={winst} soort={styles.winst} onder={winst}/></li>
    <li className={styles.antwoord}><span className={styles.wnaam}><span>{naam}<small>{voor(namen)}</small></span></span>
      <span className={styles.wbedrag}>{effect(verschil)}</span>
      <Spoor van={winst} tot={kas} soort={!brug.regels ? styles.open : verschil < 0 ? styles.netmin : styles.netplus} boven={winst} onder={kas}/></li>
    <li><span className={styles.wnaam}>{namen.operationeel}</span><span className={styles.wbedrag}>{miljoen(kas)}</span>
      <Spoor van={0} tot={kas} soort={styles.kas} boven={kas}/></li>
  </ol>;
}

export const Staaf = ({ van, tot, soort }: { van: number; tot: number; soort?: string }) => <i className={`${styles.staaf} ${soort}`}
  style={{ left: `min(${Math.min(van, tot)}%, 100% - 2px)`, width: `max(${Math.abs(tot - van)}%, 2px)` }}/>;
const Lijnen = ({ boven, onder }: { boven?: number; onder?: number }) => <>
  {boven != null && <i className={`${styles.lijn} ${styles.boven}`} style={{ left: `${boven}%` }}/>}
  {onder != null && <i className={`${styles.lijn} ${styles.onder}`} style={{ left: `${onder}%` }}/>}
</>;

/** Elke post begint waar de vorige eindigt, met de winst als nullijn. Rechts het verloop, voor alle regels op één schaal. */
function Posten({ brug, namen, formule }: { brug: Metbrug; namen: Kasnamen; formule: string }) {
  const { regels, jaren } = brug;
  const verschil = Number(brug.totalen.verschil);
  let stand = 0;
  const stappen = regels.map(regel => ({ regel, van: stand, tot: stand += Number(regel.totaal) }));
  const grenzen = [0, verschil, ...stappen.map(s => s.tot)];
  const laag = Math.min(...grenzen);
  const bereik = Math.max(...grenzen) - laag || 1;
  const x = (w: number) => (w - laag) / bereik * 100;
  const verloop = [...regels.map(r => getallen(jaren, r.bedragen)), verschillen(brug)];
  const schaal = 24 / Math.max(1, ...verloop.map(v => { const [hoog, diep] = uitersten(v); return hoog - diep; }));
  return <>
    <h3>Welke posten?</h3>
    <p className={styles.legenda}>
      <span><i className={styles.llijn}/>{klein(namen.groepswinst)}</span>
      <span><i className={styles.plus}/>+ meer {klein(namen.operationeel)}</span>
      <span><i className={styles.min}/>− minder {klein(namen.operationeel)}</span>
      <span><i className={styles.lstreep}/>{klein(formule)}</span>
      {legenda(regels).map(([teken, status]) => <span key={teken}><b className={styles.merk}>{teken}</b> {status}</span>)}
    </p>
    <ol className={styles.waterval}>
      <li className={styles.wkop} aria-hidden="true"><span/><span/><span/><span>{jaren.length > 1 ? `${jaren[0]} → ${jaren.at(-1)}` : jaren[0]}</span></li>
      {stappen.map(({ regel, van, tot }, i) => <li key={regel.begrip ?? regel.soort + regel.naam}>
        <span className={styles.wnaam}><b className={styles.nr}>{i + 1}</b>
          <span className={styles.klem} title={naamtekst(regel)}>{naamtekst(regel)}</span><Merk post={regel}/></span>
        <span className={styles.wbedrag}>{effect(regel.totaal)}</span>
        <span className={styles.spoor}>
          <Staaf van={x(van)} tot={x(tot)} soort={tot < van ? styles.min : styles.plus}/>
          <Lijnen boven={x(van)} onder={x(tot)}/>
          <i className={styles.wwinst} style={{ left: `${x(0)}%` }}/>
        </span>
        <Verloop naam={naamtekst(regel)} jaren={jaren} reeks={verloop[i]!} schaal={schaal}/>
      </li>)}
      <li className={styles.eind}>
        <span className={styles.wnaam}><b className={styles.nr}/>{formule}</span>
        <span className={styles.wbedrag}>{effect(verschil)}</span>
        <span className={styles.spoor}>
          <Staaf van={x(0)} tot={x(verschil)} soort={verschil < 0 ? styles.netmin : styles.netplus}/>
          <Lijnen boven={x(verschil)}/>
          <i className={styles.wwinst} style={{ left: `${x(0)}%` }}/>
        </span>
        <Verloop naam={formule} jaren={jaren} reeks={verloop.at(-1)!} schaal={schaal}/>
      </li>
    </ol>
  </>;
}

const uitersten = (reeks: Reeks) => [Math.max(0, ...reeks.map(([, w]) => w)), Math.min(0, ...reeks.map(([, w]) => w))] as const;

/** Een staafje per jaar, minstens 2 px hoog; een jaar zonder deze post blijft leeg. */
function Verloop({ naam, jaren, reeks, schaal }: { naam: string; jaren: number[]; reeks: Reeks; schaal: number }) {
  const [hoog, diep] = uitersten(reeks);
  const nul = Math.min(24, Math.max(2, 13 + (hoog + diep) * schaal / 2));
  const kolom = 100 / jaren.length;
  return <span className={styles.vonk} role="img" aria-label={`${naam} per jaar. ${perJaar(reeks)}`}>
    <i className={styles.vnul} style={{ top: nul }}/>
    {reeks.filter(([, w]) => w !== 0).map(([jaar, w]) => {
      const hoogte = Math.max(2, Math.abs(w) * schaal);
      return <i key={jaar} className={`${styles.staaf} ${w < 0 ? styles.min : styles.plus} ${jaar === jaren.at(-1) ? styles.nu : ""}`}
        style={{ left: `${(jaren.indexOf(jaar) + 0.14) * kolom}%`, width: `${kolom * 0.72}%`, top: w < 0 ? nul : nul - hoogte, height: hoogte }}/>;
    })}
  </span>;
}

const PLOT = 240;
const REGEL = 17;

/** Per jaar vanaf de winst: plus omhoog en min omlaag, de grootste het dichtst bij de lijn. De streep is wat overblijft. */
function Jaren({ brug, formule }: { brug: Metbrug; formule: string }) {
  const { regels, jaren, per_jaar } = brug;
  const [meer, minder] = [Math.max(0, ...jaren.map(j => Number(per_jaar[j]!.meer))), Math.max(0, ...jaren.map(j => -Number(per_jaar[j]!.minder)))];
  const schaal = PLOT / (meer + minder || 1);
  // Tussen de delen blijft 1 px vrij; de rand boven en onder draagt de sommen.
  const nul = meer * schaal + regels.length;
  const hoogte = nul + minder * schaal + regels.length;
  const kolommen = jaren.map(jaar => {
    const delen = regels.map((regel, i) => ({ regel, nr: i + 1, waarde: Number(regel.bedragen[jaar] ?? 0) })).filter(d => d.waarde !== 0);
    const stapel = (kant: 1 | -1) => {
      let stand = 1;
      return delen.filter(d => Math.sign(d.waarde) === kant).sort((a, b) => Math.abs(b.waarde) - Math.abs(a.waarde)).map(d => {
        const lengte = Math.max(1, Math.abs(d.waarde) * schaal - 1);
        const top = kant > 0 ? nul - stand - lengte : nul + stand;
        stand += lengte + 1;
        return { ...d, top, lengte };
      });
    };
    const [op, neer] = [stapel(1), stapel(-1)];
    return { jaar, delen: [...op, ...neer], top: op.at(-1)?.top ?? nul, onder: neer.length ? neer.at(-1)!.top + neer.at(-1)!.lengte : nul };
  });
  const nieuwste = kolommen.at(-1)!;
  // De bedragen naast het nieuwste jaar schuiven uit elkaar tot ze niet overlappen.
  const plekken = nieuwste.delen.map(d => ({ ...d, midden: d.top + d.lengte / 2, y: 0 })).sort((a, b) => a.midden - b.midden);
  plekken.forEach((p, i) => { p.y = Math.max(p.midden, i ? plekken[i - 1]!.y + REGEL : 0); });
  plekken.toReversed().forEach((p, i, om) => { p.y = Math.min(p.y, i ? om[i - 1]!.y - REGEL : hoogte + 8); });
  const boven = (y: number) => ({ top: `calc(var(--rand) + ${y}px)` });
  const vak = { height: `calc(${hoogte}px + 2 * var(--rand))` };
  return <>
    <h3>Per jaar</h3>
    <div className={`${styles.touw} ${jaren.length > 6 ? styles.lang : ""}`} style={{ "--n": jaren.length } as React.CSSProperties}
      role="img" aria-label={`${formule} per jaar. ${perJaar(verschillen(brug))}`}>
      <div className={`${styles.kol} ${styles.kop}`}><div style={vak}/><span className={styles.jaar}>&nbsp;</span><strong className={styles.netto}>{formule}</strong></div>
      {kolommen.map(({ jaar, delen, top, onder }) => {
        const { verschil, meer: plus, minder: min } = per_jaar[jaar]!;
        return <div key={jaar} className={`${styles.kol} ${jaar === nieuwste.jaar ? styles.nu : ""}`}>
          <div className={styles.stapel} style={vak}>
            {Number(plus) > 0 && <span className={`${styles.tot} ${styles.op}`} style={{ bottom: `calc(100% - var(--rand) - ${top - 3}px)` }}>{effect(plus)}</span>}
            {delen.map(({ regel, nr, waarde, top: y, lengte }) => <i key={nr} className={`${styles.staaf} ${waarde < 0 ? styles.min : styles.plus}`}
              title={`${naamtekst(regel)} ${effect(waarde)}`} style={{ ...boven(y), height: lengte }}/>)}
            <i className={styles.winstlijn} style={boven(nul - 1)}/>
            <i className={styles.streep} style={boven(nul - Number(verschil) * schaal - 1)}/>
            {Number(min) < 0 && <span className={styles.tot} style={boven(onder + 3)}>{effect(min)}</span>}
          </div>
          <span className={styles.jaar}><span className={styles.eeuw}>{String(jaar).slice(0, 2)}</span><span className={styles.kort}>’</span>{String(jaar).slice(2)}</span>
          <strong className={styles.netto}>{effect(verschil)}</strong>
        </div>;
      })}
      <div className={styles.namen} style={vak}>{plekken.map(p => <Fragment key={p.nr}>
        <svg width="16" height={hoogte} style={boven(0)}><line x1="0" y1={p.midden} x2="16" y2={p.y}/></svg>
        <span style={boven(p.y - 9)}><b className={styles.nr}>{p.nr}</b>{effect(p.waarde)}</span>
      </Fragment>)}</div>
    </div>
    <p className={`${styles.namenlijst} ${jaren.length > 6 ? styles.lang : ""}`}><span>{nieuwste.jaar}</span>
      {nieuwste.delen.toSorted((a, b) => a.nr - b.nr).map(d => <span key={d.nr}><b className={styles.nr}>{d.nr}</b>{effect(d.waarde)}</span>)}</p>
  </>;
}

/** De brug in het cijferpakket: elke regel en elk jaar met dezelfde bedragen als in beeld. */
function Tekst({ brug, namen, formule }: { brug: Metbrug; namen: Kasnamen; formule: string }) {
  return <>
    <h3>Welke posten? Plus is meer {klein(namen.operationeel)} dan {klein(namen.groepswinst)}, min is minder</h3>
    <ol>{brug.regels.map((r, i) => <li key={i}>{i + 1}. {naamtekst(r)}{r.status && ` (${r.status})`}: {effect(r.totaal)}
      {brug.jaren.length > 1 && <><br/>{perJaar(getallen(brug.jaren, r.bedragen))}</>}</li>)}</ol>
    <h3>{formule} per jaar, met de som van de plussen en minnen</h3>
    <p>{reeksregel(brug.jaren.map(j => {
      const { verschil, meer, minder } = brug.per_jaar[j]!;
      return [j, `${effect(verschil)} (${effect(meer)}, ${effect(minder)})`];
    }))}</p>
  </>;
}

/** Alle posten in de volgorde van het verslag, tussen de winst en de kas. */
function Bedragen({ grenzen, brug, reeks, namen }: { grenzen?: Jaargrenzen[]; brug: Metbrug; reeks: Jaar[]; namen: Kasnamen }) {
  const { jaren, posten, totalen, valuta } = brug;
  const rijen = jaren.map(j => reeks.find(r => r.jaar === j)!);
  const bedrag = bedragNotatie([...posten.flatMap(p => [p.totaal, ...Object.values(p.bedragen)]), ...Object.values(totalen),
    ...rijen.flatMap(r => [r.kas?.bedragen?.groepswinst, r.kas?.bedragen?.operationeel])]);
  const toon = (w: string) => bedrag(w).replace(/^-/, "−");
  const metPlus = (w?: string) => w == null ? "—" : metTeken(Number(w), bedrag(w));
  const vast = (veld: "groepswinst" | "operationeel", naam = namen[veld]) => <tr className={styles.vet}>
    <th scope="row">{naam}</th>
    {rijen.map(r => <td className="num" key={r.jaar} {...cijfer(naam, r.jaar, { voorbehoud: jaargrens({ grenzen }, `kas.${veld}`, r.jaar) })}>{toon(r.kas!.bedragen![veld]!)}
      <Herkomst rij={r} pad={["kas", veld]} naam={`${naam} ${r.jaar}`} eenheid={`miljoenen ${valuta}`}/></td>)}
    <td className="num">{toon(totalen[veld])}</td>
  </tr>;
  return <details className={tabel.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${tabel.kas}`}>
      <caption>{["Miljoenen " + valuta, "volgorde van het verslag", "plus is meer kas, min is minder kas",
        ...legenda(posten).map(deel => deel.join(" "))].join(" · ")}</caption>
      <thead><tr><th scope="col">Post</th>{jaren.map(j => <th className="num" scope="col" key={j}>{j}</th>)}
        <th className="num" scope="col">{jarenreeks(jaren)}</th></tr></thead>
      <tbody>
        {vast("groepswinst")}
        {posten.map(p => <tr key={p.soort + p.begrip}>
          <th scope="row">{naamtekst(p)} <Merk post={p}/></th>
          {rijen.map(r => <td className="num" key={r.jaar} {...cijfer(naamtekst(p), r.jaar, { voorbehoud: jaargrens({ grenzen }, "kas.brug", r.jaar) })}>{metPlus(p.bedragen[r.jaar])}
            {p.bedragen[r.jaar] != null && <Herkomst rij={r} pad={["kas", "brug", p.soort === "afgeleid" ? "afgeleid" : p.begrip!]}
              naam={`${naamtekst(p)} ${r.jaar}`} eenheid={`miljoenen ${valuta}`}/>}</td>)}
          <td className={`num ${styles.som}`}>{metPlus(p.totaal)}</td>
        </tr>)}
        {vast("operationeel")}
      </tbody>
    </table></div>
  </details>;
}
