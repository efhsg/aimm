import Link from "next/link";
import { useEffect, useState } from "react";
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
    methode?: "omzet_min_lasten_exclusief_rente";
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
type Uitkomst = { analyse: {
  winstkwaliteit?: {
    regels: [string, string][];
    perioden: Record<number, Kasvergelijking & { aanvullend: Kasvergelijking }>;
  };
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
    <p>{aandeel.naam} · {aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs}</p>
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
    {(!analyse?.kapitaal || analyse.vraag) && <div className="card">
      <div className="card-h"><h2>{analyse?.vraag ?? "Jaarcijfers"}</h2>{analyse && !analyse.reden && nieuwste && <p className={styles.nieuwste}>
        <span className="muted">{analyse.maat} {nieuwste.jaar}</span> {procent(nieuwste, analyse.eenheid)
          ? <strong>{procent(nieuwste, analyse.eenheid)}</strong> : <span className={styles.ontbreekt}>Ontbreekt</span>}</p>}</div>
      {analyse && (analyse.reden
        ? <div className="card-b">{analyse.reden}</div>
        : <Rapport analyse={analyse}/>)}
    </div>}
    {analyse?.kapitaal && <Rendement analyse={analyse} kaart={analyse.kapitaal}/>}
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
  return [...groepen].map(([tekst, jaren]) => [opsomming.format(jaren), tekst] as const);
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
        <Staven staven={reeks.map((r, i) => ({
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
  return <div className="card">
    <div className="card-h"><h2>Van winst naar kas</h2></div>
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
    <div className="card-b">
      {vergelijkingen.map(([maat, { jaren, uitgesloten, totalen, valuta }]) => <div key={maat}>
        <p><strong>{maat === "vrij" && "Aanvullend · "}{namen[maat]}</strong> · {totalen
          ? <>Totaal {bedrag(totalen[maat])} tegenover {bedrag(totalen.groepswinst)} miljoen {valuta} groepswinst
            {" "}({opsomming.format(jaren.map(String))}).</>
          : <>Geen totalen. {jaren.length ? `Alleen ${jaren[0]} is vergelijkbaar.` : "Geen vergelijkbare jaren."}</>}</p>
        {perTekst(Object.entries(uitgesloten)).map(([jaar, reden]) =>
          <p key={reden}>{jaar} · Uitgesloten · {reden}</p>)}
      </div>)}
      {!naLeases && <p>Kas na leases en rente is onbekend. {reeks.some(r => r.kas?.bedragen?.na_investeringen != null)
        ? "De resterende leasebetalingen zijn niet vastgesteld." : "Zie de ontbrekende bedragen hierboven."}</p>}
      <p>Vrije kasstroom is de operationele kasstroom min de bruto investeringen.
        Betalingen onder financiering zijn daar nog niet van afgetrokken.</p>
      <p>Het verschil is de operationele kasstroom min de groepswinst. Aandelenbeloning kan dit verschil
        deels verklaren en wordt niet opnieuw afgetrokken. Hogere investeringen kunnen de vrije kasstroom
        verlagen. De cijfers alleen laten niet zien hoeveel daarvan voor groei is.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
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
    return <small className={styles.herkomst}>
      {keuze.status}
      {keuze.reden && <> · {keuze.reden}</>}
      {keuze.controle ? <>
        {keuze.methode === "omzet_min_lasten_exclusief_rente" ? <>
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
    {keuze && <small className={styles.herkomst}>{keuze.status}</small>}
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
function Staven({ staven, hoogte = 64, geheel = 0 }: {
  hoogte?: number;
  geheel?: number;
  staven: { jaar: number; waarde?: string | null; tekst?: string; breuk?: boolean }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(geheel, ...waarden);
  const min = Math.min(0, ...waarden);
  const schaal = hoogte / (max - min || 1);
  const nul = 28 + max * schaal;

  return <ol className={styles.staven}>
    {staven.map(({ jaar, waarde, tekst, breuk }) => {
      const getal = waarde == null ? undefined : Number(waarde);
      const lengte = Math.abs(getal ?? 0) * schaal;
      const onder = getal != null && getal < 0;
      return <li key={jaar} className={breuk ? styles.breuk : undefined}>
        <div className={styles.vak} style={{ height: hoogte + (min < 0 ? 56 : 32) }}>
          <i className={styles.nul} style={{ top: nul }}/>
          {getal != null && geheel > 0 && <i className={styles.geheel}
            style={{ top: nul - geheel * schaal, height: geheel * schaal }}/>}
          {getal != null && <i className={styles.staaf}
            style={{ top: onder ? nul : nul - lengte, height: Math.max(lengte, 1) }}/>}
          <span style={{ top: onder ? nul + lengte + 4 : nul - Math.max(lengte, getal == null ? 0 : geheel * schaal) - 25 }}>{getal == null ? "—" : tekst}</span>
        </div>
        {jaar}
      </li>;
    })}
  </ol>;
}

function Rendement({ analyse, kaart }: Uitkomst & { kaart: Kaart }) {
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
        {stand.kortlopend != null && <small className={styles.herkomst}>Kortlopende verplichtingen {bedrag(stand.kortlopend)}</small>}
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
      {kaart.maten.map(([veld, naam, eenheid]) => {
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
