import type { ReactNode } from "react";
import { bronregels, Bronnen } from "./bronnen";
import { grenswoord, type Uitkomstcijfer } from "./cijfer";
import { plek, voorbehoudregel, type Cijferregel } from "./cijferregel";
import { BEWIJS, type plaats, type Uit } from "./cijferkenmerk";
import type { Verloop } from "./koerscijfers";
import type { Bron } from "./verdienkracht/model";
import { dag, dagen, gemeld, metTeken, MIN, miljoenen, ongeveer, perAandeel, percentage, punt } from "./verdienkracht/notatie";
import { useTekstvorm } from "./tekstvorm";
import { Grenzen } from "./verdienkracht/bronverantwoording";
import styles from "./verdienkracht.module.css";

export type Feit = {
  begrip: string; naam?: string | null; start?: string | null; eind: string; eenheid: string; waarde: string;
  /** De kolom van het verloop van het eigen vermogen, als het bedrag alleen daar staat. */
  lid?: string;
  referentie: string; publicatie?: string | null; bekend_op?: string | null; link?: string | null; link_reden?: string | null;
  /** Waarom dit bedrag telt, als het verslag het ook in een andere valuta geeft. */ valutakeuze?: string;
};
type Jaarwinst = { jaar: number; status?: string; waarde?: string | null; reden?: string; feit?: Feit };
type Uitkomst = {
  /** Hoe het bedrag is vastgesteld, in de woorden van Analyse. */ status?: string; waarde?: string; valuta?: string; reden?: string;
  /** De dagen waarover een splitsing is uitgesloten. */
  controle?: { vanaf: string; tot: string };
};
/** Waaruit het begin van de notering blijkt; de koerskaart zegt het in woorden. */
type Begin = { soort: string; opgehaald_op?: string };
/** Een alinea bij de herkomst, met de bronposten waar zij over gaat. */
type Blok = Bron & { feiten?: Feit[] };
/** Een rij van de tabel. `veld` zegt welk bedrag het is; `ook` is hetzelfde bedrag in de eenheid van de bron. `grondslag`: een bedrag waarop een
    maatstaf rust en dat nergens anders open in beeld staat. */
type Prijsrij = { veld: string; cijfer: Omit<Uitkomstcijfer, "periode">; bij?: string; uit?: Uit; ook?: { waarde: string; eenheid: string }; grondslag?: true };
/** Een maatstaf met de zinnen van haar tegel. */
export type Maatstaf = { naam: string; cijfer?: Omit<Uitkomstcijfer, "periode">; periode?: string; vergelijking?: string; regels: string[] };
/** De kaart Prijsmaatstaven; `backend/aimm/analyse/prijskaart.py` vult haar. */
export type Prijskaart<Tegels> = { rijen: Prijsrij[]; tegels: Tegels; /** Wat per jaar bij de bedragen is voorbehouden. */ voorbehoud: [jaar: number, tekst: string][] };
/** Wat elke notering krijgt, ook zonder jaarcijfers. */
export type Koersdeel = {
  model: string | null; begin: Begin; verloop: Verloop;
  notering: { isin: string; code: string; valuta: string };
  koers: { waarde?: string; valuta?: string; bronwaarde?: string; bronvaluta?: string; datum?: string; opgehaald_op?: string; reden?: string };
};
/** Wat elk rekenmodel op Prijs krijgt: de koers, de winst per aandeel, het aantal aandelen en hun bronnen. */
export type Aandeeldeel = Koersdeel & {
  eenheid: { isin: string; soort: string | null; cfi?: string[]; reden?: string; opgehaald_op?: string };
  splitsingen: { tot?: string; reden?: string; opgehaald_op?: string };
  wisselkoers: { van?: string; naar?: string; datum?: string; waarde?: string; opgehaald_op?: string; reden?: string } | null;
  winst: {
    boekjaar?: number; valuta?: string; voortgezet?: boolean; reden?: string; jaar?: Jaarwinst;
    controle_soort?: string;
  };
  koers_winst: Uitkomst & {
    winst?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null;
    /** Waarom de laatste koersdag ontbreekt; de verhouding is dan van een eerdere dag. */
    terugval?: string;
    /** Hele maanden tussen het einde van de winstperiode en de rekendatum. */
    leeftijd?: number;
    /** Ouder dan de winst in elke reeks van de historie. */
    ouder_dan_historie?: boolean;
    /** Er is al een jaarverslag over een later boekjaar, met waarom die winst nog niet telt. */
    nieuwer_verslag?: string;
  };
  aantal: { waarde?: string | null; peildatum?: string; reden?: string };
  beurswaarde: Uitkomst & { geschat?: true };
};

export const WINST = "Verwaterde winst per aandeel";
export const aandelen = (waarde: string) => Number(waarde).toLocaleString("nl-NL");
export const miljoenbedrag = (waarde: string) =>
  `${(Number(waarde) / 1e6).toLocaleString("nl-NL", { maximumFractionDigits: 3 }).replace(/^-/, MIN)} miljoen`;

/** De tabel van koers naar uitkomst, dichtgeklapt onder de tegels. Als tekst blijven alleen de grondslagen over. */
export function Prijsbedragen({ titel, voorbehoud = [], children }: { titel: string; /** Wat per jaar bij de bedragen is voorbehouden. */ voorbehoud?: [jaar: number, tekst: string][]; children: ReactNode }) {
  if (useTekstvorm()) return <><h2>Grondslagen</h2><ul>{children}</ul><Grenzen regels={voorbehoud}/></>;
  return <div className="card" id="prijsbedragen">{voorbehoud.length > 0 && <div className="card-b"><Grenzen regels={voorbehoud}/></div>}<details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
      <caption>{titel}</caption>
      <tbody>{children}</tbody>
    </table></div>
  </details></div>;
}

export function Rij({ naam, bij, bedrag, reden, stappen = [], grondslag, plek, children }: {
  naam: string; bij?: ReactNode; bedrag?: ReactNode; reden?: string; children?: ReactNode;
  /** Waaruit het bedrag volgt of wat het begrenst, open in beeld. */
  stappen?: (string | false | null | undefined)[];
  /** Een bedrag waarop een maatstaf rust en dat nergens anders open in beeld staat: ook in de tekstvorm. */
  grondslag?: boolean;
  /** De plek van het cijfer, dat elke lezer uit de uitkomst haalt. */
  plek: ReturnType<typeof plaats>;
}) {
  if (useTekstvorm()) return grondslag && <li>{naam}{bij && <> ({bij})</>}: {bedrag || "open"}
    {[reden, ...stappen].map(tekst => tekst && <div key={tekst}>{tekst}</div>)}</li>;
  return <tr {...plek}>
    <th scope="row">{naam}{bij && <small className={`muted ${styles.herkomst}`}>{bij}</small>}</th>
    <td className={styles.waarde}><div>
      {bedrag ? <strong>{bedrag}</strong> : "—"}
      {reden && <small className={styles.herkomst}>{reden}</small>}
      {stappen.map(stap => stap && <small key={stap} className={styles.herkomst}>{stap}</small>)}
      {children && <details className={styles.uitklap}>
        <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
        <div className={styles.herkomstblok}>{children}</div>
      </details>}
    </div></td>
  </tr>;
}

/** Hoeveel decimalen een berekend bedrag per aandeel krijgt; een gemeld bedrag houdt die van de bron. */
const BEREKEND: Record<string, number> = { winst_in_koersvaluta: 4, winst_per_basisaandeel: 4, winst_gemiddeld: 4 };
/** Vanaf 100 zegt een decimaal van een verschil niets meer; een verschil dat op nul afrondt, heeft geen teken. */
function verschiltekst(waarde: string) {
  const w = Number(waarde), getal = percentage(Math.abs(w), Math.abs(w) >= 100 ? 0 : 1);
  return `${metTeken(/[1-9]/.test(getal) ? w : 0, getal)}%`;
}
/** Het bedrag van een rij met zijn eenheid. `verhouding` schrijft een getal zonder eenheid, zoals koers / winst. */
function bedragtekst({ veld, cijfer: c, ook }: Prijsrij, verhouding: (waarde: string, veld: string) => string) {
  if (c.waarde == null) return c.woorden;
  const w = c.waarde, e = c.eenheid;
  const bedrag = c.per === "aandeel" ? perAandeel(w, e!, BEREKEND[veld] ?? 8)
    : veld === "wisselkoers" ? `${miljoenen.format(Number(w))} ${e}`
    : veld === "winstverschil" ? verschiltekst(w)
    : veld === "aftrek" ? `${miljoenbedrag(w).replace(MIN, `${MIN} `)} ${e}`
    : e === "aandelen" ? Math.round(Number(w)).toLocaleString("nl-NL")
    : e === "%" ? `${punt(w, 2)}%` : e ? `${miljoenbedrag(w)} ${e}` : verhouding(w, veld);
  // Bij de kas zeggen de woorden onder de naam al dat zij een schatting is.
  return `${grenswoord(c)}${veld.startsWith("kas") && veld !== "kasrendement" ? "" : ongeveer(c)}${bedrag}${ook ? ` · ${miljoenen.format(Number(ook.waarde))} ${ook.eenheid}` : ""}`;
}

/** Een regel van de tabel met wat alleen de kaart nodig heeft. */
export type Tabelregel = Cijferregel & { veld: string; grondslag?: true; opbouw?: string; blokken: Blok[] };
/** Elke rij in de volgorde van de tabel, voor de kaart en de cijferlijst. Een naam die meer keer voorkomt, krijgt een volgnummer. */
export function tabelregels(rijen: Prijsrij[], verhouding: (waarde: string, veld: string) => string): Tabelregel[] {
  const gezien = new Map<string, number>();
  return rijen.map(rij => {
    const { veld, cijfer: c, bij, uit, grondslag } = rij, naam = c.begrip;
    const keer = (gezien.get(naam) ?? 0) + 1, blokken = (c.herkomst?.bronnen ?? []) as Blok[];
    gezien.set(naam, keer);
    return { id: `prijsmaatstaven|${naam}|${keer > 1 ? `|${keer}` : ""}`, veld, naam, bij, uit, grondslag, cijfer: c, blokken, opbouw: typeof c.opbouw === "string" ? c.opbouw : undefined,
      bedrag: bedragtekst(rij, verhouding), regels: [...c.reden ? [c.reden] : [], ...c.herkomst?.stappen ?? []], uitleg: [...blokken.flatMap(bloktekst), ...voorbehoudregel(c.voorbehoud)] };
  });
}
/** Een alinea in woorden; eindigt zij op een dubbele punt, dan hoort de post erbij. */
function bloktekst(blok: Blok) {
  const tekst = bronregels({ bronnen: [blok] })[0] ?? blok.kop;
  return tekst ? [tekst.endsWith(":") && blok.feiten ? `${tekst} ${blok.feiten.map(feitregel).join("; ")}` : tekst] : [];
}

/** Een regel van de tabel. `children`: wat bij de herkomst hoort en alleen op het scherm iets doet, zoals een link. */
export function Tabelrij({ r, children }: { r: Tabelregel; children?: ReactNode }) {
  const alsTekst = useTekstvorm();
  return <Rij plek={plek(r)} naam={r.naam} bij={r.bij} grondslag={r.grondslag} bedrag={r.bedrag?.split(" · ").map((deel, i) => <span key={deel}>{i > 0 && <br/>}{deel}</span>)}
    stappen={[...r.regels, alsTekst && r.opbouw && `${r.opbouw} van het verslag`]}>
    {(r.blokken.length > 0 || children) && <>{r.blokken.map((blok, i) => <div key={i}>
      {blok.regels.length > 0 ? <Bronnen bronnen={[blok]}/> : blok.kop && <p><strong>{blok.kop}</strong></p>}
      {blok.feiten?.map((f, n) => <Winstbron key={n} feit={f}/>)}</div>)}{children}</>}
  </Rij>;
}

export function Slotkoersbron({ a: { verloop } }: { a: Koersdeel }) {
  return <Bronnen bronnen={verloop.koers?.herkomst?.bronnen?.slice(0, 1)}/>;
}

const feitbedrag = (f: Feit) => `${f.start ? dagen(f.start, f.eind) : `per ${dag(f.eind)}`} · ${
  f.eenheid === "verhouding" ? `verhouding ${aandelen(f.waarde)}` : f.eenheid === "aandelen" ? `${aandelen(f.waarde)} aandelen`
    : Math.abs(Number(f.waarde)) >= 1e6 ? `${miljoenbedrag(f.waarde)} ${f.eenheid}` : gemeld(f.waarde, f.eenheid)} zoals gerapporteerd`;
/** Een feit in één regel, voor de toelichting bij een cijfer. */
export const feitregel = (f: Feit) => [f.begrip, f.naam, f.lid && `kolom ${f.lid}`, feitbedrag(f)].filter(Boolean).join(" · ");

export function Winstbron({ feit: f }: { feit: Feit }) {
  return <p {...BEWIJS}><code>{f.begrip}</code>{f.naam && <> · {f.naam}</>}{f.lid && <> · kolom <code>{f.lid}</code></>}
    <br/>{feitbedrag(f)}
    <br/>Uit {f.referentie}{f.publicatie ? ` · gepubliceerd ${dag(f.publicatie.slice(0, 10))}`
      : f.bekend_op && ` · bekend op ${dag(f.bekend_op.slice(0, 10))}`}
    {f.link && <><br/><a href={f.link} target="_blank" rel="noopener noreferrer">Open de publicatie</a></>}
    {f.link_reden && <><br/>{f.link_reden}</>}
    {f.valutakeuze && <><br/>{f.valutakeuze}</>}</p>;
}
