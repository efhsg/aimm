import Link from "next/link";
import type { ReactNode } from "react";
import { adres, type Aandeel } from "./aandeel";
import { boekmaatstaven } from "./boekwaarde";
import { Melding } from "./melding";
import { KASRENDEMENT_GRENS, prijsmaatstaven, usePrijs, type Prijsuitkomst } from "./prijs";
import { Vergelijkkeuze } from "./vergelijkkeuze";
import { Ophaalmelding, Verslagmelding } from "./verslagmelding";
import { overPeriode, rendementsvoorbehoud } from "./verdienkracht";
import { groeimaatstaf } from "./verdienkracht/groei";
import { uitPosten, vind } from "./verdienkracht/herkomst";
import { useJaarcijfers } from "./verdienkracht/jaarcijfers";
import { kasPerWinst, kengetalVoluit, ontbreekt, type Tegelinhoud } from "./verdienkracht/kerncijfers";
import type { Groeireeks, Uitkomst } from "./verdienkracht/model";
import { kasPerWinstnaam, kasnamen, maatnaam } from "./verdienkracht/namen";
import { dag, groot, klein, percentage, procent } from "./verdienkracht/notatie";
import styles from "./vergelijking.module.css";

type Analyse = Uitkomst["analyse"];
type Prijsanalyse = Parameters<typeof prijsmaatstaven>[0];
type Inhoud = Tegelinhoud & { gemiddeld?: Tegelinhoud };
/** Eén maatstaf voor beide bedrijven. `kaart`: waar het getal met zijn herkomst op de eigen pagina staat. */
type Maatstaf = { naam: string; uitleg?: string } & (
  { bron: "verdienkracht"; kaart: string; lees: (a: Analyse) => Inhoud } | { bron: "prijs"; lees: (a: Prijsuitkomst) => Inhoud });
type Groep = [naam: string, Maatstaf[]];

/** De boekjaren waarmee ook de eigen pagina opent. */
const PERIODE = 5;
const MODELLEN: Record<string, string> = { onderneming: "een reguliere onderneming", bank: "een bank", verzekeraar: "een verzekeraar" };
const GROEI: [Groeireeks, string][] = [["omzet", "Omzet"], ["resultaat", "Bedrijfsresultaat"], ["groepswinst", "Groepswinst"], ["per_aandeel", "Winst per aandeel"]];

/** Twee aandelen met dezelfde maatstaven naast elkaar, uit de opgeslagen uitkomsten. Zonder oordeel en zonder berekend verschil. */
export function Vergelijking({ aandelen: [links, rechts], lijst }: { aandelen: [Aandeel, Aandeel]; lijst: Aandeel[] }) {
  const kanten = [useKant(links), useKant(rechts)];
  const analyses = kanten.flatMap(k => k.analyse ?? []);
  const klaar = kanten.every(k => k.klaar);
  const reden = klaar ? zonderTabel(kanten) : undefined;
  const grondslagen = analyses.map(a => a.grondslag);
  return <section className={styles.pagina}>
    <nav className={styles.kruimelpad} aria-label="Kruimelpad">
      <Link href="/">Mijn aandelen</Link> <span aria-hidden="true">/</span> <span>Vergelijking</span>
    </nav>
    <h1>{links.naam} en {rechts.naam}</h1>
    <Vergelijkkeuze aandeel={links} met={rechts} lijst={lijst}/>
    {!klaar ? <p role="status" className="muted">{kanten.some(k => k.cijfers.status === "onbekend") ? "Geen verbinding. We proberen het opnieuw." : "Cijfers laden…"}</p>
      : reden != null ? <>
        {reden && <Melding soort="info" kop="Deze twee aandelen zijn niet met dezelfde maatstaven te vergelijken.">{reden}</Melding>}
        <div className={`card card-b ${styles.koppen}`}>{kanten.map(k => <div key={k.aandeel.id}><Kolomkop kant={k}/></div>)}</div>
      </> : <>
        {analyses[0]?.model === "onderneming" && grondslagen.includes("IFRS") && grondslagen.includes("US GAAP") && <p><strong>Let op.</strong> Onder US GAAP zit de
          rente op operationele leases in de bedrijfslasten, onder IFRS niet. Marge en rendement van het bedrijf onder IFRS vallen daardoor hoger uit
          dan bij gelijke regels.</p>}
        <Tabel kanten={kanten} groepen={maatstaven(analyses)}/>
        <p className="muted">Elk getal is een link naar de kaart op de eigen pagina, met de herkomst. AIMM trekt geen conclusie.</p>
      </>}
  </section>;
}

type Kant = ReturnType<typeof useKant>;

/** Eén kolom: wat voor dit aandeel is opgeslagen. Haalt niets op en rekent niets na. */
function useKant(aandeel: Aandeel) {
  const cijfers = useJaarcijfers(aandeel, { alleenLezen: true });
  const prijs = usePrijs(aandeel, cijfers, "lezen");
  const { status, volledig } = cijfers;
  return { aandeel, cijfers, prijs, analyse: volledig && overPeriode(volledig, PERIODE), prijsanalyse: prijs.passend?.analyse ?? undefined,
    klaar: status !== "controleren" && (status !== "onbekend" || !!volledig) && prijs.gelezen };
}

/** Waarom er geen tabel is. Leeg als de kolomkoppen dat al zeggen, undefined als de tabel kan. */
function zonderTabel(kanten: Kant[]) {
  const bekend = kanten.flatMap(({ aandeel, analyse }) => analyse ? [{ naam: aandeel.naam, analyse }] : []);
  if (!bekend.length) return "";
  const open = bekend.filter(k => !MODELLEN[k.analyse.model ?? ""]);
  if (open.length) return open.map(k => `Voor ${k.naam} staat geen financieel model vast. ${k.analyse.reden ?? ""}`).join(" ");
  const [a, b] = bekend;
  if (a && b && a.analyse.model !== b.analyse.model) return `${a.naam} is ${MODELLEN[a.analyse.model!]} en ${b.naam} is ${MODELLEN[b.analyse.model!]}. Daarvoor gelden andere
    maatstaven voor kwaliteit en prijs. Kies een ander aandeel.`;
  return undefined;
}

/** Wat voor het hele bedrijf geldt: de naam, het laatste boekjaar, de grondslag, de valuta, de koersdatum en elke melding van de eigen pagina. */
function Kolomkop({ kant: { aandeel, cijfers, prijs, analyse, prijsanalyse } }: { kant: Kant }) {
  const laatste = analyse?.jaren.at(-1);
  const verdienkracht = adres("verdienkracht", aandeel.id);
  const koers = prijsanalyse?.koers.datum;
  return <>
    <Link className={styles.naam} href={verdienkracht}>{aandeel.naam}</Link>
    <div className={styles.feiten}>
      {laatste && <div>{laatste.datum ? `Boekjaar tot en met ${dag(laatste.datum)}` : `Boekjaar ${laatste.jaar}, einddatum onbekend`}</div>}
      {analyse && <div>{analyse.grondslag ?? "Grondslag open"}{laatste?.valuta && ` · verslag in ${laatste.valuta}`}</div>}
      {koers && <div>Koers van {dag(koers)}</div>}
      {analyse?.reden && <div>{analyse.reden}</div>}
      {!analyse && <div>Nog geen jaarcijfers. <Link href={verdienkracht}>Open eerst Verdienkracht</Link></div>}
      {analyse?.waarschuwing && <div><strong>Let op:</strong> {analyse.waarschuwing}</div>}
    </div>
    {cijfers.bezig && <Melding soort="info" kop="Jaarcijfers ophalen…"/>}
    <Ophaalmelding cijfers={cijfers} getroffen="Alle uitkomsten in deze kolom rekenen"/>
    <Verslagmelding cijfers={cijfers} pagina={verdienkracht}/>
    {prijs.fout && <Melding soort="fout" kop="Prijs laden mislukt." knop={<button onClick={prijs.opnieuw}>Opnieuw proberen</button>}>{prijs.fout}</Melding>}
  </>;
}

function Tabel({ kanten, groepen }: { kanten: Kant[]; groepen: Groep[] }) {
  return <div className={`card ${styles.kaart}`}><table className={`table ${styles.tabel}`}>
    <thead><tr><th scope="col"><span className="visually-hidden">Maatstaf</span></th>
      {kanten.map(k => <th scope="col" key={k.aandeel.id}><Kolomkop kant={k}/></th>)}</tr></thead>
    {groepen.map(([groep, rijen]) => <tbody key={groep}>
      <tr className={styles.groep}><th scope="rowgroup" colSpan={3}>{groep}</th></tr>
      {rijen.map(m => <tr key={m.naam}>
        <th scope="row">{m.naam}{m.uitleg && <small className="muted">{m.uitleg}</small>}</th>
        {kanten.map(k => <td key={k.aandeel.id} data-label={k.aandeel.naam}><Cel kant={k} maatstaf={m}/></td>)}
      </tr>)}
    </tbody>)}
  </table></div>;
}

function Cel({ kant: { aandeel, analyse, prijsanalyse, prijs }, maatstaf: m }: { kant: Kant; maatstaf: Maatstaf }) {
  const eigen = adres(m.bron, aandeel.id);
  const open = (wat: ReactNode) => <>{ontbreekt}<div>{wat}</div></>;
  if (!analyse) return open(<Link href={adres("verdienkracht", aandeel.id)}>Open eerst Verdienkracht</Link>);
  if (m.bron === "prijs" && !prijsanalyse) return open(prijs.fout ? "Prijs laden mislukt." : <Link href={eigen}>Open eerst Prijs</Link>);
  if (m.bron === "verdienkracht" && !analyse.jaren.length) return open(analyse.reden);
  const inhoud = m.bron === "prijs" ? m.lees(prijsanalyse!) : m.lees(analyse);
  const doel = `${eigen}#${m.bron === "prijs" ? "prijsbedragen" : m.kaart}`;
  const status = inhoud.status.filter(s => !!s) as string[];
  // Ook de vergelijking en de voorbehouden bevatten getallen. Eén link om alles houdt elk getal bij zijn herkomst.
  return <Link className={styles.cel} href={doel}>
    {[inhoud, inhoud.gemiddeld].map((deel, i) => deel && <div key={i} className={styles.getal}>
      <span className={styles.klik}>{deel.getal}</span>{deel.periode && <span className="muted">{deel.periode}</span>}</div>)}
    {inhoud.vergelijking && <div className={styles.klik}>{inhoud.vergelijking}</div>}
    {status.length > 0 && <ul className={`muted ${styles.status}`}>{status.map(s => <li key={s}>{groot(s)}</li>)}</ul>}
  </Link>;
}

/** De maatstaven van het gedeelde financiële model, in vaste volgorde. */
function maatstaven(analyses: Analyse[]): Groep[] {
  const eerste = analyses.find(a => a.kapitaal) ?? analyses[0]!, kaart = eerste.kapitaal;
  const namen = kasnamen(analyses.find(a => a.winstkwaliteit));
  if (eerste.model === "onderneming") return [
    ["Kwaliteit", [
      { naam: maatnaam(eerste, "marge"), bron: "verdienkracht", kaart: "marge", lees: a => kengetal(a, "marge") },
      { naam: maatnaam(eerste, "rendement"), bron: "verdienkracht", kaart: "rendement", uitleg: kaart?.toelichting, lees: a => kengetal(a, "rendement") },
      { naam: kasPerWinstnaam(namen), bron: "verdienkracht", kaart: "kas", lees: a => {
        const kas = a.kerncijfers?.perioden[PERIODE]?.kas_per_winst;
        return kas ? kasPerWinst(kas, a.jaren, kasnamen(a), "voluit").inhoud : NIET_OPGESLAGEN;
      } }]],
    ["Groei", GROEI.map(([veld, naam]) => ({ naam, bron: "verdienkracht", kaart: "groei", lees: a => groeimaatstaf(a.groei?.perioden[PERIODE], veld) }))],
    ["Prijs", ([["jaarwinst", "Koers / winst op de jaarwinst"], ["gemiddelde", "Koers / winst op de gemiddelde winst"],
      ["kasrendement", "Kasrendement", KASRENDEMENT_GRENS]] as const).map(([veld, naam, uitleg]) => ({ naam, uitleg, bron: "prijs",
      lees: a => prijsmaatstaven(a as Prijsanalyse)[veld] }))],
  ];
  const bank = eerste.model === "bank";
  // Bij een bank telt van de drie maten alleen het rendement zelf; de andere twee zijn de factoren ervan.
  const maten = (kaart?.maten ?? []).filter(([veld]) => !bank || veld === "rendement");
  return [
    ["Kwaliteit", [
      ...bank ? [{ naam: eerste.maat ?? "", bron: "verdienkracht", kaart: "marge", lees: kostenratio } as const] : [],
      ...maten.map(([veld, naam, eenheid]) => ({ naam, bron: "verdienkracht", kaart: "rendement",
        uitleg: veld === "rendement" ? kaart!.toelichting : undefined, lees: (a: Analyse) => maat(a, veld, eenheid) } as const))]],
    ["Prijs", ["Koers / boekwaarde", "Rendement op boekwaarde", "Koers / winst"].map(naam => ({ naam, bron: "prijs",
      lees: a => "boekwaarde" in a ? Object.fromEntries(boekmaatstaven({ a, verdienkracht: "" }))[naam]! : NIET_OPGESLAGEN }))],
  ];
}

const NIET_OPGESLAGEN: Tegelinhoud = { getal: ontbreekt, vergelijking: "Niet in de opgeslagen uitkomst.", status: [] };

function kengetal(a: Analyse, veld: "marge" | "rendement"): Inhoud {
  const cijfers = a.kerncijfers?.perioden[PERIODE];
  return cijfers ? kengetalVoluit(cijfers, veld, a.jaren, veld === "rendement" ? rendementsvoorbehoud(a, PERIODE)?.tekst : undefined) : NIET_OPGESLAGEN;
}

/** Welke bedragen achter een jaaruitkomst AIMM uit meer posten berekende, volgens haar eigen herkomst. */
const afgeleid = (rij: Analyse["jaren"][number], pad: string[]) => (vind(rij, pad)?.invoer ?? [])
  .filter(i => uitPosten(vind(rij, i.pad))).map(i => `${klein(i.naam)} afgeleid uit meerdere posten`);

function kostenratio(a: Analyse): Inhoud {
  const rij = a.jaren.at(-1)!;
  const waarde = procent(rij, a.eenheid);
  return { periode: rij.jaar, getal: waarde ? <strong>{waarde}</strong> : ontbreekt, vergelijking: waarde ? undefined : rij.reden,
    status: afgeleid(rij, ["ratio"]) };
}

/** Een maat van de rendementskaart van een bank of verzekeraar in het laatste boekjaar. */
function maat(a: Analyse, veld: "rendement" | "marge" | "omloop", eenheid: string): Inhoud {
  const rij = a.jaren.at(-1)!;
  const { waarde, reden, voorbehoud } = rij.kapitaal?.[veld] ?? {};
  return { periode: rij.jaar, getal: waarde != null ? <strong>{percentage(Number(waarde))}{eenheid}</strong> : ontbreekt, vergelijking: reden,
    status: [...afgeleid(rij, ["kapitaal", veld]), voorbehoud && `voorbehoud: ${voorbehoud}`] };
}
