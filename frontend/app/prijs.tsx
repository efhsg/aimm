import { useEffect, useState, type ReactNode } from "react";
import { haal } from "./toegang";
import { Beginbron, Koersgrafiek, type Begin, type Verloop } from "./koersgrafiek";
import { Melding } from "./melding";
import { Ophaalmelding, Verslagmelding, achterstand } from "./verslagmelding";
import { Tegel } from "./verdienkracht/kerncijfers";
import type { Jaarcijfers } from "./verdienkracht/jaarcijfers";
import { dag, miljoen, miljoenen, ophaaldatum, perAandeel, percentage } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

type Feit = {
  begrip: string; naam?: string | null; start?: string | null; eind: string; eenheid: string; waarde: string;
  referentie: string; publicatie?: string | null; bekend_op?: string | null; link?: string | null; link_reden?: string | null;
};
type Jaarwinst = { jaar: number; waarde?: string | null; reden?: string; feit?: Feit };
type Uitkomst = {
  waarde?: string; valuta?: string; reden?: string;
  /** De dagen waarover een splitsing is uitgesloten. */
  controle?: { vanaf: string; tot: string };
};
type Bewijs = {
  naam: string; begrip: string; onder?: string | null; referentie: string; datum?: string; eind?: string; link?: string | null; citaat?: string;
  waarde?: string; eenheid?: string;
};
/** Wat elke notering krijgt, ook zonder jaarcijfers en bij een bank of verzekeraar. */
type Koersdeel = {
  model: string | null; begin: Begin; verloop: Verloop;
  notering: { isin: string; code: string; valuta: string };
  koers: { waarde?: string; valuta?: string; bronwaarde?: string; bronvaluta?: string; datum?: string; opgehaald_op?: string; reden?: string };
};
type Prijsanalyse = Koersdeel & {
  reden: null;
  eenheid: { isin: string; soort: string | null; cfi?: string[]; reden?: string; opgehaald_op?: string };
  splitsingen: { tot?: string; reden?: string; opgehaald_op?: string };
  wisselkoers: { van?: string; naar?: string; datum?: string; waarde?: string; opgehaald_op?: string; reden?: string } | null;
  winst: {
    boekjaar?: number; valuta?: string; voortgezet?: boolean; reden?: string; jaar?: Jaarwinst; vorige?: Jaarwinst;
    controle_soort?: string;
  };
  koers_winst: Uitkomst & {
    winst?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null;
    /** Waarom de laatste koersdag ontbreekt; de verhouding is dan van een eerdere dag. */
    terugval?: string;
  };
  aantal: {
    bron?: "SEC" | "EODHD"; waarde?: string | null; reden?: string; peildatum?: string; feit?: Feit; opgehaald_op?: string;
    verschil?: string; controle?: { datum: string; waarde: string } | null;
    enige_soort?: { stand: "bewezen" | "meer" | "open"; reden?: string; bronnen: Bewijs[] };
  };
  beurswaarde: Uitkomst;
};
type Antwoord = { analyse: Prijsanalyse | (Koersdeel & { reden: string }) | null; fouten: Record<string, string> };

const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;
const aandelen = (waarde: string) => Number(waarde).toLocaleString("nl-NL");

/** De prijs van vandaag. Staat los van een lopende ophaalbeurt; nieuwe jaarcijfers geven een nieuwe berekening. */
export function Prijs({ aandeel: { id, code }, cijfers, verdienkracht }: {
  aandeel: { id: number; code: string }; cijfers: Jaarcijfers;
  /** Het adres van het tabblad met de jaarcijfers. */
  verdienkracht: string;
}) {
  const [antwoord, toon] = useState<Antwoord>();
  const [fout, meld] = useState("");
  const [werkt, zetBezig] = useState(false);
  const [poging, opnieuw] = useState(0);
  // Verdienkracht werkt bij het openen de opgeslagen jaarcijfers bij; daarna volgt één berekening.
  const gereed = cijfers.status !== "controleren";
  const stand = cijfers.volledig?.opgehaald_op;

  useEffect(() => {
    if (!gereed) return;
    const controller = new AbortController();
    async function vraag(method: "GET" | "POST") {
      const reactie = await haal(`/api/v1/aandelen/${id}/prijs?${new URLSearchParams({ code })}`,
        { method, signal: AbortSignal.any([controller.signal, AbortSignal.timeout(60000)]) });
      const data = await reactie.json();
      if (controller.signal.aborted) return;
      if (reactie.ok && data.analyse) toon(data);
      else if (!reactie.ok) meld(typeof data.detail === "string" ? data.detail : "De server gaf een fout.");
    }
    async function open() {
      meld("");
      zetBezig(true);
      try {
        // Eerst wat al is opgeslagen; het bijwerken kan op een trage bron wachten.
        await vraag("GET");
        await vraag("POST");
      } catch {
        if (!controller.signal.aborted) meld("Geen verbinding met AIMM.");
      }
      if (!controller.signal.aborted) zetBezig(false);
    }
    open();
    return () => controller.abort();
  }, [id, code, gereed, stand, poging]);

  const bezig = cijfers.status === "bezig" || cijfers.status === "onbekend";
  const verslag = gereed && !bezig ? cijfers.volledig?.jaarverslag : undefined;
  const a = antwoord?.analyse;
  return <section className={styles.pagina}>
    {fout && <Melding soort="fout" kop={a ? "Prijs bijwerken mislukt." : "Prijs laden mislukt."}
      knop={<button onClick={() => opnieuw(n => n + 1)}>Opnieuw proberen</button>}>{fout}</Melding>}
    {!fout && (!a || werkt) && <p role="status">{a ? "Koers bijwerken…" : "Koers laden…"}</p>}
    {a && <>
      <Mislukt fouten={antwoord!.fouten} a={a} knop={<button disabled={werkt} onClick={() => opnieuw(n => n + 1)}>Opnieuw proberen</button>}/>
      {a.verloop.punten.length > 0
        ? <Koersgrafiek verloop={a.verloop} begin={a.begin} valuta={a.koers.valuta!} bronvaluta={a.koers.bronvaluta!}
            herkomst={<><Slotkoersbron a={a}/><Beginbron begin={a.begin} isin={a.notering.isin}/></>}/>
        : <Melding soort="info" kop="Geen koersgrafiek.">{a.koers.reden}</Melding>}
    </>}
    {a && a.reden !== null && <Melding soort="info" kop="Nog niet voor deze onderneming.">{a.reden}</Melding>}
    {a && a.reden === null && <>
      {bezig && <Melding soort="info" kop="Jaarcijfers ophalen…">De winst per aandeel volgt daarna vanzelf.</Melding>}
      {!bezig && <Ophaalmelding cijfers={cijfers} getroffen="Koers / winst en beurswaarde rekenen"
        knop={<button onClick={cijfers.ververs}>Opnieuw ophalen</button>}/>}
      {cijfers.volledig && <Verslagmelding analyse={cijfers.volledig} verslag={verslag} pagina={verdienkracht}/>}
      <Tegels a={a} achterstand={achterstand(verslag)?.replace(/\.$/, "")}/>
      <Bedragen a={a}/>
    </>}
  </section>;
}

/** Per storing één melding: welke dienst faalde, wat daardoor open blijft en van wanneer de behouden gegevens zijn. */
function Mislukt({ fouten, a, knop }: { fouten: Record<string, string>; a: NonNullable<Antwoord["analyse"]>; knop: ReactNode }) {
  const mislukt = Object.entries(fouten).map(([bron, reden]) => ({ bron: bron.split(" ")[0]!, reden: reden.replace(/\.$/, "") }));
  const diensten = Map.groupBy(mislukt, ({ bron }) => bron === "eenheid" || bron === "handel" ? "ESMA FIRDS" : "EODHD");
  return [...diensten].map(([dienst, storing]) => <Melding key={dienst} soort="fout" kop={`${dienst} ophalen mislukt.`} knop={knop}>
    {[...new Set(storing.map(({ reden }) => reden))].join(". ")}. {storing.map(({ bron }) => gevolg(bron, a)).filter(Boolean).join(" ")}
  </Melding>);
}

/** Wat een mislukte bron betekent voor de uitkomsten op het scherm. */
function gevolg(bron: string, a: NonNullable<Antwoord["analyse"]>) {
  const { koers, begin } = a;
  const van = (moment: string) => `van ${ophaaldatum(moment)}`;
  if (bron === "koers") return koers.datum ? `Je ziet nog de slotkoers van ${dag(koers.datum)}, opgehaald op ${ophaaldatum(koers.opgehaald_op!)}.`
    : "Zonder slotkoers blijven de grafiek, koers / winst en beurswaarde open.";
  if (bron === "handel") return begin.soort === "onbevestigd" ? "Het begin van de koerslijn is niet bevestigd."
    : begin.opgehaald_op ? `Het begin van de koerslijn volgt uit de gegevens ${van(begin.opgehaald_op)}.`
      : "Het begin van de koerslijn volgt uit het jaarverslag.";
  if (bron === "splitsingen") {
    if (a.reden !== null) return "De koerslijn is mogelijk niet volledig op splitsingen gecontroleerd.";
    return a.splitsingen.opgehaald_op ? `De controle op splitsingen gebruikt de gegevens ${van(a.splitsingen.opgehaald_op)}.`
      : "Zonder splitsingshistorie blijven koers / winst en beurswaarde open en kan de koerslijn korter zijn.";
  }
  if (a.reden !== null) return "";
  if (bron === "eenheid") return a.eenheid.opgehaald_op
    ? `Koers / winst en beurswaarde gebruiken de CFI-code ${van(a.eenheid.opgehaald_op)}.`
    : "Zonder CFI-code blijven koers / winst en beurswaarde open.";
  return a.wisselkoers?.opgehaald_op ? `Koers / winst gebruikt de wisselkoersen ${van(a.wisselkoers.opgehaald_op)}.`
    : "Zonder wisselkoers blijft koers / winst open.";
}

function Tegels({ a, achterstand }: { a: Prijsanalyse; achterstand?: string }) {
  const { koers, winst, koers_winst: kw, aantal, beurswaarde: bw } = a;
  const { jaar, vorige } = winst;
  const voortgezet = winst.voortgezet && jaar?.waarde != null && "Winst uit voortgezette activiteiten";
  const koersOp = koers.waarde && koers.datum && `Koers ${perAandeel(koers.waarde, koers.valuta!)} op ${dag(koers.datum)}`;
  return <ul className={`${styles.kerncijfers} ${styles.prijstegels}`} aria-label="Prijs">
    <Tegel naam={kw.terugval ? "Koers / winst, laatst berekenbaar" : "Koers / winst"} periode={winst.boekjaar && `winst ${winst.boekjaar}`}
      getal={kw.waarde ? <strong>{percentage(Number(kw.waarde))}</strong>
        : kw.niet_zinvol ? <span className={styles.ontbreekt}>Niet zinvol</span> : ontbreekt}
      vergelijking={kw.waarde ? `${kw.terugval ? `Laatst berekenbaar op ${dag(kw.datum!)}: koers ${perAandeel(kw.koers!, kw.valuta!)}`
          : koersOp}, tegenover ${perAandeel(kw.winst!, kw.valuta!)} winst per aandeel`
        : <>{kw.reden}{koersOp && <> {koersOp}.</>}</>}
      status={[kw.terugval && `Voor ${dag(koers.datum!)} ontbreekt nog de wisselkoers`, voortgezet, achterstand]}/>
    <Tegel naam="Winst per aandeel" periode={winst.boekjaar}
      getal={jaar?.waarde != null ? <strong>{perAandeel(jaar.waarde, "")}<small>{winst.valuta}</small></strong> : ontbreekt}
      vergelijking={<>{jaar?.waarde == null && <>{winst.reden ?? jaar?.reden} </>}
        {vorige && (vorige.waarde != null ? `In ${vorige.jaar} ${perAandeel(vorige.waarde, winst.valuta!)}`
          : `${vorige.jaar} ontbreekt. ${vorige.reden}`)}</>}
      status={[voortgezet]}/>
    <Tegel naam="Beurswaarde" periode={bw.waarde && (aantal.bron === "SEC" ? `Aantal per ${dag(aantal.peildatum!)}`
        : `Controle met kwartaalcijfer van ${dag(aantal.controle!.datum)}`)}
      getal={bw.waarde ? <strong>{miljoen(bw.waarde)} <small>miljoen {bw.valuta}</small></strong> : ontbreekt}
      vergelijking={bw.waarde ? `${perAandeel(koers.waarde!, koers.valuta!)} × ${aandelen(aantal.waarde!)} aandelen` : bw.reden}
      status={[bw.waarde && aantal.bron === "EODHD"
        && "Peildatum onbekend. Latere inkoop, intrekking of uitgifte kan ontbreken"]}/>
  </ul>;
}

/** De berekening van boven naar beneden, met per bedrag zijn herkomst. */
function Bedragen({ a }: { a: Prijsanalyse }) {
  const { koers, winst, wisselkoers: wissel, koers_winst: kw, aantal, beurswaarde: bw } = a;
  return <div className="card"><details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
      <caption>Van koers naar koers / winst en beurswaarde</caption>
      <tbody>
        <Rij naam="Koers" bij={koers.datum && `slotkoers ${dag(koers.datum)}`} reden={koers.reden}
          bedrag={koers.waarde && <>{perAandeel(koers.waarde, koers.valuta!, 8)}
            {koers.bronvaluta !== koers.valuta && <><br/>{miljoenen.format(Number(koers.bronwaarde))} {koers.bronvaluta}</>}</>}>
          <Koersbron a={a}/>
        </Rij>
        {[winst.jaar, winst.vorige].map((j, i) => j
          ? <Rij key={j.jaar} naam={`Winst per aandeel ${j.jaar}`} bij={winst.voortgezet && "voortgezette activiteiten"} reden={j.reden}
              bedrag={j.waarde != null && perAandeel(j.waarde, winst.valuta!, 8)}>{j.feit && <Winstbron feit={j.feit}/>}</Rij>
          : i === 0 && <Rij key="winst" naam="Winst per aandeel" reden={winst.reden}/>)}
        {kw.terugval && <Rij naam="Koers op de rekendatum" bij={`slotkoers ${dag(kw.datum!)}`} bedrag={perAandeel(kw.koers!, kw.valuta!, 8)}>
          <p>De laatste dag met een slotkoers én een wisselkoers waarop deze winst al bekend was. De nieuwste koers en de beurswaarde
            gebruiken deze dag niet.</p></Rij>}
        {wissel && <Rij naam="Wisselkoers" bij={wissel.datum && dag(kw.datum ?? wissel.datum)}
          reden={kw.terugval && wissel.datum ? `Die van ${dag(wissel.datum)} ontbreekt nog.` : wissel.reden}
          bedrag={kw.wisselkoers && `${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`}>
          {wissel.opgehaald_op && <p>Slotkoers van {wissel.van}{wissel.naar} bij EODHD, opgehaald op {ophaaldatum(wissel.opgehaald_op, "short")}.</p>}
        </Rij>}
        {wissel && kw.winst && <Rij naam={`Winst per aandeel in ${kw.valuta}`} bedrag={perAandeel(kw.winst, kw.valuta!, 4)}>
          <p>Winst per aandeel ÷ wisselkoers.</p></Rij>}
        <Rij naam="Koers / winst" reden={kw.reden} bij={kw.terugval && `laatst berekenbaar op ${dag(kw.datum!)}`}
          bedrag={kw.waarde && percentage(Number(kw.waarde))}>
          {kw.waarde && <p>Koers{wissel && " × wisselkoers"} ÷ winst per aandeel, met onafgeronde bedragen.</p>}
          {kw.controle && <p>Geen splitsing bij EODHD van{" "}
            {dag(kw.controle.vanaf)} ({winst.controle_soort === "publicatie" ? "publicatie van het jaarverslag"
              : "einde van het boekjaar; de publicatiedatum is onzeker"}) tot en met {dag(kw.controle.tot)}.</p>}
        </Rij>
        <Rij naam="Aantal aandelen" bij={aantal.waarde && (aantal.bron === "SEC" ? `per ${dag(aantal.peildatum!)}` : "peildatum onbekend")}
          reden={aantal.reden} bedrag={aantal.waarde && aandelen(aantal.waarde)}>
          {aantal.bron && <Aantalbron a={a}/>}
        </Rij>
        <Rij naam="Beurswaarde" reden={bw.reden}
          bedrag={bw.waarde && `${(Number(bw.waarde) / 1e6).toLocaleString("nl-NL", { maximumFractionDigits: 3 })} miljoen ${bw.valuta}`}>
          {bw.controle && <p>Koers × aantal aandelen, met onafgeronde bedragen.
            <br/>Geen splitsing bij EODHD na {dag(bw.controle.vanaf)} tot en met {dag(bw.controle.tot)}.</p>}
        </Rij>
      </tbody>
    </table></div>
  </details></div>;
}

function Rij({ naam, bij, bedrag, reden, children }: {
  naam: string; bij?: ReactNode; bedrag?: ReactNode; reden?: string; children?: ReactNode;
}) {
  return <tr>
    <th scope="row">{naam}{bij && <small className={`muted ${styles.herkomst}`}>{bij}</small>}</th>
    <td className={styles.waarde}><div>
      {bedrag ? <strong>{bedrag}</strong> : "—"}
      {reden && <small className={styles.herkomst}>{reden}</small>}
      {children && <details className={styles.uitklap}>
        <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
        <div className={styles.herkomstblok}>{children}</div>
      </details>}
    </div></td>
  </tr>;
}

const effect: Record<string, string> = { gewoon: "gewoon aandeel", preferent: "preferent aandeel", certificaat: "certificaat" };

function Slotkoersbron({ a: { koers, notering } }: { a: Koersdeel }) {
  return koers.datum && <p>Slotkoers van <code>{notering.code}</code> bij EODHD, niet gecorrigeerd voor dividend.
    <br/>Opgehaald op {ophaaldatum(koers.opgehaald_op!, "short")}.</p>;
}

function Koersbron({ a }: { a: Prijsanalyse }) {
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

function Winstbron({ feit: f }: { feit: Feit }) {
  return <p><code>{f.begrip}</code>{f.naam && <> · {f.naam}</>}
    <br/>{f.start ? `${f.start} t/m ${f.eind}` : `per ${f.eind}`} · {f.waarde} {f.eenheid} zoals gerapporteerd
    <br/>Uit {f.referentie}{f.publicatie ? ` · gepubliceerd ${f.publicatie.slice(0, 10)}`
      : f.bekend_op && ` · bekend op ${f.bekend_op.slice(0, 10)}`}
    {f.link && <><br/><a href={f.link} target="_blank" rel="noopener noreferrer">Open de publicatie</a></>}
    {f.link_reden && <><br/>{f.link_reden}</>}</p>;
}

/** Het aantal met zijn controle, en de bron die wel of niet bewijst dat er één soort uitstaat. */
function Aantalbron({ a: { aantal, notering, eenheid } }: { a: Prijsanalyse }) {
  const { controle, enige_soort: soort } = aantal;
  return <>
    {aantal.feit && <Winstbron feit={aantal.feit}/>}
    {aantal.bron === "EODHD" && <p>
      EODHD <code>SharesStats.SharesOutstanding</code> · {aantal.waarde ? aandelen(aantal.waarde) : "ontbreekt"}
      {controle && <><br/>Kwartaalcijfer <code>commonStockSharesOutstanding</code> per {dag(controle.datum)} · {aandelen(controle.waarde)}
        {aantal.verschil && <> · verschil {percentage(Number(aantal.verschil))}%</>}</>}
      <br/>Opgehaald op {ophaaldatum(aantal.opgehaald_op!, "short")}.
      <br/>Het kwartaalcijfer kan een gemiddelde of verwaterd aantal zijn en dient alleen ter controle. Beide cijfers
      komen van EODHD, dus de controle is niet onafhankelijk.</p>}
    {soort && <><p><strong>{soort.stand === "bewezen" ? "Eén soort aandelen"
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
