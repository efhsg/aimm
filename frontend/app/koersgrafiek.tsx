import { useMemo, type ReactNode } from "react";
import { Drieluik, Koerswinstrijen, Koerswinsttekst, Leeszin, Toelichting, type Winstvenster, type Winstverloop } from "./koerswinst";
import { dag, getalOfDeel, ophaaldatum, opsomming, perAandeel, verschil } from "./verdienkracht/notatie";
import { Bespreek } from "./dialoog/kaarten";
import { useTekstvorm } from "./tekstvorm";
import { cijfer } from "./cijferkenmerk";
import styles from "./verdienkracht.module.css";

export type Punt = [datum: string, koers: string];
type Zijde = { datum: string; geleverd: string; vergelijkbaar: string };
/** `datum` is de eerste koersdag op de nieuwe basis, `gemeld` de datum bij EODHD als die afwijkt. */
type Splitsing = { datum: string; gemeld?: string; nieuw: string; oud: string; verwerkt: boolean; voor: Zijde; na: Zijde };
type Grens = { vanaf: string; soort: string; van?: string | null; tot?: string | null; datum?: string; gemeld?: string; nieuw?: string; oud?: string };
export type Venster = { begin: Punt; eind: Punt; punten: number; verandering: string | null; korter: boolean;
  /** Ontbreekt bij minder dan twee koersen. */
  dividend?: { som: string; verandering: string; reden?: undefined } | { reden: string };
  /** Ontbreekt bij minder dan twee koersen en in een gesprek dat vóór stap 07j is vastgelegd. */
  winst?: Winstvenster };
type Dividendreeks = { lijst?: { datum: string; waarde: string; valuta: string }[]; tot?: string; opgehaald_op?: string; reden?: string };
export type Verloop = { punten: Punt[]; splitsingen: Splitsing[]; grenzen: Grens[]; perioden: Record<string, Venster>; dividend?: Dividendreeks;
  /** Ontbreekt in een gesprek dat vóór stap 07j is vastgelegd. */
  winst?: Winstverloop };
export type Begin = {
  soort: "beurs" | "wisseling" | "verslag" | "vervangen" | "onbevestigd"; vanaf?: string; mic?: string; datum?: string;
  handelsplaatsen?: number; eerder?: string[]; reden?: string; opgehaald_op?: string;
  /** Uit het jaarverslag, als FIRDS geen datum geeft. */
  citaat?: string; referentie?: string; link?: string | null;
};

const KEUZES = [["alles", "Alles"], ["10", "10 jaar"], ["5", "5 jaar"], ["3", "3 jaar"], ["1", "1 jaar"]] as const;

/** De gekozen periode van de grafiek. De pagina bewaart haar, zodat een gesprek dezelfde grafiek kent als het scherm. */
export type Koerskeuze = [keuze: string, kies: (keuze: string) => void];
export const KOERSBEGIN = "1";

const vensterdagen = ({ begin, eind }: Venster) => `${dag(begin[0])} t/m ${dag(eind[0])}`;
/** De periode van de grafiek waarin een cijfer met dit tijdvak staat. */
export const koersperiode = (verloop: Verloop, tijdvak: string) => Object.keys(verloop.perioden).find(k => vensterdagen(verloop.perioden[k]!) === tijdvak);

/** Koers, jaarwinst per aandeel en koers / winst over de gekozen periode, met elke verandering uit de analyse. `twaalf`: de tegel koers / winst
    toont ook een winst over twaalf maanden. `vereist`: de kaart over de vereiste groei staat op de pagina. */
export function Koersgrafiek({ periode: [keuze, kies] = [KOERSBEGIN, () => {}], verloop, begin, valuta, bronvaluta, twaalf = false, vereist = false, herkomst }: {
  periode?: Koerskeuze; verloop: Verloop; begin: Begin; valuta: string; bronvaluta: string; twaalf?: boolean; vereist?: boolean; herkomst: ReactNode;
}) {
  const venster = verloop.perioden[keuze]!;
  const punten = useMemo(() => verloop.punten.filter(p => p[0] >= venster.begin[0]), [verloop, venster]);
  const [datum, koers] = verloop.punten.at(-1)!;
  const { verandering, dividend: met } = venster;
  const dividenden = dividendenIn(verloop, venster);
  const uitleg = keuze === "alles" || venster.korter ? verloop.grenzen.map(g => grenstekst(g, begin)) : [];
  const splitsingen = verloop.splitsingen.filter(s => s.datum > venster.begin[0]);
  const onbevestigd = begin.soort === "onbevestigd" && <><strong>Let op.</strong> De koersverandering betreft de getoonde reeks. Het begin van
    deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen.</>;

  // Als tekst staan alle perioden onder elkaar, met één keer de uitleg die voor de hele reeks geldt.
  if (useTekstvorm()) return <>
    <h2>Volgde de koers de winst?</h2>
    <p>Laatste koers: {perAandeel(koers, valuta)}, slotkoers {dag(datum)}</p>
    <ul>{KEUZES.map(([naam, tekst]) => <li key={naam}><Verandering kop={`${tekst} · `} verloop={verloop} venster={verloop.perioden[naam]!} valuta={valuta}/>
      <Koerswinsttekst verloop={verloop} venster={verloop.perioden[naam]!} valuta={valuta}/>
      {verloop.perioden[naam]!.korter && <div>{korter(naam, verloop.grenzen.length > 0)}</div>}</li>)}</ul>
    {onbevestigd && <p>{onbevestigd}</p>}
    {verloop.grenzen.map(g => <p key={g.soort + g.vanaf}>{grenstekst(g, begin)}</p>)}
    <Toelichting verloop={verloop} venster={verloop.perioden.alles!} valuta={valuta} datum={datum} twaalf={twaalf} vereist={vereist}/>
  </>;

  return <div className="card" id="koers">
    <div className="card-h"><h2>Volgde de koers de winst?</h2>
      <p className={styles.nieuwste}><strong>{perAandeel(koers, valuta)}</strong>{" "}
        <span className="muted">slotkoers {dag(datum)}</span></p><Bespreek kaart="koers" keuze={keuze} toevoeging={KEUZES.find(([naam]) => naam === keuze)![1]}/></div>
    <div className="card-b">
      <div className={styles.koerskop}>
        <div className={`${styles.periode} ${styles.koersperiode}`} role="group" aria-label="Periode van de drie grafieken">
          {KEUZES.map(([naam, tekst]) => <button key={naam} aria-pressed={keuze === naam}
            className={keuze === naam ? "btn-primary" : undefined} onClick={() => kies(naam)}>{tekst}</button>)}
        </div>
        <Leeszin venster={venster}/>
      </div>
      <Drieluik key={keuze} verloop={verloop} venster={venster} punten={punten} valuta={valuta}
        dividend={metDividend(verloop, venster, valuta)} open={verandering == null ? EEN_KOERS : undefined} twaalf={twaalf}/>
      {met?.reden && <p><strong>Verandering met dividend open.</strong> {met.reden}</p>}
      {verandering != null && onbevestigd && <p>{onbevestigd}</p>}
      {venster.korter && <p>{korter(keuze, uitleg.length > 0)}</p>}
      {uitleg.map(tekst => <p key={tekst}>{tekst}</p>)}
      <Toelichting verloop={verloop} venster={venster} valuta={valuta} datum={datum} twaalf={twaalf} vereist={vereist}/>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van koers, jaarwinst en koers / winst</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>Van begin naar einde: koers, winst per aandeel en koers / winst</caption>
        <tbody>
          <tr {...cijfer("Slotkoers aan het begin", vensterdagen(venster))}><th scope="row">Begin <small className={`muted ${styles.herkomst}`}>{dag(venster.begin[0])}</small></th>
            <td className={styles.waarde}><strong>{perAandeel(venster.begin[1], valuta, 8)}</strong></td></tr>
          {splitsingen.map(s => <tr key={s.datum}>
            <th scope="row">Splitsing {getalOfDeel(s.nieuw)} voor {getalOfDeel(s.oud)}
              <small className={`muted ${styles.herkomst}`}>{dag(s.datum)}{
                s.gemeld && <><br/>EODHD meldt {dag(s.gemeld)}; koers en correctie gaan hier over</>}</small></th>
            <td className={styles.waarde}><strong>{s.verwerkt ? "al verwerkt door EODHD"
              : `oudere koersen × ${getalOfDeel(s.oud)} ÷ ${getalOfDeel(s.nieuw)}`}</strong>
              {[s.voor, s.na].map(z => <small key={z.datum} className={styles.herkomst}>{dag(z.datum)}: geleverd{" "}
                {perAandeel(z.geleverd, bronvaluta, 8)}, in de lijn {perAandeel(z.vergelijkbaar, valuta, 4)}</small>)}</td>
          </tr>)}
          {dividenden.map(d => <tr key={d.datum + d.waarde} {...cijfer(`Dividend per aandeel ${dag(d.datum)}`, vensterdagen(venster))}>
            <th scope="row">Dividend per aandeel <small className={`muted ${styles.herkomst}`}>ex-datum {dag(d.datum)}</small></th>
            <td className={styles.waarde}><strong>{perAandeel(d.waarde, d.valuta, 8)}</strong></td></tr>)}
          <tr {...cijfer("Slotkoers aan het einde", vensterdagen(venster))}><th scope="row">Einde <small className={`muted ${styles.herkomst}`}>{dag(venster.eind[0])}</small></th>
            <td className={styles.waarde}><strong>{perAandeel(venster.eind[1], valuta, 8)}</strong></td></tr>
          <tr {...cijfer("Koersverandering zonder dividend", vensterdagen(venster), { status: verandering != null && "berekend",
            voorbehoud: [begin.soort === "onbevestigd" && "Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen.",
              venster.korter && korter(keuze, uitleg.length > 0)].filter(Boolean).join(" ") })}><th scope="row">Verandering zonder dividend <small className={`muted ${styles.herkomst}`}>(einde ÷ begin − 1) × 100%</small></th>
            <td className={styles.waarde}><strong>{verandering == null ? "—"
              : verschil(verandering, 2)}</strong>
              {!splitsingen.length && <small className={styles.herkomst}>Geen splitsing toegepast in deze periode.</small>}
              <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van de koerslijn</span></summary>
                <div className={styles.herkomstblok}>{herkomst}</div></details></td></tr>
          {met && <tr {...cijfer("Koersverandering met dividend", vensterdagen(venster), { status: met.reden === undefined && "berekend" })}><th scope="row">Verandering met dividend <small className={`muted ${styles.herkomst}`}>((einde + dividend) ÷ begin − 1) × 100%, zonder herbelegging</small></th>
            <td className={styles.waarde}><strong>{met.reden === undefined ? verschil(met.verandering, 2) : "—"}</strong>
              <small className={styles.herkomst}>{met.reden ?? (dividenden.length > 0 ? `dividend samen ${perAandeel(met.som, valuta, 8)}` : "Geen dividend in deze periode.")}</small>
              {verloop.dividend?.opgehaald_op && <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van het dividend</span></summary>
                <div className={styles.herkomstblok}><p>Dividendreeks van deze notering bij EODHD, op de aandelenbasis van de lijn.
                  <br/>Opgehaald op {ophaaldatum(verloop.dividend.opgehaald_op, "short")}.</p></div></details>}</td></tr>}
          <Koerswinstrijen verloop={verloop} venster={venster} valuta={valuta} tijdvak={vensterdagen(venster)}/>
        </tbody>
      </table></div>
    </details>
  </div>;
}

const dividendenIn = (verloop: Verloop, { begin, eind }: Venster) =>
  verloop.dividend?.lijst?.filter(d => d.datum > begin[0] && d.datum <= eind[0]) ?? [];
const korter = (jaren: string, vergelijkbaar: boolean) =>
  `Kortere reeks: er zijn geen ${vergelijkbaar ? "vergelijkbare " : ""}koersen over de hele ${jaren} jaar.`;

/** De verandering over één periode als tekst, zonder en met dividend, met haar begin en einde. */
function Verandering({ kop, verloop, venster, valuta }: { kop: string; verloop: Verloop; venster: Venster; valuta: string }) {
  const { verandering, begin, eind } = venster;
  return <><p>{kop}<strong>{verandering == null ? "Verandering open" : verschil(verandering)}</strong>
    {" "}zonder dividend · {metDividend(verloop, venster, valuta) && `${metDividend(verloop, venster, valuta)} · `}van {perAandeel(begin[1], valuta)} op {dag(begin[0])} tot{" "}
    {perAandeel(eind[1], valuta)} op {dag(eind[0])}{verandering == null && `. ${EEN_KOERS}`}</p>
    {venster.dividend?.reden && <p><strong>Verandering met dividend open.</strong> {venster.dividend.reden}</p>}</>;
}
const EEN_KOERS = "Met één vergelijkbare koers is er geen verandering te berekenen.";
const metDividend = (verloop: Verloop, venster: Venster, valuta: string) => {
  const met = venster.dividend;
  return met && met.reden === undefined && (dividendenIn(verloop, venster).length > 0
    ? `${verschil(met.verandering)} met ${perAandeel(met.som, valuta)} dividend` : "geen dividend in deze periode");
};

/** Waarom de lijn later begint dan de geleverde koersen. */
function grenstekst(g: Grens, begin: Begin) {
  const oud = begin.eerder && `ISIN ${opsomming.format(begin.eerder)}`;
  if (g.soort === "beurs") return `De lijn begint op ${dag(g.vanaf)}: de handel onder deze ISIN op deze beurs begon op ${
    dag(begin.vanaf!)}. Oudere koersen horen bij een eerder effect en tellen niet mee.`;
  if (g.soort === "wisseling") return `De lijn begint op ${dag(g.vanaf)}. Op ${dag(begin.datum!)} verving deze ISIN op ${
    begin.handelsplaatsen} andere handelsplaatsen ${oud}. De eerste handelsdag op deze beurs zelf is niet bevestigd; daarom tellen koersen tot en met ${
    dag(begin.datum!)} niet mee.`;
  if (g.soort === "verslag") return `De lijn begint op ${dag(g.vanaf)}. Volgens het jaarverslag zijn de aandelen op ${dag(begin.datum!)} door andere vervangen. ${
    begin.reden ? "ESMA FIRDS heeft nog geen gegevens geleverd" : "ESMA FIRDS geeft geen datum"}; de eerste handelsdag op deze beurs is niet bevestigd. Daarom tellen ook de koersen van de week erna niet mee.`;
  if (g.soort === "vervangen") return `Alleen de laatste koers telt. Op deze beurs is eerder ${oud} verhandeld en de dag van de wisseling is niet bekend.`;
  if (g.soort === "onderbreking") return `De lijn begint op ${dag(g.vanaf)}. Daarvoor zit een onderbreking of een sprong die geen splitsing verklaart; oudere koersen zijn niet aantoonbaar vergelijkbaar.`;
  if (g.soort === "splitsing") return `De lijn begint op ${dag(g.vanaf)}. Niet vast te stellen of de geleverde koersen de splitsing van ${
    getalOfDeel(g.nieuw!)} voor ${getalOfDeel(g.oud!)} op ${dag(g.datum!)}${
    g.gemeld ? ` (door EODHD gemeld op ${dag(g.gemeld)})` : ""} al bevatten.`;
  return `De lijn begint op ${dag(g.vanaf)}. De splitsingshistorie ${g.van && g.tot ? `dekt ${dag(g.van)} tot en met ${dag(g.tot)}` : "ontbreekt"}; van oudere koersen staat de vergelijkbaarheid niet vast.`;
}

/** Waaruit het begin van de notering blijkt. */
export function Beginbron({ begin, isin }: { begin: Begin; isin: string }) {
  return <p><strong>Begin van de notering</strong><br/>
    {begin.soort === "beurs" && <>Eerste handelsdag {dag(begin.vanaf!)} op <code>{begin.mic}</code></>}
    {begin.soort === "wisseling" && <>{opsomming.format(begin.eerder!)} eindigde en {isin} begon op {begin.handelsplaatsen} handelsplaatsen,
      op {dag(begin.datum!)}. Deze beurs zelf staat er niet bij</>}
    {begin.soort === "verslag" && <>Vervanging van aandelen op {dag(begin.datum!)}: “{begin.citaat}”
      <br/>Uit {begin.referentie}{begin.link && <> · <a href={begin.link} target="_blank" rel="noopener noreferrer">open de publicatie</a></>}
      {begin.reden && <><br/>{begin.reden}</>}</>}
    {begin.soort === "vervangen" && <>Op deze beurs staat alleen {opsomming.format(begin.eerder!)}</>}
    {begin.soort === "onbevestigd" && (begin.reden ?? "Geen eerste handelsdag op deze beurs en geen aanwijzing voor een eerdere ISIN")}
    {begin.opgehaald_op && <><br/>Velden <code>mic</code>, <code>mrkt_trdng_start_date</code> en <code>mrkt_trdng_trmination_date</code> in ESMA FIRDS.
      <br/><a href={`https://registers.esma.europa.eu/solr/esma_registers_firds/select?${new URLSearchParams({
        q: `isin:(${[isin, ...begin.eerder ?? []].join(" OR ")}) AND latest_received_flag:1${begin.mic ? ` AND mic:${begin.mic}` : ""}`,
        fl: "isin,mic,mrkt_trdng_start_date,mrkt_trdng_trmination_date", rows: "500", wt: "json" })}`}
        target="_blank" rel="noopener noreferrer">Open de regels in FIRDS</a></>}</p>;
}
