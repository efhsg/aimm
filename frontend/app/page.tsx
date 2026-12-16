"use client";

import { useEffect, useRef, useState } from "react";
import styles from "./aandelen.module.css";
import { haal } from "./toegang";

type Notering = { naam: string; isin: string; ticker: string; beurs: string; valuta: string };
type Aandeel = Notering & { id: number; beursnaam: string | null };
type Optie = { notering: Notering; beursnaam: string | null; bewijs: string | null; primair: boolean; ontbreekt: string[] };
type Beurskeuze = { code: string; naam: string };
type Groep = { naam: string; isin: string; opties: Optie[] };
type Actie = { soort: "toevoegen" } | { soort: "wijzigen" | "verwijderen"; aandeel: Aandeel };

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

async function vraag(url: string, init?: RequestInit) {
  const antwoord = await haal(url, init);
  if (!antwoord.ok) throw new Error();
  if (antwoord.status !== 204) return antwoord.json();
}

export default function Start() {
  const [lijst, zetLijst] = useState<Aandeel[]>();
  const [status, meld] = useState("Aandelen laden…");
  const [actie, kies] = useState<Actie>();
  const toevoegen = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    vraag(pad, { signal: controller.signal }).then((rijen) => {
      zetLijst(rijen);
      meld("");
    }).catch(() => {
      if (!controller.signal.aborted) meld("Laden mislukt. Laad de pagina opnieuw.");
    });
    return () => controller.abort();
  }, []);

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
    meld(nieuw === false ? `${aandeel.naam} staat al in Mijn aandelen (${aandeel.ticker} · ${aandeel.beursnaam ?? aandeel.beurs} · ${aandeel.valuta}).` : "");
    kies(undefined);
  }

  return (
    <section>
      <div className="page-head">
        <h1>Mijn aandelen</h1>
        <button ref={toevoegen} disabled={!lijst} className="btn-primary" onClick={() => kies({ soort: "toevoegen" })}>
          + Aandeel toevoegen
        </button>
      </div>
      {status && <p role="status">{status}</p>}
      {lijst?.length === 0 && <div className="card card-b">Je hebt nog geen aandelen toegevoegd.</div>}
      {!!lijst?.length && <div className={`card ${styles.kaart}`}>
        <table className={`table ${styles.lijst}`}>
          <thead><tr>
            <th>Aandeel</th><th>Ticker</th><th>Beurs</th><th>Valuta</th>
            <th><span className="visually-hidden">Acties</span></th>
          </tr></thead>
          <tbody>{lijst.map((a) => (
            <tr key={a.id}>
              <th scope="row">{a.naam}<br/><code className="muted">{a.isin}</code></th>
              <td data-label="Ticker">{a.ticker}</td>
              <td data-label="Beurs"><Beurs naam={a.beursnaam} code={a.beurs}/></td>
              <td data-label="Valuta">{a.valuta}</td>
              <td><div className={styles.acties}>
                <button onClick={() => kies({ soort: "wijzigen", aandeel: a })}>
                  Beursnotering wijzigen<span className="visually-hidden"> voor {a.naam}</span>
                </button>
                <button onClick={() => kies({ soort: "verwijderen", aandeel: a })}>
                  Verwijderen<span className="visually-hidden"> van {a.naam}</span>
                </button>
              </div></td>
            </tr>
          ))}</tbody>
        </table>
      </div>}
      {actie && <Venster actie={actie} sluit={() => kies(undefined)} klaar={klaar}/>}
    </section>
  );
}

function Venster({ actie, sluit, klaar }: {
  actie: Actie;
  sluit: () => void;
  klaar: (aandeel: Aandeel, nieuw?: boolean) => void;
}) {
  const dialoog = useRef<HTMLDialogElement>(null);
  const huidig = actie.soort === "toevoegen" ? undefined : actie.aandeel;
  const verwijderen = actie.soort === "verwijderen";
  const [groepen, toon] = useState<Groep[]>([]);
  const [keuze, kies] = useState<Optie>();
  const [zoeken, zetZoeken] = useState(false);
  const [bezig, zetBezig] = useState(false);
  const [melding, meld] = useState("");
  const [beurzen, zetBeurzen] = useState<Beurskeuze[]>([]);
  const [beursfout, zetBeursfout] = useState(false);
  const [filter, zetFilter] = useState<Beurskeuze>();

  // De gevulde knop wijst steeds de volgende stap aan: zoeken, en na een keuze afronden.
  const kiesbaar = groepen.some(g => g.opties.some(o => o.bewijs));

  async function zoek(tekst: string, signal?: AbortSignal, beurs?: Beurskeuze) {
    zetZoeken(true);
    meld("");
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
      if (huidig && !keuzes.length) {
        meld("Geen andere notering beschikbaar voor dit aandeel.");
      } else if (!resultaat.length) {
        meld(beurs ? `Geen aandelen gevonden. Gekozen beurs: ${beurs.naam}. Kies Alle beurzen of probeer een andere zoekterm.`
          : "Geen aandelen gevonden. Probeer een andere naam, ticker of ISIN.");
      }
    } catch {
      if (!signal?.aborted) meld("Zoeken lukt nu niet. Probeer het later opnieuw.");
    } finally {
      if (!signal?.aborted) zetZoeken(false);
    }
  }

  useEffect(() => {
    const venster = dialoog.current!;
    venster.showModal();
    const controller = new AbortController();
    if (actie.soort === "wijzigen") zoek(actie.aandeel.isin, controller.signal);
    if (actie.soort === "toevoegen") {
      vraag("/api/v1/beurzen", { signal: controller.signal }).then(zetBeurzen)
        .catch(() => { if (!controller.signal.aborted) zetBeursfout(true); });
    }
    return () => {
      controller.abort();
      venster.close();
    };
  }, [actie]);

  async function bevestig() {
    zetBezig(true);
    meld("");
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
      meld(verwijderen ? "Verwijderen mislukt. Probeer het opnieuw." : "Opslaan mislukt. Probeer het opnieuw.");
      zetBezig(false);
    }
  }

  return (
    <dialog ref={dialoog} className={styles.venster} aria-labelledby="titel"
      onCancel={(event) => { if (bezig) event.preventDefault(); else sluit(); }}>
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
          <input id="tekst" name="tekst" autoComplete="off" required disabled={bezig}/>
        </div>
        <div className={styles.beurs}>
          <label htmlFor="beurs">Beurs</label>
          <select id="beurs" name="beurs" disabled={bezig}>
            <option value="">Alle beurzen</option>
            {beurzen.map(b => <option key={b.code} value={b.code}>{b.naam}</option>)}
          </select>
        </div>
        <button className={kiesbaar ? undefined : "btn-primary"} disabled={zoeken || bezig}>Zoeken</button>
      </form>}
      {beursfout && <p role="status">De beurzenlijst laden lukt nu niet. Je zoekt op alle beurzen.</p>}
      {zoeken && <p role="status">Zoeken…</p>}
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
      {melding && <p role="status">{melding}</p>}
      <div className={styles.acties}>
        <button disabled={bezig} onClick={() => { dialoog.current?.close(); sluit(); }}>Annuleren</button>
        {(huidig || kiesbaar) && <button className={verwijderen || keuze ? "btn-primary" : undefined}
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
