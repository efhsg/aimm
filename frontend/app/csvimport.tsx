import { useEffect, useId, useMemo, useRef, useState, type ReactNode } from "react";
import { aantalTekst, geldTekst, isNul, korteDag, type Aantal, type Posities } from "./bezit";
import { SOORTNAAM, type Soort } from "./boekingformulier";
import styles from "./csvimport.module.css";
import { Melding } from "./melding";
import { Noteringen, type Groep, type Optie } from "./noteringen";
import { useSmal } from "./overzicht";
import { haal } from "./toegang";
import { MIN } from "./verdienkracht/notatie";
import { naarVeld, uitVeld } from "./waardering/model";

const BROKER = "DEGIRO";
/** De server neemt per verzoek ongeveer 10 MB aan; in base64 is een bestand een derde groter. */
const GROOTSTE = 6_000_000;
const PER_KEER = 200;

type Vraag = { broker: string; rekening: { id: number } | { broker: string; naam: string }; peildatum: string | null; bestanden: Bestand[]; keuzes: Keuzes };
type Bestand = { naam: string; inhoud: string; bevestigd: boolean };
/** Genoeg om dezelfde controle later te herhalen. */
export type Vorige = { rekening: number; bestanden: Bestand[]; peildatum: string };
export type Resultaat = { tekst: string; vorige: Vorige };

type Regelkeuze = { soort?: "koppel" | "los" | "apart" | "opnieuw"; versie?: "gewijzigd" | "andere"; boeking?: number; /** Per kostenpost de eigen boeking, of 0 voor andere kosten. */ kosten?: Record<number, number> };
type Beginstand = { datum: string; aantal: string };
type Keuzes = { regels: Record<string, Regelkeuze>; noteringen: { notering: Optie["notering"]; bewijs: string | null }[]; begin: Record<string, Beginstand> };

type Status = "controleren" | "nieuw" | "verwerkt" | "geld";
type Kandidaat = { id: number; /** 0 is de boeking zelf, daarna de kosten in volgorde. */ post: number; soort: Soort; datum: string; aantal: string | null; bedrag: string | null; valuta: string | null; /** Of deze boeking de regel helemaal kan verklaren. */ past: boolean };
type Kant = { isin: string | null; aantal: string | null; plek: string } | null;
type Regel = {
  key: string; bestand: string; vindplaats: string; overzicht: string; /** Stond nog open van een eerdere import. */ eerder: boolean;
  datum: string | null; tijd: string | null; valutadatum: string | null; product: string | null; isin: string | null; aantal: string | null; koers: string | null; valuta: string | null;
  bedrag: string | null; kosten: { naam: string; bedrag: string; valuta: string }[]; omschrijving: string | null; beurs: string | null; soort: string; deel: [number, number] | null;
  aandeel: string | null; status: Status; reden: string | null; kandidaten: Kandidaat[]; wissel: { van: Kant; naar: Kant } | null; /** Regels die bij dezelfde mutatie horen. */ samen: string[];
  acties: (NonNullable<Regelkeuze["soort"] | Regelkeuze["versie"]> | "terug")[]; vraag: "notering" | "begin" | null; wacht_op: string | null;
  /** Wat de import per post doet; leeg als er niets verandert. */ gevolgen: { post: number; gevolg: "nieuw" | "gekoppeld" | "blijft" }[];
};
type Stand = { totaal: Aantal | null; bekend: Aantal };
type Positie = {
  isin: string; naam: string; code: string; rekening: { was: Aantal | null; wordt: Aantal | null }; samen: { was: Stand; wordt: Stand }; redenen: string[]; later: boolean;
  voorgeschiedenis: { datum: string; begin: Aantal; uitkomst: Aantal | null; tekort: string | null; sluit_aan: boolean }[];
};
type Voorstel = {
  peildatum: string; regels: Regel[]; posities: Positie[]; historie: { isin: string; naam: string; vanaf: string }[]; beginfouten: Record<string, string>;
  akkoord: { soort: string; tekst: string }[]; let_op: string[]; aantallen: Record<"regels" | Status | "boekingen" | "gekoppeld", number>; wijzigt: boolean;
};
type Controle = {
  rekening: string; kenmerk: string; tegenspraak: string[]; voorstel: Voorstel | null;
  bestanden: { naam: string; overzicht: string | null; fout: string | null; regels: number; van: string | null; tot: string | null; bevestigen: boolean; elders: { rekening: string; aantal: number }[] }[];
};

const STATUS: Record<Status, string> = { controleren: "Te controleren", nieuw: "Nieuw", verwerkt: "Al verwerkt", geld: "Buiten de selectie" };
const TEKEN: Record<Status, string> = { controleren: "!", nieuw: "+", verwerkt: "✓", geld: "–" };
const aantalVan = (n: number, een: string, meer: string) => `${naarVeld(String(n))} ${n === 1 ? een : meer}`;
const nieuweBoekingen = ({ boekingen, gekoppeld }: Voorstel["aantallen"]) => aantalVan(boekingen, "nieuwe boeking", "nieuwe boekingen") + (gekoppeld ? ` · ${gekoppeld} gekoppeld` : "");
/** Een aantal uit de bron, zonder nullen achteraan. */
const getal = (w: string) => naarVeld(w.includes(".") ? w.replace(/\.?0+$/, "") : w).replace("-", MIN);
const naamVan = (r: Regel) => r.aandeel ?? r.product ?? r.omschrijving ?? "Regel zonder naam";
/** Wat de regel noemt: aantal en koers, of een bedrag. */
const inhoudVan = (r: Regel) => r.aantal && r.koers ? `${getal(r.soort === "Verkoop" ? r.aantal.replace("-", "") : r.aantal)} × ${geldTekst(r.koers, r.valuta)}` : r.aantal ? `${getal(r.aantal)} st.` : r.bedrag ? geldTekst(r.bedrag, r.valuta) : "Niet te lezen";
const kostenVan = (r: Regel) => r.kosten.map(k => `${k.naam} ${geldTekst(k.bedrag, k.valuta)}`).join(" · ");

async function lees(bestand: File): Promise<string> {
  const bytes = new Uint8Array(await bestand.arrayBuffer());
  let tekst = "";
  for (let i = 0; i < bytes.length; i += 32768) tekst += String.fromCharCode(...bytes.subarray(i, i + 32768));
  return btoa(tekst);
}

/** Na het weghalen van een bestand schuiven de volgende op; hun keuzes schuiven mee. */
function zonderBestand(regels: Keuzes["regels"], weg: number) {
  return Object.fromEntries(Object.entries(regels).flatMap(([key, keuze]) => {
    const [nr, regel] = key.split(":");
    if (regel === undefined || Number(nr) < weg) return [[key, keuze]];
    return Number(nr) === weg ? [] : [[`${Number(nr) - 1}:${regel}`, keuze]];
  }));
}

/** Overzichten van een broker toevoegen aan de boekingen: kiezen, controleren en bevestigen. De bestanden blijven in dit tabblad en gaan bij elke
    controle opnieuw mee; tot de bevestiging bewaart de server niets. Analyse beslist per regel, dit scherm toont dat en geeft de keuzes door. */
export function Importeren({ hervat, vorige, klaar, sluit }: { /** De rekening waarvan open regels verdergaan. */ hervat?: number; vorige?: Vorige; klaar: (r: Resultaat) => void; sluit: () => void }) {
  const [rekeningen, zetRekeningen] = useState<Posities["rekeningen"]>();
  const [laadfout, zetLaadfout] = useState(false);
  const [rekening, zetRekening] = useState("");
  const [naam, zetNaam] = useState("");
  // Zonder rekeningkenmerk bevestigt de belegger elk bestand bij elke import opnieuw.
  const [bestanden, zetBestanden] = useState<Bestand[]>(() => vorige?.bestanden.map(b => ({ ...b, bevestigd: false })) ?? []);
  const [peildatum, zetPeildatum] = useState(vorige?.peildatum ?? "");
  const [keuzes, zetKeuzes] = useState<Keuzes>({ regels: {}, noteringen: [], begin: {} });
  const [stap, zetStap] = useState<1 | 2 | 3>(hervat ? 2 : 1);
  const [antwoord, zetAntwoord] = useState<{ bij: Vraag; controle?: Controle; fout?: string; /** Er is een nieuwe controle gevraagd. */ oud?: boolean }>();
  const [ronde, zetRonde] = useState(0);
  const [akkoord, zetAkkoord] = useState<{ bij?: string; soorten: string[] }>({ soorten: [] });
  const [bezig, zetBezig] = useState(false);
  const [melding, meld] = useState<{ soort: "fout" | "info"; kop: string; tekst: string }>();
  const kop = useRef<HTMLHeadingElement>(null);

  async function leesRekeningen() {
    zetLaadfout(false);
    try {
      const r = await haal("/api/v1/bezit");
      if (!r.ok) throw new Error();
      const bij = ((await r.json()) as Posities).rekeningen.filter(r => r.broker === BROKER);
      zetRekeningen(bij);
      const begin = bij.find(r => r.id === (hervat ?? vorige?.rekening)) ?? (bij.length === 1 ? bij[0] : undefined);
      zetRekening(begin ? String(begin.id) : bij.length ? "" : "nieuw");
    } catch { zetLaadfout(true); }
  }
  useEffect(() => { leesRekeningen(); }, []);

  const nieuweNaam = naam.trim();
  const vraag = useMemo<Vraag | undefined>(() => !rekening || rekening === "nieuw" && !nieuweNaam ? undefined : {
    broker: BROKER, rekening: rekening === "nieuw" ? { broker: BROKER, naam: nieuweNaam } : { id: Number(rekening) }, peildatum: peildatum || null, bestanden, keuzes,
  }, [rekening, nieuweNaam, peildatum, bestanden, keuzes]);

  // Elke keuze geeft een nieuw voorstel. Het vorige blijft in beeld tot het antwoord er is, maar is dan niet te bevestigen.
  useEffect(() => {
    if (!vraag) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      let uit: { controle?: Controle; fout?: string } = { fout: "AIMM kon de regels niet controleren. Er is niets gewijzigd." };
      try {
        const r = await haal("/api/v1/import/controle", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(vraag), signal: controller.signal });
        const inhoud = await r.json();
        if (r.ok) uit = { controle: inhoud };
        else if (typeof inhoud.detail === "string") uit = { fout: inhoud.detail };
      } catch { /* de melding staat al klaar */ }
      if (!controller.signal.aborted) zetAntwoord({ bij: vraag, ...uit });
    }, 250);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [vraag, ronde]);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
    kop.current?.focus({ preventScroll: true });
  }, [stap]);

  const controle = vraag && antwoord?.controle, actueel = !!vraag && antwoord?.bij === vraag && !antwoord.oud;
  // Wat over een bestand is gelezen, geldt voor deze inhoud op deze rekening, ook als er intussen een ander bestand bij kwam of wegging.
  const gelezen = bestanden.map(b => vraag && antwoord?.controle && JSON.stringify(antwoord.bij.rekening) === JSON.stringify(vraag.rekening)
    ? antwoord.controle.bestanden[antwoord.bij.bestanden.findIndex(x => x.naam === b.naam && x.inhoud === b.inhoud)] : undefined);
  const fout = actueel ? antwoord?.fout : undefined;
  const voorstel = controle?.voorstel ?? undefined;
  const rekeningnaam = rekening === "nieuw" ? nieuweNaam : rekeningen?.find(r => String(r.id) === rekening)?.naam;
  const verder = actueel && !!voorstel && voorstel.regels.length > 0;
  const gegeven = akkoord.bij === controle?.kenmerk ? akkoord.soorten : [];
  const besluit = (soort: string, aan: boolean) => zetAkkoord({ bij: controle?.kenmerk, soorten: aan ? [...gegeven, soort] : gegeven.filter(s => s !== soort) });

  /** De bevestiging per bestand en de keuzes per regel horen bij één rekening. */
  function wisselRekening(naar: string, nieuw = "") {
    zetRekening(naar);
    zetNaam(nieuw);
    zetBestanden(rij => rij.map(b => ({ ...b, bevestigd: false })));
    zetKeuzes(k => ({ ...k, regels: {}, begin: {} }));
  }
  async function voegToe(lijst: File[]) {
    if (!lijst.length) return;
    meld(undefined);
    const rij = [...bestanden], dubbel: string[] = [];
    let omvang = rij.reduce((n, b) => n + b.inhoud.length * 0.75, 0);
    try {
      for (const bestand of lijst) {
        omvang += bestand.size;
        if (omvang > GROOTSTE) {
          meld({ soort: "fout", kop: `${bestand.name} past er niet bij.`, tekst: "Samen mogen de bestanden 6 MB groot zijn. Importeer een kortere periode." });
          break;
        }
        const inhoud = await lees(bestand);
        if (rij.some(b => b.inhoud === inhoud)) { dubbel.push(bestand.name); continue; }
        // DEGIRO geeft elke export dezelfde naam. De vindplaats moet toch één bestand aanwijzen.
        let eigen = bestand.name.slice(0, 180);
        for (let n = 2; rij.some(b => b.naam === eigen); n++) eigen = bestand.name.slice(0, 180).replace(/(\.[^.]*)?$/, einde => ` (${n})${einde}`);
        rij.push({ naam: eigen, inhoud, bevestigd: false });
      }
    } catch {
      meld({ soort: "fout", kop: "Een bestand was niet te lezen.", tekst: "Kies het opnieuw." });
    }
    if (dubbel.length) meld({ soort: "info", kop: "Dit bestand staat er al.", tekst: dubbel.join(", ") });
    zetBestanden(rij);
  }
  function haalWeg(nr: number) {
    zetBestanden(rij => rij.filter((_, i) => i !== nr));
    zetKeuzes(k => ({ ...k, regels: zonderBestand(k.regels, nr) }));
  }
  const kiesRegels = (keys: string[], keuze?: Regelkeuze) => zetKeuzes(k => {
    const regels = { ...k.regels };
    for (const key of keys) if (keuze) regels[key] = keuze; else delete regels[key];
    return { ...k, regels };
  });
  const kiesNotering = (isin: string, o?: Optie) => zetKeuzes(k => ({ ...k, noteringen: [...k.noteringen.filter(n => n.notering.isin !== isin), ...o ? [{ notering: o.notering, bewijs: o.bewijs }] : []] }));
  const kiesBegin = (isin: string, stand?: Beginstand) => zetKeuzes(k => {
    const { [isin]: _, ...begin } = k.begin;
    return { ...k, begin: stand ? { ...begin, [isin]: stand } : begin };
  });

  async function bevestig() {
    if (!actueel || !voorstel || !vraag) return;
    zetBezig(true);
    meld(undefined);
    let r: Response | undefined, inhoud;
    try {
      r = await haal("/api/v1/import", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...vraag, kenmerk: controle!.kenmerk, akkoord: gegeven }) });
      inhoud = await r.json();
    } catch { /* zonder bruikbaar antwoord blijft `inhoud` leeg */ }
    zetBezig(false);
    if (r?.ok && inhoud) return klaar({
      tekst: `${BROKER} · ${inhoud.rekening.naam} · ${nieuweBoekingen(inhoud.aantallen)}${inhoud.aantallen.controleren ? ` · ${inhoud.aantallen.controleren} nog te controleren` : ""}.`,
      vorige: { rekening: inhoud.rekening.id, bestanden, peildatum },
    });
    if (r?.status === 409) meld({ soort: "info", kop: "Er is intussen iets gewijzigd.", tekst: "Er is niets opgeslagen. Hieronder staat het nieuwe voorstel; bekijk het voordat je bevestigt." });
    else if (r && r.status < 500) meld({ soort: "fout", kop: "Niet opgeslagen.", tekst: typeof inhoud?.detail === "string" ? inhoud.detail : "Controleer je keuzes en probeer het opnieuw." });
    else meld({ soort: "fout", kop: "AIMM gaf geen antwoord.", tekst: "Hieronder staat wat er volgens je boekingen van nu nog over te nemen is. Een import is helemaal opgeslagen of helemaal niet." });
    zetRonde(n => n + 1);
    zetAntwoord(vorig => vorig && { ...vorig, oud: true });
  }

  const namen = ["Bestanden", "Controleren", "Bevestigen"];
  const onder = stap === 1 || !voorstel ? "Mijn aandelen" : `${BROKER} · ${rekeningnaam} · Peildatum ${korteDag(voorstel.peildatum)}`;
  let inhoud: ReactNode;
  if (laadfout) inhoud = <Melding soort="fout" kop="Je rekeningen zijn niet geladen." knop={<button type="button" onClick={leesRekeningen}>Opnieuw proberen</button>}>Er is niets gewijzigd.</Melding>;
  else if (!rekeningen) inhoud = <p role="status" className="muted">Rekeningen laden…</p>;
  else if (stap === 1 || !voorstel && !fout && actueel) inhoud = <Bestanden {...{ rekeningen, rekening, naam, rekeningnaam, bestanden, gelezen, controle, actueel, peildatum, zetPeildatum, wisselRekening, voegToe, haalWeg }}
    bevestig={(nr, bevestigd) => zetBestanden(rij => rij.map((b, i) => i === nr ? { ...b, bevestigd } : b))}/>;
  else if (!voorstel) inhoud = fout ? null : <p role="status" className="muted">Regels controleren…</p>;
  else if (stap === 2) inhoud = <Controleren {...{ voorstel, keuzes, kiesRegels, kiesNotering, kiesBegin, actueel }} rekening={rekeningnaam!}/>;
  else inhoud = <Bevestigen {...{ voorstel, keuzes, kiesBegin, gegeven, besluit, bezig }} rekening={rekeningnaam!} open={() => zetStap(2)}/>;
  const bijBestanden = stap === 1 || !voorstel;

  return <section className={styles.import} aria-busy={!!vraag && !actueel}>
    <div className={styles.kop}>
      <div><h1 ref={kop} tabIndex={-1}>CSV importeren</h1><p className="muted">{onder}</p></div>
      <ol className={styles.stappen} aria-label="Voortgang">{namen.map((n, i) => <li key={n} aria-current={i + 1 === stap ? "step" : undefined} className={i + 1 < stap ? styles.af : undefined}>
        <i aria-hidden="true">{i + 1 < stap ? "✓" : i + 1}</i>{n}{i + 1 < stap && <span className="visually-hidden"> gedaan</span>}</li>)}</ol>
    </div>
    {melding && <Melding soort={melding.soort} kop={melding.kop}>{melding.tekst}</Melding>}
    {fout && <Melding soort="fout" kop="Controleren lukt niet." knop={<button type="button" onClick={() => { zetAntwoord(undefined); zetRonde(n => n + 1); }}>Opnieuw proberen</button>}>{fout}</Melding>}
    {inhoud}
    {rekeningen && <div className={`card ${styles.balk}`}>
      {bijBestanden ? <button type="button" onClick={sluit}>Annuleren</button>
        : <button type="button" disabled={bezig} onClick={() => zetStap(stap === 3 ? 2 : 1)}><span aria-hidden="true">‹</span> {namen[stap - 2]}</button>}
      <p role="status">{vraag && !actueel ? <strong>Controleren…</strong> : bijBestanden ? <strong>{bestanden.length || !voorstel?.regels.length ? aantalVan(bestanden.length, "bestand", "bestanden") : aantalVan(voorstel.regels.length, "open regel van eerder", "open regels van eerder")}</strong>
        : <strong>{nieuweBoekingen(voorstel.aantallen)}</strong>}
        <small>{bijBestanden ? "Er wordt nog niets opgeslagen." : `${aantalVan(voorstel.aantallen.regels, "bronregel", "bronregels")} · ${voorstel.aantallen.controleren ? `${voorstel.aantallen.controleren} te controleren` : "alles gecontroleerd"}`}</small></p>
      {bijBestanden ? <button type="button" className="btn-primary" disabled={!verder} onClick={() => { meld(undefined); zetStap(2); }}>Regels controleren <span aria-hidden="true">›</span></button>
        : stap === 2 ? <button type="button" className="btn-primary" disabled={!verder} onClick={() => { meld(undefined); zetStap(3); }}>Voorstel bekijken <span aria-hidden="true">›</span></button>
        : voorstel.wijzigt ? <button type="button" className="btn-primary" disabled={bezig || !actueel || voorstel.akkoord.some(a => !gegeven.includes(a.soort))} onClick={bevestig}>{bezig ? "Opslaan…" : "Import bevestigen"}</button>
        : <button type="button" className="btn-primary" onClick={sluit}>Mijn aandelen</button>}
    </div>}
    {!bijBestanden && <p className={styles.annuleer}><button type="button" className={styles.link} disabled={bezig} onClick={sluit}>Import annuleren</button></p>}
  </section>;
}

function Let({ soort = "let", children }: { soort?: "let" | "info" | "goed" | "fout"; children: ReactNode }) {
  return <div className={`${styles.let} ${styles[soort]}`}><i aria-hidden="true">{soort === "goed" ? "✓" : soort === "info" ? "i" : "!"}</i><div>{children}</div></div>;
}
const Paar = ({ kop, children }: { kop: ReactNode; children: ReactNode }) => <div className={styles.paar}><span>{kop}</span><b>{children}</b></div>;
const Statusmerk = ({ status }: { status: Status }) => <span className={`${styles.merk} ${styles[status]}`}><i aria-hidden="true">{TEKEN[status]}</i>{STATUS[status]}</span>;

function Bestanden({ rekeningen, rekening, naam, rekeningnaam, bestanden, gelezen, controle, actueel, peildatum, zetPeildatum, wisselRekening, voegToe, haalWeg, bevestig }: {
  rekeningen: Posities["rekeningen"]; rekening: string; naam: string; rekeningnaam?: string; bestanden: Bestand[]; gelezen: (Controle["bestanden"][number] | undefined)[]; controle?: Controle; actueel: boolean;
  peildatum: string; zetPeildatum: (d: string) => void; wisselRekening: (naar: string, naam?: string) => void; voegToe: (l: File[]) => void; haalWeg: (nr: number) => void; bevestig: (nr: number, aan: boolean) => void;
}) {
  const kiezer = useRef<HTMLInputElement>(null);
  const voorstel = actueel ? controle?.voorstel : undefined;
  return <div className={`${styles.kolommen} ${styles.eerst}`}>
    <section className={`card ${styles.vak}`}>
      <h2>Broker en rekening</h2>
      <div className={styles.brokers} role="group" aria-label="Broker">
        <button type="button" aria-pressed="true" className="btn-primary">DEGIRO</button>
        <button type="button" aria-pressed="false" disabled>ING · volgt later</button>
      </div>
      <label>Rekening<select value={rekening} onChange={e => wisselRekening(e.target.value)}>
        {!rekening && <option value="">Kies een rekening</option>}
        {rekeningen.map(r => <option key={r.id} value={r.id}>{r.broker} · {r.naam}</option>)}
        <option value="nieuw">Nieuwe rekening…</option>
      </select></label>
      {rekening === "nieuw" && <label>Eigen naam<input value={naam} maxLength={40} placeholder="Bijvoorbeeld Privé" autoComplete="off" onChange={e => wisselRekening("nieuw", e.target.value)}/></label>}
      <label>Peildatum voor de controle<input type="date" value={peildatum || voorstel?.peildatum || ""} onChange={e => zetPeildatum(e.target.value)}/></label>
      <p className="muted">Kies de einddatum van je export. Je vergelijkt de aantallen op die dag met het overzicht van DEGIRO. Je ziet ook wat er nu in je hele portefeuille verandert.</p>
    </section>
    <section className={`card ${styles.vak}`}>
      <div className={styles.tussen}><h2>CSV-bestanden</h2><button type="button" onClick={() => kiezer.current?.click()}>Bestanden kiezen</button>
        <input ref={kiezer} type="file" hidden multiple accept=".csv,text/csv" aria-label="CSV-bestanden" onChange={e => { voegToe([...e.target.files ?? []]); e.target.value = ""; }}/></div>
      <p>Kies het transactieoverzicht en het rekeningoverzicht uit je DEGIRO-inbox, als Nederlandstalige CSV.</p>
      {!!bestanden.length && !rekeningnaam && <Let soort="info">{rekening === "nieuw" ? "Geef de rekening een naam" : "Kies eerst de rekening"}. Daarna controleert AIMM je bestanden.</Let>}
      {bestanden.map((b, nr) => {
        const wat = gelezen[nr];
        return <div key={nr} className={styles.bestand}>
          <div>
            <b>{b.naam}</b>
            {!wat ? rekeningnaam && <small>Bestand lezen…</small> : wat.fout ? <div role="alert"><Let soort="fout">{wat.fout}</Let></div> : <>
              <small>{wat.overzicht} · {aantalVan(wat.regels, "regel", "regels")}</small>
              <small>{wat.van && wat.tot ? wat.van === wat.tot ? `Boekingen van ${korteDag(wat.van)}` : `Boekingen van ${korteDag(wat.van)} tot en met ${korteDag(wat.tot)}` : "Geen datums gevonden"}</small>
              {wat.elders.map(e => <Let key={e.rekening}>Op {BROKER} · {e.rekening} {e.aantal === 1 ? "staat al 1" : `staan al ${e.aantal}`} van de {aantalVan(wat.regels, "regel", "regels")} uit dit bestand. Kies zelf welke rekening klopt.</Let>)}
              {wat.bevestigen ? <label className={styles.vink}><input type="checkbox" checked={b.bevestigd} onChange={e => bevestig(nr, e.target.checked)}/>Hoort bij {BROKER} · {rekeningnaam}</label>
                : <small>Rekening {BROKER} · {rekeningnaam} is eerder bevestigd.</small>}
            </>}
          </div>
          <button type="button" className={styles.kruis} aria-label={`${b.naam} weghalen`} onClick={() => haalWeg(nr)}>×</button>
        </div>;
      })}
      {actueel && controle?.tegenspraak.map(t => <div key={t} role="alert"><Let soort="fout">{t} Kies een andere rekening of haal het bestand weg.</Let></div>)}
      {!!bestanden.length && gelezen.some(w => w && !w.fout && w.bevestigen) && <Let soort="info">Deze bestanden noemen geen rekening. Bevestig daarom per bestand waar het bij hoort.</Let>}
      {!!bestanden.length && voorstel?.let_op.map(t => <Let key={t}>{t}</Let>)}
      {gelezen.some(w => w && !w.fout) && <Let soort="info">Dekking onbekend. De datums laten niet zien of je de hele periode hebt geëxporteerd.</Let>}
      {!bestanden.length && !!voorstel?.regels.length && <Let soort="info">Op deze rekening {voorstel.regels.length === 1 ? "staat nog 1 regel" : `staan nog ${voorstel.regels.length} regels`} open. Je kunt verder zonder nieuwe bestanden.</Let>}
    </section>
  </div>;
}

type Kies = {
  keuzes: Keuzes; kiesRegels: (keys: string[], keuze?: Regelkeuze) => void; kiesNotering: (isin: string, o?: Optie) => void; kiesBegin: (isin: string, stand?: Beginstand) => void;
};

function Controleren({ voorstel, rekening, actueel, ...kies }: Kies & { voorstel: Voorstel; rekening: string; actueel: boolean }) {
  const [filter, zetFilter] = useState<Status | "alle">("alle");
  const [gekozen, kiesRegel] = useState<string>();
  const [toon, zetToon] = useState(PER_KEER);
  const [open, zetOpen] = useState(false);
  const smal = useSmal("(max-width: 940px)");
  const passend = voorstel.regels.filter(r => filter === "alle" || r.status === filter), rijen = passend.slice(0, toon);
  const regel = passend.find(r => r.key === gekozen) ?? rijen.find(r => r.status === "controleren") ?? rijen[0];
  // Op een telefoon blijft een regel open die door de keuze uit de selectie verdween.
  const inVenster = smal && open ? voorstel.regels.find(r => r.key === gekozen) : undefined;
  function naar(key: string) {
    if (!passend.some(r => r.key === key)) zetFilter("alle");
    zetToon(n => Math.max(n, voorstel.regels.findIndex(r => r.key === key) + 1));
    kiesRegel(key);
  }
  // Na een keuze blijft dezelfde regel in beeld: anders staat er een andere regel onder dezelfde knop.
  const blijf = <A extends unknown[]>(r: Regel, doe: (...a: A) => void) => (...a: A) => { kiesRegel(r.key); doe(...a); };
  const detail = (r: Regel) => <Detail key={r.key} keuzes={kies.keuzes} kiesRegels={blijf(r, kies.kiesRegels)} kiesNotering={blijf(r, kies.kiesNotering)} kiesBegin={blijf(r, kies.kiesBegin)} {...{ voorstel, rekening, naar, actueel }} r={r}/>;
  return <div className={styles.kolommen}>
    <section className={`card ${styles.regels}`}>
      <div className={styles.tabs} role="group" aria-label="Filter bronregels">{(["alle", "controleren", "nieuw", "verwerkt", "geld"] as const).map(f => {
        const n = voorstel.aantallen[f === "alle" ? "regels" : f];
        return <button key={f} type="button" aria-pressed={filter === f} onClick={() => { zetFilter(f); zetToon(PER_KEER); kiesRegel(undefined); }}>{f === "alle" ? "Alle regels" : STATUS[f]} <span className={f === "controleren" && n ? styles.controleren : undefined}>{n}</span></button>;
      })}</div>
      {rijen.length ? <>
        <div className={styles.koppen} aria-hidden="true"><span>Datum / bron</span><span>Boeking</span><span>Aantal en bedrag</span><span>Status</span></div>
        <ul>{rijen.map(r => <li key={r.key}><button type="button" className={styles.rij} aria-current={r === regel && !smal} onClick={() => { kiesRegel(r.key); zetOpen(true); }}>
          <span className={styles.datum}>{r.datum ? korteDag(r.datum) : "Zonder datum"}<small>{r.bestand.replace(/\.csv$/i, "")} · {r.vindplaats.replace("regel ", "")}</small></span>
          <span className={styles.wat}><b>{naamVan(r)}</b><small>{r.soort}{r.deel && ` · ${r.deel[0]} van ${r.deel[1]}`}</small></span>
          <span className={styles.waarde}>{inhoudVan(r)}<small>{kostenVan(r) || [r.tijd, r.beurs].filter(Boolean).join(" · ")}</small></span>
          <Statusmerk status={r.status}/><span aria-hidden="true" className={styles.pijl}>›</span>
        </button></li>)}</ul>
        {passend.length > toon && <p className={styles.meer}><button type="button" onClick={() => zetToon(toon + PER_KEER)}>Meer regels tonen</button> <span className="muted">{toon} van {passend.length}</span></p>}
      </> : <p className={styles.leeg}>Geen regels in deze selectie.</p>}
    </section>
    {smal ? inVenster && <Paneel sluit={() => zetOpen(false)}>{detail(inVenster)}</Paneel> : regel && <aside className={`card ${styles.vak} ${styles.zij}`} aria-label="Gekozen regel">{detail(regel)}</aside>}
  </div>;
}

function Paneel({ sluit, children }: { sluit: () => void; children: ReactNode }) {
  const venster = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const v = venster.current!;
    v.showModal();
    return () => v.close();
  }, []);
  const dicht = () => { venster.current?.close(); sluit(); };
  return <dialog ref={venster} className={styles.venster} aria-label="Gekozen regel" onCancel={e => { e.preventDefault(); dicht(); }}>
    {children}
    <button type="button" onClick={dicht}>Sluiten</button>
  </dialog>;
}

const GEVOLG = { nieuw: "nieuwe boeking", gekoppeld: "aan eigen invoer gekoppeld", blijft: "je boeking blijft staan" };
const ACTIE: Record<Regel["acties"][number], string> = {
  koppel: "Aan eigen invoer koppelen", apart: "Als aparte boeking opnemen", los: "Keuze ongedaan maken", terug: "Keuze ongedaan maken", opnieuw: "Opnieuw opnemen", gewijzigd: "Dezelfde boeking, nu gewijzigd", andere: "Een andere boeking",
};

function Detail({ r, voorstel, rekening, keuzes, kiesRegels, kiesNotering, kiesBegin, naar, actueel }: Kies & { r: Regel; voorstel: Voorstel; rekening: string; naar: (key: string) => void; actueel: boolean }) {
  const hier = `${BROKER} · ${rekening}`, mutatie = r.kandidaten.some(k => k.soort === "splitsing" || k.soort === "overboeking");
  const positie = r.status !== "controleren" ? voorstel.posities.find(p => p.isin === r.isin) : undefined;
  const notering = keuzes.noteringen.find(n => n.notering.isin === r.isin)?.notering;
  const open = voorstel.regels.filter(x => x.status === "controleren" && !x.wacht_op), volgende = open[(open.findIndex(x => x.key === r.key) + 1) % open.length];
  const post = r.kandidaten[0]?.post ?? 0, kosten = post ? r.kosten[post - 1] : undefined;
  // Elke vraag heeft een eigen antwoord: de andere antwoorden op deze regel blijven staan.
  const doe = (actie: Regel["acties"][number], boeking?: number) => {
    const nu = keuzes.regels[r.key];
    if (actie === "terug") kiesRegels([r.key]);
    else if (actie === "gewijzigd" || actie === "andere") kiesRegels([r.key], { ...nu, versie: actie });
    else if (post) kiesRegels([r.key], { ...nu, kosten: { ...nu?.kosten, [post]: boeking ?? 0 } });
    else kiesRegels(actie === "koppel" || actie === "los" ? [r.key, ...r.samen] : [r.key], { ...nu, soort: actie, boeking });
  };
  return <>
    <div><div className={styles.tussen}><h2>{naamVan(r)}</h2><Statusmerk status={r.status}/></div>
      <small>{r.bestand} · {r.vindplaats}{r.datum && ` · ${korteDag(r.datum)}`}{r.eerder && " · open van een eerdere import"}</small></div>
    {r.kandidaten.map(k => <div key={k.id} className={styles.vergelijk}>
      <div><small>{BROKER} · {r.vindplaats}</small><b>{kosten?.naam ?? r.soort}</b><div>{kosten ? geldTekst(kosten.bedrag, kosten.valuta) : inhoudVan(r)}</div><small>{r.datum && korteDag(r.datum)}{r.tijd && ` · ${r.tijd}`}</small></div>
      <div><small>Handmatig</small><b>{SOORTNAAM[k.soort]}</b><div>{[k.aantal && (k.soort === "splitsing" ? k.aantal : k.bedrag ? k.aantal : `${k.aantal} st.`), k.bedrag && k.valuta && geldTekst(k.bedrag, k.valuta)].filter(Boolean).join(" × ")}</div><small>{korteDag(k.datum)}</small></div>
      {k.past && r.acties.includes("koppel") && <button type="button" className="btn-primary" disabled={!actueel} onClick={() => doe("koppel", k.id)}>{mutatie ? `Aan deze ${k.soort} koppelen` : kosten ? "Aan deze kosten koppelen" : ACTIE.koppel}</button>}
    </div>)}
    {r.reden && <Let soort={r.status === "controleren" ? "let" : "info"}>{r.reden}</Let>}
    {r.deel && !post && r.kandidaten.length > 0 && <small>De export bevat {r.deel[1]} gelijke uitvoeringen. Koppel alleen wat bij je eigen boeking hoort.</small>}
    {r.wissel && <div className={styles.vergelijk}>{(["van", "naar"] as const).map(kant => <div key={kant}><small>{kant === "van" ? "Afgeboekt" : "Bijgeboekt"}</small>
      <b>{r.wissel![kant]?.isin ?? "ISIN onbekend"}</b><div>{r.wissel![kant]?.aantal ? `${r.wissel![kant]!.aantal} st.` : "Aantal onbekend"}</div><small>{r.wissel![kant]?.plek ?? "Vindplaats onbekend"}</small></div>)}</div>}
    {r.wacht_op && <button type="button" onClick={() => naar(r.wacht_op!)}>Naar de regel waarop dit wacht</button>}
    {r.vraag === "notering" && r.isin && <Noteringkeuze isin={r.isin} kies={o => kiesNotering(r.isin!, o)}/>}
    {(r.vraag === "begin" || r.isin && keuzes.begin[r.isin]) && r.isin && <Beginkeuze key={r.isin} {...{ voorstel, keuzes, kiesBegin }} isin={r.isin} hier={hier} dag={r.datum}/>}
    {r.acties.filter(a => a !== "koppel").map(a => <button key={a} type="button" disabled={!actueel} onClick={() => doe(a)}>{post && a === "apart" ? "Kosten apart opnemen" : ACTIE[a]}</button>)}
    <div className={styles.feiten}>
      <Paar kop={r.soort}>{inhoudVan(r)}</Paar>
      {r.kosten.map(k => <Paar key={k.naam} kop={k.naam}>{geldTekst(k.bedrag, k.valuta)}</Paar>)}
      {r.isin && <Paar kop="ISIN">{r.isin}</Paar>}
      {r.beurs && <Paar kop="Beurs in de export">{r.beurs}</Paar>}
      {r.tijd && <Paar kop="Tijd">{r.tijd}</Paar>}
      {r.valutadatum && <Paar kop="Valutadatum">{korteDag(r.valutadatum)}</Paar>}
      {r.omschrijving && <Paar kop="Omschrijving">{r.omschrijving}</Paar>}
      <Paar kop="Overzicht">{r.overzicht}</Paar><Paar kop="Rekening">{hier}</Paar>
    </div>
    {notering && <Paar kop="Gekozen notering"><button type="button" className={styles.link} onClick={() => kiesNotering(notering.isin)}>{notering.ticker}.{notering.beurs} wijzigen</button></Paar>}
    {positie && <div className={styles.effect}><b>Effect van het hele voorstel</b>
      <Paar kop={`${BROKER} · ${korteDag(voorstel.peildatum)}`}><Verschil was={positie.rekening.was} wordt={positie.rekening.wordt}/></Paar>
      <Paar kop="Samen nu"><Verschil was={positie.samen.was.totaal} wordt={positie.samen.wordt.totaal}/></Paar></div>}
    {volgende && volgende.key !== r.key && <button type="button" className={styles.link} onClick={() => naar(volgende.key)}>{r.status === "controleren" ? "Later controleren, naar de volgende open regel" : "Naar de volgende open regel"}</button>}
  </>;
}

const Verschil = ({ was, wordt }: { was: Aantal | null; wordt: Aantal | null }) => <span className={styles.verschil}><span>{was ? aantalTekst(was) : "onbekend"}</span> <span aria-hidden="true">→</span><span className="visually-hidden">wordt</span> <b>{wordt ? `${aantalTekst(wordt)} st.` : "Onbekend"}</b></span>;

/** Een bevestigde notering voor een ISIN dat nog niet in Mijn aandelen staat, via dezelfde zoekfunctie als bij toevoegen. */
function Noteringkeuze({ isin, kies }: { isin: string; kies: (o: Optie) => void }) {
  const [stand, zet] = useState<{ groepen?: Groep[]; fout?: boolean }>({});
  const [keuze, zetKeuze] = useState<Optie>();
  const [poging, zetPoging] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    zet({});
    haal(`/api/v1/aandelen/zoeken?${new URLSearchParams({ tekst: isin })}`, { signal: controller.signal }).then(async r => {
      if (!r.ok) throw new Error();
      const groepen = ((await r.json()) as Groep[]).filter(g => g.isin === isin);
      if (controller.signal.aborted) return;
      zet({ groepen });
      const kiesbaar = groepen.flatMap(g => g.opties.filter(o => o.bewijs));
      zetKeuze(kiesbaar.length === 1 ? kiesbaar[0] : undefined);
    }).catch(() => { if (!controller.signal.aborted) zet({ fout: true }); });
    return () => controller.abort();
  }, [isin, poging]);
  if (stand.fout) return <Melding soort="fout" kop="Zoeken mislukt." knop={<button type="button" onClick={() => zetPoging(n => n + 1)}>Opnieuw proberen</button>}>De regel blijft open.</Melding>;
  if (!stand.groepen) return <p role="status" className="muted">Noteringen zoeken bij {isin}…</p>;
  if (!stand.groepen.some(g => g.opties.some(o => o.bewijs))) return <Let>Voor {isin} is geen bevestigde notering te kiezen. {stand.groepen[0]?.uitleg} De regel blijft open.</Let>;
  return <div className={styles.noteringen}>{stand.groepen.map((g, i) => <Noteringen key={i} groep={g} alles={false} bezig={false} keuze={keuze} kies={zetKeuze}/>)}
    <button type="button" className="btn-primary" disabled={!keuze} onClick={() => keuze && kies(keuze)}>Deze notering gebruiken</button>
    <small>Het aandeel komt pas bij de bevestiging in Mijn aandelen. Het staat dan nog op geen lijst.</small></div>;
}

/** De historie van een aandeel op deze rekening begint bij de eerste regel, of bij een aantal op een peildag. */
function Beginkeuze({ isin, hier, dag, voorstel, keuzes, kiesBegin }: { isin: string; hier: string; dag: string | null; voorstel: Voorstel; keuzes: Keuzes; kiesBegin: Kies["kiesBegin"] }) {
  const id = useId(), nu = keuzes.begin[isin], fout = voorstel.beginfouten[isin];
  const [datum, zetDatum] = useState(nu?.datum ?? "");
  const [aantal, zetAantal] = useState(nu ? naarVeld(nu.aantal) : "");
  const gelezen = uitVeld(aantal);
  return <form className={styles.begin} onSubmit={e => { e.preventDefault(); if (datum && gelezen) kiesBegin(isin, { datum, aantal: gelezen }); }}>
    <b>Beginpositie op {hier}</b>
    <small id={id}>Het aantal aan het einde van een peildag{dag && ", bijvoorbeeld de dag vóór je export begint"}. Regels tot en met die dag komen er niet bovenop.</small>
    <div><label>Peildag<input type="date" value={datum} aria-describedby={id} onChange={e => zetDatum(e.target.value)} required/></label>
      <label>Aantal stuks<input value={aantal} inputMode="decimal" autoComplete="off" onChange={e => zetAantal(e.target.value)} required/></label></div>
    {aantal && gelezen === undefined && <Let>Vul het aantal in met een komma voor decimalen.</Let>}
    {nu && fout && <Let soort="fout">{fout}</Let>}
    {nu && !fout && <Let soort="goed">Beginpositie van {getal(nu.aantal)} st. op {korteDag(nu.datum)} staat in het voorstel.</Let>}
    <div><button disabled={!datum || !gelezen}>{nu ? "Beginpositie aanpassen" : "Beginpositie opnemen"}</button>
      {nu && <button type="button" className={styles.link} onClick={() => { kiesBegin(isin); zetDatum(""); zetAantal(""); }}>Weghalen</button>}</div>
  </form>;
}

function Bevestigen({ voorstel, rekening, keuzes, kiesBegin, gegeven, besluit, bezig, open }: Pick<Kies, "keuzes" | "kiesBegin"> & {
  voorstel: Voorstel; rekening: string; gegeven: string[]; besluit: (soort: string, aan: boolean) => void; bezig: boolean; /** Terug naar de regels. */ open: () => void;
}) {
  const { posities, aantallen, regels, historie, akkoord } = voorstel, dag = korteDag(voorstel.peildatum), hier = `${BROKER} · ${rekening}`;
  const over = regels.filter(r => r.gevolgen.length), niet = regels.filter(r => r.status === "controleren");
  const begin = [...historie.map(h => ({ ...h, dag: h.vanaf as string | null })), ...Object.keys(keuzes.begin).filter(i => !historie.some(h => h.isin === i)).map(isin => ({ isin, naam: posities.find(p => p.isin === isin)?.naam ?? isin, dag: null }))];
  const later = posities.filter(p => p.later);
  const beginposities = Object.keys(keuzes.begin).filter(isin => !voorstel.beginfouten[isin]).length;
  return <div className={styles.kolommen}>
    <div>
      <section className={`card ${styles.posities}`}>
        <div className={styles.vak}><h2>Posities vóór en na import</h2>
          <p className="muted">Vergelijk {hier} op {dag} met het overzicht van je broker. De huidige stand omvat alle rekeningen en latere boekingen.</p></div>
        {posities.length > 0 ? <table><thead><tr><th scope="col">Aandeel</th><th scope="col">{BROKER} · {dag}</th><th scope="col">Alle brokers · nu</th></tr></thead>
          <tbody>{posities.map(p => <tr key={p.isin}><th scope="row">{p.naam}<small>{p.code}</small></th>
            <td data-label={`${BROKER} · ${dag}`}><Verschil {...p.rekening}/></td>
            <td data-label="Alle brokers · nu"><Verschil was={p.samen.was.totaal} wordt={p.samen.wordt.totaal}/>{!p.samen.wordt.totaal && !isNul(p.samen.wordt.bekend) && <small>{aantalTekst(p.samen.wordt.bekend)} st. zeker</small>}
              {p.redenen.length > 0 && <details><summary>Waarom onbekend</summary>{p.redenen.map(t => <small key={t}>{t}</small>)}</details>}
              {p.voorgeschiedenis.map(v => <small key={v.datum}>De eerdere regels komen op {korteDag(v.datum)} uit op {v.uitkomst ? aantalTekst(v.uitkomst) : "minder dan nul"} van {aantalTekst(v.begin)} st. {v.tekort} De beginpositie blijft staan{v.sluit_aan && "; vervangen kan daarna bij Transacties"}.</small>)}</td>
          </tr>)}</tbody></table> : <p className={styles.leeg}>Geen positie wijzigt.</p>}
        {later.length > 0 && <p className={styles.voetnoot}>Van {later.map(p => p.naam).join(", ")} tellen boekingen na {dag} alleen mee in de huidige stand.</p>}
      </section>
      {begin.length > 0 && <section className={`card ${styles.vak}`}><h2>Waar begint de historie?</h2>
        <p className="muted">Had je al stukken op deze rekening vóór de eerste regel in de export? Leg dan een beginpositie vast.</p>
        {begin.map(h => <details key={h.isin} open={!!keuzes.begin[h.isin]}><summary>{h.naam} · {keuzes.begin[h.isin] && !voorstel.beginfouten[h.isin] ? "beginpositie" : h.dag ? `volledig vanaf ${korteDag(h.dag)}` : "geen begin"}</summary>
          <Beginkeuze isin={h.isin} hier={hier} dag={h.dag} {...{ voorstel, keuzes, kiesBegin }}/></details>)}</section>}
      {niet.length > 0 && <section className={`card ${styles.vak}`}>
        <Let><b>{niet.length === 1 ? "1 regel blijft open" : `${niet.length} regels blijven open`}</b><br/>Zij tellen nog niet mee. Je ziet ze na de import bij Mijn aandelen terug tot ze zijn opgehelderd.</Let>
        <ul className={styles.open}>{niet.slice(0, 20).map(r => <li key={r.key}><Paar kop={`${r.bestand} · ${r.vindplaats}`}>{naamVan(r)}</Paar><small>{r.reden}</small></li>)}</ul>
        {niet.length > 20 && <p className="muted">En {niet.length - 20} andere.</p>}
        <button type="button" className={styles.link} onClick={open}>Open regels bekijken</button></section>}
    </div>
    <section className={`card ${styles.vak}`}><h2>Wat neem ik over?</h2>
      <div className={styles.feiten}><Paar kop="Bronregels">{aantallen.regels}</Paar><Paar kop="Nieuwe boekingen">{aantallen.boekingen}</Paar>{beginposities > 0 && <Paar kop="Zelf opgegeven beginposities">{beginposities}</Paar>}<Paar kop="Aan eigen invoer gekoppeld">{aantallen.gekoppeld}</Paar>
        <Paar kop="Nog te controleren">{aantallen.controleren}</Paar></div>
      {over.slice(0, 20).map(r => <div key={r.key}>{r.gevolgen.map(({ post, gevolg }) => {
        const kosten = r.kosten[post - 1];
        return <div key={post} className={styles.paar}><span>{kosten?.naam ?? naamVan(r)}<small>{!kosten && `${r.soort}${r.deel ? ` · ${r.deel[0]} van ${r.deel[1]}` : ""} · `}{GEVOLG[gevolg]}</small></span>
          <b>{kosten ? geldTekst(kosten.bedrag, kosten.valuta) : inhoudVan(r)}</b></div>;
      })}</div>)}
      {over.length > 20 && <p className="muted">En {over.length - 20} andere regels. Je vindt ze allemaal bij Controleren.</p>}
      {!voorstel.wijzigt ? <Let soort="info">Geen nieuwe gegevens om op te slaan.</Let> : akkoord.length ? akkoord.map(a => <label key={a.soort} className={styles.vink}><input type="checkbox" checked={gegeven.includes(a.soort)} disabled={bezig}
        onChange={e => besluit(a.soort, e.target.checked)}/>{a.tekst}</label>) : <Let soort="goed">Je kunt alle gecontroleerde regels overnemen.</Let>}
    </section>
  </div>;
}
