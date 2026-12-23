import { useEffect, useState, type ReactNode } from "react";
import { haal } from "./toegang";
import { Beginbron, Koersgrafiek, type Begin, type Verloop } from "./koersgrafiek";
import { Melding } from "./melding";
import { Historiegrafiek, berekend, historiezin, oud, verhouding, winstvaluta, zonderPunt, type Actueel, type Boekjaar, type Historie, type Splitsing, type Spreiding,
  type Verhouding } from "./prijshistorie";
import { Winstschaal, type Schaalpunt } from "./winstschaal";
import { Jaarstaven, gemiddeldgetal, gemiddeldpunt, gemiddeldregel, jaarregels, metCirca, type Gemiddeldewinst } from "./gemiddeldewinst";
import { Koppelbewijs, Tussenwinst, tussenregel, tussentijds, twaalfregels, twaalfTot, zoekdatum, type Twaalfmaanden } from "./twaalfmaanden";
import { Ophaalmelding, Verslagmelding, achterstand } from "./verslagmelding";
import { Tegel } from "./verdienkracht/kerncijfers";
import type { Jaarcijfers } from "./verdienkracht/jaarcijfers";
import { afleiding, circa, geschat, markering, ontbrekendeBetalingen, voorbehoud } from "./verdienkracht/kasmaat";
import type { Kasmaat } from "./verdienkracht/model";
import { dag, dagen, gemeld, groot, jarenreeks, klein, MIN, miljoen, miljoenen, ophaaldatum, perAandeel, percentage, perTekst, punt } from "./verdienkracht/notatie";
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
  };
  twaalf_maanden: Twaalfmaanden<Feit> | null;
  gemiddelde_winst: Gemiddeldewinst<Feit>;
  aantal: {
    bron?: "SEC" | "EODHD"; waarde?: string | null; reden?: string; peildatum?: string; feit?: Feit; opgehaald_op?: string;
    verschil?: string; controle?: { datum: string; waarde: string } | null;
    enige_soort?: { stand: "bewezen" | "meer" | "open"; reden?: string; bronnen: Bewijs[] };
  };
  beurswaarde: Uitkomst;
  historie: Historie<Feit>;
  kasrendement: {
    waarde?: string; reden?: string;
    jaar?: number; bedrag?: string; valuta?: string; grens?: string; grens_reden?: string; kasmaat?: Kasmaat;
    gemiddeld?: { waarde?: string; jaren?: number[]; bedrag?: string; kasmaat?: Kasmaat; reden?: string; uitgesloten: Record<string, string> };
    datum?: string; koers?: string; wisselkoers?: string | null; terugval?: string; beurswaarde?: string; koersvaluta?: string;
  };
};
type Antwoord = { analyse: Prijsanalyse | (Koersdeel & { reden: string }) | null; fouten: Record<string, string> };

const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;
const WINST = "Verwaterde winst per aandeel";
const aandelen = (waarde: string) => Number(waarde).toLocaleString("nl-NL");
/** Hoe het aantal zich verhoudt tot zijn controlecijfer; een klein verschil wordt geen nul. */
const afwijking = (verschil: string) => Number(verschil) === 0 ? "gelijk aan"
  : `wijkt ${Number(verschil) < 0.05 ? "minder dan 0,1" : percentage(Number(verschil))}% af van`;

/** De prijs op de laatste slotkoers. Staat los van een lopende ophaalbeurt; nieuwe jaarcijfers geven een nieuwe berekening. */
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
      {!bezig && <Ophaalmelding cijfers={cijfers} getroffen="Koers / winst, beurswaarde en kasrendement rekenen"
        knop={<button onClick={cijfers.ververs}>Opnieuw ophalen</button>}/>}
      {cijfers.volledig && <Verslagmelding analyse={cijfers.volledig} verslag={verslag} pagina={verdienkracht}/>}
      <Tegels a={a} achterstand={achterstand(verslag)?.replace(/\.$/, "")} verdienkracht={verdienkracht}/>
      <Perspectief a={a} achterstand={achterstand(verslag) !== undefined}/>
      <Bedragen a={a} verdienkracht={verdienkracht}/>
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
    : "Zonder slotkoers blijven de grafiek en alle uitkomsten hieronder open.";
  if (bron === "handel") return begin.soort === "onbevestigd" ? "Het begin van de koerslijn is niet bevestigd."
    : begin.opgehaald_op ? `Het begin van de koerslijn volgt uit de gegevens ${van(begin.opgehaald_op)}.`
      : "Het begin van de koerslijn volgt uit het jaarverslag.";
  if (bron === "splitsingen") {
    if (a.reden !== null) return "De koerslijn is mogelijk niet volledig op splitsingen gecontroleerd.";
    return a.splitsingen.opgehaald_op ? `De controle op splitsingen gebruikt de gegevens ${van(a.splitsingen.opgehaald_op)}.`
      : "Zonder splitsingshistorie blijven koers / winst, beurswaarde en kasrendement open en kan de koerslijn korter zijn.";
  }
  if (a.reden !== null) return "";
  if (bron === "eenheid") return a.eenheid.opgehaald_op
    ? `Koers / winst, beurswaarde en kasrendement gebruiken de CFI-code ${van(a.eenheid.opgehaald_op)}.`
    : "Zonder CFI-code blijven koers / winst, beurswaarde en kasrendement open.";
  return a.wisselkoers?.opgehaald_op ? `Koers / winst en kasrendement gebruiken de wisselkoersen ${van(a.wisselkoers.opgehaald_op)}.`
    : "Zonder wisselkoers blijven koers / winst en kasrendement open.";
}

function Tegels({ a, achterstand, verdienkracht }: { a: Prijsanalyse; achterstand?: string; verdienkracht: string }) {
  const { koers, winst, koers_winst: kw, twaalf_maanden: twaalf, gemiddelde_winst: gem, aantal, beurswaarde: bw } = a;
  const { jaar } = winst;
  const voortgezet = winst.voortgezet && jaar?.waarde != null && "Winst uit voortgezette activiteiten";
  const { historie: h } = a;
  const koersdag = kw.datum ?? twaalf?.koers_winst?.datum ?? gem.koers_winst?.datum ?? koers.datum;
  const punten: Schaalpunt[] = [
    ...kw.waarde ? [{ waarde: kw.waarde, naam: `jaarwinst ${winst.boekjaar}`, leeftijd: oud(kw.leeftijd!), soort: "jaar" as const }] : [],
    ...gemiddeldpunt(gem),
    ...twaalf?.koers_winst?.waarde ? [{ waarde: twaalf.koers_winst.waarde, naam: twaalfTot(twaalf.eind!), leeftijd: oud(twaalf.leeftijd!),
      soort: "twaalf" as const, geschat: true }] : []];
  const deel = tussentijds(twaalf, winst.boekjaar);
  const band = h.reden === undefined && h.mediaan ? { laagste: h.laagste!, mediaan: h.mediaan, hoogste: h.hoogste!,
    jaren: h.jaren.filter(j => j.waarde).map(j => j.jaar) } : undefined;
  return <ul className={`${styles.kerncijfers} ${styles.prijstegels}`} aria-label="Prijs">
    <Tegel naam={punten.length > 1 ? `Koers / winst, op ${punten.length > 2 ? "drie" : "twee"} winsten` : "Koers / winst"}
      getal={<>
        {koersdag && <small className="muted">koers van {dag(koersdag)}</small>}
        {!kw.waarde && <>{kw.niet_zinvol ? <span className={styles.ontbreekt}>Niet zinvol</span> : ontbreekt}
          <span>{kw.reden}{kw.niet_zinvol && ` Winst per aandeel over ${jaar!.jaar}: ${perAandeel(jaar!.waarde!, winst.valuta!)}.`}</span></>}
      </>}
      beeld={<Winstschaal band={band} punten={punten}/>}
      vergelijking={band && "Band op de winst van het jaar zelf"}
      status={[kw.terugval && `De wisselkoers van ${dag(koers.datum!)} ontbreekt nog`, voortgezet, ...twaalfregels(twaalf, kw.reden), gemiddeldregel(gem, kw.reden), achterstand]}
      link={twaalf?.ophalen ? [verdienkracht, "Opnieuw ophalen op Verdienkracht"] : undefined}/>
    <Tegel naam={WINST} periode={gem.valuta}
      getal={<div className={styles.metvlak}>
        {gem.jaren.length > 0 ? <Jaarstaven winst={gem}/> : <span>{ontbreekt}<span>{gem.reden}</span></span>}
        {deel && <Tussenwinst winst={deel}/>}
      </div>}
      status={[voortgezet, ...jaarregels(gem), deel && tussenregel(deel), deel && "niet op jaarbasis"]}/>
    <Tegel naam="Beurswaarde" periode={bw.waarde && `koers van ${dag(koers.datum!)}`}
      getal={bw.waarde ? <strong>{miljoen(bw.waarde)} <small>miljoen {bw.valuta}</small></strong> : ontbreekt}
      vergelijking={bw.waarde ? `${perAandeel(koers.waarde!, koers.valuta!)} × ${aandelen(aantal.waarde!)} aandelen` : bw.reden}
      status={[bw.waarde && (aantal.bron === "SEC" ? `Aantal per ${dag(aantal.peildatum!)}`
        : `Aantal zonder peildatum; ${afwijking(aantal.verschil!)} het kwartaalcijfer per ${dag(aantal.controle!.datum)}`)]}/>
    <Kasrendement k={a.kasrendement} koersdag={koers.datum}/>
  </ul>;
}

/** De kas van het laatste boekjaar en van gemiddeld vijf jaar tegenover dezelfde beurswaarde, met elk voorbehoud van de kas. */
function Kasrendement({ k, koersdag }: { k: Prijsanalyse["kasrendement"]; koersdag?: string }) {
  const { kasmaat: maat, gemiddeld: gem } = k;
  const vergeleken = gem?.waarde != null;
  const markeringen = [...new Set([...maat?.markeringen ?? [], ...vergeleken ? gem.kasmaat?.markeringen ?? [] : []])];
  // Het gemiddelde bevat het laatste jaar; zijn ontbrekende betalingen noemen dus ook die van dat jaar.
  const betalingen = vergeleken ? ontbrekendeBetalingen(gem.kasmaat, gem.jaren!.length) : ontbrekendeBetalingen(maat, 1);
  const overig = [...voorbehoud(maat && { ...maat, voor: [] }, k.valuta),
    ...vergeleken ? (gem.kasmaat?.onzeker ?? []).filter(t => !maat?.onzeker.includes(t)).map(t => `gemiddelde: ${klein(t)}`) : []];
  return <Tegel naam="Kasrendement" periode={k.jaar && `kas ${k.jaar}`}
    getal={k.waarde == null ? ontbreekt
      : <strong>{k.grens && <small>{k.grens} </small>}{circa(maat?.markeringen)}{punt(k.waarde)}%</strong>}
    vergelijking={k.waarde == null ? k.reden : vergeleken
      ? `${gem.kasmaat?.grens ? `${groot(gem.kasmaat.grens)} ` : ""}${circa(gem.kasmaat?.markeringen)}${punt(gem.waarde!)}% met de gemiddelde kas over ${jarenreeks(gem.jaren!)}`
      : gem?.reden}
    status={k.waarde == null ? [] : [
      k.terugval && `Berekend op ${dag(k.datum!)}; voor ${dag(koersdag!)} ontbreekt nog de wisselkoers`,
      geschat(markeringen) && "≈: geschat", afleiding(markeringen), betalingen, ...overig, k.grens_reden && klein(k.grens_reden)]}/>;
}

/** Koers / winst aan het eind van de laatste boekjaren op twee winsten, naast de laatste. Zonder oordeel: dat volgt pas bij de waardering. */
function Perspectief({ a, achterstand }: { a: Prijsanalyse; achterstand: boolean }) {
  const { koers, historie: h, koers_winst: kw, twaalf_maanden: t, winst, kasrendement: kas } = a;
  const datum = kw.datum ?? t?.koers_winst?.datum;
  const actueel: Actueel | undefined = datum == null ? undefined : { datum,
    jaarwinst: kw.waarde == null ? undefined : { waarde: kw.waarde, winst: winst.jaar!.waarde!, valuta: winst.valuta!, jaar: winst.boekjaar!,
      leeftijd: kw.leeftijd!, ouder: achterstand && kw.ouder_dan_historie! },
    twaalf: t?.koers_winst?.waarde == null ? undefined : { waarde: t.koers_winst.waarde, winst: t.waarde!, valuta: t.valuta!, eind: t.eind!,
      leeftijd: t.leeftijd! } };
  const winstjaren = h.reden === undefined && winstvaluta(h.jaren);
  return <div className="card">
    <div className="card-h"><h2>Is deze prijs hoog voor dit bedrijf?</h2></div>
    <div className="card-b">
      {h.reden !== undefined ? <p><strong>Historie open.</strong> {h.reden}</p> : <>
        <p className={styles.legenda}>
          {berekend(h.jaren.map(j => j.voor)) && <span><Teken soort="open"/>Op de winst van het jaar ervoor, toen ongeveer twaalf maanden oud</span>}
          {berekend(h.jaren) && <span><Teken soort="dicht"/>Op de winst van het jaar zelf, dat toen net was afgelopen</span>}
          {h.jaren.some(j => j.waarde && j.voor?.waarde) && <span><Teken soort="pijl"/>Van de winst van het jaar ervoor naar die van het jaar zelf</span>}
          {actueel?.jaarwinst && <span><Teken soort="open"/>Bij {dag(actueel.datum)}: op de laatst bekende jaarwinst, die over {actueel.jaarwinst.jaar}; haar leeftijd staat eronder</span>}
          {actueel?.twaalf && <span><Teken soort="geschat"/>Bij {dag(actueel.datum)}: op de laatste twaalf maanden, geschat; einddatum en leeftijd staan eronder</span>}
          {winstjaren && <span>Onder elk jaartal: verwaterde winst per aandeel in {winstjaren}, van het jaar ervoor naar het jaar zelf</span>}
        </p>
        <Historiegrafiek historie={h} actueel={actueel}/>
        <p>{historiezin(h)}</p>
        {zonderPunt(h.jaren).map(([jaren, reden]) => <p key={reden}><strong>{jaren}</strong> · {reden}</p>)}
        {!actueel?.jaarwinst && <p><strong>{koers.datum ? dag(koers.datum) : "Laatste koers"}</strong> · {kw.reden}</p>}
        {a.begin.soort === "onbevestigd" && berekend(h.jaren.flatMap(j => [j, j.voor])) && <p><strong>Let op.</strong> Het begin van deze notering is
          niet bevestigd; oudere koersen kunnen bij een voorganger horen.</p>}
        <p className="muted">Een hoge waarde kan ook door een lage winst komen. De eigen historie bewijst niet dat een prijs terecht is.</p>
      </>}
      {kas.waarde != null && <p className="muted">Kasrendement: de kas is van de hele groep, dus ook van aandeelhouders in deels eigen
        dochters. Aandelenbeloning is er niet van afgetrokken.</p>}
    </div>
    {h.reden === undefined && <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> per boekjaar</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>Koers / winst aan het eind van elk boekjaar</caption>
        <tbody>
          {h.jaren.toReversed().flatMap(j => [
            <Jaarrij key={j.jaar} j={j} v={j} winstjaar={j.jaar}/>,
            j.voor && <Jaarrij key={`${j.jaar} ervoor`} j={j} v={j.voor} winstjaar={j.voor.jaar}/>])}
          {([["het jaar zelf", h], ["het jaar ervoor", h.voor]] as [string, Spreiding][]).map(([wat, s]) => s.mediaan &&
            <Rij key={wat} naam="Laagste, middelste en hoogste" bij={`op de winst van ${wat}`}
              bedrag={[s.laagste, s.mediaan, s.hoogste].map(w => percentage(Number(w), 2)).join(" · ")}/>)}
        </tbody>
      </table></div>
    </details>}
  </div>;
}

const PUNT = <circle cx={9} cy={7} r={5}/>;

/** Een punt of pijl in de legenda, zoals in de grafiek. */
function Teken({ soort }: { soort: "open" | "dicht" | "geschat" | "pijl" }) {
  return <svg width={18} height={14} aria-hidden="true" className={{ open: styles.openpunt, dicht: styles.dichtpunt, geschat: styles.geschatpunt, pijl: styles.dichtpunt }[soort]}>
    {soort === "pijl" ? <path d="M0 6h9V2l8 5-8 5V8H0z"/> : PUNT}</svg>;
}

const splitsstappen = (splitsingen: Splitsing[] = []) => splitsingen.map(s =>
  `${s.terug ? "×" : "÷"} ${miljoenen.format(Number(s.nieuw) / Number(s.oud))} voor de splitsing ${verhouding(s)} op ${dag(s.datum)}`);

/** Koers / winst aan het eind van één boekjaar op één jaarwinst, stap voor stap na te rekenen. */
function Jaarrij({ j, v, winstjaar }: { j: Boekjaar<Feit>; v: Verhouding<Feit>; winstjaar: number }) {
  const { koers } = j;
  const { winst, wisselkoers: wissel } = v;
  return <Rij naam={`Koers / winst ${j.jaar}, op de winst over ${winstjaar}`} bij={j.eind && `boekjaar tot en met ${dag(j.eind)}`} reden={v.reden}
    bedrag={v.waarde && percentage(Number(v.waarde))} stappen={[
      koers && `slotkoers ${dag(koers.datum)}: ${perAandeel(koers.waarde, koers.valuta, 8)}`,
      ...splitsstappen(v.splitsingen),
      wissel && `× wisselkoers ${miljoenen.format(Number(wissel.waarde))} ${wissel.naar} per ${wissel.van}`,
      winst?.waarde != null && `${v.waarde ? "÷ " : ""}verwaterde winst per aandeel ${winstjaar} ${perAandeel(winst.waarde, winst.valuta!, 8)}${
        winst.voortgezet ? " uit voortgezette activiteiten" : ""}`]}>
    {winst?.feit && <>
      {winst.verslag !== winstjaar && <p>Vergelijkend cijfer uit het jaarverslag over {winst.verslag}; dat over {winstjaar} ontbreekt.</p>}
      <Winstbron feit={winst.feit}/></>}
  </Rij>;
}

/** De berekening van boven naar beneden, met per bedrag zijn herkomst. */
function Bedragen({ a, verdienkracht }: { a: Prijsanalyse; verdienkracht: string }) {
  const { koers, winst, wisselkoers: wissel, koers_winst: kw, gemiddelde_winst: gem, aantal, beurswaarde: bw, kasrendement: kas } = a;
  const laatste = gem.jaren.find(j => j.jaar === winst.jaar?.jaar);
  // Koers / winst rekent met de jaarwinst uit het laatste verslag zelf. Wijkt de keuze voor het gemiddelde af, dan staat zij apart.
  const gelijk = laatste?.gemeld != null && Number(laatste.gemeld) === Number(winst.jaar?.waarde ?? NaN);
  const apart = winst.jaar?.waarde != null && !gelijk ? winst.jaar : undefined;
  return <div className="card"><details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
      <caption>Van koers naar koers / winst, beurswaarde en kasrendement</caption>
      <tbody>
        <Rij naam="Koers" bij={koers.datum && `slotkoers ${dag(koers.datum)}`} reden={koers.reden}
          bedrag={koers.waarde && <>{perAandeel(koers.waarde, koers.valuta!, 8)}
            {koers.bronvaluta !== koers.valuta && <><br/>{miljoenen.format(Number(koers.bronwaarde))} {koers.bronvaluta}</>}</>}>
          <Koersbron a={a}/>
        </Rij>
        {gem.jaren.length === 0 && <Rij naam={WINST} reden={gem.reden}/>}
        {apart && <Rij naam={`${WINST} ${apart.jaar}`} bij={`${winst.voortgezet ? "voortgezette activiteiten, " : ""}gebruikt voor koers / winst`}
          bedrag={perAandeel(apart.waarde!, winst.valuta!, 8)} reden={laatste?.gemeld == null && laatste?.reden ? `Telt niet mee in het gemiddelde. ${laatste.reden}` : undefined}>
          {apart.feit && <Winstbron feit={apart.feit}/>}</Rij>}
        {gem.jaren.toReversed().filter(j => !apart || j !== laatste || j.gemeld != null).map(j => <Rij key={j.jaar} naam={`${WINST} ${j.jaar}`}
          bij={[j.voortgezet && "voortgezette activiteiten", apart && j === laatste && (j.waarde == null ? "volgens de historie" : "gebruikt voor het gemiddelde")].filter(Boolean).join(", ")}
          bedrag={j.gemeld != null && perAandeel(j.gemeld, j.valuta!, 8)} reden={j.gemeld != null && j.reden ? `Telt niet mee in het gemiddelde. ${j.reden}` : j.reden}
          stappen={j.splitsingen?.length ? [...splitsstappen(j.splitsingen), `= ${perAandeel(j.waarde!, gem.valuta!, 8)} op de aandelenbasis van de koers`] : []}>
          {j.feit && <>{j.verslag !== j.jaar && <p>Vergelijkend cijfer uit het jaarverslag over {j.verslag}; dat over {j.jaar} ontbreekt.</p>}
            <Winstbron feit={j === laatste && gelijk && winst.jaar?.feit || j.feit}/></>}</Rij>)}
        {kw.terugval && <Rij naam="Koers op de rekendatum" bij={`slotkoers ${dag(kw.datum!)}`} bedrag={perAandeel(kw.koers!, kw.valuta!, 8)}>
          <p>De laatste dag met een slotkoers én een wisselkoers waarop deze winst al bekend was. De nieuwste koers en de tegel Beurswaarde
            gebruiken deze dag niet.</p></Rij>}
        {wissel && <Rij naam="Wisselkoers" bij={wissel.datum && dag(kw.datum ?? wissel.datum)}
          reden={kw.terugval && wissel.datum ? `Die van ${dag(wissel.datum)} ontbreekt nog.` : wissel.reden}
          bedrag={kw.wisselkoers && `${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`}>
          {wissel.opgehaald_op && <p>Slotkoers van {wissel.van}{wissel.naar} bij EODHD, opgehaald op {ophaaldatum(wissel.opgehaald_op, "short")}.</p>}
        </Rij>}
        {wissel && kw.winst && <Rij naam={`${WINST} in ${kw.valuta}`} bedrag={perAandeel(kw.winst, kw.valuta!, 4)}>
          <p>{WINST} ÷ wisselkoers.</p></Rij>}
        <Rij naam="Koers / winst" reden={kw.reden} bij={kw.terugval && `laatst berekenbaar op ${dag(kw.datum!)}`}
          bedrag={kw.waarde && percentage(Number(kw.waarde))}>
          {kw.waarde && <p>Koers{wissel && " × wisselkoers"} ÷ verwaterde winst per aandeel, met onafgeronde bedragen.</p>}
          {kw.controle && <p>Geen splitsing bij EODHD van{" "}
            {dag(kw.controle.vanaf)} ({winst.controle_soort === "publicatie" ? "publicatie van het jaarverslag"
              : "einde van het boekjaar; de publicatiedatum is onzeker"}) tot en met {dag(kw.controle.tot)}.</p>}
        </Rij>
        <Twaalfrijen a={a}/>
        <Gemiddelderijen a={a}/>
        <Rij naam="Aantal aandelen" bij={aantal.waarde && (aantal.bron === "SEC" ? `per ${dag(aantal.peildatum!)}` : "peildatum onbekend")}
          reden={aantal.reden} bedrag={aantal.waarde && aandelen(aantal.waarde)}>
          {aantal.bron && <Aantalbron a={a}/>}
        </Rij>
        <Rij naam="Beurswaarde" reden={bw.reden}
          bedrag={bw.waarde && `${miljoenbedrag(bw.waarde)} ${bw.valuta}`}>
          {bw.controle && <p>Koers × aantal aandelen, met onafgeronde bedragen.
            <br/>Geen splitsing bij EODHD na {dag(bw.controle.vanaf)} tot en met {dag(bw.controle.tot)}.</p>}
        </Rij>
        {kas.bedrag && <Rij naam={`Kas na leases en rente ${kas.jaar}`} bij={markering(kas.kasmaat?.markeringen)}
          bedrag={`${kas.grens ? `${kas.grens} ` : ""}${miljoenbedrag(kas.bedrag)} ${kas.valuta}`}
          stappen={[...voorbehoud(kas.kasmaat, kas.valuta), kas.grens_reden]}>
          <p>Hetzelfde bedrag als op Verdienkracht. <a href={`${verdienkracht}#kasjaren`}>Bekijk de kas per jaar</a></p>
        </Rij>}
        {kas.gemiddeld?.bedrag && <Rij naam={`Gemiddelde kas ${jarenreeks(kas.gemiddeld.jaren!)}`} bij={markering(kas.gemiddeld.kasmaat?.markeringen)}
          bedrag={`${kas.gemiddeld.kasmaat?.grens ? `${kas.gemiddeld.kasmaat.grens} ` : ""}${miljoenbedrag(kas.gemiddeld.bedrag)} ${kas.valuta}`}
          stappen={[ontbrekendeBetalingen(kas.gemiddeld.kasmaat, kas.gemiddeld.jaren!.length),
            ...perTekst(Object.entries(kas.gemiddeld.uitgesloten)).map(([jaren, reden]) => `${jaren} telt niet mee: ${klein(reden)}`)]}/>}
        {kas.waarde && <Rij naam="Beurswaarde voor het kasrendement" bij={`slotkoers en rekendatum ${dag(kas.datum!)}`}
          bedrag={`${miljoenbedrag(kas.beurswaarde!)} ${kas.koersvaluta}`} stappen={[
            `slotkoers ${perAandeel(kas.koers!, kas.koersvaluta!, 8)}`,
            kas.wisselkoers && `wisselkoers ${miljoenen.format(Number(kas.wisselkoers))} ${kas.valuta} per ${kas.koersvaluta}`]}/>}
        <Rij naam="Kasrendement" reden={kas.reden ?? kas.gemiddeld?.reden} bij={kas.terugval && `berekend op ${dag(kas.datum!)}`}
          bedrag={kas.waarde && `${kas.grens ? `${kas.grens} ` : ""}${punt(kas.waarde, 2)}%`}
          stappen={[kas.gemiddeld?.waarde && `${kas.gemiddeld.kasmaat?.grens ? `${kas.gemiddeld.kasmaat.grens} ` : ""}${
            punt(kas.gemiddeld.waarde, 2)}% met de gemiddelde kas`]}>
          {kas.waarde && <p>Kas{kas.wisselkoers && " ÷ wisselkoers"} ÷ beurswaarde × 100%, met onafgeronde bedragen.</p>}
        </Rij>
      </tbody>
    </table></div>
  </details></div>;
}

/** De drie bedragen van de laatste twaalf maanden, hun som en koers / winst daarop. */
function Twaalfrijen({ a: { twaalf_maanden: t, winst, koers, wisselkoers: wissel } }: { a: Prijsanalyse }) {
  if (!t) return null;
  const { koers_winst: kw, koppeling } = t;
  const deel = tussentijds(t, winst.boekjaar);
  const gezocht = t.gezocht_op && <p>{zoekdatum(t.gezocht_op)}.</p>;
  return <>
    {(["lopend", "vorig"] as const).map(welk => {
      const term = t.termen?.[welk];
      const naam = deel ? `${deel.naam} ${deel[welk].jaar}` : welk === "lopend" ? "lopend boekjaar" : "zelfde periode een jaar eerder";
      return term && <Rij key={welk} naam={`${WINST}, ${naam}`} bij={dagen(term.start, term.eind)}
        bedrag={term.waarde != null && perAandeel(term.waarde, t.valuta!, 8)}
        stappen={[term.waarde != null && t.bericht && `${t.bericht.soort} van ${dag(t.bericht.bekend_op)}${welk === "vorig" ? ", vergelijkend cijfer" : ""}`]}>
        {term.feit && <Winstbron feit={term.feit}/>}</Rij>;
    })}
    {koppeling && <Rij naam="Koppeling aan de SEC" bij={koppeling.referentie && `${koppeling.soort} over ${koppeling.jaar}`}
      bedrag={koppeling.bedragen && "Bevestigd"} reden={koppeling.bedragen ? undefined : t.reden}>
      {(koppeling.bedragen || koppeling.referentie) && <Koppelbewijs koppeling={koppeling}/>}</Rij>}
    <Rij naam="Winst per aandeel over twaalf maanden" bij={t.eind && `tot en met ${dag(t.eind)}`} reden={t.reden}
      bedrag={t.waarde != null && `≈ ${perAandeel(t.waarde, t.valuta!, 8)}`}
      stappen={t.waarde == null ? [] : [
        `jaarwinst ${winst.boekjaar}: ${perAandeel(winst.jaar!.waarde!, winst.valuta!, 8)}`,
        ...splitsstappen(t.splitsingen),
        `+ ${perAandeel(t.termen!.lopend!.waarde!, t.valuta!, 8)} ${deel!.naam} ${deel!.lopend.jaar}`,
        `${MIN} ${perAandeel(t.termen!.vorig!.waarde!, t.valuta!, 8)} ${deel!.naam} ${deel!.vorig.jaar}`]}>
      {t.waarde != null ? <><p>Geschat: elke periode heeft een eigen gemiddeld aantal aandelen.</p>{gezocht}</> : gezocht}</Rij>
    {kw && <Rij naam="Koers / winst op twaalf maanden" reden={kw.reden} bedrag={kw.waarde && `≈ ${percentage(Number(kw.waarde))}`}
      stappen={kw.waarde ? [
        `slotkoers ${dag(kw.datum!)}: ${perAandeel(kw.koers!, koers.valuta!, 8)}`, ...splitsstappen(kw.splitsingen),
        wissel && kw.wisselkoers && `× wisselkoers ${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`,
        `÷ winst per aandeel over twaalf maanden ${perAandeel(t.waarde!, t.valuta!, 8)}`] : []}/>}
  </>;
}

/** Het gemiddelde van de jaren die meetellen, hun laagste en hoogste, en koers / winst daarop. */
function Gemiddelderijen({ a: { gemiddelde_winst: gem, koers, wisselkoers: wissel } }: { a: Prijsanalyse }) {
  const { koers_winst: kw, valuta, waarde } = gem;
  const waarden = gem.jaren.flatMap(j => j.waarde == null ? [] : [j.waarde]);
  if (!valuta) return null;
  const gesorteerd = waarden.toSorted((x, y) => Number(x) - Number(y));
  return <>
    <Rij naam="Gemiddelde winst per aandeel" bij={waarden.length > 0 && jarenreeks(gem.mee!)} reden={gem.reden}
      bedrag={waarde && metCirca(gem, perAandeel(waarde, valuta, 4))} stappen={waarde == null ? [] : [
        `(${waarden.map(w => Number(w) < 0 ? `(${perAandeel(w, "", 4).trim()})` : perAandeel(w, "", 4).trim()).join(" + ")}) ÷ ${waarden.length}`,
        `laagste ${perAandeel(gesorteerd[0]!, valuta, 4)}, hoogste ${perAandeel(gesorteerd.at(-1)!, valuta, 4)}`]}/>
    {kw && <Rij naam="Koers / gemiddelde winst" bij={kw.niet_zinvol && "Niet zinvol"} reden={kw.reden}
      bedrag={kw.waarde && metCirca(gem, gemiddeldgetal(gem))} stappen={kw.waarde ? [
        `slotkoers ${dag(kw.datum!)}: ${perAandeel(kw.koers!, koers.valuta!, 8)}`,
        wissel && kw.wisselkoers && `× wisselkoers ${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`,
        `÷ gemiddelde winst per aandeel ${perAandeel(waarde!, valuta, 4)}`] : []}/>}
  </>;
}

const miljoenbedrag = (waarde: string) =>
  `${(Number(waarde) / 1e6).toLocaleString("nl-NL", { maximumFractionDigits: 3 }).replace(/^-/, MIN)} miljoen`;

function Rij({ naam, bij, bedrag, reden, stappen = [], children }: {
  naam: string; bij?: ReactNode; bedrag?: ReactNode; reden?: string; children?: ReactNode;
  /** Waaruit het bedrag volgt of wat het begrenst, open in beeld. */
  stappen?: (string | false | null | undefined)[];
}) {
  return <tr>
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
    <br/>{f.start ? dagen(f.start, f.eind) : `per ${dag(f.eind)}`} · {f.eenheid === "aandelen" ? `${aandelen(f.waarde)} aandelen` : gemeld(f.waarde, f.eenheid)} zoals gerapporteerd
    <br/>Uit {f.referentie}{f.publicatie ? ` · gepubliceerd ${dag(f.publicatie.slice(0, 10))}`
      : f.bekend_op && ` · bekend op ${dag(f.bekend_op.slice(0, 10))}`}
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
      komen van EODHD, dus de controle is niet onafhankelijk.
      {aantal.waarde && <><br/>Het aantal heeft geen peildatum. Latere inkoop, intrekking of uitgifte kan ontbreken.</>}</p>}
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
