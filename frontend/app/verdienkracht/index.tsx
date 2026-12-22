import Link from "next/link";
import { useEffect, useState } from "react";
import { Melding } from "../melding";
import { update } from "../versie";
import { haal } from "../toegang";
import { winstvaluta } from "./kasmaat";
import type { Publicatiebewijs, Uitkomst } from "./model";
import { afgerond, miljoenen, percentage, procent } from "./notatie";
import { Rapport } from "./rapport";
import { Rendement } from "./rendement";
import { Kerncijfers } from "./kerncijfers";
import { Winstkwaliteit } from "./winstkwaliteit";
import { Herinvestering } from "./herinvestering";
import styles from "../verdienkracht.module.css";

type Aandeel = { id: number; code: string; naam: string; ticker: string; beurs: string; beursnaam: string | null };

export function Verdienkracht({ aandeel }: { aandeel: Aandeel }) {
  const [periode, kiesPeriode] = useState(5);
  const [volledig, toon] = useState<Uitkomst["analyse"]>();
  const [vorigeAnalyse, onthoud] = useState<Uitkomst["analyse"]>();
  const [klik, vernieuw] = useState<string>();
  const [status, zetStatus] = useState("controleren");
  const [fout, meld] = useState("");
  const [begin, start] = useState<number>();
  const { id, code } = aandeel;

  useEffect(() => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    const url = `/api/v1/aandelen/${id}/verdienkracht`;
    // Wat de belegger vóór deze ophaalbeurt zag; zonder ophaalbeurt valt er niets te vergelijken.
    let vorige = klik ? volledig : undefined;
    let gestart = false;
    let stap = klik ? "verversen" : "openen";
    let query = new URLSearchParams({ code });
    if (klik) {
      query.set("ververs", "true");
      query.set("klik", klik);
    }

    async function open() {
      try {
        const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
        const antwoord = stap === "status"
          ? await haal(`${url}/status?${query}`, { signal })
          : await haal(`${url}?${query}`, { method: "POST", signal },
              stap === "verversen" ? "verversen" : undefined);
        if (antwoord.status >= 500 || antwoord.status === 408 || antwoord.status === 429) throw new Error();
        const data = await antwoord.json();
        if (controller.signal.aborted) return;
        if (!antwoord.ok) {
          zetStatus("mislukt");
          meld(typeof data.detail === "string" ? data.detail : "Probeer het opnieuw.");
          return;
        }
        if (stap === "verversen") query = new URLSearchParams({ code });
        if (stap === "openen") {
          toon(data.analyse);
          if (data.status === "gereed") onthoud(vorige);
          else vorige ??= data.analyse ?? undefined;
        } else if (data.status === "gereed") {
          stap = "openen";
          open();
          return;
        }
        zetStatus(data.status);
        // Eenmaal per ophaalbeurt, anders verspringt de teller bij elke statuscontrole.
        if (data.status === "bezig" && data.seconden != null && !gestart) {
          gestart = true;
          start(Date.now() - data.seconden * 1000);
        }
        meld(data.fout ?? "");
        if (data.status !== "bezig") return;
        stap = "status";
      } catch {
        if (controller.signal.aborted) return;
        zetStatus("onbekend");
      }
      timer = setTimeout(open, 2000);
    }
    open();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [id, code, klik]);

  function weergave(bron?: Uitkomst["analyse"]) {
    return bron && { ...bron, jaren: bron.jaren.slice(-periode) };
  }
  const analyse = weergave(volledig);
  const eerder = weergave(vorigeAnalyse);
  const laden = status !== "gereed" && status !== "mislukt";
  const bezig = status === "bezig" || status === "onbekend";
  const opgehaald = analyse && <time dateTime={analyse.opgehaald_op}>
    {new Date(analyse.opgehaald_op).toLocaleString("nl-NL", { dateStyle: "long", timeStyle: "short" })}
  </time>;
  const verschillen = status === "gereed" && eerder && analyse ? vergelijk(eerder, analyse, periode) : undefined;
  const aantal = verschillen?.reduce((som, [, regels]) => som + regels.length, 0);
  const nieuwste = analyse?.jaren.findLast(r => r.ratio != null) ?? analyse?.jaren.at(-1);

  return <section className={styles.pagina}>
    <p><Link href="/">← Mijn aandelen</Link></p>
    <h1>Verdienkracht</h1>
    <p>{aandeel.naam} · {aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs}
      {volledig?.kerncijfers?.afsluitmaand && ` · boekjaar loopt tot eind ${volledig.kerncijfers.afsluitmaand}`}</p>
    <div className={`card ${styles.ophalen}${bezig ? ` ${styles.actief}` : ""}`}>
      <div className={styles.bron}>
        <div>
          <div role="status">
            {status === "controleren" && "Cijfers laden…"}
            {status === "bezig" && <strong>{analyse ? "Nieuwe cijfers ophalen…" : "Jaarcijfers ophalen…"}</strong>}
            {status === "onbekend" && <strong>Geen verbinding. We proberen het opnieuw.</strong>}
            {verschillen && <strong>{aantal
              ? `Bijgewerkt: ${aantal} ${aantal === 1 ? "uitkomst" : "uitkomsten"} gewijzigd`
              : "Opnieuw opgehaald: uitkomsten ongewijzigd"}</strong>}
          </div>
          {analyse && !bezig && <div className="muted">Opgehaald op {opgehaald}</div>}
        </div>
        {status === "bezig" && begin != null && <Teller begin={begin}/>}
        {!laden && <button onClick={() => {
          meld("");
          onthoud(undefined);
          start(undefined);
          zetStatus("bezig");
          vernieuw(crypto.randomUUID());
        }}>Opnieuw ophalen</button>}
      </div>
      {status === "bezig" && <div className={styles.balk} aria-hidden="true"><i/></div>}
      {bezig && <div className="muted">
        {status === "bezig" && "Dit kan meer dan een minuut duren. "}{analyse && <>Je ziet nog de cijfers van {opgehaald}.</>}
        {status === "bezig" && begin != null && <><br/>Je kunt deze pagina verlaten; het ophalen gaat door.</>}
      </div>}
      {verschillen && verschillen.length > 0 && <ul className={styles.verschillen}>
        {verschillen.map(([naam, regels]) => <li key={naam}>{naam}
          <ul>{regels.map(({ jaar, van, naar }) => <li key={jaar}>{jaar}: {van} → <strong>{naar}</strong></li>)}</ul>
        </li>)}
      </ul>}
      {verschillen && eerder && analyse && JSON.stringify(eerder.jaren) !== JSON.stringify(analyse.jaren) && !aantal &&
        <p className={styles.verschillen}>De onderliggende gegevens zijn wel gewijzigd. Zie ‘Bekijk bedragen’.</p>}
    </div>
    {!klik && update?.actie === "verversen" && update.url === location.href &&
      <Melding soort="info" kop="AIMM is bijgewerkt.">Kies ‘Opnieuw ophalen’ om de cijfers te verversen.</Melding>}
    {fout && <Melding soort="fout" kop="Ophalen mislukt.">{fout}{opgehaald && <> De cijfers hieronder zijn van {opgehaald}.</>}</Melding>}
    {analyse && analyse.jaren.length > 0 && <div className={styles.periode} role="group" aria-label="Boekjaren">
      {[5, 10].map(n => <button key={n} aria-pressed={periode === n}
        className={periode === n ? "btn-primary" : undefined} onClick={() => kiesPeriode(n)}>{n} jaar</button>)}
      <span className="muted">{analyse.jaren[0]?.jaar}{analyse.jaren.length > 1 && `–${analyse.jaren.at(-1)?.jaar}`}
        {analyse.jaren.length < periode && " · Geen eerdere boekjaren beschikbaar"}</span>
    </div>}
    {analyse?.kerncijfers?.perioden[periode] && <Kerncijfers cijfers={analyse.kerncijfers.perioden[periode]}/>}
    {(!analyse?.kapitaal || analyse.vraag) && <div className="card" id="marge">
      {/* De vraag staat er alleen als de grafiek haar beantwoordt. */}
      <div className="card-h"><h2>{analyse?.jaren.some(r => procent(r, analyse.eenheid)) && analyse.vraag || "Jaarcijfers"}</h2>{analyse && !analyse.reden && nieuwste && !analyse.kerncijfers?.perioden[periode] && <p className={styles.nieuwste}>
        <span className="muted">{analyse.maat} {nieuwste.jaar}</span> {procent(nieuwste, analyse.eenheid)
          ? <strong>{procent(nieuwste, analyse.eenheid)}</strong> : <span className={styles.ontbreekt}>Ontbreekt</span>}</p>}</div>
      {analyse && (analyse.reden
        ? <div className="card-b">{analyse.reden}{analyse.ontbrekend && <> Daardoor ontbreekt: {analyse.ontbrekend}.</>}</div>
        : <Rapport analyse={analyse} cijfers={analyse.kerncijfers?.perioden[periode]}/>)}
    </div>}
    {analyse?.kapitaal && <Rendement analyse={analyse} kaart={analyse.kapitaal}
      ontleding={analyse.kerncijfers?.perioden[periode]?.ontleding}/>}
    {analyse?.winstkwaliteit && <Winstkwaliteit analyse={analyse} periode={periode}/>}
    {analyse?.herinvestering && <Herinvestering analyse={analyse} periode={periode}/>}
    {analyse && <div className="card-note">
      {analyse.verslag ?? analyse.bron} · {analyse.grondslag ?? "Grondslag open"}
      <Grondslag analyse={analyse}/>
      {analyse.toelichting && <><br/>{analyse.toelichting}</>}
      {analyse.waarschuwing && <><br/><strong>Let op:</strong> {analyse.waarschuwing}</>}
    </div>}
  </section>;
}

/** Per publicatie het XBRL-bewijs voor haar grondslag. Een publicatie die een getoonde reeks mist, staat zichtbaar met de reden. */
function Grondslag({ analyse }: { analyse: Uitkomst["analyse"] }) {
  const bewijs = analyse.grondslagbewijs ?? [];
  const naam = (p: Publicatiebewijs) => `${p.verslag} ${p.referentie}${p.boekjaar ? ` (boekjaar ${p.boekjaar})` : ""}`;
  // Zonder jaarcijfers staat de reden al bovenaan; dan volstaat het bewijs per publicatie.
  const uitgesloten = analyse.reden ? [] : bewijs.filter(p => p.uitgesloten);
  const overig = bewijs.filter(p => !uitgesloten.includes(p));
  return <>
    {analyse.grondslag_reden && <><br/>Grondslag open: {analyse.grondslag_reden}</>}
    {uitgesloten.map(p => <span key={p.referentie}><br/>Niet in de vergelijking: {naam(p)} · {p.grondslag ?? "grondslag open"}. {p.uitgesloten}</span>)}
    {overig.length > 0 && <details><summary>Bewijs voor de grondslag per publicatie</summary><ul>
      {overig.map(p => <li key={p.referentie}>{naam(p)} · {p.taxonomieen.length
        ? `XBRL-feiten in ${p.taxonomieen.join(" en ")}` : "geen XBRL-feiten van IFRS of US GAAP"} · {p.grondslag ?? "grondslag open"}</li>)}
    </ul></details>}
  </>;
}

/** Loopt elke seconde op, zodat zichtbaar blijft dat het ophalen doorgaat. */
function Teller({ begin }: { begin: number }) {
  const [nu, tik] = useState(Date.now);
  useEffect(() => {
    const timer = setInterval(() => tik(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);
  const seconden = Math.max(0, Math.floor((nu - begin) / 1000));
  return <div className="muted">Al bezig: <strong>{Math.floor(seconden / 60)}:{String(seconden % 60).padStart(2, "0")}</strong></div>;
}

/** Alle uitkomsten per maat en jaar, plus de omzet die een eigen grafiek heeft. */
function uitkomsten(analyse: Uitkomst["analyse"], periode: number) {
  const maten = new Map<string, Map<number, string | undefined>>();
  if (analyse.maat) maten.set(analyse.maat, new Map(analyse.jaren.map(r => [r.jaar, procent(r, analyse.eenheid, 2)])));
  for (const [veld, naam, eenheid] of analyse.kapitaal?.maten ?? []) {
    maten.set(naam, new Map(analyse.jaren.map(r => {
      const waarde = r.kapitaal?.[veld].waarde;
      return [r.jaar, waarde == null ? undefined : percentage(Number(waarde), 2) + eenheid];
    })));
  }
  if (analyse.model === "onderneming") {
    maten.set("Omzet in miljoenen", new Map(analyse.jaren.map(r =>
      [r.jaar, r.omzet == null ? undefined : `${afgerond(r.omzet)} ${r.omloopbasis?.valuta ?? r.valuta ?? ""}`.trim()])));
  }
  const kas = analyse.winstkwaliteit;
  if (kas) {
    const selectie = kas.perioden[periode];
    for (const [veld, naam] of kas.regels) {
      maten.set(naam + " in miljoenen", new Map(analyse.jaren.map(({ jaar, kas }) => {
        const waarde = kas?.bedragen?.[veld];
        const munt = veld === "groepswinst" ? winstvaluta(kas) : kas?.valuta;
        return [jaar, waarde == null ? undefined : `${miljoenen.format(Number(waarde) / 1e6)} ${munt}`];
      })));
    }
    if (analyse.herinvestering) maten.set("Geschatte vervangingsbehoefte in miljoenen", new Map(analyse.jaren.map(
      ({ jaar, kas, herinvestering }) => [jaar, kas?.bedragen?.vervanging == null ? undefined
        : `${herinvestering?.grens ? "hoogstens " : ""}${miljoenen.format(Number(kas.bedragen.vervanging) / 1e6)} ${kas.valuta}`])));
    maten.set("Vergelijking winst en kas na leases en rente", new Map(analyse.jaren.map(({ jaar }) =>
      [jaar, selectie?.uitgesloten[jaar] ?? (selectie?.totalen ? "Telt mee" : "Vergelijkbaar")])));
  }
  return maten;
}

/** Wat een ophaalbeurt aan de getoonde uitkomsten veranderde, met verdwenen uitkomsten eerst. */
function vergelijk(eerder: Uitkomst["analyse"], nu: Uitkomst["analyse"], periode: number) {
  const oud = uitkomsten(eerder, periode);
  const nieuw = uitkomsten(nu, periode);
  return [...new Set([...nieuw.keys(), ...oud.keys()])].flatMap(naam => {
    const van = oud.get(naam);
    const naar = nieuw.get(naam);
    const regels = [...new Set([...van?.keys() ?? [], ...naar?.keys() ?? []])].sort((a, b) => b - a)
      .filter(jaar => van?.get(jaar) !== naar?.get(jaar))
      .map(jaar => ({
        // Een jaar dat uit het overzicht schuift, is geen verloren uitkomst.
        jaar, weg: naar?.get(jaar) == null && (!naar || naar.has(jaar)), van: van?.get(jaar) ?? "ontbrak",
        naar: naar?.get(jaar) ?? (naar?.has(jaar) ? "ontbreekt nu" : "niet meer in het overzicht"),
      }))
      .sort((a, b) => Number(b.weg) - Number(a.weg));
    return regels.length ? [[naam, regels] as const] : [];
  }).sort(([, a], [, b]) => Number(b[0]?.weg) - Number(a[0]?.weg));
}
