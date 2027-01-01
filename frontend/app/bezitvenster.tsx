import { useEffect, useId, useRef, useState, type ReactNode } from "react";
import venster from "./aandelen.module.css";
import { aantalTekst, geldTekst, isNul, korteDag, standTekst, stuks, type Positie } from "./bezit";
import styles from "./bezit.module.css";
import { beginInvoer, Boekingvelden, Gevolgen, isGeld, Perioden, rekeningnaam, SOORTNAAM, uitInvoer, useToets, Voorgeschiedenistekst,
  type Bezit, type Boeking, type Invoer, type Isinwissel, type Wijziging } from "./boekingformulier";
import { Melding } from "./melding";
import { adres } from "./aandeel";
import type { Aandeel } from "./overzicht";
import { haal } from "./toegang";
import { MIN } from "./verdienkracht/notatie";
import { vensterOvergenomen, voorHerladen } from "./versie";
import { naarVeld } from "./waardering/model";

type Stap = { soort: "transacties" | "stoppen" } | { soort: "boeken"; /** De boeking die wijzigt. */ id?: number; deel?: Partial<Invoer> } | { soort: "weghalen"; id: number };
/** Waar het venster begint, en na een nieuwe versie van AIMM ook wat er al was ingevuld. */
export type Bezitconcept = { bezitVan: Aandeel; stap: Stap; /** Het aandeel is net toegevoegd om een positie vast te leggen. */ direct?: boolean; invoer?: Invoer };

/** De transacties van één aandeel. De server bewaart en Analyse beslist wat geldig is; dit venster toont dat. */
export function Bezitvenster({ begin, lijsten, klaar, sluit, herzie }: {
  begin: Bezitconcept; /** De namen van de lijsten waarop het aandeel staat. */ lijsten: string; /** Verwerkt de nieuwe stand in het overzicht. */ klaar: (nieuw?: Positie) => void; sluit: () => void; /** Open de import waarin het aandeel bij bronregels van deze rekening te herzien is. */ herzie: (rekening: number) => void;
}) {
  const { bezitVan: aandeel, direct } = begin;
  const id = useId(), dialoog = useRef<HTMLDialogElement>(null);
  const [bezit, zetBezit] = useState<Bezit>();
  const [stap, zetStap] = useState(begin.stap);
  const [invoer, zetInvoer] = useState(begin.invoer);
  const [bezig, zetBezig] = useState(false);
  const [laadfout, zetLaadfout] = useState(false);
  const [melding, meld] = useState<{ soort: "fout" | "info"; kop: string; tekst: string }>();
  /** Een wijziging zonder antwoord: of zij in de herlezen registratie staat, en wat er dan volgt. */
  const onbevestigd = useRef<{ bewaard: (nu: Bezit) => boolean; daarna: () => void }>(undefined);

  async function lees() {
    zetLaadfout(false);
    try {
      const antwoord = await haal(`/api/v1/aandelen/${aandeel.id}/bezit`);
      if (!antwoord.ok) throw new Error();
      const nieuw: Bezit = await antwoord.json();
      zetBezit(nieuw);
      klaar(nieuw);
      if (onbevestigd.current !== undefined) {
        const { bewaard, daarna } = onbevestigd.current;
        if (bewaard(nieuw)) daarna();
        else meld({ soort: "fout", kop: "Niet opgeslagen.", tekst: "AIMM gaf geen antwoord en er is niets gewijzigd. Probeer het opnieuw." });
        onbevestigd.current = undefined;
      }
      return nieuw;
    } catch {
      zetBezit(undefined);
      zetLaadfout(true);
      klaar();
    }
  }

  useEffect(() => {
    dialoog.current!.showModal();
    lees();
    const open = dialoog.current!;
    return () => open.close();
  }, []);
  useEffect(() => {
    dialoog.current!.scrollTop = 0;
    dialoog.current!.querySelector<HTMLElement>("select:not(:disabled), input:not(:disabled), button")?.focus({ preventScroll: true });
  }, [stap, !bezit]);
  useEffect(() => {
    const bewaar = (event: Event) => { (event as CustomEvent).detail.venster = { bezitVan: aandeel, stap, direct, invoer } satisfies Bezitconcept; };
    window.addEventListener(voorHerladen, bewaar);
    vensterOvergenomen();
    return () => window.removeEventListener(voorHerladen, bewaar);
  }, [aandeel, stap, direct, invoer]);

  function ga(naar: Stap) {
    meld(undefined);
    zetInvoer(undefined);
    zetStap(naar);
  }
  function dicht() {
    // Zelf sluiten vóór het venster verdwijnt: anders krijgt de knop die het opende de focus niet terug.
    dialoog.current?.close();
    sluit();
  }

  /** Eén wijziging. Een weigering staat vast; zonder antwoord beslist de herlezen registratie of zij is `bewaard`. */
  async function bewaar(method: "POST" | "PUT", pad: string, body: object | undefined, bewaard: (nu: Bezit) => boolean, daarna: () => void, zonderAntwoord = daarna) {
    zetBezig(true);
    meld(undefined);
    let antwoord: Response | undefined, inhoud;
    try {
      antwoord = await haal(`/api/v1/aandelen/${aandeel.id}/${pad}`, { method, ...body && { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } });
      inhoud = await antwoord.json();
    } catch { /* zonder bruikbaar antwoord blijft `inhoud` leeg */ }
    if (antwoord?.ok && inhoud) {
      zetBezit(inhoud);
      klaar(inhoud);
      daarna();
    } else if (antwoord && antwoord.status >= 400 && antwoord.status < 500) {
      meld({ soort: "fout", kop: "Niet opgeslagen.", tekst: typeof inhoud?.detail === "string" ? inhoud.detail : "Controleer je invoer en probeer het opnieuw." });
      // Elders gewijzigd: de gevolgen worden opnieuw berekend op de boekingen van nu.
      if (antwoord.status === 409) await lees();
    } else {
      onbevestigd.current = { bewaard, daarna: zonderAntwoord };
      await lees();
    }
    zetBezig(false);
  }

  const boek = (w: Wijziging) => bewaar("POST", "bezit", { versie: bezit!.versie, ...w }, nu => nu.versie !== bezit!.versie, () => ga({ soort: "transacties" }), () => {
    ga({ soort: "transacties" });
    // Een andere versie kan ook van elders komen.
    meld({ soort: "info", kop: "Je boekingen zijn gewijzigd.", tekst: "AIMM gaf geen antwoord op je wijziging. Controleer hieronder of zij erbij staat." });
  });

  const bestaand = stap.soort === "boeken" || stap.soort === "weghalen" ? bezit?.boekingen.find(b => b.id === stap.id) : undefined;
  const verdwenen = !!bezit && (stap.soort === "boeken" || stap.soort === "weghalen") && stap.id !== undefined && !bestaand;
  const terug = () => bezit?.geboekt || stap.soort !== "boeken" ? ga({ soort: "transacties" }) : dicht();
  const kop = (titel: string) => <h2 id={`${id}-titel`}>{titel}<small className={styles.onder}>{aandeel.naam} · {aandeel.code}</small></h2>;
  const naam = (r: number | null) => rekeningnaam(bezit!, r);

  let inhoud: ReactNode;
  if (!bezit || verdwenen) inhoud = <>
    {kop("Transacties")}
    {laadfout ? <Melding soort="fout" kop="Je transacties zijn niet geladen." knop={<button type="button" onClick={lees}>Opnieuw proberen</button>}>
      {onbevestigd.current === undefined ? "Er is niets gewijzigd." : "AIMM gaf geen antwoord op je wijziging. Of zij is bewaard, blijkt na opnieuw lezen."}</Melding>
      : verdwenen ? <p>Deze boeking bestaat niet meer.</p> : <p role="status" className="muted">Transacties laden…</p>}
    <div className={venster.acties}><button type="button" disabled={bezig} onClick={verdwenen ? () => ga({ soort: "transacties" }) : dicht}>{verdwenen ? "Naar transacties" : "Sluiten"}</button></div>
  </>;
  else if (stap.soort === "boeken") {
    // Een aandeel dat al werd gevolgd, blijft dat standaard; wie begint met een positie, kiest dat zelf.
    const i = invoer ?? beginInvoer(bezit, aandeel, !direct && bezit.volgen, bestaand, stap.deel);
    inhoud = <Boeken {...{ aandeel, bezit, bestaand, bezig, terug }} kop={kop(bestaand ? "Boeking wijzigen" : bezit.geboekt ? "Nieuwe transactie" : "Positie invoeren")} invoer={i}
      zet={deel => zetInvoer({ ...i, ...deel })} bewaar={boek}
      weghalen={() => bestaand && ga({ soort: "weghalen", id: bestaand.id })}/>;
  } else if (stap.soort === "weghalen") {
    const vervangt = bezit.voorgeschiedenis.some(v => v.beginpositie === bestaand!.id);
    inhoud = <Weghalen {...{ aandeel, bezit, bezig, terug }} kop={kop(vervangt ? "Beginpositie vervangen?" : "Boeking verwijderen?")} boeking={bestaand!} vervangt={vervangt} bewaar={boek}/>;
  } else if (stap.soort === "stoppen") inhoud = <>
    {kop("Stoppen met volgen?")}
    <p>{aandeel.naam} verdwijnt van al je lijsten en uit het standaardoverzicht. Alle boekingen blijven bewaard bij Eerder in portefeuille.</p>
    <div className={venster.acties}><button type="button" disabled={bezig} onClick={dicht}>Annuleren</button>
      <button type="button" className="btn-danger" disabled={bezig} onClick={() => bewaar("POST", "stoppen", undefined, nu => !nu.volgen && !nu.op_lijst, dicht)}>Stoppen met volgen</button></div>
  </>;
  else inhoud = <>
    <div className={styles.kop}>
      <div><h2 id={`${id}-titel`}>{aandeel.naam} <span>· {aandeel.code}</span></h2><p className="muted">{lijsten}</p></div>
      <button type="button" className={styles.sluit} aria-label="Sluiten" onClick={dicht}>×</button>
    </div>
    {melding && <Melding soort={melding.soort} kop={melding.kop}>{melding.tekst}</Melding>}
    <Samenvatting bezit={bezit}/>
    {[...bezit.voorgangers, ...bezit.opvolgers].map(w => <Wissel key={w.rekening + w.van} w={w} opvolger={bezit.opvolgers.includes(w)}/>)}
    <div className={styles.kop}>
      <div><h3>Transacties</h3><p className="muted">{!bezit.boekingen.some(uitImport) && "Handmatig · "}{bezit.geboekt} {bezit.geboekt === 1 ? "boeking" : "boekingen"}</p></div>
      <button type="button" className="btn-primary" onClick={() => ga({ soort: "boeken" })}>{bezit.geboekt ? "+ Transactie" : "Positie invoeren"}</button>
    </div>
    {bezit.voorgeschiedenis.map(v => <div key={v.rekening} className={styles.gevolgen}>
      <p><Voorgeschiedenistekst v={v} naam={naam(v.rekening)}/></p>
      {v.sluit_aan && <button type="button" onClick={() => ga({ soort: "weghalen", id: v.beginpositie })}>Beginpositie vervangen</button>}
    </div>)}
    {bezit.boekingen.length ? <ul className={styles.boekingen}>
      <li className={styles.koppen} aria-hidden="true"><span>Datum</span><span>Boeking</span><span>Mutatie</span><span>Stand na</span><span/></li>
      {bezit.boekingen.map(b => <Regel key={b.id} b={b} naam={naam} herzie={rekening => { dicht(); herzie(rekening); }} wijzig={() => ga({ soort: "boeken", id: b.id })}
        aanvullen={() => ga({ soort: "boeken", deel: { soort: "koop", datum: b.datum!, rekening: String(b.rekening) } })}/>)}
    </ul> : <p className="muted">Begin met je eerste aankoop, of voer het aantal op een peildag in. Bij een beginpositie mag de aankoopprijs onbekend zijn.</p>}
    {bezit.geboekt > 0 && <label className={styles.vink}><input type="checkbox" checked={bezit.volgen} disabled={bezig}
      onChange={({ target: { checked: volgen } }) => bewaar("PUT", "volgen", { volgen }, nu => nu.volgen === volgen, () => {})}/><span>Blijven volgen na de laatste verkoop</span></label>}
  </>;

  return <dialog ref={dialoog} aria-labelledby={`${id}-titel`} className={`${venster.venster} ${stap.soort === "transacties" ? styles.ruim : ""}`} onCancel={event => {
    event.preventDefault();
    if (!bezig) dicht();
  }}>
    {inhoud}
    {melding && bezit && stap.soort !== "transacties" && <Melding soort={melding.soort} kop={melding.kop}>{melding.tekst}</Melding>}
  </dialog>;
}

type Formulier = { aandeel: Aandeel; bezit: Bezit; bezig: boolean; kop: ReactNode; terug: () => void; bewaar: (w: Wijziging) => void };

function Boeken({ aandeel, bezit, bestaand, invoer, zet, bezig, kop, terug, bewaar, weghalen }: Formulier & {
  bestaand?: Boeking; invoer: Invoer; zet: (deel: Partial<Invoer>) => void; weghalen: () => void;
}) {
  const wijziging = uitInvoer(invoer, !bezit.geboekt, bestaand?.id), toets = useToets(aandeel.id, bezit.versie, wijziging);
  return <form className={styles.formulier} onSubmit={event => {
    event.preventDefault();
    if (toets.past && !bezig && typeof wijziging !== "string") bewaar(wijziging);
  }}>
    {kop}
    <Boekingvelden {...{ bezit, invoer, zet, bestaand, bezig }} notering={aandeel}/>
    <Gevolgen {...{ wijziging, toets }}/>
    {bestaand && <div><button type="button" className={`${styles.link} ${styles.weg}`} disabled={bezig} onClick={weghalen}>Boeking verwijderen</button></div>}
    <div className={venster.acties}><button type="button" disabled={bezig} onClick={terug}>Annuleren</button>
      <button className="btn-primary" disabled={bezig || !toets.past}>Opslaan</button></div>
  </form>;
}

function Weghalen({ aandeel, bezit, boeking, vervangt, bezig, kop, terug, bewaar }: Formulier & { boeking: Boeking; /** Boekingen van vóór de beginpositie nemen het over. */ vervangt: boolean }) {
  const wijziging = { vervangt: boeking.id }, toets = useToets(aandeel.id, bezit.versie, wijziging);
  return <>
    {kop}
    <p>{soortnaam(boeking)} · {boeking.datum ? korteDag(boeking.datum) : "zonder datum"}{boeking.stuks && ` · ${stuks(boeking.stuks)}`}
      {boeking.bedrag && isGeld(boeking.soort) && ` · ${bedrag(boeking)}`}{boeking.rekening && ` · ${rekeningnaam(bezit, boeking.rekening)}`}</p>
    {uitImport(boeking) && <p className="muted">Deze boeking komt uit een export. Bij een volgende import blijft zij weg, tenzij je haar daar opnieuw opneemt.</p>}
    <Gevolgen {...{ wijziging, toets }}/>
    <div className={venster.acties}><button type="button" disabled={bezig} onClick={terug}>Annuleren</button>
      <button type="button" className={vervangt ? "btn-primary" : "btn-danger"} disabled={bezig || !toets.past} onClick={() => bewaar(wijziging)}>{vervangt ? "Beginpositie vervangen" : "Verwijderen"}</button></div>
  </>;
}

const bedrag = (b: Boeking) => geldTekst(b.bedrag!, b.valuta);
const soortnaam = (b: Boeking) => (b.soort ? SOORTNAAM[b.soort] : "Boeking") + (isGeld(b.soort) && b.bedrag?.startsWith("-") ? " · tegenboeking" : "");
const uitImport = (b: Boeking) => b.bronnen.some(bron => bron.aangemaakt);

/** Waar een boeking vandaan komt. Een gekoppelde eigen boeking houdt ook haar eigen herkomst. */
function Herkomst({ b }: { b: Boeking }) {
  if (!b.bronnen.length) return null;
  return <>{!uitImport(b) && <small>Handmatig</small>}
    {b.bronnen.map(bron => <small key={bron.bestand + bron.vindplaats + bron.detail}>{bron.broker} · CSV · {bron.rekening} · {bron.overzicht} · {bron.bestand}, {bron.vindplaats}{bron.detail && ` · ${bron.detail}`}
      {bron.verschil && <span className={styles.onzeker}> {bron.verschil}</span>}</small>)}</>;
}

function Samenvatting({ bezit: { status, totaal, bekend, brokers, rekeningen, te_kiezen_brokers, perioden, redenen } }: { bezit: Bezit }) {
  const perBroker = te_kiezen_brokers.map(broker => [broker, rekeningen.filter(r => r.broker === broker)] as const).filter(([, r]) => r.length);
  const samen = (broker: string) => { const { aantal: totaal, bekend } = brokers.find(b => b.broker === broker)!; return { totaal, bekend }; };
  return <section className={styles.samenvatting} aria-label="Positie">
    <p className="muted">{status === "gesloten" ? "Eerder in portefeuille" : "Gezamenlijke positie"}</p>
    <strong className={styles.totaal}>{status === "geen" ? "Geen registratie" : totaal ? stuks(totaal) : "Onbekend"}</strong>
    {!totaal && <>
      {!isNul(bekend) && <p>Zeker: {stuks(bekend)}.</p>}
      {redenen.map(r => <p key={r} className={styles.onzeker}>{r}</p>)}
    </>}
    {totaal && !isNul(totaal) && <div className={styles.balk} aria-hidden="true">{brokers.filter(b => !isNul(b.bekend)).map(({ broker, bekend }) => <span key={broker} data-broker={te_kiezen_brokers.indexOf(broker)} style={{ flexGrow: Number(bekend.waarde) }}/>)}</div>}
    {rekeningen.length > 0 && <ul>{perBroker.flatMap(([broker, r]) => [r.length > 1 && <li key={broker} data-broker={te_kiezen_brokers.indexOf(broker)}><strong>{broker} samen</strong>
        <strong>{standTekst(samen(broker))}</strong></li>, ...r.map(({ id, naam, aantal, bekend_vanaf, laatst_bevestigd }) => <li key={id} data-broker={te_kiezen_brokers.indexOf(broker)}>
      <strong>{broker}</strong><small>{naam}{bekend_vanaf && ` · bekend vanaf ${korteDag(bekend_vanaf)}`}{laatst_bevestigd && ` · laatst bevestigd ${aantalTekst(laatst_bevestigd)} st.`}</small><strong>{aantal ? `${aantalTekst(aantal)} st.` : "Onbekend"}</strong></li>)])}</ul>}
    <Perioden perioden={perioden}/>
  </section>;
}

/** Een ISIN-wissel: waar het bezit vandaan komt of naartoe ging, met de bron en de weg naar het andere aandeel. */
function Wissel({ w, opvolger }: { w: Isinwissel; /** Het bezit ging naar het andere aandeel. */ opvolger: boolean }) {
  const a = w.aandeel;
  return <section className={styles.wissel} aria-label={`ISIN-wissel op ${korteDag(w.datum)}`}>
    <strong>ISIN-wissel op {korteDag(w.datum)}</strong>
    <p>Oud {w.van} → nieuw {w.naar}. {opvolger ? "Het bezit van deze rekening staat sindsdien bij de opvolger." : "Je bezit liep door."}</p>
    {a && <p>{opvolger ? "Opvolger" : "Eerdere analyse"}: <a href={adres("verdienkracht", a.id)}>{a.naam} · {a.code}</a>{a.besluit && <> · <a href={adres("beslissing", a.id)}>Beslissing</a></>}{a.lijsten.length > 0 && ` · op ${a.lijsten.join(", ")}`}</p>}
    <small>{w.rekening} · {w.regels.map(r => `${r.bestand}, ${r.vindplaats}`).join(" en ")} · <a href={w.bron} target="_blank" rel="noopener noreferrer">Beursbericht van Eurex openen</a></small>
  </section>;
}

function Regel({ b, naam, wijzig, aanvullen, herzie }: { b: Boeking; naam: (r: number | null) => string; herzie: (rekening: number) => void; wijzig: () => void; aanvullen: () => void }) {
  const geld = isGeld(b.soort), soort = soortnaam(b), datum = b.datum ? korteDag(b.datum) : "Zonder datum";
  const mutatie = b.wijzigt[0]?.mutatie, te_herzien = b.bronnen.find(bron => bron.te_herzien)?.te_herzien;
  return <li>
    <span className={styles.datum}>{datum}</span>
    <div className={styles.boeking}><strong>{soort}</strong>
      <small>{b.soort === "splitsing" ? "Alle rekeningen" : naam(b.rekening)}</small>
      {b.soort === "overboeking" && <small>Naar {naam(b.naar)}</small>}
      {b.gebrek ? <small className={styles.onzeker}>{b.gebrek}</small>
        : b.soort === "splitsing" ? <small>{naarVeld(b.aantal)} nieuw voor {naarVeld(b.deler)} oud</small>
        : b.soort === "beginpositie" ? <small>Aantal aan het einde van de dag</small>
        : (b.soort === "koop" || b.soort === "verkoop") && <small>{aantalTekst(b.stuks!)} × {bedrag(b)} · {b.code}</small>}
      <Herkomst b={b}/>
      {te_herzien && <button type="button" className={styles.link} onClick={() => herzie(te_herzien)}>Ander aandeel kiezen</button>}
      {b.in_beginpositie.map(r => <small key={r} className={styles.onzeker}>Zit al in de beginpositie van {naam(r)}</small>)}
      {b.soort === "beginpositie" && b.datum && <button type="button" className={styles.link} onClick={aanvullen}>Voorgeschiedenis aanvullen</button>}
    </div>
    <div className={styles.mutatie}>
      <strong>{geld ? b.bedrag && bedrag(b) : b.soort === "overboeking" ? b.stuks && `${aantalTekst(b.stuks)} st.` : b.soort === "splitsing" ? "" : b.soort === "beginpositie" ? b.stuks && aantalTekst(b.stuks)
        : mutatie ? `${mutatie.teken.replace("-", MIN)}${aantalTekst(mutatie)}` : "Telt niet mee"}</strong>
      {b.wijzigt.map(w => <small key={w.rekening}>{w.stand ? aantalTekst(w.stand) : "onbekend"} bij {naam(w.rekening).split(" · ")[0]}</small>)}
    </div>
    <div className={styles.stand}><i>Stand daarna </i><strong>{b.totaal ? `${aantalTekst(b.totaal)} st.` : "Onbekend"}</strong>
      {!b.totaal && !isNul(b.bekend) && <small>{aantalTekst(b.bekend)} st. zeker</small>}</div>
    <button type="button" className={styles.link} onClick={wijzig}>Wijzigen<span className="visually-hidden"> van {soort.toLowerCase()} op {datum}</span></button>
  </li>;
}
