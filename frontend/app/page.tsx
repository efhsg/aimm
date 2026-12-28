"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import { Aandeelpagina, adres } from "./aandeel";
import { Aandeelmenu } from "./aandeelmenu";
import { Aandeelvlak, koersdatum, NIEUWER, standVan, Toelichting, Voetregel, zelfdeLijst, type Standen } from "./aandelenstand";
import styles from "./aandelen.module.css";
import { Melding } from "./melding";
import { Vergelijking } from "./vergelijking";
import { update, vensterOvergenomen, voorHerladen } from "./versie";
import { haal } from "./toegang";
import { ophaaldatum } from "./verdienkracht/notatie";

type Notering = { naam: string; isin: string; ticker: string; beurs: string; valuta: string };
/** De GICS-indeling van de onderneming. Zonder sector zegt `stand` waarom, met de `reden` van de server. */
type Indeling = {
  sector: string | null; industrie: string | null; opgehaald_op: string | null;
  stand: "bekend" | "nieuw" | "bezig" | "mislukt" | "onbekend"; reden: string | null; opmerking: string | null;
};
type Aandeel = Notering & { id: number; code: string; beursnaam: string | null; indeling: Indeling };
type Optie = { notering: Notering; beursnaam: string | null; bewijs: string | null; primair: boolean; ontbreekt: string[] };
type Beurskeuze = { code: string; naam: string };
type Groep = { naam: string; isin: string; opties: Optie[]; uitleg: string | null };
type Actie = { soort: "toevoegen" } | { soort: "wijzigen" | "verwijderen"; aandeel: Aandeel };

type Concept = {
  actie: Actie;
  tekst: string;
  beurs: string;
  groepen: Groep[];
  index: number;
  filter?: Beurskeuze;
};

type Uitkomst = { soort: "fout" | "info"; kop: string; tekst?: string };

const pad = "/api/v1/aandelen";
const landen = new Intl.DisplayNames("nl", { type: "region", fallback: "none" });

/** Het land uit de eerste twee letters van de ISIN. */
function land(isin: string) {
  return /^[A-Z]{2}/.test(isin) ? landen.of(isin.slice(0, 2)) : undefined;
}

/** De beursnaam met de broncode erachter, tenzij die hetzelfde zegt; zonder bekende naam alleen de code. */
function Beurs({ naam, code }: { naam: string | null; code: string }) {
  if (!naam || naam.toUpperCase() === code) return <>{naam ?? code}</>;
  return <>{naam} <small className={`muted ${styles.code}`}>{code}</small></>;
}

const vergelijkNaam = new Intl.Collator("nl").compare;

/** De aandelen per sector op alfabet, daarbinnen op naam. Zonder sector staan ze onderaan. */
function perSector(lijst: Aandeel[]) {
  const groepen = new Map<string | null, Aandeel[]>();
  for (const a of lijst.toSorted((a, b) => vergelijkNaam(a.naam, b.naam))) groepen.set(a.indeling.sector, [...groepen.get(a.indeling.sector) ?? [], a]);
  return [...groepen].sort(([a], [b]) => a === null ? 1 : b === null ? -1 : vergelijkNaam(a, b));
}

const WAAROM = { nieuw: "Nog niet opgevraagd.", bezig: "Bezig met ophalen.", mislukt: "Ophalen mislukt.", onbekend: "", bekend: "" };

/** De industrie, en zonder sector waarom die ontbreekt. */
function Industrie({ indeling }: { indeling: Indeling }) {
  return <>
    <dt>Industrie</dt><dd>{indeling.industrie ?? (indeling.sector ? "EODHD noemt geen industrie." : "Ontbreekt")}</dd>
    {!indeling.sector && <><dt>Sector</dt><dd className={styles.regels}>Ontbreekt. {WAAROM[indeling.stand]} {indeling.reden}</dd></>}
  </>;
}

/** Per aandeel de indeling met haar ophaaldatum en de koersdatum. */
function Herkomst({ aandelen, standen, mislukt }: { aandelen: Aandeel[]; standen?: Standen; mislukt: boolean }) {
  return <details className={styles.herkomst}>
    <summary>Indeling: GICS via EODHD · Herkomst per aandeel</summary>
    <p>De namen zijn die van de bron. Dezelfde industrie betekent nog niet dat twee ondernemingen vergelijkbaar zijn.</p>
    <table className="table">
      <thead><tr><th>Aandeel</th><th>Sector (GicSector)</th><th>Industrie (GicIndustry)</th><th>Indeling opgehaald op</th><th>Koersdatum</th></tr></thead>
      <tbody>{aandelen.map(a => <tr key={a.id}>
        <th scope="row">{a.naam}</th>
        <td data-label="Sector">{a.indeling.sector ?? "Ontbreekt"}</td>
        <td data-label="Industrie">{a.indeling.industrie ?? "Ontbreekt"}</td>
        <td data-label="Indeling opgehaald op">{a.indeling.opgehaald_op ? ophaaldatum(a.indeling.opgehaald_op) : "Ontbreekt"}
          {a.indeling.opmerking && <><br/>{NIEUWER} {a.indeling.opmerking}</>}</td>
        <td data-label="Koersdatum">{koersdatum(standVan(standen, a), mislukt)}</td>
      </tr>)}</tbody>
    </table>
  </details>;
}

async function vraag(url: string, init?: RequestInit) {
  const antwoord = await haal(url, init);
  if (!antwoord.ok) throw new Error();
  if (antwoord.status !== 204) return antwoord.json();
}

export default function Start() {
  return <Suspense><Aandelen/></Suspense>;
}

function Aandelen() {
  const adresdelen = useSearchParams()!; // Alleen buiten de map app is dit leeg.
  const tabblad = (["prijs", "beslissing"] as const).find(naam => adresdelen.has(naam)) ?? "verdienkracht";
  const selectie = adresdelen.get(tabblad);
  const router = useRouter();
  const [lijst, zetLijst] = useState<Aandeel[]>();
  const [standen, zetStanden] = useState<Standen>();
  const [standfout, zetStandfout] = useState(false);
  const [gelezen, zetGelezen] = useState(0);
  const [poging, zetPoging] = useState(0);
  const [laden, zetLaden] = useState(true);
  const [laadfout, zetLaadfout] = useState(false);
  const [bestaand, zetBestaand] = useState<Aandeel>();
  const [concept, zetConcept] = useState(update?.venster as Concept | undefined);
  const [actie, kies] = useState<Actie | undefined>(concept?.actie);
  const [beheren, zetBeheren] = useState(!!concept && concept.actie.soort !== "toevoegen");
  function sluit() {
    zetConcept(undefined);
    kies(undefined);
  }
  const toevoegen = useRef<HTMLButtonElement>(null);

  // Terug op de lijst kan een opvraag intussen een sector hebben opgeleverd. Tot het antwoord blijft de vorige lijst staan.
  const opLijst = selectie === null;
  const geladen = !!lijst;
  useEffect(() => {
    if (!opLijst && geladen) return;
    const controller = new AbortController();
    zetLaden(true);
    vraag(pad, { signal: controller.signal }).then((rijen) => {
      if (controller.signal.aborted) return;
      zetLijst(vorige => JSON.stringify(vorige) === JSON.stringify(rijen) ? vorige : rijen);
      zetLaadfout(false);
      zetGelezen(n => n + 1);
    }).catch(() => {
      if (!controller.signal.aborted) zetLaadfout(true);
    }).finally(() => {
      if (!controller.signal.aborted) zetLaden(false);
    });
    return () => controller.abort();
  }, [poging, opLijst]);

  // Zolang een opvraag loopt, volgt de lijst vanzelf.
  const wacht = opLijst && !!lijst?.some(a => a.indeling.stand === "bezig" || standVan(standen, a)?.kwaliteit?.status === "bezig");
  useEffect(() => {
    if (!wacht || laden) return;
    const timer = setTimeout(() => zetPoging(n => n + 1), 5000);
    return () => clearTimeout(timer);
  }, [wacht, laden]);

  // Bij het openen van de lijst vervalt wat eerder is gelezen: een besluit of koers kan intussen zijn gewijzigd.
  useEffect(() => zetStanden(undefined), [opLijst]);
  // Na elk antwoord met de lijst en na elke wijziging. Tijdens het lezen blijft staan wat bij dezelfde notering hoort.
  useEffect(() => {
    if (!lijst || !opLijst) return;
    const controller = new AbortController();
    vraag(`${pad}/standen`, { signal: controller.signal }).then((rijen: Standen) => {
      if (controller.signal.aborted) return;
      zetStanden(rijen);
      zetStandfout(false);
      // In een ander venster gewijzigd: lees de lijst opnieuw, daarna volgen de standen.
      if (!zelfdeLijst(rijen, lijst)) zetPoging(n => n + 1);
    }).catch(() => {
      if (controller.signal.aborted) return;
      zetStanden(undefined);
      zetStandfout(true);
    });
    return () => controller.abort();
  }, [gelezen, lijst]);

  function klaar(aandeel: Aandeel, nieuw?: boolean) {
    if (!lijst) return;
    const verwijderen = actie?.soort === "verwijderen";
    const rest = lijst.filter((rij) => rij.isin !== aandeel.isin);
    if (verwijderen) {
      zetLijst(rest);
      toevoegen.current?.focus();
    } else if (rest.length === lijst.length) {
      zetLijst([...lijst, aandeel]);
    } else {
      zetLijst(lijst.map((rij) => rij.isin === aandeel.isin ? aandeel : rij));
    }
    zetBestaand(nieuw === false ? aandeel : undefined);
    if (nieuw) router.push(adres("verdienkracht", aandeel.id));
    sluit();
  }

  const gekozen = lijst?.find(a => String(a.id) === selectie);
  if (gekozen) return <Aandeelpagina key={gekozen.id + ":" + gekozen.code} aandeel={gekozen} tabblad={tabblad} lijst={lijst!}/>;

  const vergelijk = adresdelen.has("vergelijk");
  const [links, rechts] = ["vergelijk", "met"].map(deel => lijst?.find(a => String(a.id) === adresdelen.get(deel)));
  if (vergelijk && links && rechts && links !== rechts) return <Vergelijking key={[links, rechts].map(a => a.id + ":" + a.code).join("-")}
    aandelen={[links, rechts]} lijst={lijst!}/>;

  const sectoren = perSector(lijst ?? []);
  const mislukt = standfout || laadfout;
  return (
    <section>
      <div className="page-head">
        <h1>Mijn aandelen</h1>
        <div className={styles.acties}>
          {!!lijst?.length && <button onClick={() => zetBeheren(!beheren)}>{beheren ? "Klaar met beheren" : "Beheren"}</button>}
          <button ref={toevoegen} disabled={!lijst} className="btn-primary" onClick={() => kies({ soort: "toevoegen" })}>
            + Aandeel toevoegen
          </button>
        </div>
      </div>
      {!lijst && !laadfout && <p role="status" className="muted">Aandelen laden…</p>}
      {laadfout && <Melding soort="fout" kop="Laden mislukt."
        knop={<button onClick={() => zetPoging(poging + 1)}>{laden ? "Laden…" : "Opnieuw proberen"}</button>}>Er is niets gewijzigd.</Melding>}
      {vergelijk && lijst && <Melding soort="info" kop="Deze vergelijking is niet te tonen.">Kies twee verschillende aandelen die in Mijn aandelen staan.</Melding>}
      {bestaand && <Melding soort="info" kop={`${bestaand.naam} staat al in Mijn aandelen.`}>
        Notering: {bestaand.ticker} · {bestaand.beursnaam ?? bestaand.beurs} · {bestaand.valuta}.
      </Melding>}
      {standfout && !!lijst?.length && <Melding soort="info" kop="Koersen, rendementen en beslissingen zijn niet geladen."
        knop={<button onClick={() => zetPoging(poging + 1)}>{laden ? "Laden…" : "Opnieuw proberen"}</button>}>Je aandelen staan er wel.</Melding>}
      {lijst?.length === 0 && <div className="card card-b">Je hebt nog geen aandelen toegevoegd.</div>}
      {!!lijst?.length && <>
        <div className={styles.blokken}>{sectoren.map(([sector, aandelen]) => <section key={sector ?? ""} className={styles.blok}>
          <div className={styles.kop}><h2>{sector ?? "Sector nog onbekend"}</h2>{!beheren && <span>Rendement</span>}</div>
          <ul>{aandelen.map(a => {
            const stand = standVan(standen, a);
            return <li key={a.id}>
              <div className={styles.vlak}><Aandeelvlak aandeel={a} stand={stand} mislukt={mislukt} beheren={beheren}/></div>
              {beheren && <Aandeelmenu id={a.id} naam={a.naam} acties={[
                ["Beursnotering wijzigen", "voor", () => kies({ soort: "wijzigen", aandeel: a })],
                ["Verwijderen", "van", () => kies({ soort: "verwijderen", aandeel: a })],
              ]}>
                <dt>ISIN</dt><dd><code>{a.isin}</code></dd>
                <dt>Beurs</dt><dd><Beurs naam={a.beursnaam} code={a.beurs}/></dd>
                <dt>Valuta</dt><dd>{a.valuta}</dd>
                <Industrie indeling={a.indeling}/>
                <Toelichting stand={stand}/>
              </Aandeelmenu>}
            </li>;
          })}</ul>
        </section>)}</div>
        <div className={styles.voet}>
          <Voetregel rijen={sectoren.flatMap(([, aandelen]) => aandelen).map(a => ({ naam: a.naam, stand: standVan(standen, a) }))}/>
          <Herkomst aandelen={sectoren.flatMap(([, aandelen]) => aandelen)} standen={standen} mislukt={mislukt}/>
        </div>
      </>}
      {lijst && actie && <Venster actie={actie} concept={concept} sluit={sluit} klaar={klaar}/>}
    </section>
  );
}

function Venster({ actie, concept, sluit, klaar }: {
  concept?: Concept;
  actie: Actie;
  sluit: () => void;
  klaar: (aandeel: Aandeel, nieuw?: boolean) => void;
}) {
  const dialoog = useRef<HTMLDialogElement>(null);
  const huidig = actie.soort === "toevoegen" ? undefined : actie.aandeel;
  const verwijderen = actie.soort === "verwijderen";
  const [groepen, toon] = useState<Groep[]>(concept?.groepen ?? []);
  const [keuze, kies] = useState<Optie | undefined>(() => concept?.groepen.flatMap(g => g.opties)[concept.index]);
  const [zoeken, zetZoeken] = useState(false);
  const [bezig, zetBezig] = useState(false);
  const [uitkomst, meld] = useState<Uitkomst | undefined>(concept && {
    soort: "info", kop: "AIMM is bijgewerkt.",
    tekst: !huidig && !concept.groepen.length ? "Kies Zoeken om verder te gaan." : "Controleer je keuze en bevestig de actie.",
  });
  const [beurzen, zetBeurzen] = useState<Beurskeuze[]>([]);
  const [beursfout, zetBeursfout] = useState(false);
  const [filter, zetFilter] = useState<Beurskeuze | undefined>(concept?.filter);
  const [beurscode, zetBeurscode] = useState(concept?.beurs ?? "");

  useEffect(() => {
    function bewaar(event: Event) {
      const tekst = dialoog.current?.querySelector<HTMLInputElement>("#tekst")?.value ?? "";
      const opties = groepen.flatMap(g => g.opties);
      (event as CustomEvent).detail.venster = {
        actie, tekst, beurs: beurscode, groepen, index: keuze ? opties.indexOf(keuze) : -1, filter,
      } satisfies Concept;
    }
    window.addEventListener(voorHerladen, bewaar);
    vensterOvergenomen();
    return () => window.removeEventListener(voorHerladen, bewaar);
  }, [actie, beurscode, groepen, keuze, filter]);

  // De gevulde knop wijst steeds de volgende stap aan: zoeken, en na een keuze afronden.
  const kiesbaar = groepen.some(g => g.opties.some(o => o.bewijs));
  // Eén zoekopdracht geeft elke treffer zonder ISIN dezelfde uitleg.
  const uitleg = groepen.find(g => g.uitleg)?.uitleg;

  async function zoek(tekst: string, signal?: AbortSignal, beurs?: Beurskeuze) {
    zetZoeken(true);
    meld(undefined);
    kies(undefined);
    toon([]);
    zetFilter(beurs);
    const query = new URLSearchParams(huidig ? { id: String(huidig.id) } : { tekst, ...(beurs && { beurs: beurs.code }) });
    try {
      const resultaat: Groep[] = await vraag(`${pad}/zoeken?${query}`, { signal });
      if (signal?.aborted) return;
      toon(resultaat);
      const keuzes = resultaat.flatMap(g => g.opties.filter(o => o.bewijs));
      if (keuzes.length === 1) kies(keuzes[0]);
      if (huidig && !keuzes.length && !resultaat.some(g => g.uitleg)) {
        meld({ soort: "info", kop: "Geen andere notering beschikbaar voor dit aandeel." });
      } else if (!resultaat.length) {
        meld({ soort: "info", kop: "Geen aandelen gevonden.", tekst: beurs
          ? `Gekozen beurs: ${beurs.naam}. Kies Alle beurzen of probeer een andere zoekterm.`
          : "Probeer een andere zoekterm." });
      }
    } catch {
      if (!signal?.aborted) meld({ soort: "fout", kop: "Zoeken mislukt.", tekst: "Probeer het later opnieuw." });
    } finally {
      if (!signal?.aborted) zetZoeken(false);
    }
  }

  useEffect(() => {
    const venster = dialoog.current!;
    venster.showModal();
    const controller = new AbortController();
    if (actie.soort === "wijzigen" && !concept?.groepen.length) zoek(actie.aandeel.isin, controller.signal);
    if (actie.soort === "toevoegen") {
      vraag("/api/v1/beurzen", { signal: controller.signal }).then(zetBeurzen)
        .catch(() => { if (!controller.signal.aborted) zetBeursfout(true); });
    }
    return () => {
      controller.abort();
      venster.close();
    };
  }, [actie, concept]);

  async function bevestig() {
    zetBezig(true);
    meld(undefined);
    try {
      const url = huidig ? `${pad}/${huidig.id}` : pad;
      if (actie.soort === "verwijderen") {
        await vraag(url, { method: "DELETE" });
        dialoog.current?.close();
        klaar(actie.aandeel);
      } else if (keuze) {
        const resultaat = await vraag(url, {
          method: huidig ? "PUT" : "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ notering: keuze.notering, bewijs: keuze.bewijs }),
        });
        dialoog.current?.close();
        klaar(resultaat.aandeel, resultaat.nieuw);
      }
    } catch {
      meld({ soort: "fout", kop: verwijderen ? "Verwijderen mislukt." : "Opslaan mislukt.", tekst: "Probeer het opnieuw." });
      zetBezig(false);
    }
  }

  return (
    <dialog ref={dialoog} className={styles.venster} aria-labelledby="titel"
      onCancel={(event) => {
        // Zelf sluiten vóór het venster verdwijnt: anders krijgt de knop die het opende de focus niet terug.
        event.preventDefault();
        if (bezig) return;
        dialoog.current?.close();
        sluit();
      }}>
      <h2 id="titel">{verwijderen ? `${huidig?.naam} verwijderen uit Mijn aandelen?`
        : huidig ? "Beursnotering wijzigen" : "Aandeel toevoegen"}</h2>
      {huidig ? <>
        {!verwijderen && <strong>{huidig.naam} · {huidig.isin}</strong>}
        <p>Huidig · {huidig.ticker} · <Beurs naam={huidig.beursnaam} code={huidig.beurs}/> · {huidig.valuta}</p>
      </> : <form className={styles.zoekvak} onSubmit={(event) => {
        event.preventDefault();
        const invoer = new FormData(event.currentTarget);
        const tekst = String(invoer.get("tekst")).trim();
        const beurs = beurzen.find(b => b.code === invoer.get("beurs"));
        if (tekst && !zoeken && !bezig) zoek(tekst, undefined, beurs);
      }}>
        <div className={styles.zoekterm}>
          <label htmlFor="tekst">Naam, ticker of ISIN</label>
          <input id="tekst" name="tekst" defaultValue={concept?.tekst} autoComplete="off" required disabled={bezig}/>
        </div>
        <div className={styles.beurs}>
          <label htmlFor="beurs">Beurs</label>
          <select id="beurs" name="beurs" value={beurscode} onChange={e => zetBeurscode(e.target.value)} disabled={bezig}>
            <option value="">Alle beurzen</option>
            {beurzen.map(b => <option key={b.code} value={b.code}>{b.naam}</option>)}
          </select>
        </div>
        <button className={kiesbaar ? undefined : "btn-primary"} disabled={zoeken || bezig}>Zoeken</button>
      </form>}
      {beursfout && <Melding soort="info" kop="Beurzenlijst niet geladen.">Je zoekt op alle beurzen.</Melding>}
      {zoeken && <p role="status" className="muted">Zoeken…</p>}
      {filter && !!groepen.length &&
        <p className="status-line">Gekozen beurs: {filter.naam}.
          {!groepen.every(g => g.opties.some(o => o.primair)) && " De primaire notering kan op een andere beurs staan."}</p>}
      {groepen.some(g => g.opties.some(o => o.primair)) &&
        <p className="status-line">EODHD bepaalt wat primair is. Dat is niet altijd de grootste beurs; bekijk ook de andere noteringen.</p>}
      <div className={styles.resultaten}>
        {groepen.map((groep, index) => (
          <Noteringen key={index} groep={groep} alles={!!huidig} bezig={bezig} keuze={keuze} kies={kies}/>
        ))}
      </div>
      {uitleg && <Melding soort="info" kop={kiesbaar ? "Niet elke notering is te kiezen." : "Nog geen notering te kiezen."}>{uitleg}</Melding>}
      {uitkomst && <Melding soort={uitkomst.soort} kop={uitkomst.kop}>{uitkomst.tekst}</Melding>}
      <div className={styles.acties}>
        <button disabled={bezig} onClick={() => { dialoog.current?.close(); sluit(); }}>Annuleren</button>
        {(huidig || kiesbaar) && <button className={verwijderen ? "btn-danger" : keuze ? "btn-primary" : undefined}
          disabled={bezig || (!verwijderen && !keuze)} onClick={bevestig}>
          {verwijderen ? "Verwijderen" : huidig ? "Opslaan" : "Toevoegen"}
        </button>}
      </div>
    </dialog>
  );
}

/** De noteringen van één ISIN: eerst de primaire en anders de eerste die te kiezen is, de rest na een klik. */
function Noteringen({ groep, alles, bezig, keuze, kies }: {
  groep: Groep;
  alles: boolean;
  bezig: boolean;
  keuze?: Optie;
  kies: (optie: Optie) => void;
}) {
  const [open, zetOpen] = useState(alles);
  const eerste = groep.opties.findIndex(o => o.bewijs);
  const compact = eerste < 0 ? groep.opties : groep.opties.filter((o, i) => i <= eerste || o.primair || o === keuze);
  const meer = groep.opties.length - compact.length;

  return (
    <fieldset disabled={bezig}>
      <legend>{[groep.naam, groep.isin, land(groep.isin)].filter(Boolean).join(" · ")}</legend>
      <div className={`${styles.regel} muted`}>
        <span/><span>Ticker</span><span>Beurs</span><span>Valuta</span>
      </div>
      {(open ? groep.opties : compact).map((optie) => (
        <label className={styles.regel} key={groep.opties.indexOf(optie)}>
          {optie.bewijs ? <input type="radio" name="notering" checked={keuze === optie}
            onChange={() => kies(optie)}/> : <span/>}
          <span>{optie.notering.ticker}</span>
          <span><Beurs naam={optie.beursnaam} code={optie.notering.beurs}/></span>
          <span>{optie.notering.valuta}</span>
          {optie.primair && <strong>Primair</strong>}
          {optie.ontbreekt.map(veld => <small key={veld} className={styles.ontbreekt}>{veld} ontbreekt</small>)}
        </label>
      ))}
      {!alles && meer > 0 && <button type="button" className={styles.meer} aria-expanded={open}
        onClick={() => zetOpen(!open)}>
        {open ? "Andere noteringen verbergen"
          : `${meer} andere ${meer === 1 ? "notering" : "noteringen"} tonen`}
        <span className="visually-hidden"> van {groep.naam || groep.isin}</span>
      </button>}
    </fieldset>
  );
}
