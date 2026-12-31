import { Fragment } from "react";
import type { Feit, Herkomst as Bron, Jaar } from "./model";
import { ONBENOEMD } from "./namen";
import { MIN, groot, ongeveer, opsomming, perTekst } from "./notatie";
import { AlleenTekst } from "../tekstvorm";
import { BEWIJS } from "../cijferkenmerk";
import { isOpen, samenstelling, type Punt } from "../cijfer";
import { Winstbron, feitregel } from "../prijstabel";
import styles from "../verdienkracht.module.css";

const [OPEN, GRENS] = ["Open", "Alleen een grens bekend"];
/** `kop`: wat vóór de reden staat, als het cijfer dat zelf zegt. */
type Blok = Bron & { kop?: string | false };
/** De herkomst van een cijfer. Wat het cijfer over zichzelf zegt, geldt; de bronposten zeggen daar niets over. */
export function herkomstVan(c: Punt, rij?: object): Blok | undefined {
  const opbouw = samenstelling(c);
  // Staat de herkomst al in de jaarrij, dan wijst het cijfer haar aan.
  const pad = c.herkomst?.pad, blok = pad ? rij && vind(rij, pad) : c.herkomst;
  return blok && { ...blok, status: c.status, opbouw, uit_posten: opbouw && blok.uit_posten, kop: isOpen(c) ? OPEN : !!c.grens && GRENS,
    reden: isOpen(c) || pad && blok.reden != null ? c.reden : pad ? undefined : blok.reden };
}

/** De herkomst waar een pad in de jaarrij naar wijst: het laatste deel is de sleutel binnen `herkomst`, of een cijfer met een eigen herkomst. */
export function vind(rij: object, pad: string[]): Blok | undefined {
  let deel: unknown = rij;
  for (const stap of pad.slice(0, -1)) deel = (deel as Record<string, unknown> | undefined)?.[stap];
  const houder = deel as Record<string, Punt | undefined> & { herkomst?: Record<string, Bron> } | undefined;
  const cijfer = houder?.[pad.at(-1)!];
  return houder?.herkomst?.[pad.at(-1)!] ?? (cijfer && herkomstVan(cijfer, rij));
}

/** Welke bedragen AIMM zelf samenstelde en in welke jaren: per opbouw uit de uitkomst één zin. */
export function Opbouwzinnen<R extends { jaar: number }>({ reeks, posten, opbouw }: {
  reeks: R[]; posten: readonly (readonly [veld: string, naam: string])[]; opbouw: (rij: R, veld: string) => string | undefined;
}) {
  const zinnen = new Map<string, string[]>();
  for (const [veld, naam] of posten) for (const [jaren, tekst] of perTekst(reeks.flatMap(r => {
    const tekst = opbouw(r, veld);
    return tekst ? [[String(r.jaar), tekst] as [string, string]] : [];
  }))) zinnen.set(tekst, [...zinnen.get(tekst) ?? [], `${naam} (${jaren})`]);
  return zinnen.size > 0 && <AlleenTekst>{[...zinnen].map(([tekst, delen]) => <p key={tekst}>{groot(tekst)} van het verslag: {delen.join("; ")}.</p>)}</AlleenTekst>;
}

/** Waarom een bedrag in een jaar openblijft: elke reden eenmaal, met de bedragen en jaren waarvoor zij geldt. In beeld staat zij bij het bedrag. */
export function Openredenen({ kop, posten }: { kop: string; posten: { naam: string; jaren: Record<string, Punt> }[] }) {
  const redenen = new Map<string, string[]>();
  for (const { naam, jaren } of posten) for (const [periode, reden] of perTekst(Object.entries(jaren).flatMap(([jaar, c]) =>
    c.waarde == null && c.reden ? [[jaar, c.reden] as [string, string]] : []))) redenen.set(reden, [...redenen.get(reden) ?? [], `${naam} (${periode})`]);
  return redenen.size > 0 && <AlleenTekst><h3>{kop}</h3><ul>{[...redenen].map(([reden, delen]) => <li key={reden}>{reden}<br/>{delen.join("; ")}</li>)}</ul></AlleenTekst>;
}

/** Hoe het bedrag erboven is vastgesteld, als dat niet rechtstreeks uit een XBRL-post komt. */
export function Status({ tekst }: { tekst?: string }) {
  return tekst ? <small className={styles.status}>{tekst}</small> : null;
}

const gerapporteerd = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 8 });
const inMiljoenen = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 3 });

/** De eenheid van een invoer: miljoenen in de valuta van zijn feiten, ook via een tussenliggende formule. */
function eenheidVan(rij: object, h?: Bron, diepte = 0): string | undefined {
  if (!h || diepte > 5) return undefined;
  const valuta = h.feiten?.[0]?.valuta;
  if (valuta) return `miljoenen ${valuta}`;
  return h.invoer?.map(i => eenheidVan(rij, vind(rij, i.pad), diepte + 1)).find(Boolean);
}

/** Eén bedrag uitgeklapt tot zijn herkomst: begrip, vaststelling, feiten en links. */
export function Herkomst({ rij, pad, bron, naam, eenheid, uitkomst, geschat, verslag }: {
  rij: Jaar; pad?: string[]; bron?: Blok; naam: string; eenheid?: string; uitkomst?: string; /** Of `uitkomst` een schatting is. */ geschat?: boolean; verslag?: string;
}) {
  const h = bron ?? (pad && vind(rij, pad));
  if (!h) return null;
  return <details className={styles.uitklap}>
    <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <Inhoud rij={rij} h={h} naam={naam} eenheid={eenheid} uitkomst={uitkomst} geschat={geschat} verslag={verslag}/>
  </details>;
}

/** De naam uit de publicatie; zonder label de naam van het begrip in losse woorden. */
export const postnaam = (f: Pick<Feit, "naam" | "begrip">) => f.naam ?? f.begrip.replace(/^.*:/, "").replace(/([a-z0-9])(?=[A-Z])|([A-Z])(?=[A-Z][a-z])/g, "$1$2 ");

/** In gewone taal waar een gebruikt bedrag vandaan komt, of niets als geen post meetelt. */
function koppeling(naam: string, { feiten = [], uit_posten }: Bron, verslag: string) {
  const telt = rekentermen(feiten);
  if (!telt.length) return undefined;
  const meervoud = /(investeringen|betalingen|afschrijvingen|verplichtingen|inkomsten|activa|kosten|baten|lasten)( \d{4})?$/i.test(naam);
  const bron = telt.some(f => f.tabel) ? `de toelichting in het ${verslag}` : `het ${verslag}`;
  const posten = [...new Set(telt.map(postnaam))];
  const komt = meervoud ? "komen" : "komt";
  if (posten.length === 1) return `${komt} uit de post ${posten[0]} van ${bron}`;
  return `${uit_posten ? `${meervoud ? "zijn" : "is"} ${uit_posten}` : komt} uit ${posten.length > 3 ? `${posten.length} posten` : `de posten ${opsomming.format(posten)}`} van ${bron}`;
}

const VERSLAG = "jaarverslag";
const telt = (h: Bron) => rekentermen(h.feiten ?? []).length > 0;
const redenregel = ({ kop, ...h }: Blok) => [kop ?? (telt(h) ? GRENS : OPEN), h.reden].filter(Boolean).join(" · ");
const voorbehoudregel = ({ tekst, posten }: NonNullable<Bron["voorbehoud"]>) => ` · ${tekst}: ${opsomming.format(posten)}.`;
const [ZELFDE, CONTROLE] = ["Elk begrip meldt hetzelfde bedrag.", "Controle vanuit de gerapporteerde winst"];
const [IN_BEDRAG, NIET_GEBRUIKT] = ["Zit al in dit bedrag", "Gemeld, niet gebruikt"];
const samen = ({ feiten = [] }: Bron) => feiten.length > 1 && feiten.every(f => f.teken == null);

/** Hetzelfde blok als regels tekst, zonder technisch bewijs: hoe het bedrag volgens de vastgelegde herkomst tot stand kwam. Van een
    gebruikt bedrag telt hoe AIMM het vaststelde; een rechtstreeks gemeld bedrag spreekt voor zich. */
export function toelichting(rij: object, h: Blok, naam: string, eenheid?: string): string[] {
  const uit = koppeling(naam, h, VERSLAG);
  const posten = (kop: string, feiten: Feit[] = []) => feiten.length ? [`${kop}: ${feiten.map(f => [`${postnaam(f)} · ${postbedrag(f)}`, f.reden && `${f.reden}.`]
    .filter(Boolean).join(" · ")).join("; ")}`] : [];
  return [
    ...uit || !eenheid ? [[[naam, uit].filter(Boolean).join(" "), eenheid].filter(Boolean).join(" · ")] : [],
    ...h.reden != null ? [redenregel(h)] : [],
    ...h.voorbehoud ? [`Voorbehoud${voorbehoudregel(h.voorbehoud)}`] : [],
    ...h.formule ? [`Berekening · ${h.formule}`, ...h.invoer?.flatMap(i => {
      const [post, invoer] = [i.naam || ONBENOEMD, vind(rij, i.pad)];
      return !invoer || invoer.rechtstreeks || !(telt(invoer) || invoer.reden != null || invoer.formule || invoer.uitleg) ? [] : toelichting(rij, invoer, post, eenheidVan(rij, invoer)).map(regel => `${post} · ${regel}`);
    }) ?? []] : [],
    ...h.strategie ? [[`Strategie · ${h.strategie}`, ...berekening(h.feiten ?? [])].join("; ")] : [],
    ...h.uitleg ? [`Toelichting · ${h.uitleg}`] : [],
    ...samen(h) ? [ZELFDE] : [],
    ...h.tegenproef ? [[CONTROLE, ...berekening(h.tegenproef.feiten, h.tegenproef.uitkomst)].join("; ")] : [],
    ...posten(IN_BEDRAG, h.onderdelen), ...posten(NIET_GEBRUIKT, h.niet_gebruikt), ...groepregels(h),
  ];
}

/** De bronposten van een balansbedrag naar hun rol, met wat AIMM ermee deed, als regels tekst. */
export const groepregels = ({ regels = [], groepen = [] }: Bron) => [...regels, ...groepen.flatMap(g => [...new Set(g.posten.flatMap(p => p.zinnen)),
  `${g.kop ?? "Bronposten"}: ${g.posten.flatMap(p => p.feiten.map(f => [f.rol, feitregel(f)].filter(Boolean).join(" · "))).join("; ")}`])];

/** Dezelfde bronposten op het scherm. */
export const Postgroepen = ({ h: { regels, groepen } }: { h: Bron }) => <>
  {regels?.map(regel => <p key={regel}>{regel}</p>)}
  {groepen?.map((g, i) => <Fragment key={i}>{g.kop && <p><strong>{g.kop}</strong></p>}
    {g.posten.map((p, n) => <div key={n}>{p.zinnen.map(zin => <p key={zin}>{zin}</p>)}
      {p.feiten.map((f, m) => <Fragment key={m}>{f.rol && <p><strong>{f.rol}</strong></p>}<Winstbron feit={f}/></Fragment>)}</div>)}</Fragment>)}
</>;

function Inhoud({ rij, h, naam, eenheid, uitkomst, geschat, verslag = VERSLAG }: {
  rij: Jaar; h: Blok; naam: string; eenheid?: string; uitkomst?: string; geschat?: boolean; verslag?: string;
}) {
  const feiten = h.feiten ?? [];
  return <div className={styles.herkomstblok} data-status={h.status} data-rechtstreeks={h.rechtstreeks && ""} data-eenheid={eenheid}>
    <p><strong>{naam}</strong> {koppeling(naam, h, verslag)}{eenheid && <> · {eenheid}</>}</p>
    {h.reden != null && <p>{redenregel(h)}</p>}
    {h.voorbehoud && <p><strong>Voorbehoud</strong>{voorbehoudregel(h.voorbehoud)}</p>}
    {h.formule && <>
      <p>Berekening · {h.formule}</p>
      <ul>{h.invoer?.map(i => {
        const post = i.naam || ONBENOEMD;
        const invoer = vind(rij, i.pad);
        return <li key={i.pad.join(".")}>{invoer
          ? <details><summary>{post}</summary>
            <Inhoud rij={rij} h={invoer} naam={post} eenheid={eenheidVan(rij, invoer)}
              verslag={i.pad.includes("kwartaal") ? "kwartaalbericht" : undefined}/></details>
          : <>{post} · geen vastgelegde herkomst</>}</li>;
      })}</ul>
    </>}
    {h.strategie && <p>Strategie · {h.strategie}<Berekening feiten={feiten} uitkomst={uitkomst} geschat={geschat}/></p>}
    {h.uitleg && <p>Toelichting · {h.uitleg}</p>}
    {samen(h) && <p>{ZELFDE}</p>}
    <Feiten feiten={feiten}/>
    {h.tegenproef && <>
      <p>{CONTROLE}<Berekening feiten={h.tegenproef.feiten}
        uitkomst={h.tegenproef.uitkomst}/></p>
      <Feiten feiten={h.tegenproef.feiten}/>
    </>}
    <Posten kop={IN_BEDRAG} feiten={h.onderdelen}/>
    <Posten kop={NIET_GEBRUIKT} feiten={h.niet_gebruikt}/>
    <Postgroepen h={h}/>
    {h.bevestigd && h.bevestigd.length > 0 && <p {...BEWIJS}>Ook bevestigd in {opsomming.format(h.bevestigd)}.</p>}
  </div>;
}

/** Gemelde posten naast het bedrag: de leesbare naam met het bedrag, de reden en de publicatie. */
function Posten({ kop, feiten }: { kop: string; feiten?: Feit[] }) {
  if (!feiten?.length) return null;
  return <>
    <p><strong>{kop}</strong></p>
    <ul>{feiten.map((f, i) => <li key={`${f.begrip}-${f.referentie}-${i}`}>
      <p>{postnaam(f)} · <strong>{miljoenen(f.waarde)}</strong> miljoen {f.valuta}{f.reden && <><br/>{f.reden}.</>}</p>
      <Regel f={f}/><Bronfeit f={f} kort/></li>)}</ul>
  </>;
}

/** Rekentermen: teken +1 of −1. Teken 0 verklaart een nul; geen teken bevestigt een getelde term. */
function rekentermen(feiten: Feit[]) {
  const telt = feiten.filter(f => f.teken != null && f.teken !== 0);
  return telt.length || !feiten.some(f => f.teken == null) ? telt : feiten.slice(0, 1);
}

const Berekening = (deel: { feiten: Feit[]; uitkomst?: string; geschat?: boolean }) =>
  berekening(deel.feiten, deel.uitkomst, deel.geschat).map(regel => <Fragment key={regel}><br/>{regel}</Fragment>);

/** De rekenregel met de bronposten en daaronder met hun bedragen. */
function berekening(feiten: Feit[], uitkomst?: string, geschat?: boolean) {
  const telt = rekentermen(feiten);
  if (!telt.length) return [`Berekening · 0${feiten.length ? " · de feiten hieronder tellen niet mee" : ""}`];
  return [`Berekening · ${term(telt, f => f.tabel ? `${f.tabel.regel}${f.tabel.voetnoot ? " (voetnoot)" : ""}` : f.begrip)}`,
    `In miljoenen · ${term(telt, f => miljoenen(f.waarde, true))}${uitkomst != null ? ` = ${ongeveer({ geschat })}${miljoenen(uitkomst)}` : ""}`];
}

const postbedrag = (f: Feit) => `${miljoenen(f.waarde)} miljoen ${f.valuta}`;

/** Een bedrag in miljoenen; als term staat een negatief bedrag tussen haakjes. */
function miljoenen(waarde: string, term = false) {
  const n = Number(waarde) / 1e6;
  const tekst = inMiljoenen.format(Math.abs(n));
  return n < 0 ? (term ? `(${MIN}${tekst})` : `${MIN}${tekst}`) : tekst;
}

function Feiten({ feiten }: { feiten: Feit[] }) {
  if (!feiten.length) return null;
  // Alleen naast een getelde term met teken is een feit zonder teken een bevestiging.
  const gemengd = feiten.some(f => f.teken != null && f.teken !== 0);
  return <ol className={styles.feiten}>{feiten.map((f, i) => <li key={`${f.begrip}-${f.lid ?? ""}-${f.referentie}-${f.tabel ? i : ""}`}>
    <Regel f={f}/><Bronfeit f={f} bevestigt={f.teken == null && gemengd}/></li>)}</ol>;
}

function term(feiten: Feit[], tekst: (f: Feit) => string) {
  return feiten.map((f, i) => `${f.teken != null && f.teken < 0 ? ` ${MIN} ` : i ? " + " : ""}${tekst(f)}`).join("");
}

/** Hoe AIMM het begrip vaststelt: de tabelregel, of het anker of de rekenrelatie uit de publicatie. */
function Regel({ f }: { f: Feit }) {
  if (f.regel) return <p {...BEWIJS}>Tabelregel · <code>{f.regel.tabel} · {f.regel.pad}</code></p>;
  if (!f.bewijs) return null;
  return <p {...BEWIJS}>Eigen begrip van de publicatie
    {f.bewijs.ankers.map(([breed, smal]) => <span key={`${breed}${smal}`}><br/>Anker · {breed} → {smal}</span>)}
    {f.bewijs.rekenrelaties.map(([post, totaal, gewicht]) =>
      <span key={`${post}${totaal}`}><br/>Rekenrelatie · {post} → {totaal} ({Number(gewicht) < 0 ? MIN : "+"}1)</span>)}
  </p>;
}

function Bronfeit({ f, bevestigt, kort }: { f: Feit; bevestigt?: boolean; kort?: boolean }) {
  const periode = f.start ? `${f.start} t/m ${f.eind}` : `per ${f.eind}`;
  const doel = f.link?.includes("filings.xbrl.org") ? "Open het feit in de iXBRL-viewer"
    : f.link?.includes("/ix?doc=") ? "Open het hoofddocument in de SEC-viewer"
    : f.link?.endsWith("-index.htm") ? "Open de indexpagina van de indiening" : "Open het hoofddocument";
  return <p {...BEWIJS}>
    <code>{f.begrip}</code>{f.naam && !kort ? <> · {f.naam}</> : null}{f.lid && <> · lid <code>{f.lid}</code></>}
    {f.tabel && <><br/>{f.tabel.zin != null ? <>Zin in het tekstblok · {f.tabel.status} · “{f.tabel.zin}”</>
      : <>Tabel in het tekstblok · {f.tabel.status} · regel “{f.tabel.regel}” · kolom {f.tabel.kolom} · {f.tabel.eenheid}</>}
      <br/>{f.tabel.voetnoot ? <>Voetnoot · {f.tabel.voetnoot}</> : <>Gedrukt als {f.tabel.gedrukt}</>}</>}
    {f.teken === 0 && !kort && <><br/>Telt niet mee</>}
    {bevestigt && <><br/>Bevestigt hetzelfde bedrag · telt niet mee</>}
    <br/>{periode} · {f.valuta} {gerapporteerd.format(Number(f.waarde))} {f.tabel ? `volgens de schaal van de ${f.tabel.zin != null ? "zin" : "tabel"}` : "zoals gerapporteerd"}
    <br/>Uit {f.referentie}{f.publicatie ? <> · gepubliceerd {f.publicatie.slice(0, 10)}</>
      : f.bekend_op && <> · bekend op {f.bekend_op.slice(0, 10)}</>}
    {f.link && <><br/><a href={f.link} target="_blank" rel="noopener noreferrer">{doel}</a></>}
    {f.link_reden && <><br/>{f.link_reden}</>}
  </p>;
}
