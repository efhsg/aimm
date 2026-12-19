import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Melding } from "./melding";
import { update } from "./versie";
import { haal } from "./toegang";
import styles from "./verdienkracht.module.css";

type Maat = "rendement" | "marge" | "omloop";
type Post = "voor_belasting" | "belasting" | "na_belasting" | "groepswinst" | "verzekeringsresultaat" |
  "verzekeringsopbrengsten" | "resultaat" | "omzet" | "inkomsten";
type Kaart = {
  basis: string; toelichting: string;
  maten: [Maat, string, string][];
} & ({ titel: string; posten: [Post, string][]; uitleg: string } | {
  teller: string; inkomsten: string;
  resultaat: "resultaat" | "voor_belasting"; baten: "omzet" | "inkomsten";
});
type Balansposten = { activa: string; kortlopend: string };
type Stand = {
  leaseverschil?: boolean;
  kwartaal?: { datum: string; referentie: string; publicatie: string; bronposten: Record<string, string> };
  segmentactiva?: { groep: string; afgestoten: string; voortgezet: string; referentie: string; valuta: string };
  voortgezet?: (Balansposten & { referentie: string; afgestoten: Balansposten; via_segment?: boolean }) | null;
  opgaven?: Stand[]; bekend_op?: string; valuta?: string;
  datum: string; referentie: string; publicatie?: string;
  vermogen?: string; activa?: string; kortlopend?: string; bronposten: Record<string, string>;
  afgeleid?: Record<string, string>;
};
type Standen = { begin?: string; eind?: string; gemiddeld?: string };
type Jaar = Partial<Record<Post, string | null>> & {
  kas?: {
    winstbron?: { referentie: string; publicatie?: string; start: string; datum: string; valuta: string };
    basis?: string; winstbasis?: string; valuta?: string; start?: string; datum?: string;
    publicatie?: string; referentie?: string; bedragen?: Record<string, string>;
    bronnen?: Record<string, Record<string, string>>; ontbreekt?: Record<string, string>; uitleg?: Record<string, string>;
  };
  begin?: Stand;
  eind?: Stand;
  omloopbasis?: { begin: Stand; eind: Stand; valuta: string; start: string; datum: string };
  kapitaal?: Record<Maat, { waarde?: string; reden?: string; breuk?: Jaar["breuk"] }> & Standen & { omloopbasis?: Standen };
  jaar: number;
  datum?: string;
  valuta?: string;
  kostprijs?: string | null;
  brutowinst?: string | null;
  marge?: string;
  kostenpercentage?: string;
  rente?: string | null;
  overig?: string | null;
  kosten?: string | null;
  ratio?: string;
  perioden?: Record<string, { start: string; datum: string; valuta: string }>;
  afwijkende_perioden?: Partial<Record<"marge" | "ratio", { start: string; datum: string; valuta: string }>>;
  start?: string;
  publicatie?: string;
  referentie?: string;
  onderbouwing?: { resultaat?: {
    status: string; reden?: string; rol?: string; controle?: string; posten?: Record<string, string>;
    herindeling?: Record<string, string>; van?: string;
    methode?: "omzet_min_lasten_exclusief_rente" | "uitsplitsing";
    berekening?: [string, number][];
    tegenproef?: [string, number][];
    referentie?: string; publicatie?: string;
  } };
  bronposten?: Record<string, string[]>;
  bronnen?: Record<string, string[]>;
  opgaven?: { referentie: string; publicatie?: string; bronposten: Record<string, string[]> }[];
  waarschuwing?: string;
  breuk?: { van: number; tot: number; uitleg: string };
  verdeling?: { kostprijs: string; overig: string; verschil: string } | null;
  reden?: string;
};
type Kasvergelijking = {
  jaren: number[]; uitgesloten: Record<string, string>; totalen?: Record<string, string>; valuta?: string;
};
type Kasbedrag = { bedrag: string; valuta: string; basis: string };
type Indexmaat = {
  begin: string | null; eind: string | null; begin_reden?: string; eind_reden?: string;
  index?: Record<string, string | null>; index_reden?: string;
  waarschuwingen: { jaar: number; van: number; tot: number; uitleg: string }[];
  ontbreekt: Record<string, string>;
};
type Periodecijfers = {
  jaren: [number, number];
  marge: {
    jaar: number; waarde?: string; reden?: string; vorig_jaar?: number; vorige?: string; verschil?: string;
    verschil_reden?: string; voorbehoud?: string; gemiddeld?: string; gemiddeld_jaren?: number[];
    ontbreekt: Record<string, string>;
  };
  rendement: { jaar: number; eerste_jaar: number; waarde?: string; waarde_reden?: string; eerste?: string; eerste_reden?: string };
  kas_per_winst: Partial<Kasvergelijking> & { verhouding?: string; reden?: string };
  vrije_kasstroom: Partial<Kasbedrag> & {
    jaar: number; reden?: string; vorig_jaar?: number; vorige?: Kasbedrag; verschil?: string;
    verschil_reden?: string; groei?: string; groei_reden?: string;
  };
  ontleding: {
    basisjaar: number; jaar: number; maten: Record<Maat, Indexmaat>;
    bijdrage: {
      reden?: string; verandering?: string; marge?: string; omloop?: string; rendement?: "stijging" | "daling";
      richting?: Record<"marge" | "omloop", "hoger" | "lager" | "gelijk">;
    };
    beperkte_overgangen: { van: number; tot: number; maten: string[]; uitleg: string[] }[];
  };
};
type Uitkomst = { analyse: {
  winstkwaliteit?: {
    regels: [string, string][];
    perioden: Record<number, Kasvergelijking & { aanvullend: Kasvergelijking; operationeel?: Kasvergelijking }>;
  };
  kerncijfers?: { afsluitmaand: string | null; perioden: Record<number, Periodecijfers> };
  kapitaal?: Kaart;
  bron: string; opgehaald_op: string; grondslag?: string; verslag?: string;
  toelichting?: string; waarschuwing?: string | null;
  vraag?: string; maat: string; eenheid: string; uitleg: string; duiding?: string;
  model: string | null; reden: string | null; jaren: Jaar[];
} };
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
    {(!analyse?.kapitaal || analyse.vraag) && <div className="card">
      <div className="card-h"><h2>{analyse?.vraag ?? "Jaarcijfers"}</h2>{analyse && !analyse.reden && nieuwste && !analyse.kerncijfers?.perioden[periode] && <p className={styles.nieuwste}>
        <span className="muted">{analyse.maat} {nieuwste.jaar}</span> {procent(nieuwste, analyse.eenheid)
          ? <strong>{procent(nieuwste, analyse.eenheid)}</strong> : <span className={styles.ontbreekt}>Ontbreekt</span>}</p>}</div>
      {analyse && (analyse.reden
        ? <div className="card-b">{analyse.reden}</div>
        : <Rapport analyse={analyse}/>)}
    </div>}
    {analyse?.kapitaal && <Rendement analyse={analyse} kaart={analyse.kapitaal}
      ontleding={analyse.kerncijfers?.perioden[periode]?.ontleding}/>}
    {analyse?.winstkwaliteit && <Winstkwaliteit analyse={analyse} periode={periode}/>}
    {analyse && <div className="card-note">
      {[analyse.bron, analyse.grondslag].filter(Boolean).join(" · ")}
      {analyse.toelichting && <><br/>{analyse.toelichting}</>}
      {analyse.waarschuwing && <><br/><strong>Let op:</strong> {analyse.waarschuwing}</>}
    </div>}
  </section>;
}

const miljoenen = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 8 });
const opsomming = new Intl.ListFormat("nl");

/** Volledige bedragen met overal evenveel decimalen, zodat de cijfers recht onder elkaar staan. */
function bedragNotatie(waarden: (string | null | undefined)[]) {
  const decimalen = Math.max(0, ...waarden.map(w =>
    w == null ? 0 : miljoenen.format(Number(w) / 1e6).split(",")[1]?.length ?? 0));
  const notatie = new Intl.NumberFormat("nl-NL", { minimumFractionDigits: decimalen, maximumFractionDigits: decimalen });
  return (waarde?: string | null) => waarde == null ? "—" : notatie.format(Number(waarde) / 1e6);
}

function percentage(waarde: number, decimalen = 1) {
  return waarde.toLocaleString("nl-NL", { minimumFractionDigits: decimalen, maximumFractionDigits: decimalen });
}

/** Kop en grafiek tonen één decimaal, de tabel twee. */
function procent({ marge, ratio }: Jaar, eenheid: string, decimalen?: number) {
  const waarde = ratio ?? marge;
  return waarde == null ? undefined : percentage(Number(waarde), decimalen) + eenheid;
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
        const munt = veld === "groepswinst" ? kas?.winstbron?.valuta ?? kas?.valuta : kas?.valuta;
        return [jaar, waarde == null ? undefined : `${miljoenen.format(Number(waarde) / 1e6)} ${munt}`];
      })));
    }
    maten.set("Vergelijking winst en vrije kasstroom", new Map(analyse.jaren.map(({ jaar }) =>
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

/** Voegt jaren met dezelfde tekst samen tot één regel. */
function perTekst(regels: [string, string][]) {
  const groepen = new Map<string, string[]>();
  for (const [jaar, tekst] of regels) groepen.set(tekst, [...groepen.get(tekst) ?? [], jaar]);
  return [...groepen].map(([tekst, jaren]) => [jarenreeks(jaren), tekst] as const);
}

/** Opeenvolgende boekjaren als bereik: 2017–2019 en 2021. */
function jarenreeks(jaren: (number | string)[]) {
  const reeks = jaren.map(Number).toSorted((a, b) => a - b);
  const delen: string[] = [];
  for (let i = 0; i < reeks.length; i++) {
    const begin = reeks[i]!;
    while (reeks[i + 1] === reeks[i]! + 1) i++;
    delen.push(reeks[i] === begin ? String(begin) : `${begin}–${reeks[i]}`);
  }
  return opsomming.format(delen);
}

/** Kort voor in de grafiek; de tabel houdt het volledige bedrag. */
function afgerond(waarde?: string | null) {
  const miljoen = Number(waarde ?? 0) / 1e6;
  return miljoen.toLocaleString("nl-NL", { maximumFractionDigits: Math.abs(miljoen) < 100 ? 1 : 0 });
}

function Rapport({ analyse }: Uitkomst) {
  const { jaren: reeks, model, eenheid } = analyse;
  if (model === "bank") return <Bankrapport reeks={reeks} analyse={analyse}/>;
  // Omzet in een andere valuta past niet op dezelfde schaal.
  const valuta = reeks.filter(r => r.omzet != null).map(r => r.omloopbasis?.valuta ?? r.valuta).filter(Boolean).at(-1);
  const zelfdeValuta = (r: Jaar) => !!valuta && (r.omloopbasis?.valuta ?? r.valuta) === valuta;
  const toonMarge = reeks.some(r => r.marge != null);
  const toonOmzet = reeks.some(r => r.omzet != null);
  const opmerkingen = perTekst(reeks.flatMap(r => [
    ...(r.reden ? [[String(r.jaar), r.reden] as [string, string]] : []),
    ...(r.omzet != null && !zelfdeValuta(r)
      ? [[String(r.jaar), `Omzet in ${r.omloopbasis?.valuta ?? r.valuta}, niet op deze schaal`] as [string, string]] : []),
  ]));
  const bedrag = bedragNotatie(reeks.flatMap(r => [r.omzet, r.kostprijs, r.brutowinst, r.resultaat]));
  const kolommen: Kolom[] = [
    ["Netto-omzet", r => <>{bedrag(r.omzet)}<Bronpost rij={r} veld="omzet"/></>],
  ];
  if (reeks.some(r => r.brutowinst != null)) {
    kolommen.push(
      ["Kostprijs", r => <>{bedrag(r.kostprijs)}<Bronpost rij={r} veld="kostprijs"/></>],
      ["Brutowinst", r => <>{bedrag(r.brutowinst)}<Bronpost rij={r} veld="brutowinst"/></>],
    );
  }
  kolommen.push(["Bedrijfsresultaat", r => <>{bedrag(r.resultaat)}<Bronpost rij={r} veld="resultaat"/></>]);
  return <>
    <div className="card-b">
      {toonMarge && <Verdeling reeks={reeks} eenheid={eenheid}/>}
      {toonOmzet && <>
        <h3>Omzet <small className="muted">miljoenen {valuta}</small></h3>
        <Staven hoogte={36} staven={reeks.map((r, i) => ({
          jaar: r.jaar, waarde: zelfdeValuta(r) ? r.omzet : null, tekst: afgerond(r.omzet), breuk: i > 0 && !!r.breuk,
        }))}/>
      </>}
      <Breuken reeks={reeks}/>
      {opmerkingen.length > 0 && <ul>{opmerkingen.map(([jaren, tekst]) => <li key={tekst}>{jaren}: {tekst}</li>)}</ul>}
    </div>
    <Bedragen reeks={reeks} kolommen={kolommen} analyse={analyse} open={!toonMarge}/>
  </>;
}

function Winstkwaliteit({ analyse, periode }: Uitkomst & { periode: number }) {
  const tabel = analyse.winstkwaliteit;
  const selectie = tabel?.perioden[periode];
  if (!tabel || !selectie) return null;
  const { regels } = tabel;
  const namen = Object.fromEntries(regels);
  const reeks = analyse.jaren;
  const naLeases = reeks.some(r => r.kas?.bedragen?.na_leases != null);
  const zichtbaar = naLeases ? regels : regels.filter(([veld]) => !["leases", "na_leases", "rente", "vrij"].includes(veld));
  const vergelijkingen: [string, Kasvergelijking][] = [["na_investeringen", selectie]];
  if (naLeases) vergelijkingen.push(["vrij", selectie.aanvullend]);
  const bedrag = bedragNotatie([...reeks.flatMap(r => Object.values(r.kas?.bedragen ?? {})),
    ...vergelijkingen.flatMap(([, paar]) => Object.values(paar.totalen ?? {}))]);
  const operationeel = analyse.kerncijfers?.perioden[periode]?.kas_per_winst;
  const nieuwste = reeks.at(-1);
  return <div className="card">
    <div className="card-h"><h2>Van winst naar kas</h2>
      {operationeel && <p className={styles.nieuwste}>
        <span className="muted">Operationele kasstroom / groepswinst {bereik(operationeel.jaren)}</span>{" "}
        {operationeel.verhouding ? <strong>{percentage(Number(operationeel.verhouding))}%</strong>
          : <span className={styles.ontbreekt}>Ontbreekt</span>}
        {operationeel.totalen && <><br/><small>{afgerond(operationeel.totalen.operationeel)} tegenover
          {" "}{afgerond(operationeel.totalen.groepswinst)} miljoen {operationeel.valuta}</small></>}
      </p>}
    </div>
    {operationeel && nieuwste && <div className={`card-b ${styles.kaskaart}`}>
      <Waterval rij={nieuwste}/>
      <Kasverschil reeks={reeks} vergelijking={operationeel}/>
    </div>}
    <div className="card-b">
      {vergelijkingen.map(([maat, { jaren, uitgesloten, totalen, valuta }]) => <div key={maat}>
        <p><strong>{maat === "vrij" && "Aanvullend · "}{namen[maat]}</strong> · {totalen
          ? <>Totaal {bedrag(totalen[maat])} tegenover {bedrag(totalen.groepswinst)} miljoen {valuta} groepswinst
            {" "}({jarenreeks(jaren)}).</>
          : <>Geen totalen. {jaren.length ? `Alleen ${jaren[0]} is vergelijkbaar.` : "Geen vergelijkbare jaren."}</>}</p>
        {perTekst(Object.entries(uitgesloten)).map(([jaar, reden]) =>
          <p key={reden}>{jaar} · Uitgesloten · {reden}</p>)}
      </div>)}
      {!naLeases && <p>Kas na leases en rente is onbekend. {reeks.some(r => r.kas?.bedragen?.na_investeringen != null)
        ? "De resterende leasebetalingen zijn niet vastgesteld." : "Zie de ontbrekende bedragen onder ‘Bekijk bedragen’."}</p>}
      {reeks.some(r => r.kas?.bedragen?.na_materieel != null) &&
        <p>Kas na alleen materiële aankopen is een tussenstand. Uitgaven aan bijvoorbeeld software
          of andere immateriële activa kunnen de vrije kasstroom verder verlagen.</p>}
      <p>Vrije kasstroom is de operationele kasstroom min de bruto investeringen.
        Betalingen onder financiering zijn daar nog niet van afgetrokken.</p>
      <p>Het verschil is de operationele kasstroom min de groepswinst. Aandelenbeloning kan dit verschil
        deels verklaren en wordt niet opnieuw afgetrokken. Hogere investeringen kunnen de vrije kasstroom
        verlagen. De cijfers alleen laten niet zien hoeveel daarvan voor groei is.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box">
      <table className={`table ${styles.kas}`}>
        <caption>Bedragen in miljoenen · Uitgaven positief weergegeven</caption>
        <thead><tr><th scope="col">Boekjaar</th>
          {reeks.map(({ jaar, kas }) => <th className="num" scope="col" key={jaar}>{jaar} {kas?.valuta}</th>)}
        </tr></thead>
        <tbody>{zichtbaar.map(([veld, naam]) => <tr key={veld} className={veld === "na_investeringen" ? styles.vrij : undefined}>
          <th scope="row">{naam}</th>
          {reeks.map(({ jaar, kas }) => <td className="num" key={jaar}>{bedrag(kas?.bedragen?.[veld])}
            {veld === "groepswinst" && kas?.winstbron && kas.winstbron.valuta !== kas.valuta && ` ${kas.winstbron.valuta}`}
          </td>)}
        </tr>)}</tbody>
      </table>
    </div>
      <div className="card-b">{reeks.toReversed().map(({ jaar, kas }) => kas?.bedragen &&
        <section key={jaar} className={styles.kasbron}>
          <h3>{jaar} · {kas.basis} · {kas.valuta} · {kas.start} t/m {kas.datum}</h3>
          <p>{analyse.bron} · {analyse.grondslag} · {kas.publicatie} · {kas.referentie}</p>
          <ul>{regels.map(([veld, naam]) => {
            const bron = veld === "groepswinst" && kas.winstbron;
            const posten = kas.bronnen?.[veld];
            const reden = kas.ontbreekt?.[veld];
            if (!posten && !reden && !kas.uitleg?.[veld]) return null;
            return <li key={veld}>{naam}{veld === "groepswinst" && ` (${kas.winstbasis})`} · {reden && `${reden}. `}
              {bron && <span>{bron.publicatie} · {bron.referentie} · {bron.start} t/m {bron.datum} · </span>}
              {Object.entries(posten ?? {}).map(([tag, waarde]) =>
                <span key={tag}>{tag} · {bedrag(waarde)} miljoen {bron ? bron.valuta : kas.valuta} </span>)}
              {kas.uitleg?.[veld]}
            </li>;
          })}</ul>
        </section>)}</div>
    </details>
  </div>;
}

function Bankrapport({ reeks, analyse }: Uitkomst & { reeks: Jaar[] }) {
  const { eenheid } = analyse;
  const toonGrafiek = reeks.some(r => r.ratio != null);
  const bedrag = bedragNotatie(reeks.flatMap(r => [r.rente, r.overig, r.inkomsten, r.kosten]));
  const kolommen: Kolom[] = [
    ["Netto rentebaten", r => <>{bedrag(r.rente)}<Bronpost rij={r} veld="rente"/></>],
    ["Overige baten", r => <>{bedrag(r.overig)}<Bronpost rij={r} veld="overig"/></>],
    ["Totale inkomsten", r => <>{bedrag(r.inkomsten)}<Bronpost rij={r} veld="inkomsten"/></>],
    ["Bedrijfskosten", r => <>{bedrag(r.kosten)}<Bronpost rij={r} veld="kosten"/></>],
  ];
  return <>
    <div className="card-b">
      <p>{analyse.duiding}</p>
      {toonGrafiek && <>
        <p className={styles.legenda}>
          <span><i className={styles.staaf}/>Bedrijfskosten</span>
          <span><i className={styles.geheel}/>Totale inkomsten = 100</span>
        </p>
        <Staven hoogte={200} geheel={100} staven={reeks.map((r, i) => ({
          jaar: r.jaar, waarde: r.ratio, tekst: procent(r, eenheid), breuk: i > 0 && !!r.breuk,
        }))}/>
      </>}
      <Breuken reeks={reeks}/>
    </div>
    <Bedragen reeks={reeks} kolommen={kolommen} analyse={analyse} open={!toonGrafiek}/>
  </>;
}

/** Waarom jaren aan weerszijden van een stippellijn niet zomaar vergelijkbaar zijn. */
function Breuken({ reeks }: { reeks: Jaar[] }) {
  return reeks.slice(1).map(({ jaar, breuk, waarschuwing }) => {
    const uitleg = breuk ? <><strong>{breuk.van}–{breuk.tot}</strong> · {breuk.uitleg}</> : waarschuwing;
    return uitleg && <p key={jaar} className={styles.breukuitleg}>{uitleg}</p>;
  });
}

type Kolom = [naam: string, cel: (r: Jaar) => React.ReactNode];

function Bronpost({ rij, veld }: { rij: Jaar; veld: string }) {
  const periode = rij.perioden?.[veld];
  const afwijkend = periode && (periode.valuta !== rij.valuta || periode.start !== rij.start || periode.datum !== rij.datum);
  const keuze = veld === "resultaat" && rij.onderbouwing?.resultaat;
  if (keuze && keuze.status !== "gerapporteerd") {
    const tags = rij.bronposten?.[veld] ?? [];
    const bedragen = tags.map(tag => keuze.posten?.[tag]);
    const bedrag = bedragNotatie(bedragen);
    const formule = (termen: [string, number][] = []) => termen.map(([tag, teken], i) => {
      const waarde = keuze.posten?.[tag];
      const getal = Number(waarde) < 0 ? `(${bedrag(waarde)})` : bedrag(waarde);
      return (teken < 0 ? " − " : i ? " + " : "") + getal;
    }).join("");
    return <small className={styles.herkomst}>
      {keuze.status}
      {keuze.reden && <> · {keuze.reden}</>}
      {keuze.controle ? <>
        {keuze.methode === "uitsplitsing" ? <>
          <br/>Bedrijfsresultaat uit de operationele posten
          <br/>{formule(keuze.berekening)} = {bedrag(rij.resultaat)}
          <br/>Controle vanuit de gerapporteerde winst
          <br/>{formule(keuze.tegenproef)} = {bedrag(keuze.controle)}
        </> : keuze.methode === "omzet_min_lasten_exclusief_rente" ? <>
          <br/>Omzet − totale lasten + rentelasten
          <br/>{bedrag(bedragen[0])} − {bedrag(bedragen[1])} + {bedrag(bedragen[2])}
          <br/>Vóór belasting + rentelasten − resultaat deelnemingen − rente en overige baten
          <br/>{bedrag(bedragen[3])} + {bedrag(bedragen[2])} − ({bedrag(bedragen[4])}) − ({bedrag(bedragen[5])}) = {bedrag(keuze.controle)}
        </> : <>
          <br/>Brutowinst − operationele lasten
          <br/>{bedrag(bedragen[0])} − ({bedrag(bedragen[1])})
          <br/>Vóór belasting − netto niet-operationeel
          <br/>{bedrag(bedragen[2])} − ({bedrag(bedragen[3])}) = {bedrag(keuze.controle)}
        </>}
        <br/>{keuze.rol}
        {tags.map(tag => <span key={tag}><br/>{tag} · {bedrag(keuze.posten?.[tag])}</span>)}
      </> : tags.length > 0 && <> · {tags.join(", ")}</>}
      {keuze.referentie && keuze.referentie !== rij.referentie && <><br/>{keuze.referentie} · {keuze.publicatie}</>}
      {afwijkend && <><br/>{periode.valuta} · {periode.start} t/m {periode.datum}</>}
    </small>;
  }
  const bronnen = rij.bronnen?.[veld];
  const namen = rij.bronposten?.[veld];
  return <>
    {keuze && <small className={styles.herkomst}>{keuze.status}{keuze.reden && <> · {keuze.reden}</>}</small>}
    {keuze && keuze.van && Object.entries(keuze.herindeling ?? {}).map(([post, waarde]) =>
      <small key={post} className={styles.herkomst}>{keuze.van} → {post} · {miljoen(waarde)} miljoen {rij.valuta}</small>)}
    {afwijkend && <small className={styles.herkomst}>{periode.valuta} · {periode.start} t/m {periode.datum}</small>}
    {bronnen && (bronnen.length > 1 || bronnen[0] !== rij.referentie)
      ? rij.opgaven?.filter(o => bronnen.includes(o.referentie) && o.bronposten[veld]).map(o =>
        <small key={o.referentie} className={styles.herkomst}>
          {o.bronposten[veld]?.join(", ")} · {o.referentie} {o.publicatie}
        </small>)
      : namen?.length ? <small className={`muted ${styles.herkomst}`}>{namen.join(", ")}</small> : null}
  </>;
}

/** Eén rij per boekjaar, het nieuwste bovenaan, zodat ook een lange reeks leesbaar blijft. */
function Bedragen({ reeks, kolommen, analyse, open, uitleg }: Uitkomst & {
  reeks: Jaar[]; kolommen: Kolom[]; open?: boolean; uitleg?: string;
}) {
  const bron = analyse.verslag ?? "Publicatie";
  return <details className={styles.bedragen} open={open}><summary>Bekijk bedragen</summary><div className="table-box">
      <table className={`table ${styles.tabel}`}>
        <caption>Bedragen in miljoenen · {uitleg ?? analyse.uitleg}</caption>
        <thead><tr>
          <th scope="col">Boekjaar</th>
          {kolommen.map(([naam]) => <th scope="col" className={styles.waarde} key={naam}>{naam}</th>)}
          {!uitleg && <th scope="col" className={styles.waarde}>{analyse.maat}</th>}
          <th scope="col">{bron}</th>
        </tr></thead>
        <tbody>{reeks.toReversed().map(r => <tr key={r.jaar}>
          <th scope="row">{r.jaar} {r.afwijkende_perioden && "Groep · "}{r.valuta}
            {r.start && <small className={`muted ${styles.herkomst}`}>{r.start} t/m {r.datum}</small>}
            {r.omloopbasis && r.omzet != null && <small className={styles.herkomst}>Omzet · {r.omloopbasis.valuta} ·
              {" "}{r.omloopbasis.start} t/m {r.omloopbasis.datum}</small>}
            {r.afwijkende_perioden?.ratio && <small className={styles.herkomst}>Inkomsten en kosten · {r.afwijkende_perioden.ratio.valuta} ·
              {" "}{r.afwijkende_perioden.ratio.start} t/m {r.afwijkende_perioden.ratio.datum}</small>}
            {r.afwijkende_perioden?.marge && <small className={styles.herkomst}>Marge · {r.afwijkende_perioden?.marge.valuta} ·
              {" "}{r.afwijkende_perioden?.marge.start} t/m {r.afwijkende_perioden?.marge.datum}</small>}</th>
          {kolommen.map(([naam, cel]) => <td className={styles.waarde} data-label={naam} key={naam}><div>{cel(r)}</div></td>)}
          {!uitleg && <td className={styles.waarde} data-label={analyse.maat}><div className={styles.uitkomst}>
            {r.reden ?? <strong>{procent(r, analyse.eenheid, 2) ?? "—"}</strong>}</div></td>}
          <td data-label={bron}><div>{r.referentie
            ? <>{r.publicatie}<small className={`muted ${styles.herkomst}`}>{r.referentie}</small></> : "—"}</div></td>
        </tr>)}</tbody>
      </table>
    </div></details>;
}

/** Per jaar een staaf van 100 omzet: kosten onderop, daarboven wat overblijft. Kosten boven 100 zijn het verlies. */
function Verdeling({ reeks, eenheid }: { reeks: Jaar[]; eenheid: string }) {
  const bekend = reeks.filter(r => r.marge != null);
  const max = Math.max(100, ...bekend.map(r => Number(r.kostenpercentage)));
  const schaal = 240 / max;
  const legenda = [
    ["kostprijs", "Kostprijs", bekend.some(r => r.verdeling)],
    ["overig", "Overige kosten per saldo", bekend.some(r => r.verdeling)],
    ["kosten", "Alle kosten", bekend.some(r => !r.verdeling)],
    ["verschil", "Sluit niet aan", bekend.some(r => Number(r.verdeling?.verschil) > 0)],
    ["over", "Blijft over", bekend.some(r => Number(r.marge) > 0)],
    ["verlies", "Verlies", max > 100],
  ] as const;

  return <>
    <p className={styles.legenda}>{legenda.map(([soort, naam, zichtbaar]) => zichtbaar &&
      <span key={soort}><i className={styles[soort]}/>{naam}</span>)}</p>
    <ol className={styles.staven}>{reeks.map((r, i) => {
      const marge = Number(r.marge);
      const delen: [keyof typeof styles, string, number][] = r.verdeling
        ? [["kostprijs", "Kostprijs", Number(r.verdeling.kostprijs)], ["overig", "Overige kosten per saldo", Number(r.verdeling.overig)],
          ["verschil", "Sluit niet aan", Number(r.verdeling.verschil)]]
        : [["kosten", "Alle kosten", Math.max(0, Number(r.kostenpercentage))]];
      let hoogte = 0;
      return <li key={r.jaar} className={i > 0 && r.breuk ? styles.breuk : undefined}>
        <div className={styles.vak} style={{ height: 272 }}>
          {r.marge != null && delen.map(([soort, naam, deel]) => {
            const van = hoogte;
            const tot = hoogte += deel;
            return deel > 0 && <span key={soort} className={`${styles.deel} ${styles[soort]}`}
              style={{ top: 28 + (max - tot) * schaal, height: (tot - van) * schaal }}>
              <span className="visually-hidden">{naam} </span>
              <span className={(tot - van) * schaal < 18 ? "visually-hidden" : styles.getal}>{percentage(deel)}</span>
            </span>;
          })}
          {r.marge != null && marge !== 0 && <span className={`${styles.deel} ${marge > 0 ? styles.over : styles.verlies}`}
            style={{ top: 28 + (max - Math.max(100, Number(r.kostenpercentage))) * schaal, height: (marge > 0 ? Math.min(100, marge) : -marge) * schaal }}/>}
          {max > 100 && <i className={styles.nul} style={{ top: 28 + (max - 100) * schaal }}/>}
          <i className={styles.nul} style={{ top: 268 }}/>
          <strong style={{ top: r.marge == null ? 243 : 3 + (max - Math.max(100, Number(r.kostenpercentage))) * schaal }}>
            {procent(r, eenheid) ?? "—"}</strong>
        </div>
        <span>{r.jaar}</span>
      </li>;
    })}</ol>
  </>;
}

/** Eén staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje.
    Met een geheel staat elke staaf in een kader van die hoogte. */
function Staven({ staven, hoogte = 64, geheel = 0, eenRij = false }: {
  hoogte?: number;
  eenRij?: boolean;
  geheel?: number;
  staven: { jaar: number; waarde?: string | null; tekst?: string; breuk?: boolean; klasse?: string }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(geheel, ...waarden);
  const min = Math.min(0, ...waarden);
  const schaal = hoogte / (max - min || 1);
  const nul = 28 + max * schaal;

  return <ol className={`${styles.staven}${eenRij ? ` ${styles.eenrij}` : ""}`}>
    {staven.map(({ jaar, waarde, tekst, breuk, klasse }) => {
      const getal = waarde == null ? undefined : Number(waarde);
      const lengte = Math.abs(getal ?? 0) * schaal;
      const onder = getal != null && getal < 0;
      return <li key={jaar} className={breuk ? styles.breuk : undefined}>
        <div className={styles.vak} style={{ height: hoogte + (min < 0 ? 56 : 32) }}>
          <i className={styles.nul} style={{ top: nul }}/>
          {getal != null && geheel > 0 && <i className={styles.geheel}
            style={{ top: nul - geheel * schaal, height: geheel * schaal }}/>}
          {getal != null && <i className={`${styles.staaf} ${klasse ?? ""}`}
            style={{ top: onder ? nul : nul - lengte, height: Math.max(lengte, 1) }}/>}
          <span style={{ top: onder ? nul + lengte + 4 : nul - Math.max(lengte, getal == null ? 0 : geheel * schaal) - 25 }}>{getal == null ? "—" : tekst}</span>
        </div>
        {jaar}
      </li>;
    })}
  </ol>;
}

function Rendement({ analyse, kaart, ontleding }: Uitkomst & { kaart: Kaart; ontleding?: Periodecijfers["ontleding"] }) {
  const reeks = analyse.jaren;
  const posten: [Post, string][] = "posten" in kaart ? kaart.posten :
    [[kaart.resultaat, kaart.teller], [kaart.baten, kaart.inkomsten]];
  const bedrag = bedragNotatie(reeks.flatMap(r => [
    ...posten.map(([veld]) => r[veld]), r.kapitaal?.gemiddeld,
    ...Object.values(r.begin?.kwartaal?.bronposten ?? {}),
    ...[r.begin, r.eind].flatMap(s => [s?.segmentactiva?.afgestoten, s?.voortgezet?.afgestoten.activa, s?.voortgezet?.afgestoten.kortlopend]),
    ...[r.begin, r.eind, r.omloopbasis?.begin, r.omloopbasis?.eind].flatMap(s => (s?.opgaven ?? [s]).flatMap(bron =>
      Object.values(bron?.bronposten ?? {}).filter(v => Number.isFinite(Number(v))))),
  ]));
  function balans(r: Jaar, kant: "begin" | "eind", omloop = false) {
    const stand = omloop ? r.omloopbasis?.[kant] : r[kant];
    const cijfers = omloop ? r.kapitaal?.omloopbasis : r.kapitaal;
    if (!stand) return "—";
    const deel = stand.voortgezet;
    const segment = stand.segmentactiva;
    return <>
      <strong>{omloop && "Omloop · "}{bedrag(cijfers?.[kant])} {stand.valuta}</strong>
      <small className={styles.herkomst}>{stand.datum}</small>
      {stand.vermogen != null && <small className={styles.herkomst}>Eigen vermogen {bedrag(stand.vermogen)}</small>}
      {deel ? <small className={styles.herkomst}>
        Voortgezette activiteiten · groep min afgestoten activiteiten
        <br/>Activa {bedrag(stand.activa)} − {bedrag(deel.afgestoten.activa)} = {bedrag(deel.activa)}
        <br/>Kortlopende verplichtingen {bedrag(stand.kortlopend)} − {bedrag(deel.afgestoten.kortlopend)} = {bedrag(deel.kortlopend)}
        <br/>{deel.via_segment ? "SegmentDiscontinuedOperationsMember" : "Uitsplitsing"} · {deel.referentie}
      </small> : segment ? <small className={styles.herkomst}>
        Activa voortgezette activiteiten · {segment.valuta}
        <br/>Groep − afgestoten activiteiten
        <br/>{bedrag(segment.groep)} − {bedrag(segment.afgestoten)} = {bedrag(segment.voortgezet)}
        <br/>Kortlopende verplichtingen onbekend
        <br/>us-gaap:Assets · SegmentDiscontinuedOperationsMember
        <br/>{segment.referentie}
      </small> : deel === null ? <small className={styles.herkomst}>Geen bevestigde uitsplitsing voor de voortgezette activiteiten</small> : <>
        {stand.activa != null && <small className={styles.herkomst}>Totale activa {bedrag(stand.activa)}</small>}
        {stand.kortlopend != null && <small className={styles.herkomst}>Kortlopende verplichtingen {bedrag(stand.kortlopend)}
          {stand.afgeleid?.["ifrs-full:CurrentLiabilities"] && " · inclusief de afzonderlijk vermelde verplichtingen van onderdelen die te koop staan"}
        </small>}
      </>}
      {stand.leaseverschil && <small className={styles.herkomst}>Leasegrondslag wijkt af · buiten het gemiddelde</small>}
      {stand.kwartaal && <small className={styles.herkomst}>
        Groepsbalans aan het einde van het eerste kwartaal · {stand.kwartaal.datum} · {stand.valuta}
        <br/>{stand.kwartaal.referentie} · {stand.kwartaal.publicatie}
        {Object.entries(stand.kwartaal.bronposten).map(([naam, waarde]) =>
          <span key={naam}><br/>{naam} {bedrag(waarde)}</span>)}
      </small>}
      {(stand.opgaven ?? [stand]).map(bron => <div key={`${bron.referentie}-${bron.valuta}`}>
        <small className={styles.herkomst}>{bron.valuta} · {bron.referentie} {bron.publicatie ??
          (bron.bekend_op && `bekend op ${bron.bekend_op}`)}</small>
        {Object.entries(bron.bronposten).map(([naam, waarde]) =>
          <small key={naam} className={styles.herkomst}>{naam} {Number.isFinite(Number(waarde)) ? bedrag(waarde) : waarde}</small>)}
      </div>)}
    </>;
  }
  const kolommen: Kolom[] = posten.map(([veld, naam]) =>
    [naam, r => <>{bedrag(r[veld])}<Bronpost rij={r} veld={veld}/></>]);
  kolommen.push(
    ["Beginstand", r => <>{balans(r, "begin")}{r.omloopbasis && balans(r, "begin", true)}</>],
    ["Eindstand", r => <>{balans(r, "eind")}{r.omloopbasis && balans(r, "eind", true)}</>],
    ["Gemiddelde", r => <>{bedrag(r.kapitaal?.gemiddeld)} {r.valuta}
      {r.omloopbasis && <div>Omloop · {bedrag(r.kapitaal?.omloopbasis?.gemiddeld)} {r.omloopbasis.valuta}</div>}</>],
  );
  for (const [veld, naam, eenheid] of kaart.maten) {
    kolommen.push([naam, r => {
      const waarde = r.kapitaal?.[veld].waarde;
      return waarde == null ? "—" : <strong>{percentage(Number(waarde), 2)}{eenheid}</strong>;
    }]);
  }
  return <div className="card">
    <div className="card-h"><h2>{"titel" in kaart ? kaart.titel : `Rendement op ${kaart.basis} vóór belasting`}</h2></div>
    <div className="card-b">
      <p>{kaart.toelichting} {!("posten" in kaart) && "Rendement op kapitaal en rendement op eigen vermogen van banken zijn niet onderling vergelijkbaar."}</p>
      {ontleding ? <Index ontleding={ontleding} kaart={kaart}/> : kaart.maten.map(([veld, naam, eenheid]) => {
        const staven = reeks.map((r, i) => {
          const waarde = r.kapitaal?.[veld].waarde;
          return { jaar: r.jaar, waarde, breuk: i > 0 && !!r.kapitaal?.[veld].breuk, tekst: waarde == null ? undefined : percentage(Number(waarde)) + eenheid };
        });
        const redenen = perTekst(reeks.flatMap(r => {
          const reden = r.kapitaal?.[veld].reden;
          return reden ? [[String(r.jaar), reden] as [string, string]] : [];
        }));
        return <div key={veld}>
          <h3>{naam}</h3>
          {staven.some(s => s.waarde != null) && <Staven staven={staven}/>}
          <Breuken reeks={reeks.map(r => ({ jaar: r.jaar, breuk: r.kapitaal?.[veld].breuk }))}/>
          {redenen.map(([jaren, tekst]) => <p key={tekst}>{jaren} · {tekst}</p>)}
        </div>;
      })}
    </div>
    <Bedragen analyse={analyse} reeks={reeks} kolommen={kolommen}
      uitleg={"posten" in kaart ? kaart.uitleg : `Gemiddeld ${kaart.basis} = (beginstand + eindstand) / 2. Rendement = 100 × ${kaart.teller.toLowerCase()} / gemiddeld ${kaart.basis}. Beide factoren geven het bedrag per 100.`}/>
  </div>;
}

const MIN = "\u2212";

/** Een richting staat in tekens, niet alleen in kleur. */
function metTeken(waarde: number, tekst: string) {
  return waarde > 0 ? `+${tekst}` : waarde < 0 ? `${MIN}${tekst.replace(/^-/, "")}` : tekst;
}

function bereik(jaren?: number[]) {
  if (!jaren?.length) return "";
  const [laag, hoog] = [Math.min(...jaren), Math.max(...jaren)];
  return laag === hoog ? String(laag) : `${laag}–${hoog}`;
}

function miljoen(waarde?: string | number) {
  return afgerond(String(waarde)).replace(/^-/, MIN);
}

/** Bovenaan: elk kerncijfer met een vergelijkingspunt, zodat beter of slechter ook zonder kleur leesbaar is. */
function Kerncijfers({ cijfers }: { cijfers: Periodecijfers }) {
  const { marge, rendement, kas_per_winst: kas, vrije_kasstroom: vrij } = cijfers;
  const [eerste, laatste] = cijfers.jaren;
  const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;
  return <ul className={styles.kerncijfers} aria-label={`Kerncijfers ${eerste}–${laatste}`}>
    <li className="card">
      <span className="muted">Operationele marge {marge.jaar}</span>
      {marge.waarde ? <strong>{percentage(Number(marge.waarde))}%</strong> : ontbreekt}
      {marge.reden && <small>{marge.reden}</small>}
      {marge.verschil != null
        ? <small>{metTeken(Number(marge.verschil), percentage(Math.abs(Number(marge.verschil))))} procentpunt
          ten opzichte van {marge.vorig_jaar} ({percentage(Number(marge.vorige))}%)</small>
        : marge.verschil_reden && <small>Vergelijking met {marge.vorig_jaar} niet vast te stellen: {marge.verschil_reden}</small>}
      {marge.voorbehoud && <small className={styles.voorbehoud}>Let op: {marge.voorbehoud}</small>}
      {marge.gemiddeld && <small>Gemiddeld {percentage(Number(marge.gemiddeld))}% over {bereik(marge.gemiddeld_jaren)}
        {Object.keys(marge.ontbreekt).length > 0 && ` (zonder ${opsomming.format(Object.keys(marge.ontbreekt))})`}</small>}
    </li>
    <li className="card">
      <span className="muted">Rendement op aangewend kapitaal {rendement.jaar}</span>
      {rendement.waarde ? <strong>{percentage(Number(rendement.waarde))}%</strong> : ontbreekt}
      {rendement.waarde_reden && <small>{rendement.waarde_reden}</small>}
      {rendement.eerste_jaar !== rendement.jaar && (rendement.eerste
        ? <small>In {rendement.eerste_jaar}: {percentage(Number(rendement.eerste))}%</small>
        : <small>Vergelijking met {rendement.eerste_jaar} niet vast te stellen: {rendement.eerste_reden}</small>)}
    </li>
    <li className="card">
      <span className="muted">Operationele kasstroom / groepswinst {bereik(kas.jaren)}</span>
      {kas.verhouding ? <strong>{percentage(Number(kas.verhouding))}%</strong> : ontbreekt}
      {kas.totalen && <small>{miljoen(kas.totalen.operationeel)} tegenover {miljoen(kas.totalen.groepswinst)} miljoen {kas.valuta}</small>}
      {kas.reden && <small>{kas.reden}</small>}
      {kas.uitgesloten && Object.keys(kas.uitgesloten).length > 0 &&
        <small>Telt niet mee: {opsomming.format(Object.keys(kas.uitgesloten).sort())} (zie Van winst naar kas)</small>}
    </li>
    <li className="card">
      <span className="muted">Vrije kasstroom volgens Morningstar {vrij.jaar}</span>
      {vrij.bedrag != null ? <strong>{miljoen(vrij.bedrag)} <small>miljoen {vrij.valuta}</small></strong> : ontbreekt}
      {vrij.reden && <small>{vrij.reden}</small>}
      {vrij.vorige && <small>{vrij.vorig_jaar}: {miljoen(vrij.vorige.bedrag)} miljoen {vrij.vorige.valuta}
        {vrij.verschil != null && <> · {metTeken(Number(vrij.verschil), miljoen(Math.abs(Number(vrij.verschil))))}
          {vrij.groei != null && ` (${metTeken(Number(vrij.groei), percentage(Math.abs(Number(vrij.groei)), 0))}%)`}</>}</small>}
      {vrij.verschil_reden && <small>Verandering ten opzichte van {vrij.vorig_jaar} niet vast te stellen: {vrij.verschil_reden}</small>}
      {vrij.groei_reden && <small>Groeipercentage niet te berekenen: {vrij.groei_reden}</small>}
    </li>
    <li className={`card ${styles.prijs}`}>
      <span className="muted">Prijs</span>
      <strong className={styles.ontbreekt}>Nog niet berekend</strong>
      <small>Koers en waarde per aandeel volgen in een latere stap.</small>
    </li>
  </ul>;
}

const LIJNEN: Record<Maat, { naam: string; streep?: string; eenheid: string }> = {
  rendement: { naam: "Rendement", eenheid: "%" },
  omloop: { naam: "Omloop", streep: "7 4", eenheid: "" },
  marge: { naam: "Marge", streep: "1.5 4", eenheid: "%" },
};

function Lijnvoorbeeld({ maat }: { maat: Maat }) {
  return <svg width="28" height="10" aria-hidden="true" className={styles[`lijn_${maat}`]}>
    <line x1="1" y1="5" x2="27" y2="5" strokeDasharray={LIJNEN[maat].streep}/>
  </svg>;
}

/** Breedte van het element in pixels, zodat tekst in een SVG op elk scherm even groot blijft. */
function useBreedte(standaard: number) {
  const ref = useRef<SVGSVGElement>(null);
  const [breedte, zetBreedte] = useState(standaard);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const waarnemer = new ResizeObserver(([meting]) => {
      if (meting) zetBreedte(Math.max(280, Math.round(meting.contentRect.width)));
    });
    waarnemer.observe(element);
    return () => waarnemer.disconnect();
  }, []);
  return [ref, breedte] as const;
}

/** Rendement, marge en omloop als index op het eerste getoonde jaar, met de ontleding van de verandering. */
function Index({ ontleding, kaart }: { ontleding: Periodecijfers["ontleding"]; kaart: Kaart }) {
  const { maten, basisjaar, jaar: eindjaar, bijdrage } = ontleding;
  const jaren = Array.from({ length: eindjaar - basisjaar + 1 }, (_, i) => basisjaar + i);
  const volgorde: Maat[] = ["rendement", "omloop", "marge"];
  const waarden = volgorde.flatMap(m => Object.values(maten[m].index ?? {}).flatMap(w => w == null ? [] : [Number(w)]));
  const [svg, breed] = useBreedte(640);
  // De schaal omvat 100 en alle waarden, ook negatieve; nul alleen als een waarde eronder komt.
  const hoog = Math.max(100, ...waarden);
  const laag = Math.min(100, ...waarden);
  const rand = (hoog - laag) * 0.08 || 10;
  const [hoogte, links, rechts, boven, onder] = [240, 40, breed < 520 ? 110 : 150, 12, 28];
  const x = (j: number) => links + (jaren.length > 1 ? (j - basisjaar) / (jaren.length - 1) : 0.5) * (breed - links - rechts);
  const [top, bodem] = [hoog + rand, laag - rand];
  const y = (w: number) => boven + (top - w) / (top - bodem) * (hoogte - boven - onder);
  // Een schaalgetal dat te dicht bij een ander staat, vervalt; 100 en de hoogste waarde gaan voor.
  const stappen = [100, hoog, ...(bodem < 0 && top > 0 ? [0] : []), laag]
    .reduce<number[]>((gekozen, w) => gekozen.some(g => Math.abs(y(g) - y(w)) < 14) ? gekozen : [...gekozen, w], []);
  const waarschuwingen = volgorde.flatMap(m => maten[m].waarschuwingen.map(w => ({ ...w, maat: m })));
  const eindpunten = volgorde.flatMap(m => {
    const w = maten[m].index?.[eindjaar];
    return w == null ? [] : [{ maat: m, w: Number(w) }];
  }).sort((a, b) => b.w - a.w);
  // Labels rechts naast het eindpunt schuiven uit elkaar als ze elkaar raken.
  const labelY: Partial<Record<Maat, number>> = {};
  let vorige = -Infinity;
  for (const { maat, w } of eindpunten) vorige = labelY[maat] = Math.max(y(w), vorige + 14);
  // Op een smal scherm krijgt niet elk jaar een label; het eerste en het nieuwste jaar blijven.
  const stap = Math.ceil(36 / ((breed - links - rechts) / Math.max(1, jaren.length - 1)));
  const toonJaar = (j: number) => j === eindjaar || ((j - basisjaar) % stap === 0 && eindjaar - j >= stap);
  const naam = (m: Maat) => kaart.maten.find(([v]) => v === m)?.[1] ?? LIJNEN[m].naam;
  const waarde = (m: Maat, w: string | null) => w == null ? "—"
    : percentage(Number(w)).replace(/^-/, MIN) + LIJNEN[m].eenheid;

  return <>
    <h3>Welke factor draagt het rendement? <small className="muted">rendement = marge × omloop · index, {basisjaar} = 100</small></h3>
    <p>{zin(ontleding)}</p>
    <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.index} role="img"
      aria-label={`Index van rendement, omloop en marge, ${basisjaar} = 100`}>
      {stappen.map(w => <g key={w}>
        <line x1={links} x2={breed - rechts} y1={y(w)} y2={y(w)}
          className={w === 100 ? styles.referentie : styles.raster}/>
        <text x={links - 6} y={y(w) + 4} textAnchor="end">{Math.round(w)}</text>
      </g>)}
      {waarschuwingen.map(({ jaar, maat }) => <line key={`${maat}-${jaar}`} x1={x(jaar - 0.5)} x2={x(jaar - 0.5)}
        y1={boven} y2={hoogte - onder} className={styles.waarschuwing}/>)}
      {jaren.filter(toonJaar).map(j => <text key={j} x={x(j)} y={hoogte - 8} textAnchor="middle"
        fontWeight={j === eindjaar ? 700 : 400}>{j}</text>)}
      {volgorde.map(m => {
        const index = maten[m].index;
        if (!index) return null;
        // Een ontbrekend jaar onderbreekt de lijn.
        const segmenten: [number, number][][] = [[]];
        for (const j of jaren) {
          const w = index[j];
          if (w == null) segmenten.push([]);
          else segmenten.at(-1)!.push([x(j), y(Number(w))]);
        }
        return <g key={m} className={styles[`lijn_${m}`]}>
          {segmenten.filter(d => d.length > 1).map((d, i) =>
            <polyline key={i} points={d.map(p => p.join(",")).join(" ")} strokeDasharray={LIJNEN[m].streep}/>)}
          {segmenten.filter(d => d.length === 1).map((d, i) => <circle key={i} cx={d[0]![0]} cy={d[0]![1]} r={3}/>)}
          {labelY[m] != null && <text x={breed - rechts + 6} y={labelY[m]! + 4}>
            {LIJNEN[m].naam.toLowerCase()} {Math.round(Number(index[eindjaar]))}</text>}
        </g>;
      })}
    </svg>
    <ul className={styles.indexlegenda}>{volgorde.map(m => {
      const r = maten[m];
      return <li key={m}><Lijnvoorbeeld maat={m}/> <strong>{naam(m)}</strong>{" "}
        {basisjaar} {waarde(m, r.begin)} → {eindjaar} {waarde(m, r.eind)}
        {r.index_reden && <> · geen index{r.begin == null ? `: ${basisjaar} ontbreekt (zie hieronder)` : `: ${r.index_reden}`}</>}
      </li>;
    })}</ul>
    {volgorde.map(m => perTekst(Object.entries(maten[m].ontbreekt)).map(([jaren, tekst]) =>
      <p key={`${m}-${tekst}`}>{naam(m)} · {jaren} · {tekst}</p>))}
    {waarschuwingen.map(({ maat, van, tot, uitleg }) =>
      <p key={`${maat}-${tot}`} className={styles.breukuitleg}><strong>{naam(maat)} · {van}–{tot}</strong> · {uitleg}</p>)}
    {bijdrage.reden == null && <p className="muted">Dit verklaart de cijfers, niet de oorzaken.</p>}
  </>;
}

/** De verdeling van de rendementsverandering in één zin, met de beperkingen erbij. */
function zin({ maten, bijdrage, basisjaar, jaar, beperkte_overgangen: beperkt }: Periodecijfers["ontleding"]) {
  const { begin, eind } = maten.rendement;
  const verloop = begin && eind
    ? `Het rendement ging van ${percentage(Number(begin))}% in ${basisjaar} naar ${percentage(Number(eind))}% in ${jaar}. ` : "";
  // Per jaarovergang één voorbehoud, met de concrete beperking uit de analyse.
  const voorbehoud = beperkt.map(({ van, tot, maten, uitleg }) =>
    ` Let op: ${van}–${tot} beperkt de vergelijking van ${opsomming.format(maten)}. ${uitleg.join(" ")}`).join("")
    + (beperkt.length ? " Dat deel van de verandering komt niet zonder meer uit de bedrijfsvoering." : "");
  if (bijdrage.reden || !bijdrage.richting) return verloop + (bijdrage.reden ?? "") + voorbehoud;
  const richting = bijdrage.richting;
  const namen = { omloop: "omloop", marge: "marge" } as const;
  const gelijk = (["omloop", "marge"] as const).filter(m => richting[m] === "gelijk");
  const delen = (["omloop", "marge"] as const).filter(m => richting[m] !== "gelijk")
    .map(m => ({ m, aandeel: Number(bijdrage[m]) }))
    .sort((a, b) => Math.abs(b.aandeel) - Math.abs(a.aandeel))
    .map(({ m, aandeel }) => `${percentage(100 * aandeel).replace(/^-/, MIN)}% uit de ${richting[m]}e ${namen[m]}`);
  const tegen = (["omloop", "marge"] as const).some(m => Number(bijdrage[m]) < 0)
    ? " Een negatief aandeel betekent dat die factor de andere kant op werkte." : "";
  const stil = gelijk.map(m => ` De ${namen[m]} bleef gelijk.`).join("");
  return `${verloop}Van de ${bijdrage.rendement} komt ${delen.join(" en ")}.${stil}${tegen}${voorbehoud}`;
}

/** Van operationele kasstroom via bruto investeringen naar vrije kasstroom voor het nieuwste jaar. */
function Waterval({ rij }: { rij: Jaar }) {
  const kas = rij.kas;
  const b = kas?.bedragen ?? {};
  const deel = b.na_investeringen == null && b.na_materieel != null;
  const [op, inv, vrij] = [b.operationeel, deel ? b.materieel : b.investeringen, deel ? b.na_materieel : b.na_investeringen];
  const beloning = b.beloning != null && <p className={styles.beloning}>
    <strong>Aandelenbeloning {miljoen(b.beloning)} miljoen {kas?.valuta}</strong>
    {" "}drukt de winst zonder dezelfde kasuitgave. Dit bedrag is niet opnieuw afgetrokken.</p>;
  if (op == null || inv == null || vrij == null) return <div>
    <h3>Wat blijft over na investeringen? {rij.jaar}</h3>
    <p>Geen waterval voor {rij.jaar}: {[op == null && "operationele kasstroom", inv == null && "bruto investeringen"]
      .filter(Boolean).join(" en ") || "vrije kasstroom"} ontbreekt{kas?.ontbreekt?.investeringen && ` (${kas.ontbreekt.investeringen})`}.</p>
    {beloning}
  </div>;
  const getallen = [Number(op), Number(vrij)];
  const hoog = Math.max(0, ...getallen);
  const laag = Math.min(0, ...getallen);
  const hoogte = 140;
  const y = (w: number) => 24 + (hoog - w) / (hoog - laag || 1) * hoogte;
  const staven: [string, number, number, string | undefined, string][] = [
    ["Operationele kasstroom", 0, Number(op), styles.kasstroom, miljoen(op)],
    [deel ? "Materiële aankopen" : "Bruto investeringen", Number(vrij), Number(op), styles.investering, `${MIN}${miljoen(inv).replace(MIN, "")}`],
    [deel ? "Tussenstand" : "Vrije kasstroom", 0, Number(vrij), styles.vrijekas, miljoen(vrij)],
  ];
  return <div>
    <h3>{deel ? "Kas na materiële aankopen" : "Wat blijft over na investeringen?"} {rij.jaar} <small className="muted">miljoenen {kas?.valuta}</small></h3>
    <ol className={styles.waterval} style={{ height: hoogte + 72 }}>
      {staven.map(([naam, van, tot, soort, tekst]) => {
        const boven = y(Math.max(van, tot));
        return <li key={naam}>
          <span className={styles.wbedrag} style={{ top: boven - 20 }}>{tekst}</span>
          <i className={soort} style={{ top: boven, height: Math.max(1, Math.abs(y(van) - y(tot))) }}/>
          <i className={styles.nul} style={{ top: y(0) }}/>
          <span className={styles.wnaam}>{naam}</span>
        </li>;
      })}
    </ol>
    <p>{miljoen(op)} {MIN} {miljoen(inv).replace(MIN, "")} = {miljoen(vrij)} miljoen {kas?.valuta}</p>
    {deel && <p>De volledige vrije kasstroom is onbekend. {kas?.ontbreekt?.investeringen}</p>}
    {beloning}
  </div>;
}

/** Operationele kasstroom min groepswinst per meegeteld jaar, vanaf één nullijn. */
function Kasverschil({ reeks, vergelijking }: { reeks: Jaar[]; vergelijking: Partial<Kasvergelijking> }) {
  const mee = new Set(vergelijking.jaren ?? []);
  const uitgesloten = vergelijking.uitgesloten ?? {};
  const staven = reeks.map(({ jaar, kas }) => {
    const waarde = mee.has(jaar) ? kas?.bedragen?.verschil : undefined;
    const getal = Number(waarde);
    return { jaar, waarde, klasse: waarde == null ? undefined : getal < 0 ? styles.negatief : styles.positief,
      tekst: waarde == null ? undefined : getal < 0 ? `▼ ${miljoen(waarde)}` : miljoen(waarde) };
  });
  // Bedraglabels vragen ongeveer 44 pixels per staaf; daaronder liggen de staven.
  return <div className={`${styles.kasverschil}${staven.length > 5 ? ` ${styles.veel}` : ""}`}>
    <h3>Kasstroom min groepswinst <small className="muted">miljoenen {vergelijking.valuta}</small></h3>
    {staven.some(s => s.waarde != null) && <>
      <div className={styles.staand}><Staven hoogte={80} eenRij staven={staven}/></div>
      <Smal staven={staven}/>
    </>}
    {perTekst(reeks.flatMap(({ jaar }) => uitgesloten[jaar] ? [[String(jaar), uitgesloten[jaar]] as [string, string]] : []))
      .map(([jaren, reden]) => <p key={reden}>{jaren} · Telt niet mee · {reden}</p>)}
  </div>;
}

/** Smalle grafiek: staande staven vanaf één nullijn; jaar- en bedraglabels staan verticaal en passen zo in elke kolom. */
function Smal({ staven }: { staven: { jaar: number; waarde?: string | null; tekst?: string; klasse?: string }[] }) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const hoog = Math.max(0, ...waarden);
  const laag = Math.min(0, ...waarden);
  const [plot, label] = [120, 64];
  const schaal = plot / (hoog - laag || 1);
  const nul = label + hoog * schaal;
  const totaal = nul + Math.abs(laag) * schaal + (laag < 0 ? label : 8);
  return <ol className={styles.smal}>
    {staven.map(({ jaar, waarde, tekst, klasse }) => {
      const getal = waarde == null ? undefined : Number(waarde);
      const lengte = Math.abs(getal ?? 0) * schaal;
      const onder = getal != null && getal < 0;
      return <li key={jaar}>
        <div className={styles.vak} style={{ height: totaal }}>
          <i className={styles.nul} style={{ top: nul }}/>
          {getal != null && <i className={`${styles.staaf} ${klasse ?? ""}`}
            style={{ top: onder ? nul : nul - lengte, height: Math.max(lengte, 1) }}/>}
          {/* Een gedraaid ▼ wijst omhoog: hier geven de neerwaartse staaf en het minteken de richting. */}
          {getal == null ? <span className={styles.leeg} style={{ top: nul - 20 }}>—</span>
            : <span className={styles.staand_label} style={onder ? { top: nul + lengte + 4 } : { bottom: totaal - (nul - lengte) + 4 }}>
              {tekst?.replace(/^[▲▼] /, "")}</span>}
        </div>
        <span className={styles.staand_label}>{jaar}</span>
      </li>;
    })}
  </ol>;
}
