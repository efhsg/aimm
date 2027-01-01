import { useEffect, useId, useState, type ReactNode } from "react";
import { aantalTekst, isNul, korteDag, standTekst, stuks, type Aantal, type Positie } from "./bezit";
import styles from "./bezit.module.css";
import { haal } from "./toegang";
import { naarVeld, uitVeld } from "./waardering/model";

export type Soort = "beginpositie" | "koop" | "verkoop" | "splitsing" | "overboeking" | "dividend" | "dividendbelasting" | "kosten";
export const SOORTNAAM: Record<Soort, string> = {
  beginpositie: "Beginpositie", koop: "Koop", verkoop: "Verkoop", splitsing: "Splitsing of samenvoeging", overboeking: "Overboeking",
  dividend: "Bruto dividend", dividendbelasting: "Ingehouden dividendbelasting", kosten: "Kosten",
};
export const isGeld = (soort: Soort | null) => soort === "dividend" || soort === "dividendbelasting" || soort === "kosten";
type Rekening = { id: number; broker: string; naam: string };
export type Rekeningstand = Rekening & { /** Ontbreekt als de stand niet vaststaat, met de `reden`. */ aantal: Aantal | null; bekend_vanaf: string | null; reden: string | null;
  /** De stand volgens de boekingen, als alleen een open bronregel haar onzeker maakt. */ laatst_bevestigd: Aantal | null };
export type Periode = { van: string; bekend_vanaf: boolean; tot: string | null; /** Wanneer niet vaststaat of er stukken waren. */ onzeker: { van: string; tot: string | null }[] };
/** Eén boeking met wat zij wijzigde en de gezamenlijke stand erna. */
export type Boeking = {
  id: number; soort: Soort | null; datum: string | null; volgorde: number | null; rekening: number | null; naar: number | null; stuks: Aantal | null;
  aantal: string | null; deler: string | null; bedrag: string | null; valuta: string | null; code: string | null; gebrek: string | null;
  bekend: Aantal; totaal: Aantal | null; /** De rekeningen waar deze boeking al in de beginpositie zit. */ in_beginpositie: number[];
  /** Waar de boeking in een export staat. `aangemaakt`: de import maakte haar; anders is eigen invoer aan de bron gekoppeld. `verschil`: wat de belegger daarna wijzigde. */
  bronnen: { broker: string; rekening: string; overzicht: string; bestand: string; vindplaats: string; aangemaakt: boolean; detail: string; verschil: string | null;
    /** De rekening waarop de belegger het aandeel bij deze regel zelf aanwees, en dus kan herzien. */ te_herzien: number | null }[];
  wijzigt: { rekening: number; mutatie: Aantal & { teken: "" | "+" | "-" }; stand: Aantal | null }[];
};
/** Waar de boekingen van vóór een beginpositie op uitkomen. */
type Voorgeschiedenis = { rekening: number; beginpositie: number; datum: string; begin: Aantal; uitkomst: Aantal | null; tekort: string | null; sluit_aan: boolean };
type Stand = Omit<Positie, "volgen" | "geboekt"> & { rekeningen: Rekeningstand[]; perioden: Periode[] };
/** Een administratieve ISIN-wissel op één rekening, met het andere aandeel als dat in Mijn aandelen staat. */
export type Isinwissel = { datum: string; van: string; naar: string; bron: string; titel: string; /** Wat de wissel met het bezit deed. */ gevolg: string; rekening: string; regels: { bestand: string; vindplaats: string }[];
  aandeel: { id: number; naam: string; code: string; besluit: boolean; lijsten: string[] } | null };
export type Bezit = Positie & Stand & { versie: number; /** Of het aandeel op een persoonlijke lijst staat. */ op_lijst: boolean; voorgeschiedenis: Voorgeschiedenis[]; boekingen: Boeking[]; te_kiezen: Rekening[]; te_kiezen_brokers: string[];
  /** De wissels waardoor bezit hier uitkwam. */ voorgangers: Isinwissel[]; /** De wissels waardoor bezit naar een ander aandeel ging. */ opvolgers: Isinwissel[] };
type Gevolg = { fouten: string[]; toelichting: string | null; was: Omit<Positie, "volgen" | "geboekt">; wordt: Stand;
  /** Geen stand of periode wijzigt. */ ongewijzigd: boolean; /** Deze wijziging sluit de positie. */ sluit: boolean; voorgeschiedenis: Voorgeschiedenis[];
  gevolgen: ({ id: number; datum: string | null; soort: Soort | null } & Record<"was" | "wordt", Pick<Positie, "totaal" | "bekend">>)[] };

/** De velden zoals de belegger ze invult. `rekening` en `naar`: het nummer, of “nieuw” met broker en naam. */
export type Invoer = Record<"soort" | "datum" | "rekening" | "rekeningBroker" | "rekeningNaam" | "naar" | "naarBroker" | "naarNaam" | "aantal" | "oud" | "bedrag" | "valuta" | "code"
  | /** De plaats binnen de dag; leeg is achteraan, of waar de boeking al stond. */ "plaats", string> & { soort: Soort; volgen: boolean };
export type Wijziging = { boeking?: object; vervangt?: number; plaats?: number; volgen?: boolean };

export const rekeningnaam = (b: Pick<Bezit, "rekeningen" | "te_kiezen">, id: number | null) => {
  const r = [...b.rekeningen, ...b.te_kiezen].find(r => r.id === id);
  return r ? `${r.broker} · ${r.naam}` : "Rekening onbekend";
};
const periodetekst = ({ van, bekend_vanaf, tot }: Periode) => `${bekend_vanaf ? "Bekend vanaf " : ""}${korteDag(van)} – ${tot ? korteDag(tot) : "nu"}`;

const vandaag = () => new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Amsterdam" }).format(new Date());
const veld = (w: string | null) => naarVeld(w?.includes(".") ? w.replace(/\.?0+$/, "") : w);

/** Wat er klaarstaat bij een nieuwe boeking, of de boeking die wordt gewijzigd. */
export function beginInvoer(bezit: Bezit, notering: { code: string; valuta: string }, volgen: boolean, bestaand?: Boeking, deel?: Partial<Invoer>): Invoer {
  const eerste = !bezit.geboekt, metStukken = bezit.rekeningen.find(r => r.aantal && !isNul(r.aantal));
  const rekening = bezit.te_kiezen.length ? String((metStukken ?? bezit.te_kiezen[0]!).id) : "nieuw";
  const leeg: Invoer = {
    soort: eerste ? "beginpositie" : bezit.status === "open" ? "verkoop" : "koop", datum: vandaag(), rekening, rekeningBroker: bezit.te_kiezen_brokers[0]!, rekeningNaam: "",
    naar: "", naarBroker: bezit.te_kiezen_brokers[0]!, naarNaam: "", aantal: "", oud: "1", bedrag: "", valuta: notering.valuta, code: notering.code, plaats: "", volgen,
  };
  if (!bestaand) return { ...leeg, ...deel };
  const { soort, datum, rekening: bij, naar, aantal, deler, bedrag, valuta, code } = bestaand;
  return { ...leeg, soort: soort ?? "koop", datum: datum ?? "", rekening: bij ? String(bij) : "", naar: naar ? String(naar) : "",
    aantal: soort === "splitsing" || !deler || Number(deler) === 1 ? veld(aantal) : `${Number(aantal)}/${Number(deler)}`, oud: soort === "splitsing" ? veld(deler) : "1",
    bedrag: veld(bedrag), valuta: valuta ?? notering.valuta, code: code ?? notering.code };
}

/** De perioden van bezit, met wanneer niet vaststaat of er stukken waren. */
export function Perioden({ perioden }: { perioden: Periode[] }) {
  return perioden.length > 0 && <div className={styles.perioden}><strong>{perioden.length === 1 ? "Bezitsperiode" : "Bezitsperioden"}</strong>
    {perioden.map(p => <div key={p.van + p.tot}>{periodetekst(p)}
      {p.onzeker.map(o => <small key={o.van}>Van {korteDag(o.van)} tot {o.tot ? korteDag(o.tot) : "nu"} staat niet vast of je bezit onderbroken was.</small>)}</div>)}</div>;
}

/** Een getal, of een breuk zoals 100/3. */
function hoeveelheid(tekst: string): [aantal: string, deler: string] | undefined {
  const breuk = /^\s*(\d{1,40})\s*\/\s*(\d{1,40})\s*$/.exec(tekst);
  const delen = breuk ? [breuk[1]!, breuk[2]!] as const : [uitVeld(tekst), "1"] as const;
  return delen.every(Boolean) ? [delen[0]!, delen[1]] : undefined;
}

/** De wijziging voor de server, of welk veld nog leeg of niet te lezen is. Of de boeking kan, beslist Analyse. */
export function uitInvoer(i: Invoer, eerste: boolean, vervangt?: number): Wijziging | string {
  const rekening = (welke: "rekening" | "naar") => i[welke] !== "nieuw" ? i[welke] ? { id: Number(i[welke]) } : undefined
    : i[`${welke}Naam`].trim() ? { broker: i[`${welke}Broker`], naam: i[`${welke}Naam`] } : undefined;
  if (!i.datum) return "Vul de datum in.";
  const boeking: Record<string, unknown> = { soort: i.soort, datum: i.datum };
  if (i.soort !== "splitsing" && !(boeking.rekening = rekening("rekening"))) return i.rekening === "nieuw" ? "Geef de rekening een herkenbare naam." : "Kies de rekening.";
  if (i.soort === "overboeking" && !(boeking.naar = rekening("naar"))) return i.naar === "nieuw" ? "Geef de ontvangende rekening een herkenbare naam." : "Kies de ontvangende rekening.";
  if (i.soort === "splitsing") {
    const nieuw = uitVeld(i.aantal), oud = uitVeld(i.oud);
    if (!nieuw || !oud) return "Vul de verhouding in, bijvoorbeeld 10 nieuwe voor 1 oud stuk.";
    Object.assign(boeking, { aantal: nieuw, deler: oud });
  } else if (!isGeld(i.soort)) {
    const delen = hoeveelheid(i.aantal);
    if (!delen) return "Vul het aantal stuks in, met een komma voor decimalen.";
    [boeking.aantal, boeking.deler] = delen;
  }
  if (isGeld(i.soort) || i.soort === "koop" || i.soort === "verkoop") {
    const bedrag = uitVeld(i.bedrag);
    if (!bedrag) return isGeld(i.soort) ? "Vul het bedrag in, met een komma voor decimalen." : "Vul de prijs per stuk in, met een komma voor decimalen.";
    if (!/^[A-Z]{3}$/.test(i.valuta)) return "Vul de valuta in met drie letters, zoals EUR.";
    if (!isGeld(i.soort) && !i.code.trim()) return "Vul de notering in, zoals SHELL.AS.";
    Object.assign(boeking, { bedrag, valuta: i.valuta }, !isGeld(i.soort) && { code: i.code.trim() });
  }
  return { boeking, vervangt, plaats: i.plaats ? Number(i.plaats) : undefined, volgen: eerste ? i.volgen : undefined };
}

/** Wat een wijziging volgens Analyse verandert. `past`: het antwoord hoort bij de invoer van nu en staat bewaren toe. */
export function useToets(id: number, versie: number, wijziging: Wijziging | string) {
  const vraag = typeof wijziging === "string" ? undefined : JSON.stringify({ versie, ...wijziging });
  const [antwoord, zet] = useState<{ bij: string; gevolg?: Gevolg; fout?: string }>();
  useEffect(() => {
    if (!vraag) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      let uit: { gevolg?: Gevolg; fout?: string } = { fout: "AIMM kon de gevolgen niet berekenen. Wijzig iets of probeer het later opnieuw." };
      try {
        const r = await haal(`/api/v1/aandelen/${id}/bezit/toets`, { method: "POST", headers: { "Content-Type": "application/json" }, body: vraag, signal: controller.signal });
        const inhoud = await r.json();
        if (r.ok) uit = { gevolg: inhoud };
        else if (typeof inhoud.detail === "string") uit = { fout: inhoud.detail };
      } catch { /* de melding staat al klaar */ }
      if (!controller.signal.aborted) zet({ bij: vraag, ...uit });
    }, 200);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [id, vraag]);
  const nu = antwoord?.bij === vraag ? antwoord : undefined;
  return { ...nu, past: !!nu?.gevolg && !nu.gevolg.fouten.length };
}

/** De nieuwe stand vóór het bewaren, of waarom de wijziging niet kan. */
export function Gevolgen({ wijziging, toets: { gevolg, fout } }: { wijziging: Wijziging | string; toets: ReturnType<typeof useToets> }) {
  let inhoud: ReactNode;
  const fouten = typeof wijziging === "string" ? [] : fout ? [fout] : gevolg?.fouten ?? [];
  if (typeof wijziging === "string") inhoud = wijziging;
  else if (fouten.length) inhoud = fouten.map(tekst => <p key={tekst}>{tekst}</p>);
  else if (!gevolg) inhoud = "Gevolgen berekenen…";
  else {
    const { was, wordt, gevolgen, toelichting, voorgeschiedenis, ongewijzigd, sluit } = gevolg;
    inhoud = <>
      <strong>{ongewijzigd ? `De stand blijft ${standTekst(wordt)}` : `Samen ${standTekst(was)} → ${standTekst(wordt)}`}</strong>
      {!ongewijzigd && <p>{wordt.rekeningen.map(r => `${r.broker} · ${r.naam} ${r.aantal ? aantalTekst(r.aantal) : "onbekend"}`).join(", ")}</p>}
      {!wordt.totaal && wordt.redenen.map(r => <p key={r}>{r}</p>)}
      {toelichting && <p>{toelichting}</p>}
      {voorgeschiedenis.map(v => <p key={v.rekening}><Voorgeschiedenistekst v={v} naam={rekeningnaam({ rekeningen: wordt.rekeningen, te_kiezen: [] }, v.rekening)}/></p>)}
      {!ongewijzigd && <Perioden perioden={wordt.perioden}/>}
      {sluit && <p>Daarna staat het aandeel bij Eerder in portefeuille.</p>}
      {gevolgen.length > 0 && <details open={gevolgen.length < 4}><summary>Ook de stand na {gevolgen.length === 1 ? "één andere boeking wijzigt" : `${gevolgen.length} andere boekingen wijzigt`}</summary>
        <ul>{gevolgen.map(g => <li key={g.id}>{g.datum ? korteDag(g.datum) : "Zonder datum"} · {g.soort ? SOORTNAAM[g.soort] : "Boeking"}: {standTekst(g.was)} → {standTekst(g.wordt)}</li>)}</ul></details>}
    </>;
  }
  return <div role="status" className={`${styles.gevolgen} ${fouten.length ? styles.fout : ""}`}>{inhoud}</div>;
}

export function Voorgeschiedenistekst({ v, naam }: { v: Voorgeschiedenis; naam: string }) {
  return <>De voorgeschiedenis van {naam} komt op {korteDag(v.datum)} uit op {v.uitkomst ? aantalTekst(v.uitkomst) : "minder dan nul"} van {stuks(v.begin)}. {v.tekort}{" "}
    {v.sluit_aan ? "Zij sluit aan en kan de beginpositie vervangen." : "De beginpositie blijft gelden."}</>;
}

/** De velden van één boeking. */
export function Boekingvelden({ bezit, invoer: i, zet, bestaand, bezig, notering }: {
  bezit: Bezit; invoer: Invoer; zet: (deel: Partial<Invoer>) => void; bestaand?: Boeking; bezig: boolean; notering: { code: string; valuta: string };
}) {
  const id = useId(), eerste = !bezit.geboekt, geld = isGeld(i.soort), handel = i.soort === "koop" || i.soort === "verkoop";
  const soorten: Soort[] = bestaand?.soort ? [bestaand.soort] : eerste ? ["beginpositie", "koop"] : ["koop", "verkoop", "beginpositie", "splitsing", "overboeking", "dividend", "dividendbelasting", "kosten"];
  const tekst = (naam: "aantal" | "oud" | "bedrag" | "code" | "valuta", kop: string, eigen?: object) => <label>{kop}
    <input value={i[naam]} onChange={e => zet({ [naam]: naam === "valuta" ? e.target.value.toUpperCase() : e.target.value })} autoComplete="off" disabled={bezig}
      inputMode={naam === "code" || naam === "valuta" ? undefined : "decimal"} {...eigen}/></label>;
  const rekeningveld = (welke: "rekening" | "naar", kop: string) => <>
    <label className={styles.breed}>{kop}
      <select value={i[welke]} onChange={e => zet({ [welke]: e.target.value })} disabled={bezig}>
        {!i[welke] && <option value="">Kies een rekening</option>}
        {bezit.te_kiezen.map(r => <option key={r.id} value={r.id}>{r.broker} · {r.naam}</option>)}
        <option value="nieuw">Nieuwe rekening…</option>
      </select></label>
    {i[welke] === "nieuw" && <>
      <label>Broker<select value={i[`${welke}Broker`]} onChange={e => zet({ [`${welke}Broker`]: e.target.value })} disabled={bezig}>{bezit.te_kiezen_brokers.map(b => <option key={b}>{b}</option>)}</select></label>
      <label>Eigen naam<input value={i[`${welke}Naam`]} onChange={e => zet({ [`${welke}Naam`]: e.target.value })} maxLength={40} placeholder="Bijvoorbeeld Privé" autoComplete="off" disabled={bezig}/></label>
    </>}
  </>;
  const stand = bezit.rekeningen.find(r => String(r.id) === i.rekening)?.aantal;
  // Analyse geeft alleen een plaats aan boekingen waarvan de volgorde binnen de dag ertoe doet.
  const dag = bezit.boekingen.filter(b => b.datum === i.datum && b.volgorde !== null);
  const anderen = dag.filter(b => b.id !== bestaand?.id), hier = dag.findIndex(b => b.id === bestaand?.id);
  const noteringen = new Map([...bezit.boekingen.flatMap(b => b.code && b.valuta ? [[b.code, b.valuta] as const] : []), [notering.code, notering.valuta]]);
  return <>
    <div className={styles.velden}>
      <label>Boeking<select value={i.soort} onChange={e => zet({ soort: e.target.value as Soort, aantal: "", plaats: "" })} disabled={bezig || !!bestaand?.soort}>
        {soorten.map(s => <option key={s} value={s}>{SOORTNAAM[s]}</option>)}</select></label>
      <label>{i.soort === "beginpositie" ? "Peildag" : i.soort === "splitsing" ? "Eerste handelsdag op de nieuwe basis" : geld ? "Boekingsdatum" : "Datum"}
        <input type="date" max={vandaag()} value={i.datum} onChange={e => zet({ datum: e.target.value, plaats: "" })} disabled={bezig}/></label>
      {i.soort !== "splitsing" && rekeningveld("rekening", i.soort === "overboeking" ? "Van rekening" : "Rekening")}
      {i.soort === "overboeking" && rekeningveld("naar", "Naar rekening")}
      {i.soort === "splitsing" ? <>{tekst("aantal", "Nieuwe stukken")}{tekst("oud", "Voor oude stukken")}</> : !geld && tekst("aantal", "Aantal stuks")}
      {handel ? tekst("bedrag", "Prijs per stuk") : geld && tekst("bedrag", "Bedrag")}
      {handel && <label>Notering<input value={i.code} list={`${id}-noteringen`} onChange={e => zet({ code: e.target.value, valuta: noteringen.get(e.target.value) ?? i.valuta })} autoComplete="off" disabled={bezig}/>
        <datalist id={`${id}-noteringen`}>{[...noteringen.keys()].map(code => <option key={code} value={code}/>)}</datalist></label>}
      {(handel || geld) && tekst("valuta", "Valuta", { maxLength: 3 })}
      {(handel || i.soort === "overboeking") && anderen.length > 0 && <label className={styles.breed}>Plaats op deze dag
        <select value={i.plaats || String(hier < 0 ? anderen.length + 1 : hier + 1)} onChange={e => zet({ plaats: e.target.value })} disabled={bezig}>
          {anderen.map((b, n) => <option key={b.id} value={n + 1}>Vóór {b.soort ? SOORTNAAM[b.soort].toLowerCase() : "boeking"}{b.stuks && ` van ${aantalTekst(b.stuks)}`} · {rekeningnaam(bezit, b.rekening)}</option>)}
          <option value={anderen.length + 1}>Na de andere boekingen</option>
        </select></label>}
    </div>
    {!bestaand && (i.soort === "verkoop" || i.soort === "overboeking") && stand && !isNul(stand) && <p className={styles.hulp}>Nu op deze rekening: {stuks(stand)}.{" "}
      <button type="button" className={styles.link} disabled={bezig} onClick={() => zet({ aantal: stand.exact.includes("/") ? stand.exact : naarVeld(stand.exact) })}>Alles invullen</button></p>}
    <p className={styles.hulp}>{{
      beginpositie: "Het aantal aan het einde van deze dag. De eerdere aankoopdatum en prijs mogen onbekend zijn. Latere boekingen tellen erbij.",
      koop: eerste ? "Volledige historie: begin met je eerste aankoop op deze rekening." : "De prijs op de notering waarop je handelde.",
      verkoop: "De prijs op de notering waarop je handelde.",
      splitsing: "De verhouding geldt eenmaal voor alle rekeningen, vóór de handel van deze dag. Bij een samenvoeging van 3 naar 1 vul je 1 en 3 in.",
      overboeking: "Beide rekeningen wijzigen samen. Je gezamenlijke aantal blijft gelijk.",
      dividend: "Het bedrag vóór inhouding van belasting. Een tegenboeking krijgt een minteken. Het aantal stukken verandert niet.",
      dividendbelasting: "Het ingehouden bedrag. Een tegenboeking krijgt een minteken. Het aantal stukken verandert niet.",
      kosten: "Losse kosten bij dit aandeel. Een teruggave krijgt een minteken. Het aantal stukken verandert niet.",
    }[i.soort]}</p>
    {eerste && <label className={styles.vink}><input type="checkbox" checked={i.volgen} onChange={e => zet({ volgen: e.target.checked })} disabled={bezig}/>
      <span>Blijven volgen na de laatste verkoop</span></label>}
  </>;
}
