import { Fragment, type ReactNode } from "react";
import { Bronnen } from "./bronnen";
import type { Verloop } from "./koerscijfers";
import { dag, dagen, gemeld, groot, metTeken, MIN, miljoenen, ophaaldatum, percentage } from "./verdienkracht/notatie";
import { metStatus, type Status } from "./gemiddeldewinst";
import { useTekstvorm } from "./tekstvorm";
import { BEWIJS, cijfer, plaats, type Uit } from "./cijferkenmerk";
import { Grenzen } from "./verdienkracht/bronverantwoording";
import styles from "./verdienkracht.module.css";

export type Feit = {
  begrip: string; naam?: string | null; start?: string | null; eind: string; eenheid: string; waarde: string;
  /** De kolom van het verloop van het eigen vermogen, als het bedrag alleen daar staat. */
  lid?: string;
  referentie: string; publicatie?: string | null; bekend_op?: string | null; link?: string | null; link_reden?: string | null;
};
type Jaarwinst = { jaar: number; status?: string; waarde?: string | null; reden?: string; feit?: Feit };
type Uitkomst = {
  /** Hoe het bedrag is vastgesteld, in de woorden van Analyse. */ status?: string; waarde?: string; valuta?: string; reden?: string;
  /** De dagen waarover een splitsing is uitgesloten. */
  controle?: { vanaf: string; tot: string };
};
/** Waaruit het begin van de notering blijkt; de koerskaart zegt het in woorden. */
type Begin = { soort: string; opgehaald_op?: string };
type Bewijs = {
  naam: string; begrip: string; onder?: string | null; referentie: string; datum?: string; eind?: string; link?: string | null; citaat?: string;
  waarde?: string; eenheid?: string;
};
/** Een aantal tegenover het cijfer van EODHD, met het verschil in procenten of waarom de controle niet slaagt. */
type Nagerekend = { waarde?: string; eodhd: { datum: string; waarde: string } | null; verschil?: string; reden?: string };
/** Wat elke notering krijgt, ook zonder jaarcijfers. */
export type Koersdeel = {
  model: string | null; begin: Begin; verloop: Verloop;
  notering: { isin: string; code: string; valuta: string };
  koers: { waarde?: string; valuta?: string; bronwaarde?: string; bronvaluta?: string; datum?: string; opgehaald_op?: string; reden?: string };
};
/** Wat elk rekenmodel op Prijs krijgt: de koers, de winst per aandeel, het aantal aandelen en hun bronnen. */
export type Aandeeldeel = Koersdeel & {
  eenheid: { isin: string; soort: string | null; cfi?: string[]; reden?: string; opgehaald_op?: string };
  splitsingen: { tot?: string; reden?: string; opgehaald_op?: string };
  wisselkoers: { van?: string; naar?: string; datum?: string; waarde?: string; opgehaald_op?: string; reden?: string } | null;
  winst: {
    boekjaar?: number; valuta?: string; voortgezet?: boolean; reden?: string; jaar?: Jaarwinst;
    controle_soort?: string;
  };
  koers_winst: Uitkomst & {
    winst?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null;
    /** Waarom de laatste koersdag ontbreekt; de verhouding is dan van een eerdere dag. */
    terugval?: string;
    /** Hele maanden tussen het einde van de winstperiode en de rekendatum. */
    leeftijd?: number;
    /** Ouder dan de winst in elke reeks van de historie. */
    ouder_dan_historie?: boolean;
    /** Er is al een jaarverslag over een later boekjaar, met waarom die winst nog niet telt. */
    nieuwer_verslag?: string;
  };
  aantal: {
    bron?: "SEC" | "ESEF" | "EODHD"; waarde?: string | null; reden?: string; peildatum?: string; feit?: Feit; opgehaald_op?: string;
    /** Hoe het aantal is vastgesteld. `uitleg` vult het merk of de status aan tot een zin bij de herkomst. `posten`: de bijdragen aan een som. */
    status?: string; merk?: string; uitleg?: string; posten?: { rol: string; bijdrage: string; feit: Feit }[];
    /** Wat het jaarverslag per soort aandelen meldt. */
    per_soort?: Feit[];
    /** Bij EODHD: het toegewezen begrip en waarom het jaarverslag het aantal niet levert. */
    begrip?: string; eenheid?: string; ontbreekt?: string;
    /** `controlerol`: of het kwartaalcijfer van EODHD in `controle` het aantal toetst of alleen informatie is. */
    verschil?: string; controle?: { datum: string; waarde: string } | null; controlerol?: "toets" | "informatief";
    /** Of het aantal compleet is, als niet bewezen is dat er één soort aandelen uitstaat. */
    nagerekend?: { boekjaar: Nagerekend & Status & { jaar: number | null }; nu: Nagerekend & {
      /** Ontbreken in een gesprek dat vóór stap 07m is vastgelegd; toen toetste altijd het kwartaalcijfer van nu. */
      naam?: string; maat?: "jaarcijfer" | "kwartaalcijfer"; jaar?: number } };
    /** `alleen_preferent`: naast de gewone aandelen staan alleen preferente aandelen uit. */
    enige_soort?: { stand: "bewezen" | "meer" | "open"; alleen_preferent?: boolean; reden?: string; bronnen: Bewijs[] };
  };
  beurswaarde: Uitkomst & { geschat?: true };
};

export const WINST = "Verwaterde winst per aandeel";
export const aandelen = (waarde: string) => Number(waarde).toLocaleString("nl-NL");
/** Hoe het aantal zich verhoudt tot zijn controlecijfer; een klein verschil wordt geen nul. */
const afwijking = (verschil: string) => Number(verschil) === 0 ? "gelijk aan"
  : `wijkt ${Number(verschil) < 0.05 ? "minder dan 0,1" : percentage(Number(verschil))}% af van`;

/** Hoe ver het aantal van het nieuwste gedateerde cijfer van EODHD ligt, achter de zin over zijn peildatum. */
export const aantalverschil = ({ verschil, controle }: Aandeeldeel["aantal"]) =>
  verschil && controle ? `; ${afwijking(verschil)} het kwartaalcijfer per ${dag(controle.datum)}` : "";

export const miljoenbedrag = (waarde: string) =>
  `${(Number(waarde) / 1e6).toLocaleString("nl-NL", { maximumFractionDigits: 3 }).replace(/^-/, MIN)} miljoen`;

/** De tabel van koers naar uitkomst, dichtgeklapt onder de tegels. Als tekst blijven alleen de grondslagen over. */
export function Prijsbedragen({ titel, voorbehoud = [], children }: { titel: string; /** Wat per jaar bij de bedragen is voorbehouden. */ voorbehoud?: [jaar: number, tekst: string][]; children: ReactNode }) {
  if (useTekstvorm()) return <><h2>Grondslagen</h2><ul>{children}</ul><Grenzen regels={voorbehoud}/></>;
  return <div className="card" id="prijsbedragen">{voorbehoud.length > 0 && <div className="card-b"><Grenzen regels={voorbehoud}/></div>}<details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
      <caption>{titel}</caption>
      <tbody>{children}</tbody>
    </table></div>
  </details></div>;
}

export function Rij({ naam, bij, bedrag, reden, stappen = [], grondslag, status, geschat, uit, voorbehoud, tijdvak = "", plek, children }: {
  naam: string; bij?: ReactNode; bedrag?: ReactNode; reden?: string; children?: ReactNode;
  /** Waaruit het bedrag volgt of wat het begrenst, open in beeld. */
  stappen?: (string | false | null | undefined)[];
  /** Een bedrag waarop een maatstaf rust en dat nergens anders open in beeld staat: ook in de tekstvorm. */
  grondslag?: boolean;
  /** Hoe het bedrag volgens de uitkomst is vastgesteld. */
  status?: string;
  /** Of het bedrag volgens de uitkomst is geschat. */
  geschat?: boolean;
  uit?: Uit;
  /** Wat het bedrag volgens de uitkomst begrenst. */
  voorbehoud?: string[];
  /** De periode waarvoor het bedrag geldt, als dezelfde naam in meer perioden voorkomt. */
  tijdvak?: string;
  /** De plek van een cijfer dat elke lezer uit de uitkomst haalt. */
  plek?: ReturnType<typeof plaats>;
}) {
  if (useTekstvorm()) return grondslag && <li>{naam}{bij && <> ({bij})</>}: {bedrag || "open"}
    {[reden, ...stappen].map(tekst => tekst && <div key={tekst}>{tekst}</div>)}</li>;
  return <tr {...plek ?? cijfer(naam, tijdvak, { uit, status: bedrag ? status : "open", geschat: !!bedrag && geschat, voorbehoud: voorbehoud?.join("\n") })}>
    <th scope="row">{naam}{bij && <small className={`muted ${styles.herkomst}`}>{bij}</small>}</th>
    <td className={styles.waarde}><div>
      {bedrag ? <strong>{bedrag}</strong> : "—"}
      {reden && <small className={styles.herkomst}>{reden}</small>}
      {stappen.map(stap => stap && <small key={stap} className={styles.herkomst}>{stap}</small>)}
      {children && <details className={styles.uitklap}>
        <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
        <div className={styles.herkomstblok}>{children}</div>
      </details>}
    </div></td>
  </tr>;
}

function Narekening({ naam, c, children }: { naam: string; c: Nagerekend; children: ReactNode }) {
  return <p><strong>{naam}: {c.verschil == null ? "open" : `${metTeken(Number(c.verschil), percentage(Number(c.verschil)))}%`}</strong>
    {c.reden && <><br/>{c.reden}</>}
    <br/>{children}{c.eodhd && <><br/>EODHD <code>commonStockSharesOutstanding</code> per {dag(c.eodhd.datum)} · {aandelen(c.eodhd.waarde)}</>}</p>;
}

const onderBoven = (verschil: string) => Number(verschil) === 0 ? "gelijk aan"
  : `${percentage(Math.abs(Number(verschil)))}% ${Number(verschil) < 0 ? "onder" : "boven"}`;

const effect: Record<string, string> = { gewoon: "gewoon aandeel", preferent: "preferent aandeel", certificaat: "certificaat" };

export function Slotkoersbron({ a: { verloop } }: { a: Koersdeel }) {
  return <Bronnen bronnen={verloop.koers?.herkomst?.bronnen?.slice(0, 1)}/>;
}

export function Koersbron({ a }: { a: Aandeeldeel }) {
  const { eenheid } = a;
  return <>
    <Slotkoersbron a={a}/>
    <p><strong>Verhandelde eenheid</strong><br/>
      {eenheid.cfi?.length ? <>CFI-code <code>{eenheid.cfi.join(", ")}</code>{eenheid.soort && ` · ${effect[eenheid.soort]}`}</> : "Geen CFI-code"}
      {eenheid.reden && <> · {eenheid.reden}</>}
      <br/>Veld <code>gnr_cfi_code</code> bij ISIN <code>{eenheid.isin}</code> in ESMA FIRDS
      {eenheid.opgehaald_op && <>, opgehaald op {ophaaldatum(eenheid.opgehaald_op, "short")}</>}.
      <br/><a href={`https://registers.esma.europa.eu/solr/esma_registers_firds/select?${new URLSearchParams({
        q: `isin:${eenheid.isin} AND latest_received_flag:1`, fl: "isin,mic,gnr_cfi_code", wt: "json" })}`}
        target="_blank" rel="noopener noreferrer">Open de regels in FIRDS</a></p>
  </>;
}

const feitbedrag = (f: Feit) => `${f.start ? dagen(f.start, f.eind) : `per ${dag(f.eind)}`} · ${
  f.eenheid === "verhouding" ? `verhouding ${aandelen(f.waarde)}` : f.eenheid === "aandelen" ? `${aandelen(f.waarde)} aandelen`
    : Math.abs(Number(f.waarde)) >= 1e6 ? `${miljoenbedrag(f.waarde)} ${f.eenheid}` : gemeld(f.waarde, f.eenheid)} zoals gerapporteerd`;
/** Een feit in één regel, voor de toelichting bij een cijfer. */
export const feitregel = (f: Feit) => [f.begrip, f.naam, f.lid && `kolom ${f.lid}`, feitbedrag(f)].filter(Boolean).join(" · ");

export function Winstbron({ feit: f }: { feit: Feit }) {
  return <p {...BEWIJS}><code>{f.begrip}</code>{f.naam && <> · {f.naam}</>}{f.lid && <> · kolom <code>{f.lid}</code></>}
    <br/>{feitbedrag(f)}
    <br/>Uit {f.referentie}{f.publicatie ? ` · gepubliceerd ${dag(f.publicatie.slice(0, 10))}`
      : f.bekend_op && ` · bekend op ${dag(f.bekend_op.slice(0, 10))}`}
    {f.link && <><br/><a href={f.link} target="_blank" rel="noopener noreferrer">Open de publicatie</a></>}
    {f.link_reden && <><br/>{f.link_reden}</>}</p>;
}

/** De rij met het aantal, zijn peildatum en zijn herkomst. */
export function Aantalrij({ a, grondslag }: { a: Aandeeldeel; grondslag?: boolean }) {
  const { aantal } = a;
  return <Rij grondslag={grondslag} status={aantal.status} naam="Aantal aandelen"
    bij={aantal.waarde && (aantal.peildatum ? `per ${dag(aantal.peildatum)}${aantal.merk ? `, ${aantal.merk}` : ""}` : "peildatum onbekend")}
    reden={aantal.reden} bedrag={aantal.waarde && aandelen(aantal.waarde)}
    stappen={[aantal.posten?.map(({ rol, bijdrage }, i) => `${bijdrage.startsWith("-") ? `${MIN} ` : i ? "+ " : ""}${aandelen(bijdrage.replace("-", ""))} ${rol}`).join(" ")]}>
    {aantal.bron && <Aantalbron a={a}/>}
  </Rij>;
}

/** Het aantal met zijn controle, en de bron die wel of niet bewijst dat er één soort uitstaat. */
function Aantalbron({ a: { aantal, notering, eenheid } }: { a: Aandeeldeel }) {
  const { controle, enige_soort: soort, nagerekend } = aantal;
  const informatief = aantal.controlerol === "informatief";
  return <>
    {aantal.uitleg && <p><strong>{groot(aantal.merk ?? aantal.status ?? "")}</strong> {aantal.uitleg}</p>}
    {aantal.feit && <Winstbron feit={aantal.feit}/>}
    {aantal.posten?.map(p => <Fragment key={p.rol}><p>{p.bijdrage.startsWith("-") ? "Daarvan afgetrokken, " : ""}{p.rol}:</p><Winstbron feit={p.feit}/></Fragment>)}
    {aantal.per_soort && <p><strong>Per soort aandelen</strong> in het jaarverslag:</p>}
    {aantal.per_soort?.map((f, i) => <Winstbron key={i} feit={f}/>)}
    {informatief && controle && <p>Kwartaalcijfer van EODHD <code>commonStockSharesOutstanding</code> per {dag(controle.datum)} · {aandelen(controle.waarde)}
      {aantal.verschil && <> · verschil {percentage(Number(aantal.verschil))}%</>}
      <br/>Alleen ter informatie: het kan een gemiddelde of verwaterd aantal zijn. Opgehaald op {ophaaldatum(aantal.opgehaald_op!, "short")}.</p>}
    {aantal.bron === "EODHD" && <p>
      {aantal.ontbreekt && <>{aantal.ontbreekt} Daarom komt het van EODHD.<br/></>}
      EODHD <code>SharesStats.SharesOutstanding</code> · {aantal.waarde ? `${aandelen(aantal.waarde)} aandelen` : "ontbreekt"}
      {aantal.begrip && <><br/>Door AIMM toegewezen aan <code>{aantal.begrip}</code>; EODHD noemt zelf geen begrip.</>}
      {controle && <><br/>Kwartaalcijfer <code>commonStockSharesOutstanding</code> per {dag(controle.datum)} · {aandelen(controle.waarde)}
        {aantal.verschil && !nagerekend && <> · verschil {percentage(Number(aantal.verschil))}%</>}</>}
      <br/>Opgehaald op {ophaaldatum(aantal.opgehaald_op!, "short")}.
      <br/>Het kwartaalcijfer kan een gemiddelde of verwaterd aantal zijn en dient alleen ter controle. Beide cijfers
      komen van EODHD, dus de controle is niet onafhankelijk.
      {aantal.waarde && <><br/>Het aantal heeft geen peildatum. Latere inkoop, intrekking of uitgifte kan ontbreken.</>}</p>}
    {nagerekend && <>
      <p><strong>Telt dit aantal alle gewone aandelen?</strong><br/>De controles zetten het jaarcijfer van EODHD tegenover het aantal uit de winst,
        en het gebruikte aantal tegenover {nagerekend.nu.maat === "jaarcijfer" ? "hetzelfde jaarcijfer" : "haar laatste kwartaalcijfer"}. Elk verschil mag hooguit 5% zijn.
        Een extra soort gewone aandelen binnen die marge kan onopgemerkt blijven. Preferente aandelen ziet de controle niet.
        {aantal.bron === "SEC" && <> EODHD opgehaald op {ophaaldatum(aantal.opgehaald_op!, "short")}.</>}</p>
      <Narekening naam={`Over boekjaar ${nagerekend.boekjaar.jaar ?? "onbekend"}`} c={nagerekend.boekjaar}>
        Winst voor aandeelhouders ÷ verwaterde winst per aandeel{nagerekend.boekjaar.waarde && ` · ${metStatus(nagerekend.boekjaar, aandelen(String(Math.round(Number(nagerekend.boekjaar.waarde)))))}`}</Narekening>
      <Narekening naam={nagerekend.nu.naam ?? "Nu"} c={nagerekend.nu}>Het gebruikte aantal{aantal.waarde && ` · ${aandelen(aantal.waarde)}`}
        {nagerekend.nu.jaar && nagerekend.nu.verschil && ` · ${onderBoven(nagerekend.nu.verschil)} het EODHD-${nagerekend.nu.maat} over ${nagerekend.nu.jaar}`}</Narekening>
    </>}
    {soort && <><p><strong>{soort.stand === "bewezen" ? `Eén soort ${soort.alleen_preferent ? "gewone " : ""}aandelen`
      : soort.stand === "meer" ? "Meer dan één soort aandelen" : "Aantal soorten onzeker"}</strong>
      {soort.reden && <><br/>{soort.reden}</>}</p>
      {soort.bronnen.map(b => <p key={b.naam + b.begrip + b.referentie}>{b.naam} · <code>{b.begrip}</code>
        {b.onder && <> · onder “{b.onder}”</>}
        {b.waarde != null && <> · {b.eenheid === "aandelen" ? aandelen(b.waarde) : miljoenen.format(Number(b.waarde))} {b.eenheid} gemeld</>}
        {b.citaat && <><br/>“{b.citaat}”</>}
        <br/>Per {dag((b.datum ?? b.eind)!)} · uit {b.referentie}
        {b.link && <><br/><a href={b.link} target="_blank" rel="noopener noreferrer">Open de publicatie</a></>}</p>)}
      {soort.stand === "bewezen" && eenheid.soort === "gewoon" && <p>Koppeling: ISIN <code>{notering.isin}</code> is volgens ESMA FIRDS een gewoon
        aandeel. Meer beurzen voor dit ISIN zijn meer noteringen, geen extra soort.</p>}</>}
  </>;
}
