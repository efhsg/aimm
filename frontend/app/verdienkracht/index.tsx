import { Fragment, useEffect, useState, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { Bespreek, Kaartvak, Kwaliteitsoordeel, type Kaart } from "../dialoog/kaarten";
import { Melding } from "../melding";
import { AlleenScherm } from "../tekstvorm";
import { Ophaalmelding, Verslagmelding, Verslagverwachting } from "../verslagmelding";
import { kasbedrag, kasgrens, markering, winstvaluta } from "./kasmaat";
import type { Jaarcijfers } from "./jaarcijfers";
import type { Publicatiebewijs, Uitkomst } from "./model";
import { afgerond, miljoenen, ophaaldatum, perAandeel, percentage, procent } from "./notatie";
import { Rapport } from "./rapport";
import { Rendement } from "./rendement";
import { Groei } from "./groei";
import { Winstbrug, bijdragen } from "./winstbrug";
import { Aandeelhouderstegel, Kapitaalallocatie } from "./kapitaalallocatie";
import { Kerncijfers } from "./kerncijfers";
import { Winstkwaliteit } from "./winstkwaliteit";
import { Kasbrug } from "./kasbrug";
import { Klant, MAAT, per100 } from "./klant";
import { Herinvestering } from "./herinvestering";
import { Rentetegel, Weerbaarheidskaart, dekkingtekst, kasdekkingtekst } from "./weerbaarheid";
import styles from "../verdienkracht.module.css";

export function Verdienkracht({ cijfers, periode, kiesPeriode }: {
  cijfers: Jaarcijfers; periode: number; kiesPeriode: (periode: number) => void;
}) {
  const { volledig, vorigeAnalyse, verslagbericht, status, bezig, begin, ververs, onderbroken } = cijfers;

  const analyse = volledig && overPeriode(volledig, periode);
  const eerder = vorigeAnalyse && overPeriode(vorigeAnalyse, periode);
  const laden = status !== "gereed" && status !== "mislukt";
  const opgehaald = analyse && <time dateTime={analyse.opgehaald_op}>
    {ophaaldatum(analyse.opgehaald_op, "short")}
  </time>;
  const verschillen = status === "gereed" && eerder && analyse ? vergelijk(eerder, analyse, periode) : undefined;
  const aantal = verschillen?.reduce((som, [, regels]) => som + regels.length, 0);

  const metJaren = !!analyse?.jaren.length;

  return <section className={styles.pagina}>
    {(analyse || !laden) && <div className={styles.bronrij}>
      {metJaren && <div className={styles.keuze} role="group" aria-label="Boekjaren">{[10, 5].map(n => <button key={n} aria-pressed={periode === n}
        className={periode === n ? "btn-primary" : undefined} onClick={() => kiesPeriode(n)}>{n} jaar</button>)}</div>}
      <span className="muted">{metJaren && <>{analyse.jaren[0]?.jaar}{analyse.jaren.length > 1 && `–${analyse.jaren.at(-1)?.jaar}`}
        {analyse.jaren.length < periode && " · Geen eerdere boekjaren beschikbaar"}</>}
        {/* Tijdens het ophalen noemt de kaart de datum. */}
        {analyse && !bezig && <>{metJaren ? " · jaarcijfers" : "Jaarcijfers"} opgehaald op {opgehaald}</>}<Verslagverwachting verslag={analyse?.jaarverslag}/></span>
      {!laden && <button onClick={ververs}>Opnieuw ophalen</button>}
    </div>}
    {/* Alleen een kaart als er iets te melden is. De status blijft staan, zodat een schermlezer een nieuwe melding voorleest. */}
    <div className={bezig || verschillen || verslagbericht ? `card ${styles.ophalen}${bezig ? ` ${styles.actief}` : ""}` : undefined}>
      <div className={styles.bron}>
        <div role="status">
          {status === "controleren" && "Cijfers laden…"}
          {status === "bezig" && <strong>{analyse ? "Nieuwe cijfers ophalen…" : "Jaarcijfers ophalen…"}</strong>}
          {status === "onbekend" && <strong>Geen verbinding. We proberen het opnieuw.</strong>}
          {verschillen && <strong>{aantal
            ? `Bijgewerkt: ${aantal} ${aantal === 1 ? "uitkomst" : "uitkomsten"} gewijzigd`
            : "Opnieuw opgehaald: uitkomsten ongewijzigd"}</strong>}
          {verslagbericht && <div>{verslagbericht}</div>}
        </div>
        {status === "bezig" && begin != null && <Teller begin={begin}/>}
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
    {onderbroken &&
      <Melding soort="info" kop="AIMM is bijgewerkt.">Kies ‘Opnieuw ophalen’ om de cijfers te verversen.</Melding>}
    <Ophaalmelding cijfers={cijfers} getroffen="Alle uitkomsten hieronder rekenen"/>
    <Verslagmelding cijfers={cijfers}/>
    {analyse ? <Uitkomsten analyse={analyse} periode={periode}/>
      : <div className="card"><div className="card-h"><h2>Jaarcijfers</h2></div></div>}
  </section>;
}

/** De analyse over de laatste boekjaren van de gekozen periode. */
export const overPeriode = (analyse: Uitkomst["analyse"], periode: number) => ({ ...analyse, jaren: analyse.jaren.slice(-periode) });

/** Het voorbehoud bij het rendement over de gekozen periode. Een oudere uitkomst, zoals in een eerder gesprek, kent er één over alle
    boekjaren. Dat geldt alleen letterlijk als de periode ze allemaal omvat; anders zijn de betrokken `jaren` niet bekend. */
export function rendementsvoorbehoud({ kapitaal, kerncijfers }: Uitkomst["analyse"], periode: number): { tekst: string; jaren?: number[] } | undefined {
  const eigen = kerncijfers?.perioden[periode];
  if (eigen?.rendement.voorbehoud || !kapitaal?.voorbehoud) return eigen?.rendement.voorbehoud;
  const alles = eigen && Object.values(kerncijfers!.perioden).every(p => p.jaren[0] >= eigen.jaren[0]);
  return { tekst: alles ? kapitaal.voorbehoud : JAREN_ONBEKEND };
}
const JAREN_ONBEKEND = "Het afgeleide bedrijfsresultaat kan het resultaat uit deelnemingen weglaten. Voor welke jaren van deze periode dat geldt, "
  + "is in deze eerder opgeslagen uitkomst niet bekend. Het aangewende kapitaal kan die deelnemingen wel bevatten. De ROCE is dan "
  + "beperkt vergelijkbaar met die van een bedrijf dat dezelfde activiteiten zelf uitvoert.";

/** De kaarten over de gekozen periode in hun vaste volgorde. Een kaart zonder uitkomst toont niets. */
export function verdienkrachtkaarten({ analyse, periode }: Uitkomst & { periode: number }): [Kaart, ReactNode][] {
  const nieuwste = analyse.jaren.findLast(r => r.ratio != null) ?? analyse.jaren.at(-1);
  const voorbehoud = rendementsvoorbehoud(analyse, periode);
  return [
    ["kerncijfers", analyse.kerncijfers?.perioden[periode] && <Kerncijfers cijfers={analyse.kerncijfers.perioden[periode]}
      reeks={analyse.jaren} voorbehoud={!!voorbehoud}>
      {/* Deze twee vatten hun kaart samen in haar eigen woorden; als tekst volstaat die kaart. */}
      <AlleenScherm><Aandeelhouderstegel analyse={analyse} periode={periode}/>{analyse.weerbaarheid && <Rentetegel w={analyse.weerbaarheid}/>}</AlleenScherm>
    </Kerncijfers>],
    ["groei", <Groei analyse={analyse} periode={periode}/>],
    ["winstbrug", <Winstbrug analyse={analyse} periode={periode}/>],
    ["aandeelhouder", <Kapitaalallocatie analyse={analyse} periode={periode}/>],
    ["marge", (!analyse.kapitaal || analyse.vraag) && <div className="card" id="marge">
      {/* De vraag staat er alleen als de grafiek haar beantwoordt. */}
      <div className="card-h"><h2>{analyse.jaren.some(r => procent(r, analyse.eenheid)) && analyse.vraag || "Jaarcijfers"}</h2>{!analyse.reden && nieuwste && !analyse.kerncijfers?.perioden[periode] && <p className={styles.nieuwste}>
        <span className="muted">{analyse.maat} {nieuwste.jaar}</span> {procent(nieuwste, analyse.eenheid)
          ? <strong>{procent(nieuwste, analyse.eenheid)}</strong> : <span className={styles.ontbreekt}>Ontbreekt</span>}</p>}<Bespreek kaart="marge"/></div>
      {analyse.reden
        ? <div className="card-b">{analyse.reden}{analyse.ontbrekend && <> Daardoor ontbreekt: {analyse.ontbrekend}.</>}</div>
        : <Rapport analyse={analyse} cijfers={analyse.kerncijfers?.perioden[periode]}/>}
    </div>],
    ["klant", <Klant analyse={analyse}/>],
    ["rendement", analyse.kapitaal && <Rendement analyse={analyse} kaart={analyse.kapitaal}
      ontleding={analyse.kerncijfers?.perioden[periode]?.ontleding} voorbehoud={voorbehoud?.tekst}/>],
    ["kas", analyse.winstkwaliteit && <Winstkwaliteit analyse={analyse} periode={periode}/>],
    ["kasbrug", <Kasbrug analyse={analyse} periode={periode}/>],
    ["herinvestering", analyse.herinvestering && <Herinvestering analyse={analyse} periode={periode}/>],
    ["weerbaarheid", analyse.weerbaarheid && <Weerbaarheidskaart w={analyse.weerbaarheid} grondslag={analyse.grondslag}/>],
  ];
}

/** Alle uitkomsten over de gekozen periode, los van het ophalen. */
export function Uitkomsten({ analyse, periode }: Uitkomst & { periode: number }) {
  const kaarten = verdienkrachtkaarten({ analyse, periode });
  const tegels = analyse.kerncijfers?.perioden[periode] ? (["kerncijfers", "aandeelhouder", "weerbaarheid"] as const).filter(k =>
    k === "kerncijfers" || (k === "aandeelhouder" ? analyse.kapitaalallocatie?.perioden[periode] : analyse.weerbaarheid)) : [];
  return <>
    {kaarten.map(([kaart, inhoud]) => <Fragment key={kaart}><Kaartvak kaart={kaart}>{inhoud}</Kaartvak>
      {/* Voor banken en verzekeraars geldt een eigen beoordeling. */}
      {kaart === "kerncijfers" && analyse.model === "onderneming" && !analyse.reden && analyse.jaren.length > 0 && <Kwaliteitsoordeel tegels={tegels}
        kaarten={() => kaarten.flatMap(([id, deel]) => renderToStaticMarkup(deel) ? [id] : [])}/>}</Fragment>)}
    <Uitkomstnoot analyse={analyse}/>
  </>;
}

/** Bron, grondslag en voorbehoud bij alle kaarten. */
export function Uitkomstnoot({ analyse }: Uitkomst) {
  return <>
    <div className="card-note">
      {analyse.verslag ?? analyse.bron} · {analyse.grondslag ?? "Grondslag open"}
      <Grondslag analyse={analyse}/>
      {analyse.toelichting && <><br/>{analyse.toelichting}</>}
      {analyse.waarschuwing && <><br/><strong>Let op:</strong> {analyse.waarschuwing}</>}
    </div>
  </>;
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
    {uitgesloten.map(p => <span key={p.referentie} id={p.boekjaar ? `uitgesloten-${p.boekjaar}` : undefined}><br/>Niet in de vergelijking: {naam(p)} · {p.grondslag ?? "grondslag open"}. {p.uitgesloten}</span>)}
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
    for (const [naam, perJaar] of bijdragen(analyse.jaren)) maten.set(naam, perJaar);
    maten.set(MAAT, new Map(analyse.jaren.map(r => [r.jaar, per100(r)])));
    maten.set("Winst per aandeel", new Map(analyse.jaren.map(({ jaar }) => {
      const winst = analyse.groei?.winst_per_aandeel[jaar];
      return [jaar, winst?.bedrag == null ? undefined : perAandeel(winst.bedrag, winst.valuta!, 3)];
    })));
    maten.set("Aantal aandelen in miljoenen", new Map(analyse.kapitaalallocatie?.perioden[periode]?.jaren?.map(({ jaar, aantal }) =>
      [jaar, aantal.waarde == null ? undefined : `${aantal.grens ? `${aantal.grens} ` : aantal.onzeker || aantal.ruim ? "≈ " : ""}${percentage(Number(aantal.waarde) / 1e6)}`])));
  }
  if (analyse.weerbaarheid) {
    const jaren = analyse.weerbaarheid.jaren;
    maten.set("Resultaat gedeeld door rente", new Map(jaren.map(j => [j.jaar, dekkingtekst(j.dekking)])));
    maten.set("Kas gedeeld door wat binnen een jaar vervalt", new Map(jaren.map(j => [j.jaar, kasdekkingtekst(j.kasdekking)])));
  }
  const kas = analyse.winstkwaliteit;
  if (kas) {
    const selectie = kas.perioden[periode];
    for (const [veld, naam] of kas.regels) {
      maten.set(naam + " in miljoenen", new Map(analyse.jaren.map(({ jaar, kas }) => {
        const waarde = kasbedrag(kas, veld);
        const grens = kasgrens(kas, veld);
        const munt = veld === "groepswinst" ? winstvaluta(kas) : kas?.valuta;
        const bij = markering(veld === "vrij" ? kas?.kasmaat?.markeringen : kas?.markeringen?.[veld]);
        return [jaar, waarde == null ? undefined : `${grens ? `${grens} ` : ""}${miljoenen.format(Number(waarde) / 1e6)} ${munt}${bij ? ` (${bij})` : ""}`];
      })));
    }
    if (analyse.herinvestering) maten.set("Geschatte vervangingsbehoefte in miljoenen", new Map(analyse.jaren.map(
      ({ jaar, kas, herinvestering }) => [jaar, kas?.bedragen?.vervanging == null ? undefined
        : `${herinvestering?.grenzen?.vervanging ? `${herinvestering.grenzen.vervanging} ` : ""}${miljoenen.format(Number(kas.bedragen.vervanging) / 1e6)} ${kas.valuta}`])));
    maten.set("Vergelijking winst en kas na leases en rente", new Map(analyse.jaren.map(({ jaar }) =>
      [jaar, selectie?.uitgesloten[jaar] ?? selectie?.grensjaren?.[jaar] ?? (selectie?.totalen ? "Telt mee" : "Vergelijkbaar")])));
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
