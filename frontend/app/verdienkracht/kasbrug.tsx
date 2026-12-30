import { Fragment } from "react";
import type { Brugpost, Kasbrug as Brug, Uitkomst } from "./model";
import { bedragNotatie, jarenreeks, metTeken, miljoen, klein, perTekst } from "./notatie";
import { Herkomst, Openredenen, herkomstVan, toelichting } from "./herkomst";
import { Sluiting, bedragsom } from "./optelsom";
import { reeksregel, useTekstvorm } from "../tekstvorm";
import tabel from "../verdienkracht.module.css";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { inMiljoenen, metStatus, uitReeks, type Punt, type Uitkomstcijfer } from "../cijfer";
import { voorbehoudregel } from "../cijferregel";
import { plaats, type Uit } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import styles from "../kasbrug.module.css";

type Metbrug = Brug & Required<Pick<Brug, "posten" | "volgorde" | "grafiek" | "per_jaar">>;
type Reeks = [jaar: number, waarde: number][];
const heeftPosten = (brug: Brug): brug is Metbrug => !!brug.posten;

const effect = (w?: string | number) => metTeken(Number(w), miljoen(Math.abs(Number(w))));
const getallen = (jaren: number[], per: Record<string, Punt>): Reeks =>
  jaren.flatMap(j => per[j]?.waarde == null ? [] : [[j, Number(per[j]!.waarde)]]);
const verschillen = (brug: Metbrug): Reeks => brug.jaren.map(j => [j, Number(brug.per_jaar[j]!.verschil.waarde)]);
const perJaar = (reeks: Reeks) => reeksregel(reeks.map(([j, w]) => [j, effect(w)]));

const TEKENS: Partial<Record<Brugpost["soort"], string>> = { eigen: "◇", afgeleid: "△" };
/** Elk teken dat bij deze posten staat, met wat het betekent. */
const legenda = (posten: Brugpost[]) => Object.entries(TEKENS).flatMap(([soort, teken]) => {
  const status = posten.find(p => p.soort === soort)?.reeks.status;
  return status ? [[teken, status] as const] : [];
});
const Merk = ({ post: { soort, reeks: { status } } }: { post: Brugpost }) => status ? <i className={styles.merk} title={status}>{TEKENS[soort]}</i> : null;
const metNaam = (sleutels: string[], { posten }: Metbrug) => sleutels.map(sleutel => ({ sleutel, post: posten[sleutel]!, naam: posten[sleutel]!.reeks.begrip }));
const regelsVan = (brug: Metbrug) => metNaam(brug.grafiek, brug);
const tabelposten = (brug: Metbrug) => metNaam(brug.volgorde, brug);
/** De posten die volgens de uitkomst in de som van de plussen of de minnen van dit jaar tellen, of niets als zij dat niet zegt. */
const postenIn = ({ per_jaar }: Metbrug, jaar: number, kant: "meer" | "minder") => per_jaar[jaar]![kant].herkomst?.invoer?.map(({ pad }) => pad[1]!);

const sleutelVan = (veld: string, jaar: number | "periode") => `kasbrug|${veld}|${jaar}`;
const PERIODE = "periode", TOTAAL = "totaal", VAST = ["groepswinst", "operationeel"] as const;
/** De cijfers waaruit een cijfer volgens zijn herkomst volgt: een post in één jaar of een bedrag over de periode. */
const uitInvoer = (c: Uitkomstcijfer): Uit | undefined => c.herkomst?.invoer?.map(({ pad: [, veld, deel, jaar] }) =>
  deel === "jaren" ? ["kasbrug", veld!, jaar!] as const : ["kasbrug", `${TOTAAL}.${veld}`, PERIODE] as const);

/** Een bedrag voluit; alle bedragen van de kaart hebben evenveel decimalen. */
const notatie = ({ totalen, bedragen, posten = {} }: Brug) => bedragNotatie([...Object.values(totalen), ...VAST.flatMap(veld => Object.values(bedragen[veld])),
  ...Object.values(posten).flatMap(p => [p.totaal, ...Object.values(p.jaren)])].map(c => c.waarde));
type Bedrag = ReturnType<typeof notatie>;
const heel = (bedrag: Bedrag, w?: string) => bedrag(w).replace(/^-/, "−");
const metPlus = (bedrag: Bedrag, w?: string) => w == null ? "—" : metTeken(Number(w), bedrag(w));

/** De cijfers van de kaart in woorden, voor het gesprek: over de periode en per boekjaar, rechtstreeks uit de uitkomst. */
export function brugcijfers(analyse: Uitkomst["analyse"], periode: number): Lijstcijfer[] {
  const brug = analyse.kasbrug?.perioden[periode];
  if (!brug) return [];
  const { totalen, jaren, bedragen, conclusie } = brug, bedrag = notatie(brug);
  const rijen = new Map(analyse.jaren.map(r => [r.jaar, r]));
  const maak = (veld: string, jaar: number | "periode", c: Uitkomstcijfer, tekst: string | undefined, uitleg: string[] = []): Lijstcijfer => {
    const rij = jaar === PERIODE ? undefined : rijen.get(jaar), h = herkomstVan(c, rij);
    return { id: sleutelVan(veld, jaar), kaart: KAARTEN.kasbrug[1], begrip: c.begrip, jaar: jaar === PERIODE ? jarenreeks(c.periode.jaren ?? []) : String(jaar), geschat: !!c.geschat,
      tekst: tekst == null ? "open" : metStatus(tekst, c), uit: uitInvoer(c), vooraan: tekst == null && c.reden ? [`Open · ${c.reden}`] : [],
      toelichting: [...new Set([...rij && c.herkomst?.pad && h ? toelichting(rij, h, `${c.begrip} ${jaar}`, `miljoenen ${c.eenheid}`) : h?.formule ? [`Berekening · ${h.formule}`] : [],
        ...uitleg, ...voorbehoudregel([...c.voorbehoud ?? [], ...c.vergelijking ?? []])])] };
  };
  const voluit = (c: Uitkomstcijfer, plus = true) => c.waarde == null ? undefined : inMiljoenen((plus ? metPlus : heel)(bedrag, c.waarde), c);
  const buiten = perTekst(Object.entries(brug.uitgesloten ?? {})).map(([welke, reden]) => `${welke} · Telt niet mee · ${reden}`);
  const niet = brug.niet_uitgesplitst;
  const zonder = niet ? perTekst(Object.entries(niet.redenen)).map(([welke, reden], _, alle) => [niet.woorden, alle.length > 1 && welke, reden].filter(Boolean).join(" · ")) : [];
  const vast = (veld: "groepswinst" | "operationeel") => jaren.map(j => maak(veld, j, { ...bedragen[veld][j]!, begrip: totalen[veld].begrip }, voluit({ ...bedragen[veld][j]!, begrip: "" }, false)));
  const periodecijfers = [
    maak("conclusie", PERIODE, conclusie, conclusie.woorden, buiten),
    ...(["groepswinst", "verschil", "operationeel"] as const).map(veld => maak(`${TOTAAL}.${veld}`, PERIODE, totalen[veld], voluit(totalen[veld], veld === "verschil"),
      veld === "verschil" ? zonder : [])),
  ];
  // Zonder uitsplitsing toont de kaart alleen de periode.
  if (!heeftPosten(brug)) return periodecijfers;
  const post = ({ sleutel, post: p, naam }: ReturnType<typeof tabelposten>[number]) => jaren.flatMap(j => p.jaren[j] ? [maak(sleutel, j, { ...uitReeks(p.reeks, p.jaren[j]!), begrip: naam }, voluit(uitReeks(p.reeks, p.jaren[j]!)))] : []);
  const alle = [...tabelposten(brug), ...regelsVan(brug).filter(r => r.post.soort === "overig")];
  return [...periodecijfers,
    ...alle.map(({ sleutel, post: p, naam }) => maak(`${TOTAAL}.${sleutel}`, PERIODE, { ...uitReeks(p.reeks, p.totaal), begrip: naam }, voluit(uitReeks(p.reeks, p.totaal)), p.reeks.status ? [`Elk jaar: ${p.reeks.status}`] : [])),
    ...(["verschil", "meer", "minder"] as const).flatMap(kant => jaren.map(j => maak(kant, j, brug.per_jaar[j]![kant], voluit(brug.per_jaar[j]![kant])))),
    ...vast("groepswinst"), ...alle.flatMap(post), ...vast("operationeel")];
}

/** De posten van het verslag tussen de groepswinst en de operationele kasstroom, opgeteld en per jaar. */
export function Kasbrug({ analyse, periode }: Uitkomst & { periode: number }) {
  const alsTekst = useTekstvorm();
  const brug = analyse.kasbrug?.perioden[periode];
  if (!brug) return null;
  const metPosten = heeftPosten(brug) ? brug : undefined;
  const { operationeel } = brug.totalen;
  // Waar elk cijfer op de kaart staat, met zijn waarde zoals de lijst haar noemt.
  const waarden = new Map(brugcijfers(analyse, periode).map(c => [c.id, c.tekst.split(" · ")[0]!]));
  const wijs: Wijs = (veld, jaar = PERIODE) => { const id = sleutelVan(veld, jaar); return waarden.has(id) ? plaats(id, waarden.get(id)!) : {}; };
  const redenen = perTekst(Object.entries(brug.uitgesloten ?? brug.niet_uitgesplitst?.redenen ?? {}));
  return <div className="card" id="kasbrug">
    <div className="card-h"><h2>{metPosten ? "Waardoor verschilt de kas van de winst?" : `Van winst naar ${klein(operationeel.begrip)}`}</h2><Bespreek kaart="kasbrug"/></div>
    <div className="card-b">
      <div className="muted">{jarenreeks(brug.jaren)} · miljoenen {brug.eenheid}</div>
      <Antwoord brug={brug} wijs={wijs}/>
      {metPosten && (alsTekst ? <Tekst brug={metPosten}/> : <>
        <Posten brug={metPosten} wijs={wijs}/>
        <Jaren brug={metPosten} wijs={wijs}/>
      </>)}
      <Sluiting sommen={sommen(brug)}/>
      <Grenzen regels={brug.jaren.flatMap(jaar => [...new Set([brug.bedragen.groepswinst[jaar]!, brug.bedragen.operationeel[jaar]!, ...Object.values(brug.posten ?? {}).flatMap(p => p.jaren[jaar] ?? [])]
        .flatMap(c => c.vergelijking ?? []))].map((zin): [number, string] => [jaar, zin]))}/>
      {metPosten ? <>
        {redenen.length > 0 && <p>Alleen {jarenreeks(brug.jaren)} {brug.jaren.length === 1 ? "telt" : "tellen"} mee.
          {redenen.map(([jaren, reden]) => <Fragment key={reden}><br/>{jaren} · Telt niet mee · {reden}</Fragment>)}</p>}
        <p className={styles.letop}><strong>Let op.</strong> Dit verklaart de cijfers, niet de oorzaken.</p>
      </> : <p className={styles.letop}><strong>{brug.niet_uitgesplitst?.woorden}.</strong>{" "}
        {redenen.length === 1 ? redenen[0]![1] : redenen.map(([jaren, reden]) => <Fragment key={reden}><br/>{jaren} · {reden}</Fragment>)}</p>}
    </div>
    {metPosten && <Bedragen brug={metPosten} analyse={analyse} wijs={wijs}/>}
  </div>;
}
type Wijs = (veld: string, jaar?: number | "periode") => object;

/** De sommen op de kaart: winst en verschil, de posten, en per jaar de plussen, de minnen en de posten. De tekstvorm noemt de posten van elk
    jaar en het scherm die van een ouder jaar bij aanwijzen; daarom telt elk jaar mee. */
function sommen(brug: Brug) {
  const { eenheid, totalen: t } = brug;
  const som = (totaal: Punt, delen: Punt[]) => bedragsom(eenheid, totaal.waarde!, delen.map(d => d.waarde!));
  const alle = [som(t.operationeel, [t.groepswinst, t.verschil])];
  if (!heeftPosten(brug)) return alle;
  const regels = regelsVan(brug).map(r => r.post);
  return [...alle, som(t.verschil, regels.map(r => r.totaal)), ...brug.jaren.flatMap(jaar => {
    const { verschil, meer, minder } = brug.per_jaar[jaar]!;
    const posten = regels.flatMap(r => r.jaren[jaar]?.waarde == null ? [] : [r.jaren[jaar]!]);
    return [som(verschil, [meer, minder]), som(verschil, posten),
      ...([["meer", meer], ["minder", minder]] as const).flatMap(([kant, c]) => {
        const sleutels = postenIn(brug, jaar, kant);
        return sleutels ? [som(c, sleutels.map(sleutel => brug.posten[sleutel]!.jaren[jaar]!))] : [];
      })];
  })];
}

/** Winst, verschil en kas onder elkaar op één schaal vanaf nul. Wat het verschil betekent, zegt de conclusie. */
function Antwoord({ brug, wijs }: { brug: Brug; wijs: Wijs }) {
  const alsTekst = useTekstvorm();
  const { conclusie, totalen: t } = brug;
  const [winst, kas, verschil] = [t.groepswinst, t.operationeel, t.verschil].map(c => Number(c.waarde)) as [number, number, number];
  const naam = conclusie.woorden ?? t.verschil.begrip, bij = conclusie.voorbehoud?.join(" ");
  if (alsTekst) return <ul>
    <li>{t.groepswinst.begrip}: {miljoen(winst)}</li>
    <li>{naam}: {effect(verschil)}{bij && ` (${bij})`}</li>
    <li>{t.operationeel.begrip}: {miljoen(kas)}</li>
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
    <li><span className={styles.wnaam}>{t.groepswinst.begrip}</span><span className={styles.wbedrag} {...wijs(`${TOTAAL}.groepswinst`)}>{miljoen(winst)}</span>
      <Spoor van={0} tot={winst} soort={styles.winst} onder={winst}/></li>
    <li className={styles.antwoord}><span className={styles.wnaam}><span {...wijs("conclusie")}>{naam}<small>{bij}</small></span></span>
      <span className={styles.wbedrag} {...wijs(`${TOTAAL}.verschil`)}>{effect(verschil)}</span>
      <Spoor van={winst} tot={kas} soort={!brug.posten ? styles.open : verschil < 0 ? styles.netmin : styles.netplus} boven={winst} onder={kas}/></li>
    <li><span className={styles.wnaam}>{t.operationeel.begrip}</span><span className={styles.wbedrag} {...wijs(`${TOTAAL}.operationeel`)}>{miljoen(kas)}</span>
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
function Posten({ brug, wijs }: { brug: Metbrug; wijs: Wijs }) {
  const { jaren, totalen } = brug, regels = regelsVan(brug), formule = totalen.verschil.begrip;
  const verschil = Number(totalen.verschil.waarde);
  let stand = 0;
  const stappen = regels.map(regel => ({ ...regel, van: stand, tot: stand += Number(regel.post.totaal.waarde) }));
  const grenzen = [0, verschil, ...stappen.map(s => s.tot)];
  const laag = Math.min(...grenzen);
  const bereik = Math.max(...grenzen) - laag || 1;
  const x = (w: number) => (w - laag) / bereik * 100;
  const verloop = [...regels.map(r => getallen(jaren, r.post.jaren)), verschillen(brug)];
  const schaal = 24 / Math.max(1, ...verloop.map(v => { const [hoog, diep] = uitersten(v); return hoog - diep; }));
  return <>
    <h3>Welke posten?</h3>
    <p className={styles.legenda}>
      <span><i className={styles.llijn}/>{klein(totalen.groepswinst.begrip)}</span>
      <span><i className={styles.plus}/>+ meer {klein(totalen.operationeel.begrip)}</span>
      <span><i className={styles.min}/>− minder {klein(totalen.operationeel.begrip)}</span>
      <span><i className={styles.lstreep}/>{klein(formule)}</span>
      {legenda(regels.map(r => r.post)).map(([teken, status]) => <span key={teken}><b className={styles.merk}>{teken}</b> {status}</span>)}
    </p>
    <ol className={styles.waterval}>
      <li className={styles.wkop} aria-hidden="true"><span/><span/><span/><span>{jaren.length > 1 ? `${jaren[0]} → ${jaren.at(-1)}` : jaren[0]}</span></li>
      {stappen.map(({ sleutel, post, naam, van, tot }, i) => <li key={sleutel}>
        <span className={styles.wnaam}><b className={styles.nr}>{i + 1}</b>
          <span className={styles.klem} title={naam}>{naam}</span><Merk post={post}/></span>
        <span className={styles.wbedrag} {...post.soort === "overig" ? wijs(`${TOTAAL}.${sleutel}`) : {}}>{effect(post.totaal.waarde)}</span>
        <span className={styles.spoor}>
          <Staaf van={x(van)} tot={x(tot)} soort={tot < van ? styles.min : styles.plus}/>
          <Lijnen boven={x(van)} onder={x(tot)}/>
          <i className={styles.wwinst} style={{ left: `${x(0)}%` }}/>
        </span>
        <Verloop naam={naam} jaren={jaren} reeks={verloop[i]!} schaal={schaal}/>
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
function Jaren({ brug, wijs }: { brug: Metbrug; wijs: Wijs }) {
  const { jaren, per_jaar } = brug, regels = regelsVan(brug), formule = brug.totalen.verschil.begrip;
  const [meer, minder] = [Math.max(0, ...jaren.map(j => Number(per_jaar[j]!.meer.waarde))), Math.max(0, ...jaren.map(j => -Number(per_jaar[j]!.minder.waarde)))];
  const schaal = PLOT / (meer + minder || 1);
  // Tussen de delen blijft 1 px vrij; de rand boven en onder draagt de sommen.
  const nul = meer * schaal + regels.length;
  const hoogte = nul + minder * schaal + regels.length;
  const kolommen = jaren.map(jaar => {
    const delen = regels.map((regel, i) => ({ regel, nr: i + 1, waarde: Number(regel.post.jaren[jaar]?.waarde ?? 0) }));
    // Wat in de som van de plussen telt, staat boven de lijn en wat in die van de minnen telt eronder. Noemt de uitkomst die posten niet,
    // dan staat elk bedrag aan zijn eigen kant van nul.
    const stapel = (kant: "meer" | "minder") => {
      let stand = 1;
      const sleutels = postenIn(brug, jaar, kant);
      return delen.filter(d => sleutels?.includes(d.regel.sleutel) ?? (kant === "meer" ? d.waarde > 0 : d.waarde < 0)).sort((a, b) => Math.abs(b.waarde) - Math.abs(a.waarde)).map(d => {
        const lengte = Math.max(1, Math.abs(d.waarde) * schaal - 1);
        const top = kant === "meer" ? nul - stand - lengte : nul + stand;
        stand += lengte + 1;
        return { ...d, top, lengte };
      });
    };
    const [op, neer] = [stapel("meer"), stapel("minder")];
    // Een samengenomen bedrag van nul heeft geen staaf; het jaartal wijst het dan aan.
    const nulpost = regels.find(({ post: { soort, jaren: per } }) => soort === "overig" && per[jaar] && Number(per[jaar].waarde) === 0);
    return { jaar, nulpost, delen: [...op, ...neer], top: op.at(-1)?.top ?? nul, onder: neer.length ? neer.at(-1)!.top + neer.at(-1)!.lengte : nul };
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
      {kolommen.map(({ jaar, nulpost, delen, top, onder }) => {
        const { verschil, meer: plus, minder: min } = per_jaar[jaar]!;
        // Een som van nul staat niet in beeld; haar kolom of het vak van de staven wijst haar dan aan.
        return <div key={jaar} className={`${styles.kol} ${jaar === nieuwste.jaar ? styles.nu : ""}`} {...!Number(plus.waarde) && wijs("meer", jaar)}>
          <div className={styles.stapel} style={vak} {...!Number(min.waarde) && wijs("minder", jaar)}>
            {Number(plus.waarde) > 0 && <span className={`${styles.tot} ${styles.op}`} style={{ bottom: `calc(100% - var(--rand) - ${top - 3}px)` }} {...wijs("meer", jaar)}>{effect(plus.waarde)}</span>}
            {delen.map(({ regel, nr, waarde, top: y, lengte }) => <i key={nr} className={`${styles.staaf} ${waarde < 0 ? styles.min : styles.plus}`}
              title={`${regel.naam} ${effect(waarde)}`} style={{ ...boven(y), height: lengte }} {...regel.post.soort === "overig" ? wijs(regel.sleutel, jaar) : {}}/>)}
            <i className={styles.winstlijn} style={boven(nul - 1)}/>
            <i className={styles.streep} style={boven(nul - Number(verschil.waarde) * schaal - 1)}/>
            {Number(min.waarde) < 0 && <span className={styles.tot} style={boven(onder + 3)} {...wijs("minder", jaar)}>{effect(min.waarde)}</span>}
          </div>
          <span className={styles.jaar} {...nulpost && wijs(nulpost.sleutel, jaar)}><span className={styles.eeuw}>{String(jaar).slice(0, 2)}</span><span className={styles.kort}>’</span>{String(jaar).slice(2)}</span>
          <strong className={styles.netto} {...wijs("verschil", jaar)}>{effect(verschil.waarde)}</strong>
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

/** De brug in het cijferpakket: elke regel en elk jaar met dezelfde bedragen als in beeld, en waarom een post in een jaar openblijft. */
function Tekst({ brug }: { brug: Metbrug }) {
  const { totalen: t } = brug;
  return <>
    <h3>Welke posten? Plus is meer {klein(t.operationeel.begrip)} dan {klein(t.groepswinst.begrip)}, min is minder</h3>
    <ol>{regelsVan(brug).map(({ post: p, naam }, i) => <li key={i}>{i + 1}. {naam}{p.reeks.status && ` (${p.reeks.status})`}: {effect(p.totaal.waarde)}
      {brug.jaren.length > 1 && <><br/>{perJaar(getallen(brug.jaren, p.jaren))}</>}</li>)}</ol>
    <h3>{t.verschil.begrip} per jaar, met de som van de plussen en minnen</h3>
    <p>{reeksregel(brug.jaren.map(j => {
      const { verschil, meer, minder } = brug.per_jaar[j]!;
      return [j, `${effect(verschil.waarde)} (${effect(meer.waarde)}, ${effect(minder.waarde)})`];
    }))}</p>
    <Openredenen kop="Open posten" posten={tabelposten(brug).map(({ post, naam }) => ({ naam, jaren: post.jaren }))}/>
  </>;
}

/** Alle posten in de volgorde van het verslag, tussen de winst en de kas. */
function Bedragen({ brug, analyse, wijs }: { brug: Metbrug; analyse: Uitkomst["analyse"]; wijs: Wijs }) {
  const { jaren, totalen, bedragen, eenheid } = brug, posten = tabelposten(brug), bedrag = notatie(brug);
  const rijen = jaren.map(j => analyse.jaren.find(r => r.jaar === j)!);
  const vast = (veld: "groepswinst" | "operationeel", naam = totalen[veld].begrip) => <tr className={styles.vet}>
    <th scope="row">{naam}</th>
    {rijen.map(r => <td className="num" key={r.jaar} {...wijs(veld, r.jaar)}>{heel(bedrag, bedragen[veld][r.jaar]!.waarde)}
      <Herkomst rij={r} bron={herkomstVan(bedragen[veld][r.jaar]!, r)} naam={`${naam} ${r.jaar}`} eenheid={`miljoenen ${eenheid}`}/></td>)}
    <td className="num">{heel(bedrag, totalen[veld].waarde)}</td>
  </tr>;
  return <details className={tabel.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${tabel.kas}`}>
      <caption>{["Miljoenen " + eenheid, "volgorde van het verslag", "plus is meer kas, min is minder kas",
        ...legenda(posten.map(p => p.post)).map(deel => deel.join(" "))].join(" · ")}</caption>
      <thead><tr><th scope="col">Post</th>{jaren.map(j => <th className="num" scope="col" key={j}>{j}</th>)}
        <th className="num" scope="col">{jarenreeks(jaren)}</th></tr></thead>
      <tbody>
        {vast("groepswinst")}
        {posten.map(({ sleutel, post: p, naam }) => <tr key={sleutel}>
          <th scope="row">{naam} <Merk post={p}/></th>
          {rijen.map(r => <td className="num" key={r.jaar} {...wijs(sleutel, r.jaar)}>{metPlus(bedrag, p.jaren[r.jaar]?.waarde)}
            <Herkomst rij={r} bron={herkomstVan(p.jaren[r.jaar]!, r)} naam={`${naam} ${r.jaar}`} eenheid={`miljoenen ${eenheid}`}/></td>)}
          <td className={`num ${styles.som}`} {...wijs(`${TOTAAL}.${sleutel}`)}>{metPlus(bedrag, p.totaal.waarde)}</td>
        </tr>)}
        {vast("operationeel")}
      </tbody>
    </table></div>
  </details>;
}
