import Link from "next/link";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { korteDag, type Posities } from "./bezit";
import styles from "./csvimport.module.css";
import { aantalVan, Aandelen, leesBestanden, Let, Opslaguitleg, Transacties, useImportkeuzes, type Broker, type Controle, type Keuzes, type Resultaat } from "./csvimport";
import { Melding } from "./melding";
import type { Optie } from "./noteringen";
import { haal } from "./toegang";

/** Hoe de export bij de broker heet en waarvoor zij dient. Welke exports nodig zijn en of zij er zijn, bepaalt de server. */
const UITLEG: Record<Broker, Record<string, { naam: string; bij?: string; wat: string }>> = {
  DEGIRO: {
    transacties: { naam: "Transactieoverzicht", bij: "Transactions.csv", wat: "Je aankopen en verkopen, met de kosten." },
    rekening: { naam: "Rekeningoverzicht", bij: "Account.csv", wat: "Je dividend, inhoudingen en andere geldbewegingen." },
    portefeuille: { naam: "Portefeuilleoverzicht", bij: "Portfolio.csv", wat: "Controleert je eindstand. Het boekt niets." },
  },
  ING: {
    beleggingen: { naam: "Beleggingstransacties", wat: "Je aankopen en verkopen, en je dividend in geld met de inhouding." },
    geld: { naam: "Geldtransacties", wat: "De afrekeningen en andere geldbewegingen." },
    portefeuille: { naam: "Historisch portefeuilleoverzicht", wat: "Controleert je eindstand. Het boekt niets." },
  },
};
const BROKERS = Object.keys(UITLEG) as Broker[];
const MERK = { niet_gekozen: ["geld", "–", "Nog niet gekozen"], ontbreekt: ["controleren", "!", "Ontbreekt"], optioneel: ["geld", "–", "Optioneel"], ontvangen: ["nieuw", "✓", "Ontvangen"], dubbel: ["controleren", "!", "Dubbel"] } as const;

/** Wat de belegger bij één broker koos. Zonder eigen datum geldt het voorstel. `bevestigd`: het kenmerk van de groep die hij bevestigde. */
type Invoer = { rekening?: number; van?: string; tot?: string; standdag?: string; bevestigd?: string };
type Vraag = { bestanden: { naam: string; inhoud: string }[]; brokers: Record<Broker, Invoer & { keuzes: Keuzes }> };
type Bestand = { naam: string; broker: Broker | null; soort: string | null; fout: string | null; regels: number; van: string | null; tot: string | null };
type Groep = {
  broker: Broker; rekening: number | null; /** De bestanden in de volgorde waarin het voorstel ze nummert. */ bestanden: string[];
  van: string; tot: string; /** Of een grens van de periode een voorstel van AIMM is. */ aanname: boolean; stand: { datum: string; in_bestand: boolean; aanname: boolean } | null;
  /** Wat eerst te herstellen is. */ vragen: string[]; kenmerk: string; bevestigd: boolean; controle: Controle | null;
};
/** Per broker elke verwachte export met haar status, in vaste volgorde. Ook zonder gekozen bestanden. */
type Verwacht = { broker: Broker; bestanden: { soort: string; status: keyof typeof MERK }[] };
type Antwoord = { bestanden: Bestand[]; verwacht: Verwacht[]; groepen: Groep[]; /** Of er een voorstel voor alle rekeningen samen is. */ klaar: boolean; wijzigt: boolean; kenmerk: string };

/** De exports van DEGIRO en ING samen verwerken: kiezen en per rekening bevestigen, daarna één voorstel en één bevestiging. De server herkent de
    bestanden, stelt rekening en periode voor en bewaart tot de bevestiging niets. Dit scherm toont dat en geeft de keuzes door. */
export function Bijwerken({ klaar, sluit }: { klaar: (r: Resultaat) => void; sluit: () => void }) {
  const [rekeningen, zetRekeningen] = useState<Posities["rekeningen"]>();
  const [laadfout, zetLaadfout] = useState(false);
  const [bestanden, zetBestanden] = useState<Vraag["bestanden"]>([]);
  const [invoer, zetInvoer] = useState<Record<Broker, Invoer>>({ DEGIRO: {}, ING: {} });
  const keuzes = { DEGIRO: useImportkeuzes(), ING: useImportkeuzes() };
  const [antwoord, zetAntwoord] = useState<{ bij?: Vraag; controle?: Antwoord; fout?: string }>({});
  const [verwacht, zetVerwacht] = useState<Verwacht[]>([]);
  const [ronde, zetRonde] = useState(0);
  const [stap, zetStap] = useState<1 | 2>(1);
  const [transacties, zetTransacties] = useState<{ broker: Broker; key?: string }>();
  const [akkoord, zetAkkoord] = useState<{ bij?: string; soorten: string[] }>({ soorten: [] });
  const [bezig, zetBezig] = useState(false);
  const [melding, meld] = useState<{ soort: "fout" | "info"; kop: string; tekst: string }>();
  const kop = useRef<HTMLHeadingElement>(null), kiezer = useRef<HTMLInputElement>(null);
  /** Waar een bestand in het laatste voorstel stond. De keuzes per bronregel verwijzen naar die plaats. */
  const plaats = useRef(new Map<string, { broker: Broker; nr: number }>());

  async function leesRekeningen() {
    zetLaadfout(false);
    try {
      const r = await haal("/api/v1/bezit");
      if (!r.ok) throw new Error();
      zetRekeningen(((await r.json()) as Posities).rekeningen);
    } catch { zetLaadfout(true); }
  }
  useEffect(() => { leesRekeningen(); }, []);

  const vraag = useMemo<Vraag>(() => ({ bestanden, brokers: {
    DEGIRO: { ...invoer.DEGIRO, keuzes: keuzes.DEGIRO.keuzes }, ING: { ...invoer.ING, keuzes: keuzes.ING.keuzes },
  } }), [bestanden, invoer, keuzes.DEGIRO.keuzes, keuzes.ING.keuzes]);

  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      let uit: { controle?: Antwoord; fout?: string } = { fout: "AIMM kon de bestanden niet controleren. Er is niets gewijzigd." };
      try {
        const r = await haal("/api/v1/portefeuille/controle", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(vraag), signal: controller.signal });
        const inhoud = await r.json();
        if (r.ok) uit = { controle: inhoud };
        else if (typeof inhoud.detail === "string") uit = { fout: inhoud.detail };
      } catch { /* de melding staat al klaar */ }
      if (controller.signal.aborted) return;
      zetAntwoord({ bij: vraag, ...uit });
      if (uit.controle) zetVerwacht(uit.controle.verwacht);
    }, vraag.bestanden.length ? 250 : 0);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [vraag, ronde]);

  const controle = antwoord.controle, actueel = antwoord.bij === vraag, fout = actueel ? antwoord.fout : undefined;
  const groep = (broker: Broker) => controle?.groepen.find(g => g.broker === broker);
  const stuk = actueel && !controle?.klaar;

  useEffect(() => {
    if (!controle) return;
    // Een andere groep vraagt een nieuwe bevestiging, ook als de belegger haar daarna weer terugzet.
    const vervallen = BROKERS.filter(b => invoer[b].bevestigd && invoer[b].bevestigd !== groep(b)?.kenmerk);
    if (vervallen.length) zetInvoer(i => ({ ...i, ...Object.fromEntries(vervallen.map(b => [b, { ...i[b], bevestigd: undefined }])) }));
    if (!controle.klaar) return;
    for (const g of controle.groepen) {
      g.bestanden.forEach((naam, nr) => plaats.current.set(naam, { broker: g.broker, nr }));
      keuzes[g.broker].zoekNieuw(g.controle!.voorstel!);
    }
  }, [controle]);
  // Klopt de selectie niet meer, dan staat bij Bestanden wat te herstellen is.
  useEffect(() => { if (stuk) { zetStap(1); zetTransacties(undefined); } }, [stuk]);
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
    kop.current?.focus({ preventScroll: true });
  }, [stap, !transacties]);

  const wijzig = (broker: Broker, deel: Invoer) => zetInvoer(i => ({ ...i, [broker]: { ...i[broker], bevestigd: undefined, ...deel } }));
  function kiesRekening(broker: Broker, rekening?: number) {
    wijzig(broker, { rekening });
    keuzes[broker].zetKeuzes(k => ({ ...k, regels: {}, begin: {} }));
  }
  async function voegToe(lijst: File[]) {
    if (!lijst.length) return;
    const { nieuw, melding } = await leesBestanden(bestanden, lijst);
    meld(melding);
    zetBestanden(rij => [...rij, ...nieuw]);
  }
  function haalWeg(naam: string) {
    zetBestanden(rij => rij.filter(b => b.naam !== naam));
    const stond = plaats.current.get(naam);
    if (!stond) return;
    plaats.current.delete(naam);
    keuzes[stond.broker].zetKeuzes(k => ({ ...k, regels: Object.fromEntries(Object.entries(k.regels).filter(([key]) => !key.startsWith(`${stond.nr}:`))) }));
  }
  // De notering geldt voor het hele ISIN, dus bij beide brokers.
  const kiesNotering = (isin: string, o?: Optie) => BROKERS.forEach(b => keuzes[b].kies.kiesNotering(isin, o));

  const gegeven = akkoord.bij === controle?.kenmerk ? akkoord.soorten : [];
  const nodig = controle?.klaar ? controle.groepen.flatMap(g => g.controle!.voorstel!.akkoord.map(a => ({ ...a, broker: g.broker, id: `${g.broker} ${a.soort}` }))) : [];
  const zoekt = BROKERS.some(b => keuzes[b].zoekt > 0);
  const naam = (broker: Broker, id?: number | null) => `${broker} · ${rekeningen?.find(r => r.id === id)?.naam ?? ""}`;

  async function bevestig() {
    if (!actueel || !controle) return;
    zetBezig(true);
    meld(undefined);
    let r: Response | undefined, inhoud;
    try {
      const brokers = Object.fromEntries(BROKERS.map(b => [b, { ...vraag.brokers[b], akkoord: nodig.filter(a => a.broker === b && gegeven.includes(a.id)).map(a => a.soort) }]));
      r = await haal("/api/v1/portefeuille", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...vraag, brokers, kenmerk: controle.kenmerk }) });
      inhoud = await r.json();
    } catch { /* zonder bruikbaar antwoord blijft `inhoud` leeg */ }
    zetBezig(false);
    if (r?.ok && inhoud) return klaar({ tekst: controle.groepen.map(g => `${naam(g.broker, g.rekening)}, stand op ${korteDag(g.tot)}.${g.controle!.voorstel!.status.soort === "klaar" ? "" : ` ${g.controle!.voorstel!.status.tekst}`}`).join(" ") });
    if (r?.status === 409) meld({ soort: "info", kop: "Er is intussen iets gewijzigd.", tekst: "Er is bij geen enkele rekening iets opgeslagen. Hieronder staat het nieuwe voorstel. Bekijk het voordat je bevestigt." });
    else if (r && r.status < 500) meld({ soort: "fout", kop: "Niet opgeslagen.", tekst: typeof inhoud?.detail === "string" ? inhoud.detail : "Controleer je keuzes en probeer het opnieuw." });
    else meld({ soort: "fout", kop: "AIMM gaf geen antwoord.", tekst: "Hieronder staat wat er volgens je boekingen van nu nog over te nemen is. De wijzigingen zijn voor alle rekeningen opgeslagen of voor geen enkele." });
    zetAntwoord(vorig => ({ ...vorig, bij: undefined }));
    zetRonde(n => n + 1);
  }

  const voorstelInBeeld = stap === 2 && !!controle?.klaar;
  let inhoud: ReactNode;
  // De status van een bestand geldt alleen voor de selectie die is gecontroleerd.
  const gezien = !!controle && antwoord.bij?.bestanden === bestanden;
  if (laadfout) inhoud = <Melding soort="fout" kop="Je rekeningen zijn niet geladen." knop={<button type="button" onClick={leesRekeningen}>Opnieuw proberen</button>}>Er is niets gewijzigd.</Melding>;
  else if (!rekeningen) inhoud = <p role="status" className="muted">Rekeningen laden…</p>;
  else if (!voorstelInBeeld) {
    const onbekend = controle?.bestanden.filter(b => b.fout && bestanden.some(x => x.naam === b.naam)) ?? [];
    inhoud = <div className={styles.een}><div>
      <section className={`card ${styles.vak}`}>
        <div className={styles.tussen}><h2>Kies je CSV-bestanden</h2><button type="button" className={bestanden.length ? undefined : "btn-primary"} onClick={() => kiezer.current?.click()}>Bestanden kiezen</button>
          <input ref={kiezer} type="file" hidden multiple accept=".csv,text/csv" aria-label="CSV-bestanden" onChange={e => { voegToe([...e.target.files ?? []]); e.target.value = ""; }}/></div>
        <p>Kies alle bestanden tegelijk of voeg ze in delen toe, in elke volgorde. AIMM herkent ze aan de inhoud. Je kunt ook één broker bijwerken.</p>
        <p>Maak beide exports van een broker over dezelfde periode, bijvoorbeeld vanaf 1 januari van dit jaar tot en met vandaag, en kies de stand op de einddatum. Overlap met een eerdere import mag. Een nieuwe beginstand is niet nodig.</p>
        <p className="muted">Is dit je eerste import, heb je meer perioden of een andere combinatie? Gebruik dan <Link href="/?importeren=">CSV importeren</Link>.</p>
        {bestanden.filter(b => !controle?.bestanden.some(x => x.naam === b.naam)).map(b => <p key={b.naam} role="status">{b.naam} · {fout ? "niet gecontroleerd" : "bestand lezen…"}</p>)}
        {onbekend.map(b => <div key={b.naam} role="alert" className={styles.bestand}><div><b>{b.naam}</b><Let soort="fout">{b.fout} Haal het weg om verder te gaan.</Let></div><Weg naam={b.naam} haalWeg={haalWeg}/></div>)}
      </section>
      <div className={styles.brokerkaarten}>{verwacht.map(({ broker: b, bestanden: soorten }) => <Brokerkaart key={b} broker={b} soorten={soorten} status={gezien ? undefined : fout ? "Niet gecontroleerd" : "Controleren…"} rekeningen={rekeningen.filter(r => r.broker === b)} bestanden={controle?.bestanden.filter(x => x.broker === b && bestanden.some(y => y.naam === x.naam)) ?? []}
        groep={groep(b)} invoer={invoer[b]} {...{ actueel, haalWeg }} wijzig={deel => wijzig(b, deel)} kiesRekening={r => kiesRekening(b, r)}/>)}</div>
    </div></div>;
  } else {
    const delen = (g: Groep) => ({ BROKER: g.broker, ...keuzes[g.broker].kies, kiesNotering, voorstel: g.controle!.voorstel!, actueel, rekening: g.controle!.rekening });
    const open = transacties && controle.groepen.find(g => g.broker === transacties.broker);
    inhoud = open ? <Transacties key={open.broker} {...delen(open)} begin={transacties.key} terug={() => zetTransacties(undefined)}/>
      : <div className={styles.een}>
        {controle.groepen.map(g => <Aandelen key={g.broker} bijwerken {...delen(g)} open={key => zetTransacties({ broker: g.broker, key })}/>)}
        <div><section className={`card ${styles.vak}`}><h2>Klopt dit?</h2>
          {controle.groepen.map(g => <p key={g.broker}><b>{naam(g.broker, g.rekening)}</b> · {korteDag(g.van)} tot en met {korteDag(g.tot)} · {g.controle!.voorstel!.status.tekst}</p>)}
          {controle.groepen.some(g => g.controle!.voorstel!.regels.some(r => r.blijft_open)) && <Let>Er blijven regels open. Zij tellen nog niet mee. Je ziet ze na de import bij Mijn aandelen terug tot ze zijn opgehelderd.</Let>}
          {!controle.wijzigt && <Let soort="info">Er zijn geen wijzigingen. Er wordt niets opnieuw geboekt.</Let>}
          {controle.wijzigt && <><h3>Dit wordt opgeslagen</h3>{controle.groepen.map(g => <Opslaguitleg key={g.broker} kop={naam(g.broker, g.rekening)} voorstel={g.controle!.voorstel!}/>)}</>}
          {controle.wijzigt && nodig.map(a => <label key={a.id} className={styles.vink}><input type="checkbox" checked={gegeven.includes(a.id)} disabled={bezig || !actueel}
            onChange={e => zetAkkoord({ bij: controle.kenmerk, soorten: e.target.checked ? [...gegeven, a.id] : gegeven.filter(s => s !== a.id) })}/><span><b>{a.broker}</b> · {a.tekst}</span></label>)}
        </section></div>
      </div>;
  }

  return <section className={styles.import} aria-busy={!actueel}>
    <div className={styles.kop}>
      <div><h1 ref={kop} tabIndex={-1}>Portefeuille bijwerken</h1><p className="muted">{voorstelInBeeld ? controle.groepen.map(g => naam(g.broker, g.rekening)).join(" en ") : "Mijn aandelen"}</p></div>
      <ol className={styles.stappen} aria-label="Voortgang">{["Bestanden", "Controleren en bevestigen"].map((n, i) => {
        const nu = voorstelInBeeld ? 1 : 0;
        return <li key={n} aria-current={i === nu ? "step" : undefined} className={i < nu ? styles.af : undefined}><i aria-hidden="true">{i < nu ? "✓" : i + 1}</i>{n}{i < nu && <span className="visually-hidden"> gedaan</span>}</li>;
      })}</ol>
    </div>
    {melding && <Melding soort={melding.soort} kop={melding.kop}>{melding.tekst}</Melding>}
    {fout && <Melding soort="fout" kop="Controleren lukt niet." knop={<button type="button" onClick={() => { zetAntwoord({}); zetRonde(n => n + 1); }}>Opnieuw proberen</button>}>{fout}</Melding>}
    {inhoud}
    {rekeningen && <div className={`card ${styles.balk}`}>
      {!voorstelInBeeld ? <button type="button" onClick={sluit}>Annuleren</button>
        : <button type="button" disabled={bezig} onClick={() => transacties ? zetTransacties(undefined) : zetStap(1)}><span aria-hidden="true">‹</span> {transacties ? "Voorstel" : "Bestanden"}</button>}
      <p role="status"><strong>{bestanden.length > 0 && !actueel ? "Controleren…" : aantalVan(bestanden.length, "bestand", "bestanden")}</strong>
        <small>{voorstelInBeeld && !controle.wijzigt ? "Er is niets om op te slaan." : "Er is nog niets opgeslagen."}</small></p>
      {!voorstelInBeeld ? <button type="button" className="btn-primary" disabled={!actueel || !controle?.klaar} onClick={() => { meld(undefined); zetStap(2); }}>Voorstel bekijken <span aria-hidden="true">›</span></button>
        : transacties ? null
        : controle.wijzigt ? <button type="button" className="btn-primary" disabled={bezig || !actueel || zoekt || nodig.some(a => !gegeven.includes(a.id))} onClick={bevestig}>{bezig ? "Opslaan…" : zoekt ? "Kandidaten zoeken…" : "Alles bevestigen"}</button>
        : <button type="button" className="btn-primary" onClick={sluit}>Mijn aandelen</button>}
    </div>}
    {voorstelInBeeld && <p className={styles.annuleer}><button type="button" className={styles.link} disabled={bezig} onClick={sluit}>Bijwerken annuleren</button></p>}
  </section>;
}

const Weg = ({ naam, haalWeg }: { naam: string; haalWeg: (naam: string) => void }) => <button type="button" className={styles.kruis} aria-label={`${naam} weghalen`} onClick={() => haalWeg(naam)}>×</button>;

/** De verwachte bestanden van één broker met wat er is ontvangen, en daaronder de rekening, de periode en de ene bevestiging voor de groep. */
function Brokerkaart({ broker, soorten, status: nogNiet, rekeningen, bestanden, groep: g, invoer, actueel, wijzig, kiesRekening, haalWeg }: {
  broker: Broker; soorten: Verwacht["bestanden"]; /** Zolang de huidige selectie niet is gecontroleerd. */ status?: string; rekeningen: Posities["rekeningen"]; bestanden: Bestand[]; groep?: Groep; invoer: Invoer; actueel: boolean; wijzig: (deel: Invoer) => void; kiesRekening: (id?: number) => void; haalWeg: (naam: string) => void;
}) {
  const mee = bestanden.length > 0 && !!g, rekeningnaam = rekeningen.find(r => r.id === g?.rekening)?.naam;
  return <section className={`card ${styles.vak}`} aria-label={broker}>
    <h2>{broker}</h2>
    {soorten.map(({ soort, status }) => {
      const { naam, bij, wat } = UITLEG[broker][soort]!, deze = bestanden.filter(b => b.soort === soort);
      const [merk, teken, tekst] = nogNiet ? ["geld", "–", nogNiet] : MERK[status];
      return <div key={soort} className={styles.verwacht}>
        <div className={styles.tussen}><b>{naam}{bij && <small>{bij}</small>}</b><span className={`${styles.merk} ${styles[merk]}`}><i aria-hidden="true">{teken}</i>{tekst}</span></div>
        <small>{wat}</small>
        {deze.map(b => <div key={b.naam} className={styles.bestand}><div><b>{b.naam}</b>
          <small>{soort === "portefeuille" ? aantalVan(b.regels, "regel", "regels") : !b.regels ? "Dit bestand bevat geen boekingen" : !b.van || !b.tot ? "Geen boekingsdatums gevonden" : b.van === b.tot ? `Boekingen van ${korteDag(b.van)}` : `Boekingen van ${korteDag(b.van)} tot en met ${korteDag(b.tot)}`}</small>
          {g?.controle?.bestanden.find(x => x.naam === b.naam)?.elders.map(e => <Let key={e.rekening}>Op {broker} · {e.rekening} {e.aantal === 1 ? "staat al 1" : `staan al ${e.aantal}`} van de {aantalVan(b.regels, "regel", "regels")} uit dit bestand. Controleer welke rekening klopt.</Let>)}
        </div><Weg naam={b.naam} haalWeg={haalWeg}/></div>)}
      </div>;
    })}
    {mee && <>
      {rekeningen.length > 0 && <label>Rekening<select value={invoer.rekening ?? g.rekening ?? ""} onChange={e => kiesRekening(Number(e.target.value) || undefined)}>
        {rekeningen.length > 1 && <option value="">Kies een rekening</option>}
        {rekeningen.map(r => <option key={r.id} value={r.id}>{broker} · {r.naam}</option>)}
      </select></label>}
      <div className={styles.periode}>
        <label>Export van<input type="date" value={invoer.van ?? g.van} onChange={e => wijzig({ van: e.target.value || undefined })}/></label>
        <label>tot en met<input type="date" value={invoer.tot ?? g.tot} onChange={e => wijzig({ tot: e.target.value || undefined })}/></label></div>
      {g.aanname && <Let soort="info"><b>Deze periode is een aanname.</b> De exports noemen hun periode niet en de boekingen bewijzen haar niet. Vergelijk haar met de periode die je bij {broker} koos en corrigeer haar zo nodig.</Let>}
      {g.stand && (g.stand.in_bestand ? <p>Stand aan het einde van {korteDag(g.stand.datum)}, volgens het portefeuilleoverzicht.</p> : <>
        <div className={styles.periode}><label>Stand aan het einde van<input type="date" value={invoer.standdag ?? g.stand.datum} onChange={e => wijzig({ standdag: e.target.value || undefined })}/></label></div>
        {g.stand.aanname && <small>Het portefeuilleoverzicht noemt geen dag. AIMM stelt de einddatum van je export voor.</small>}</>)}
      {!g.stand && <Let soort="info">Zonder portefeuilleoverzicht wordt de eindstand niet getoetst.</Let>}
      {[...g.vragen, ...g.controle?.tegenspraak ?? []].map(t => <div key={t} role="alert"><Let>{t}</Let></div>)}
      {!g.vragen.length && rekeningnaam && <label className={`${styles.vink} ${styles.groepsvink}`}><input type="checkbox" disabled={!actueel} checked={invoer.bevestigd === g.kenmerk} onChange={e => wijzig({ bevestigd: e.target.checked ? g.kenmerk : undefined })}/>
        <span><b>Deze {g.bestanden.length} bestanden horen bij {broker} · {rekeningnaam}.</b> {g.bestanden.join(", ")}. De exports lopen van {korteDag(g.van)} tot en met {korteDag(g.tot)}.{g.stand && ` De stand is die aan het einde van ${korteDag(g.stand.datum)}.`}</span></label>}
    </>}
  </section>;
}
