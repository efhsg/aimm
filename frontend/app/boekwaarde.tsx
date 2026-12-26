import type { ReactNode } from "react";
import { Tegel, type Tegelinhoud } from "./verdienkracht/kerncijfers";
import { dag, groot, miljoen, miljoenen, ophaaldatum, perAandeel, percentage, punt } from "./verdienkracht/notatie";
import { Aantalbron, Koersbron, Prijsbedragen, Rij, WINST, Winstbron, aandelen, miljoenbedrag, uitPosten, type Aandeeldeel, type Feit } from "./prijstabel";
import { useTekstvorm } from "./tekstvorm";
import styles from "./verdienkracht.module.css";

/** Een bedrag zoals het in een tabel van een toelichting staat. */
type Tabelbedrag = { regel: string; kolom: string; gedrukt: string; waarde: string };
/** Het bewijs uit een toelichting: het verslag, de vindplaats en de regel of verklaring. */
type Toelichting = Tabelbedrag & { naam: string; begrip: string; referentie: string; link?: string | null; link_reden?: string | null };
type Winsttoelichting = Toelichting & {
  aanwijzing: string; aantal: Tabelbedrag; per_aandeel: Tabelbedrag; aansluiting: Feit;
  /** Wat de bank van de winst van de moeder aftrekt; ontbreekt als beide gelijk zijn. */
  verschil?: { waarde: string; verklaring: string; regels: Tabelbedrag[] };
  versies: { referentie: string; regel: string; gedrukt: string; link?: string | null }[];
};
type Grens = { grens?: string; grens_reden?: string };
type Verhouding = { waarde?: string; grens?: string; reden?: string; niet_zinvol?: boolean;
  /** De boekwaarde waardoor is gedeeld. */
  noemer?: string;
};
/** Een bank of verzekeraar: de koers tegenover het eigen vermogen en de winst van de gewone aandeelhouders. */
export type Boekanalyse = Aandeeldeel & {
  beurswaarde: { datum?: string; koers?: string; wisselkoers?: string | null; terugval?: string };
  boekwaarde: Grens & {
    boekjaar?: number; eind?: string; valuta?: string; waarde?: string; reden?: string;
    /** `minderheid`: het verslag meldt alleen het groepstotaal; dit belang van anderen is daar afgetrokken. */
    eigen_vermogen?: { waarde: string; feit: Feit; minderheid?: { waarde: string; feit: Feit } };
    aftrek?: { waarde: string; feit: Feit; bewijs: string; opname: string; preferent: boolean }[];
    immaterieel?: { waarde?: string; feiten?: Feit[]; reden?: string };
    winst?: Grens & { waarde?: string; feiten?: (Feit & { teken?: number })[]; reden?: string; toelichting?: Winsttoelichting };
    /** De levering mist de XBRL-bijlagen van het laatste 10-K; opnieuw ophalen vult ze aan. */
    bijlagen_ontbreken?: boolean;
  };
  koers_boekwaarde: Verhouding; zonder_immaterieel: Verhouding; rendement: Verhouding;
  /** `omgekeerd`: het omgekeerde van koers / winst op dezelfde dag, als percentage. */
  op_de_koers: Verhouding & { omgekeerd?: string };
};

const zonderPunt = (tekst: string) => tekst.replace(/\.$/, "");
const metGrens = (v: Grens | Verhouding, getal: string) => `${v.grens ? `${v.grens} ` : ""}${getal}`;

function Getal({ v, eenheid = "" }: { v: Verhouding; eenheid?: string }) {
  return v.waarde != null ? <strong>{v.grens && <small>{v.grens} </small>}{punt(v.waarde)}{eenheid}</strong>
    : <span className={styles.ontbreekt}>{v.niet_zinvol ? "Niet zinvol" : "Ontbreekt"}</span>;
}

type Boektegel = { a: Boekanalyse; achterstand?: string; verdienkracht: string };

export function Boektegels(boek: Boektegel) {
  return <ul className={`${styles.kerncijfers} ${styles.boektegels}`} aria-label="Prijsmaatstaven">
    {boekmaatstaven(boek).map(([naam, inhoud]) => <Tegel key={naam} naam={naam} {...inhoud}/>)}
  </ul>;
}

/** Drie getallen die bij elkaar horen: wat ik voor de boekwaarde betaal, wat zij verdient en de koers tegenover de winst. */
export function boekmaatstaven({ a, achterstand, verdienkracht }: Boektegel): [naam: string, Tegelinhoud][] {
  const { koers, winst, koers_winst: kw, aantal, beurswaarde: bw, boekwaarde: b, koers_boekwaarde: kb, zonder_immaterieel: zonder,
    rendement, op_de_koers: opKoers } = a;
  const bedrag = (waarde: string) => `${miljoen(waarde)} miljoen ${b.valuta}`;
  const reden = (v: Verhouding) => v.niet_zinvol ? `${zonderPunt(v.reden!)}: ${bedrag(v.noemer!)}.` : v.reden;
  const link: [string, string] | undefined = b.bijlagen_ontbreken ? [verdienkracht, "Opnieuw ophalen op Verdienkracht"] : undefined;
  const terugval = bw.terugval && `Berekend op ${dag(bw.datum!)}; voor ${dag(koers.datum!)} ontbreekt nog de wisselkoers`;
  const { jaar } = winst;
  return [
    ["Koers / boekwaarde", { periode: b.eind && `balans ${dag(b.eind)}`,
      link,
      getal: <Getal v={kb}/>,
      vergelijking: kb.waarde == null ? reden(kb) : zonder.waarde != null
        ? groot(metGrens(zonder, `${punt(zonder.waarde)} zonder goodwill en immateriële activa`))
        : `Zonder goodwill en immateriële activa ${zonder.niet_zinvol ? "niet zinvol" : "open"}. ${reden(zonder)}`,
      status: [
        ...(b.aftrek ?? []).map(p => `${p.preferent ? "preferente aandelen" : "andere eigenvermogensinstrumenten"} van ${bedrag(p.waarde)} tellen niet mee`),
        kb.waarde != null && (aantal.peildatum ? `het aantal aandelen is van ${dag(aantal.peildatum)}` : "het aantal aandelen heeft geen peildatum"),
        b.grens && `boekwaarde ${metGrens(b, bedrag(b.waarde!))}. ${zonderPunt(b.grens_reden!)}`, terugval, achterstand] }],
    ["Rendement op boekwaarde", { periode: b.boekjaar && `winst ${b.boekjaar}`,
      link,
      getal: <Getal v={rendement} eenheid="%"/>,
      vergelijking: [reden(rendement), opKoers.waarde != null
        ? groot(metGrens(opKoers, `${punt(opKoers.waarde)}% op de koers van ${dag(bw.datum!)}`)) + (rendement.waarde == null ? "." : "")
        : opKoers.reden === rendement.reden ? undefined
          : opKoers.reden === kb.reden ? "Op de koers open om dezelfde reden als koers / boekwaarde." : `Op de koers open. ${opKoers.reden}`].filter(Boolean).join(" "),
      status: ["na belasting, voor gewone aandeelhouders, op de eindstand",
        b.winst?.grens && `winst ${metGrens(b.winst, bedrag(b.winst.waarde!))}. ${zonderPunt(b.winst.grens_reden!)}`,
        b.grens && `boekwaarde ${metGrens(b, bedrag(b.waarde!))}`] }],
    ["Koers / winst", { periode: winst.boekjaar && `winst ${winst.boekjaar}`,
      getal: <Getal v={kw}/>,
      vergelijking: kw.waarde ? `Koers ${perAandeel(kw.koers!, koers.valuta!)} tegenover ${perAandeel(jaar!.waarde!, winst.valuta!)} winst per aandeel`
        : `${kw.reden}${kw.niet_zinvol ? ` Winst per aandeel: ${perAandeel(jaar!.waarde!, winst.valuta!)}.` : ""}`,
      status: [kw.terugval && `Berekend op ${dag(kw.datum!)}; voor ${dag(koers.datum!)} ontbreekt nog de wisselkoers`,
        kw.waarde && !kw.terugval && `koers van ${dag(kw.datum!)}`,
        winst.voortgezet && jaar?.waarde != null && "winst uit voortgezette activiteiten", kw.nieuwer_verslag] }],
  ];
}

/** De berekening van boven naar beneden, met per bedrag zijn herkomst. */
export function Boekbedragen({ a }: { a: Boekanalyse }) {
  const { koers, winst, wisselkoers: wissel, koers_winst: kw, aantal, beurswaarde: bw, boekwaarde: b, koers_boekwaarde: kb,
    zonder_immaterieel: zonder, rendement, op_de_koers: opKoers } = a;
  const bedrag = (waarde: string) => `${miljoenbedrag(waarde)} ${b.valuta}`;
  const alsTekst = useTekstvorm();
  const { eigen_vermogen: ev, aftrek = [], immaterieel, winst: w } = b;
  const rekendag = bw.terugval ? bw : kw.terugval ? kw : undefined;
  const omrekening = bw.wisselkoers && ` × wisselkoers`;
  const verhouding = (v: Verhouding, eenheid = "") => v.waarde != null ? metGrens(v, `${percentage(Number(v.waarde), 2).replace(/^-/, "\u2212")}${eenheid}`)
    : v.niet_zinvol ? "Niet zinvol" : undefined;
  // Zelfde koers en winst, ander aantal aandelen: daardoor is dit niet het omgekeerde van koers / winst.
  const omgekeerd = opKoers.omgekeerd && [
    `Het omgekeerde van koers / winst is ${punt(opKoers.omgekeerd)}%. Dat deelt door het verwaterde, gewogen gemiddelde aantal aandelen over ${winst.boekjaar}; dit rendement door het aantal ${
      aantal.peildatum ? `van ${dag(aantal.peildatum)}` : "zonder peildatum bij EODHD"}.`];
  return <Prijsbedragen titel="Van koers naar koers / boekwaarde, rendement op boekwaarde en koers / winst">
    <Rij naam="Koers" bij={koers.datum && `slotkoers ${dag(koers.datum)}`} reden={koers.reden}
      bedrag={koers.waarde && <>{perAandeel(koers.waarde, koers.valuta!, 8)}
        {koers.bronvaluta !== koers.valuta && <><br/>{miljoenen.format(Number(koers.bronwaarde))} {koers.bronvaluta}</>}</>}>
      <Koersbron a={a}/>
    </Rij>
    {rekendag && <Rij grondslag naam="Koers op de rekendatum" bij={`slotkoers ${dag(rekendag.datum!)}`} bedrag={perAandeel(rekendag.koers!, koers.valuta!, 8)}>
      <p>De laatste dag met een slotkoers én een wisselkoers waarop deze jaarcijfers al bekend waren.</p></Rij>}
    {wissel && <Rij grondslag naam="Wisselkoers" bij={wissel.datum && dag((rekendag ?? wissel).datum!)}
      reden={rekendag && wissel.datum ? `Die van ${dag(wissel.datum)} ontbreekt nog.` : wissel.reden}
      bedrag={(bw.wisselkoers ?? kw.wisselkoers) && `${miljoenen.format(Number(bw.wisselkoers ?? kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`}>
      {wissel.opgehaald_op && <p>Slotkoers van {wissel.van}{wissel.naar} bij EODHD, opgehaald op {ophaaldatum(wissel.opgehaald_op, "short")}.</p>}
    </Rij>}
    <Rij grondslag naam="Aantal aandelen" bij={aantal.waarde && (aantal.peildatum ? `per ${dag(aantal.peildatum)}` : "peildatum onbekend")}
      reden={aantal.reden} bedrag={aantal.waarde && aandelen(aantal.waarde)}>
      {aantal.bron && <Aantalbron a={a}/>}
    </Rij>
    <Rij grondslag status="berekend" naam="Beurswaarde van de gewone aandelen" reden={bw.reden} bij={bw.terugval && `laatst berekenbaar op ${dag(bw.datum!)}`}
      bedrag={bw.waarde && `${miljoenbedrag(bw.waarde)} ${bw.valuta}`}>
      {bw.controle && <p>Koers × aantal aandelen, met onafgeronde bedragen.
        <br/>Geen splitsing bij EODHD na {dag(bw.controle.vanaf)} tot en met {dag(bw.controle.tot)}.</p>}
    </Rij>
    <Rij status={ev?.minderheid ? "afgeleid uit meerdere posten" : "gerapporteerd"} naam="Eigen vermogen van de aandeelhouders" bij={b.eind && `balans ${dag(b.eind)}`} reden={b.reden}
      bedrag={ev && bedrag(ev.waarde)}>
      {ev && <><Winstbron feit={ev.feit}/>{ev.minderheid
        ? <><p>Hiervan afgetrokken, omdat de rekenrelaties van het verslag het in dit totaal meetellen:</p><Winstbron feit={ev.minderheid.feit}/></>
        : <p>Zonder minderheidsbelangen.</p>}</>}
    </Rij>
    {ev && aftrek.length === 0 && <Rij naam="Niet voor gewone aandeelhouders" reden={b.grens ? "Geen bewezen aftrek." : "Geen: elk onderdeel van de balans komt aan gewone aandeelhouders toe."}/>}
    {aftrek.map(p => <Rij key={p.feit.begrip + p.feit.lid} naam="Niet voor gewone aandeelhouders" bij={p.preferent ? "preferente aandelen" : "andere eigenvermogensinstrumenten"}
      bedrag={`\u2212 ${bedrag(p.waarde)}`}>
      <Winstbron feit={p.feit}/>
      <p><strong>Zit in het eigen vermogen</strong><br/>{p.opname}</p>
      <p><strong>Geen gewoon aandeel</strong><br/>{p.bewijs}</p>
    </Rij>)}
    {b.waarde && <Rij grondslag status="berekend" naam="Boekwaarde" bij="voor gewone aandeelhouders" bedrag={metGrens(b, bedrag(b.waarde))} reden={b.grens_reden}
      stappen={[alsTekst && (ev?.minderheid || aftrek.length > 0) && "afgeleid uit meerdere posten van het verslag"]}>
      <p>Eigen vermogen van de aandeelhouders min wat niet aan gewone aandeelhouders toekomt.</p></Rij>}
    {immaterieel && <Rij status={uitPosten(immaterieel.feiten) ? "afgeleid uit meerdere posten" : "gerapporteerd"} naam="Goodwill en immateriële activa" bedrag={immaterieel.waarde && bedrag(immaterieel.waarde)} reden={immaterieel.reden}
      stappen={[zonder.noemer && `boekwaarde zonder deze post: ${metGrens(b, bedrag(zonder.noemer))}`]}>
      {immaterieel.feiten && <Feiten feiten={immaterieel.feiten}/>}</Rij>}
    {w && <Rij grondslag status={uitPosten(w.feiten) ? "afgeleid uit meerdere posten" : "gerapporteerd"} naam={`Winst voor gewone aandeelhouders ${b.boekjaar}`} bij="na belasting" bedrag={w.waarde && metGrens(w, bedrag(w.waarde))}
      reden={w.reden ?? w.grens_reden}
      stappen={[w.toelichting && (w.toelichting.verschil ? `tabelbedrag uit de toelichting op de winst per aandeel: ${bedrag(w.feiten![0]!.waarde)} min ${bedrag(w.toelichting.verschil.waarde)}`
        : "XBRL-bedrag, door de toelichting op de winst per aandeel als teller aangewezen"),
        alsTekst && !w.toelichting && uitPosten(w.feiten) && "afgeleid uit meerdere posten van het verslag"]}>
      {w.toelichting && <Tellerbron t={w.toelichting}/>}
      {w.feiten && <>{w.toelichting && <p><strong>Winst van de moedermaatschappij</strong></p>}<Feiten feiten={w.feiten}/></>}</Rij>}
    <Rij status="gerapporteerd" naam={`${WINST}${winst.jaar ? ` ${winst.jaar.jaar}` : ""}`} bij={winst.voortgezet && "voortgezette activiteiten"}
      bedrag={winst.jaar?.waarde && perAandeel(winst.jaar.waarde, winst.valuta!, 8)} reden={winst.reden ?? winst.jaar?.reden}>
      {winst.jaar?.feit && <Winstbron feit={winst.jaar.feit}/>}</Rij>
    <Rij status="berekend" naam="Koers / boekwaarde" bedrag={verhouding(kb)} reden={kb.reden}
      stappen={[zonder.waarde != null ? `${verhouding(zonder)} zonder goodwill en immateriële activa` : zonder.reden !== kb.reden && zonder.reden]}>
      {kb.waarde != null && <p>Beurswaarde{omrekening} ÷ boekwaarde, met onafgeronde bedragen.</p>}</Rij>
    <Rij status="berekend" naam="Rendement op boekwaarde" bedrag={verhouding(rendement, "%")} reden={rendement.reden}>
      {rendement.waarde != null && <p>Winst voor gewone aandeelhouders ÷ boekwaarde op {dag(b.eind!)} × 100%. Verdienkracht toont een ander
        rendement: vóór belasting en op het gemiddelde eigen vermogen van de hele groep.</p>}</Rij>
    <Rij status="berekend" naam="Rendement op de koers" bedrag={verhouding(opKoers, "%")} reden={opKoers.reden} stappen={omgekeerd || []}>
      {opKoers.waarde != null && <p>Winst voor gewone aandeelhouders ÷ beurswaarde{omrekening && ` (${omrekening.trim()})`} × 100%.</p>}</Rij>
    <Rij status="berekend" naam="Koers / winst" reden={kw.reden} bij={kw.terugval && `laatst berekenbaar op ${dag(kw.datum!)}`} bedrag={verhouding(kw)}>
      {kw.waarde && <p>Koers{kw.wisselkoers && " × wisselkoers"} ÷ verwaterde winst per aandeel, met onafgeronde bedragen.</p>}
      {kw.controle && <p>Geen splitsing bij EODHD van {dag(kw.controle.vanaf)} tot en met {dag(kw.controle.tot)}.</p>}
    </Rij>
  </Prijsbedragen>;
}

/** De plaats van een tabelbedrag in het verslag. */
function Tabelbron({ t }: { t: Toelichting }) {
  return <p><strong>{t.naam}</strong><br/><code>{t.begrip}</code> · tabel in een tekstblok, geen XBRL-bedrag
    <br/>Regel {`\u201c${t.regel}\u201d`} · kolom {`\u201c${t.kolom}\u201d`} · gedrukt {t.gedrukt}
    <br/>Uit {t.referentie}
    {t.link && <><br/><a href={t.link} target="_blank" rel="noopener noreferrer">Open de toelichting</a></>}
    {t.link_reden && <><br/>{t.link_reden}</>}</p>;
}

/** Waarom dit de teller is, wat ervan af is en hoe hij op de XBRL-feiten aansluit. */
function Tellerbron({ t }: { t: Winsttoelichting }) {
  return <>
    <Tabelbron t={t}/>
    <p><strong>Aangewezen als teller</strong><br/>{t.aanwijzing}</p>
    {t.verschil && <p><strong>Verschil met de winst van de moedermaatschappij</strong><br/>{miljoenbedrag(t.verschil.waarde)} {t.aansluiting.eenheid}
      {t.verschil.regels.map(r => <span key={r.regel}><br/>{`\u201c${r.regel}\u201d`} · gedrukt {r.gedrukt}</span>)}
      {t.verschil.verklaring !== t.aanwijzing && <><br/>{`\u201c${t.verschil.verklaring}\u201d`}</>}</p>}
    <p><strong>Aansluiting op de gewone winst per aandeel</strong><br/>{miljoenbedrag(t.waarde)} {t.aansluiting.eenheid} ÷ {aandelen(t.aantal.waarde)} aandelen gewogen gemiddeld past binnen de afronding bij:</p>
    <Winstbron feit={t.aansluiting}/>
    {t.versies.map(v => <p key={v.referentie}>Zelfde bedrag in {v.referentie}: {`\u201c${v.regel}\u201d`} · gedrukt {v.gedrukt}
      {v.link && <><br/><a href={v.link} target="_blank" rel="noopener noreferrer">Open de toelichting</a></>}</p>)}
  </>;
}

function Feiten({ feiten }: { feiten: (Feit & { teken?: number })[] }): ReactNode {
  return feiten.map(f => <div key={f.begrip}>{f.teken === -1 && <p>Hiervan afgetrokken:</p>}<Winstbron feit={f}/></div>);
}
