import { Fragment, useEffect, useState, type ReactNode } from "react";
import { haal } from "./toegang";
import { Boektegels, maatstaf, type Boekanalyse } from "./boekwaarde";
import { Koersgrafiek, type Koerskeuze } from "./koersgrafiek";
import { Bespreek, Kaartvak, type Kaart } from "./dialoog/kaarten";
import { Melding, Vang } from "./melding";
import { Bronnen } from "./bronnen";
import { lijstcijfer, plek } from "./cijferregel";
import { Historiegrafiek, berekend, historiebanden, historieregels, historiezin, oud, winstbasis, winstvaluta, zonderPunt, type Actueel, type Historie } from "./prijshistorie";
import { Winstschaal, type Schaalpunt } from "./winstschaal";
import { Jaarstaven, gemiddeldgetal, gemiddeldpunt, staafnaam, type Gemiddeldewinst } from "./gemiddeldewinst";
import { Tussenwinst, tussentijds, twaalfTot, type Twaalfmaanden } from "./twaalfmaanden";
import { Prijsbedragen, Rij, Slotkoersbron, Tabelrij, Winstbron, tabelregels, type Aandeeldeel, type Feit, type Koersdeel, type Maatstaf, type Prijskaart, type Tabelregel } from "./prijstabel";
import { Jaarrij, Uitkeringskaart, Uitkeringsrendement, laatsteUitkering, type Jaarregel, type Rekendag, type Uitkering } from "./uitkering";
import { Winstoverkaart, type WinstOver } from "./winstover";
import { VereisteGroeikaart, type VereisteGroei } from "./vereistegroei";
import { Ophaalmelding, Verslagmelding, achterstand } from "./verslagmelding";
import { Grenzen } from "./verdienkracht/bronverantwoording";
import { Tegel, type Tegelinhoud } from "./verdienkracht/kerncijfers";
import { VERWERKEN, type Jaarcijfers } from "./verdienkracht/jaarcijfers";
import type { Kasmaat } from "./verdienkracht/model";
import { dag, groot, klein, miljoen, ongeveer, ophaaldatum, perAandeel, percentage, punt } from "./verdienkracht/notatie";
import { AlleenScherm, AlleenTekst } from "./tekstvorm";
import { Waarderingsfout, Waarderingskaart } from "./waardering";
import { Positiekaart } from "./waardering/positie";
import { Prijsgrenzenkaart } from "./waardering/prijsgrenzen";
import type { Waarderingsstand } from "./waardering/gegevens";
import styles from "./verdienkracht.module.css";

export type Prijsanalyse = Aandeeldeel & {
  twaalf_maanden: Twaalfmaanden<Feit> | null;
  gemiddelde_winst: Gemiddeldewinst<Feit>;
  historie: Historie;
  uitkering: Uitkering;
  kaart: Prijskaart<Record<"koers_winst" | "winst" | "beurswaarde" | "kasrendement" | "uitkeringsrendement", Maatstaf> & { /** Elk getal apart, voor de vergelijking met een ander aandeel. */
    naast_elkaar: Record<"jaarwinst" | "gemiddelde" | "kasrendement", Maatstaf> }>;
  /** Ontbreekt in een gesprek dat vóór stap 13 is vastgelegd. */
  vereiste_groei?: VereisteGroei;
  /** Ontbreekt in gesprekken van vóór deze kaart. */ winst_over?: WinstOver;
  kasrendement: Rekendag & {
    waarde?: string; reden?: string; geschat?: true;
    /** Geldt voor de kas, de beurswaarde en het rendement. */ status?: string;
    jaar?: number; bedrag?: string; valuta?: string; grens?: string; grens_reden?: string; kasmaat?: Kasmaat;
    gemiddeld?: { waarde?: string; geschat?: true; status?: string; jaren?: number[]; bedrag?: string; kasmaat?: Kasmaat; reden?: string; uitgesloten: Record<string, string> };
  };
};
export type Prijsuitkomst = Prijsanalyse | Boekanalyse;
type Antwoord = { analyse: Prijsuitkomst | null; versie?: string | null; fouten: Record<string, string> };
/** `past_bij`: het kenmerk van de jaarcijfers waar deze prijs volgens de server bij past, of null als zij er geen gebruikt. */
type Gelezen = Antwoord & { past_bij: string | null };

const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;
const GEEN_FOUTEN: Antwoord["fouten"] = {};

export type Prijsstand = ReturnType<typeof usePrijs>;

/** De opgeslagen prijs van één notering. Hoort bij de pagina van het aandeel, zodat elk tabblad dezelfde uitkomst gebruikt.
    `bijwerken` leest haar en werkt haar bij, `lezen` haalt alleen op wat al is opgeslagen. Staat los van een lopende
    ophaalbeurt; nieuwe jaarcijfers geven een nieuwe berekening. */
export function usePrijs({ id, code }: { id: number; code: string }, cijfers: Jaarcijfers, modus?: "bijwerken" | "lezen") {
  const [antwoord, toon] = useState<Gelezen>();
  /** `bij`: de getoonde prijs die niet kon worden bijgewerkt. */
  const [fout, meld] = useState<{ tekst: string; bij?: string | null }>();
  const [werkt, zetBezig] = useState(false);
  const [poging, opnieuw] = useState(0);
  const [gelezen, zetGelezen] = useState<string | null>();
  // Werkt Verdienkracht de jaarcijfers bij het openen bij, dan volgt met hun nieuwe kenmerk een nieuwe berekening.
  const gereed = cijfers.gelezen, opent = cijfers.status === "controleren";
  const stand = cijfers.kenmerk;
  const passend: Omit<Antwoord, "fouten"> & Partial<Pick<Gelezen, "past_bij">> | undefined = antwoord?.analyse && (antwoord.past_bij === null || antwoord.past_bij === cijfers.kenmerk) ? antwoord : undefined;

  // Een net gelezen prijs die niet past, rust op nieuwere jaarcijfers dan het scherm toont, bijvoorbeeld na verversen in een ander venster.
  useEffect(() => { if (antwoord?.analyse && !passend && !cijfers.bezig && !opent) cijfers.herlees(); }, [antwoord, opent]);

  useEffect(() => {
    if (!gereed || !modus) return;
    const controller = new AbortController();
    let gelezenVersie: string | null | undefined;
    async function vraag(method: "GET" | "POST") {
      const reactie = await haal(`/api/v1/aandelen/${id}/prijs?${new URLSearchParams({ code })}`,
        { method, signal: AbortSignal.any([controller.signal, AbortSignal.timeout(method === "POST" ? VERWERKEN : 60000)]) });
      const data = await reactie.json();
      if (controller.signal.aborted) return;
      // Ook een leeg antwoord geldt: dan past de eerdere prijs niet meer bij de opgeslagen gegevens.
      if (!reactie.ok) return meld({ tekst: typeof data.detail === "string" ? data.detail : "De server gaf een fout.", bij: gelezenVersie });
      if (method === "POST") return toon(data);
      gelezenVersie = data.versie;
      // Lezen vernieuwt niets: bij dezelfde prijs blijft staan wat eerder niet lukte.
      toon(vorige => data.versie && vorige?.versie === data.versie ? vorige : data);
      meld(vorige => data.versie && vorige?.bij === data.versie ? vorige : undefined);
    }
    async function open() {
      if (modus === "bijwerken") meld(undefined);
      zetBezig(true);
      try {
        // Eerst wat al is opgeslagen; het bijwerken kan op een trage bron wachten.
        await vraag("GET");
        if (!controller.signal.aborted) zetGelezen(stand);
        if (modus === "bijwerken") await vraag("POST");
      } catch {
        if (!controller.signal.aborted) meld({ tekst: "Geen verbinding met AIMM.", bij: gelezenVersie });
      }
      if (controller.signal.aborted) return;
      zetGelezen(stand);
      zetBezig(false);
    }
    open();
    return () => {
      controller.abort();
      // Heropenen wacht op de prijs die dan is opgeslagen.
      zetGelezen(undefined);
    };
  }, [id, code, gereed, stand, poging, modus]);

  return { fout: fout?.tekst ?? "", werkt, opnieuw: () => opnieuw(n => n + 1),
    /** Of de opgeslagen prijs bij deze jaarcijfers is opgevraagd. */
    gelezen: gereed && gelezen === stand,
    /** De prijs die volgens de server op precies deze jaarcijfers rust, of op geen: dan is alles open wat jaarcijfers vraagt. */
    passend,
    /** De laatst gelezen koers. Die rust niet op jaarcijfers en blijft dus staan als er geen passende prijs is. */
    koers: antwoord?.analyse as Koersdeel | undefined,
    /** Welke prijsbronnen niet te lezen waren. Ook dat rust niet op jaarcijfers en geldt dus met en zonder passende prijs. */
    fouten: antwoord?.fouten ?? GEEN_FOUTEN };
}

/** De prijs op de laatste slotkoers. */
export function Prijs({ aandeel: { naam }, cijfers, prijs: { passend, koers, fouten, fout, werkt, gelezen }, waardering, werkBij, alleenLezen, koersperiode, verdienkracht }: {
  aandeel: { naam: string }; cijfers: Jaarcijfers; prijs: Prijsstand; waardering: Waarderingsstand; werkBij: () => void; koersperiode: Koerskeuze;
  /** Ik kwam hier vanuit een gesprek; dat vraagt niets op bij een bron. */
  alleenLezen: boolean;
  /** Het adres van het tabblad met de jaarcijfers. */
  verdienkracht: string;
}) {
  const { bezig } = cijfers;
  const a = passend?.analyse;
  return <section className={styles.pagina}>
    {fout && <Melding soort="fout" kop={a ? "Prijs bijwerken mislukt." : "Prijs laden mislukt."}
      knop={<button onClick={werkBij}>Opnieuw proberen</button>}>{fout}</Melding>}
    {alleenLezen && gelezen && !fout && <Melding soort="info" kop={koers ? "Opgeslagen koers." : "Er is nog geen opgeslagen prijs."}
      knop={<button onClick={werkBij}>Koers bijwerken</button>}>Een gesprek haalt geen nieuwe koers op.</Melding>}
    {!fout && (alleenLezen ? !gelezen : !koers || werkt) && <p role="status">{koers ? "Koers bijwerken…" : "Koers laden…"}</p>}
    <Mislukt fouten={fouten} a={a} koers={koers?.koers} knop={<button disabled={werkt} onClick={werkBij}>Opnieuw proberen</button>}/>
    {a && <Kaartvak kaart="koers"><Koersverloop a={a} periode={koersperiode}/></Kaartvak>}
    {!a && koers && <div className="card"><div className="card-b">
      <p>{koers.koers.waarde ? <>Slotkoers <strong>{perAandeel(koers.koers.waarde, koers.koers.valuta!)}</strong> van {dag(koers.koers.datum!)}</> : koers.koers.reden}</p>
      <Slotkoersbron a={koers}/>
      <p>De uitkomsten op de jaarcijfers, zoals koers / winst, ontbreken tot de prijs met de jaarcijfers van nu is berekend.</p>
    </div></div>}
    {koers && <>
      {bezig && <Melding soort="info" kop="Jaarcijfers ophalen…">De winst per aandeel volgt daarna vanzelf.</Melding>}
      <Ophaalmelding cijfers={cijfers} getroffen={!a || !passend.past_bij ? "Verdienkracht rekent" : `${"boekwaarde" in a ? "Koers / boekwaarde, rendement op boekwaarde en koers / winst" : "Koers / winst, beurswaarde, kasrendement en uitkering"} rekenen`}
        knop={!bezig && <button onClick={cijfers.ververs}>Opnieuw ophalen</button>}/>
      <Verslagmelding cijfers={cijfers} pagina={verdienkracht}/>
      {a && <Prijsmaten a={a} naam={naam} achterstand={achterstand(cijfers.volledig?.jaarverslag)} verdienkracht={verdienkracht}
        na={{ ["winst_over" in a && a.winst_over ? "winstover" : "vereistegroei"]: <>
          <Vang bij={waardering.concept} terugval={<Waarderingsfout w={waardering} kop="Deze berekening is niet te tonen.">Een deel van de bewaarde uitkomst is niet te lezen. Zij is niet gewijzigd.</Waarderingsfout>}><Waarderingskaart w={waardering}/></Vang>
          <Vang bij={waardering.concept} terugval={<Melding soort="fout" kop="De koop- en houdgrens van deze berekening is niet te tonen."/>}><Prijsgrenzenkaart w={waardering}/></Vang>
          <Vang bij={waardering.concept} terugval={<Melding soort="fout" kop="De maximale positie van deze berekening is niet te tonen."/>}><Positiekaart w={waardering}/></Vang></> }}/>}
    </>}
  </section>;
}

export function Koersverloop({ a, periode }: { a: NonNullable<Antwoord["analyse"]>; periode?: Koerskeuze }) {
  return a.verloop.perioden.alles
    ? <Koersgrafiek periode={periode} verloop={a.verloop}
        twaalf={"twaalf_maanden" in a && a.twaalf_maanden?.koers_winst?.waarde != null} vereist={"vereiste_groei" in a && !!a.vereiste_groei}/>
    : <Melding soort="info" kop="Geen koersgrafiek.">{a.koers.reden}</Melding>;
}

type Maten = { a: Prijsuitkomst; naam: string; achterstand?: string; verdienkracht: string };

/** De kaarten van het rekenmodel in hun vaste volgorde. `achterstand` meldt dat de jaarcijfers achterlopen. */
export function prijskaarten({ a, naam, achterstand, verdienkracht }: Maten): [Kaart, ReactNode][] {
  const melding = achterstand?.replace(/\.$/, "");
  const maatstaven = (tegels: ReactNode, bedragen: ReactNode): [Kaart, ReactNode] =>
    ["prijsmaatstaven", <>{tegels}<Bespreek kaart="prijsmaatstaven"/>{bedragen}</>];
  return "boekwaarde" in a ? [
    maatstaven(<Boektegels a={a} achterstand={melding} verdienkracht={verdienkracht}/>, <Bedragen a={a} verdienkracht={verdienkracht}/>),
  ] : [
    maatstaven(<Tegels a={a} achterstand={melding} verdienkracht={verdienkracht}/>, null),
    ["uitkering", <Uitkeringskaart u={a.uitkering} naam={naam}/>],
    ...a.vereiste_groei ? [["vereistegroei", <VereisteGroeikaart v={a.vereiste_groei}/>] as [Kaart, ReactNode]] : [],
    ...a.winst_over ? [["winstover", <Winstoverkaart v={a.winst_over}/>] as [Kaart, ReactNode]] : [],
    ["prijshistorie", <Perspectief a={a} achterstand={achterstand !== undefined}/>],
  ];
}

/** `na`: wat op de pagina na een kaart staat en niet bij het cijferpakket of een gesprek hoort. */
export function Prijsmaten({ na, ...maten }: Maten & { na?: Partial<Record<Kaart, ReactNode>> }) {
  return <>
    {prijskaarten(maten).map(([kaart, inhoud]) => <Fragment key={kaart}><Kaartvak kaart={kaart}>{inhoud}</Kaartvak>{na?.[kaart]}</Fragment>)}
    <Kaartvak kaart="prijsmaatstaven"><Prijsberekening {...maten}/></Kaartvak>
  </>;
}

/** De berekening onder de maatstaven van een onderneming. Bij een bank of verzekeraar hoort zij bij de tegels. */
export function Prijsberekening({ a, verdienkracht }: Pick<Maten, "a" | "verdienkracht">) {
  return "boekwaarde" in a ? null : <Bedragen a={a} verdienkracht={verdienkracht}/>;
}

/** Per storing één melding: welke dienst faalde, wat daardoor open blijft en van wanneer de behouden gegevens zijn. Zonder passende prijs `a`
    staan er geen uitkomsten; dan telt alleen het gevolg voor de getoonde `koers`. */
export function Mislukt({ fouten, a, koers = a?.koers, knop }: { fouten: Record<string, string>; a?: Antwoord["analyse"]; koers?: Koersdeel["koers"]; knop?: ReactNode }) {
  const mislukt = Object.entries(fouten).map(([bron, reden]) => ({ bron: bron.startsWith("rente") ? bron : bron.split(" ")[0]!, reden: reden.replace(/\.$/, "") }));
  const diensten = Map.groupBy(mislukt, ({ bron }) => bron === "eenheid" || bron === "handel" ? "ESMA FIRDS"
    : bron.startsWith("rente") ? RENTEDIENST[bron.split(" ")[1]!] ?? "Rente" : "EODHD");
  return [...diensten].map(([dienst, storing]) => <Melding key={dienst} soort="fout" kop={`${dienst} ophalen mislukt.`} knop={knop}>
    {[...new Set(storing.map(({ reden }) => reden))].join(". ")}. {storing.map(({ bron }) => bron === "koers" ? koers && koersgevolg(koers) : a && gevolg(bron, a)).filter(Boolean).join(" ")}
  </Melding>);
}

/** De dienst achter de rente per valuta. */
const RENTEDIENST: Record<string, string> = { EUR: "Eurostat", USD: "US Treasury" };

const koersgevolg = (koers: Koersdeel["koers"]) => koers.datum ? `Je ziet nog de slotkoers van ${dag(koers.datum)}, opgehaald op ${ophaaldatum(koers.opgehaald_op!)}.`
  : "Zonder slotkoers blijven de grafiek en alle uitkomsten hieronder open.";

/** Wat een andere mislukte bron dan de koers betekent voor de uitkomsten op het scherm. */
function gevolg(bron: string, a: NonNullable<Antwoord["analyse"]>) {
  const { koers, begin } = a;
  const van = (moment: string) => `van ${ophaaldatum(moment)}`;
  const boek = "boekwaarde" in a;
  const uitkomsten = boek ? "oers / winst, koers / boekwaarde en het rendement op de koers" : "oers / winst, beurswaarde, kasrendement en uitkeringsrendement";
  const omgerekend = boek ? uitkomsten : "oers / winst, kasrendement en uitkeringsrendement";
  if (bron.startsWith("rente")) {
    const rente = "vereiste_groei" in a ? a.vereiste_groei?.rente : undefined;
    return `${rente?.waarde ? `De grens voor blijvende groei gebruikt de rente van ${dag(rente.datum!)}.` : "Zonder rente kan AIMM niet toetsen of de vereiste groei blijvend kan zijn."} Koers en jaarcijfers veranderen hierdoor niet.`;
  }
  if (bron === "handel") return begin.soort === "onbevestigd" ? "Het begin van de koerslijn is niet bevestigd."
    : begin.opgehaald_op ? `Het begin van de koerslijn volgt uit de gegevens ${van(begin.opgehaald_op)}.`
      : "Het begin van de koerslijn volgt uit het jaarverslag.";
  if (bron === "splitsingen") {
    return a.splitsingen.opgehaald_op ? a.splitsingen.reden ? `${a.splitsingen.reden} K${uitkomsten} blijven open en de koerslijn kan korter zijn.`
      : `De controle op splitsingen gebruikt de gegevens ${van(a.splitsingen.opgehaald_op)}.`
      : `Zonder splitsingshistorie blijven k${uitkomsten} open en kan de koerslijn korter zijn.`;
  }
  if (bron === "dividend") {
    const reeks = a.verloop.dividend, opgehaald = reeks?.herkomst?.bronnen?.[0]?.opgehaald_op;
    return opgehaald ? reeks.reden ? `${reeks.reden} De verandering met dividend blijft open.` : `De verandering met dividend gebruikt de dividendreeks ${van(opgehaald)}.`
      : "Zonder dividendreeks blijft de verandering met dividend open.";
  }
  if (bron === "eenheid") return a.eenheid.opgehaald_op
    ? `K${uitkomsten} gebruiken de CFI-code ${van(a.eenheid.opgehaald_op)}.`
    : `Zonder CFI-code blijven k${uitkomsten} open.`;
  return a.wisselkoers?.opgehaald_op ? `K${omgerekend} gebruiken de wisselkoersen ${van(a.wisselkoers.opgehaald_op)}.`
    : `Zonder wisselkoers blijven k${omgerekend} open.`;
}

function Tegels({ a, achterstand, verdienkracht }: { a: Prijsanalyse; achterstand?: string; verdienkracht: string }) {
  const { koers, winst, koers_winst: kw, twaalf_maanden: twaalf, gemiddelde_winst: gem, beurswaarde: bw, kaart: { tegels: t } } = a;
  const { banden, reden: zonderBand } = historiebanden(a.historie);
  const koersdag = kw.datum ?? twaalf?.koers_winst?.datum ?? gem.koers_winst?.datum ?? koers.datum;
  const punten: Schaalpunt[] = [
    ...kw.waarde ? [{ waarde: kw.waarde, naam: `jaarwinst ${winst.boekjaar}`, leeftijd: oud(kw.leeftijd!), soort: "jaar" as const }] : [],
    ...gemiddeldpunt(gem),
    ...twaalf?.koers_winst?.waarde ? [{ waarde: twaalf.koers_winst.waarde, naam: twaalfTot(twaalf.eind!), leeftijd: oud(twaalf.leeftijd!),
      soort: "twaalf" as const, geschat: twaalf.koers_winst.geschat }] : []];
  const deel = tussentijds(twaalf);
  return <ul className={`${styles.kerncijfers} ${styles.prijstegels}`} id="prijsmaatstaven" aria-label="Prijsmaatstaven">
    <Tegel naam={punten.length > 1 ? `Koers / winst, op ${punten.length > 2 ? "drie" : "twee"} winsten` : "Koers / winst"}
      getal={<>
        {koersdag && <small className="muted">koers van {dag(koersdag)}</small>}
        {!kw.waarde && <>{maatstaf(t.koers_winst).getal}<span>{t.koers_winst.cijfer?.reden}</span></>}
      </>}
      beeld={<Winstschaal banden={banden} punten={punten}/>}
      vergelijking={[t.koers_winst.vergelijking, banden.length > 0 && "Aan het eind van een boekjaar was het jaar zelf net afgelopen; de winst van het jaar ervoor was toen ongeveer twaalf maanden oud."].filter(Boolean).join(" ")}
      status={[zonderBand, ...t.koers_winst.regels, achterstand]}
      link={twaalf?.ophalen ? [verdienkracht, "Opnieuw ophalen op Verdienkracht"] : undefined}/>
    <Tegel naam={staafnaam(gem)} periode={gem.valuta}
      getal={<div className={styles.metvlak}>
        {gem.jaren.length > 0 ? <Jaarstaven winst={gem}/> : <span>{ontbreekt}<span>{gem.reden}</span></span>}
        {deel && <Tussenwinst winst={deel}/>}
      </div>}
      status={t.winst.regels}/>
    <Tegel naam="Beurswaarde" {...maatstaf(t.beurswaarde)}
      getal={bw.waarde ? <strong>{ongeveer(bw)}{miljoen(bw.waarde)} <small>miljoen {bw.valuta}</small></strong> : ontbreekt}/>
    <Tegel naam="Kasrendement" {...maatstaf(t.kasrendement)}/>
    <Uitkeringsrendement tegel={t.uitkeringsrendement} u={a.uitkering} kas={a.kasrendement}/>
  </ul>;
}

/** De prijsmaatstaven van een reguliere onderneming zonder beeld: elk getal apart, met wat het begrenst. */
export function prijsmaatstaven({ kaart: { tegels: { naast_elkaar: n } }, gemiddelde_winst: gem }: Prijsanalyse): Record<"jaarwinst" | "gemiddelde" | "kasrendement", Tegelinhoud> {
  return { jaarwinst: maatstaf(n.jaarwinst), gemiddelde: maatstaf(n.gemiddelde, () => gemiddeldgetal(gem)), kasrendement: maatstaf(n.kasrendement) };
}

/** Wat een kasrendement niet laat zien. */
export const KASRENDEMENT_GRENS = "De kas is van de hele groep, dus ook van aandeelhouders in deels eigen dochters. Aandelenbeloning is er niet van afgetrokken.";

/** Koers / winst aan het eind van de laatste boekjaren op twee winsten, naast de laatste. Zonder oordeel: dat volgt pas bij de waardering. */
function Perspectief({ a, achterstand }: { a: Prijsanalyse; achterstand: boolean }) {
  const { koers, historie: h, koers_winst: kw, twaalf_maanden: t, winst, kasrendement: kas } = a;
  const datum = kw.datum ?? t?.koers_winst?.datum;
  const actueel: Actueel | undefined = datum == null ? undefined : { datum,
    jaarwinst: kw.waarde == null ? undefined : { waarde: kw.waarde, winst: winst.jaar!.waarde!, valuta: winst.valuta!, jaar: winst.boekjaar!,
      leeftijd: kw.leeftijd!, ouder: achterstand && kw.ouder_dan_historie! },
    twaalf: t?.koers_winst?.waarde == null ? undefined : { waarde: t.koers_winst.waarde, winst: t.waarde!, valuta: t.valuta!, eind: t.eind!,
      leeftijd: t.leeftijd!, geschat: t.koers_winst.geschat, winst_geschat: t.geschat } };
  const winstjaren = h.reden === undefined && winstvaluta(h.jaren);
  return <div className="card">
    <div className="card-h"><h2>Is deze prijs hoog voor dit bedrijf?</h2><Bespreek kaart="prijshistorie"/></div>
    <div className="card-b">
      {h.reden !== undefined ? <p><strong>Historie open.</strong> {h.reden}</p> : <>
        <AlleenScherm><p className={styles.legenda}>
          {berekend(h.jaren.map(j => j.ervoor)) && <span><Teken soort="open"/>{groot(h.spreiding.ervoor.basis)}, toen ongeveer twaalf maanden oud</span>}
          {berekend(h.jaren.map(j => j.zelf)) && <span><Teken soort="dicht"/>{groot(h.spreiding.zelf.basis)}, dat toen net was afgelopen</span>}
          {h.jaren.some(j => j.zelf.waarde && j.ervoor?.waarde) && <span><Teken soort="pijl"/>Van de winst van het jaar ervoor naar die van het jaar zelf</span>}
          {actueel?.jaarwinst && <span><Teken soort="open"/>Bij {dag(actueel.datum)}: op de laatst bekende jaarwinst, die over {actueel.jaarwinst.jaar}; haar leeftijd staat eronder</span>}
          {actueel?.twaalf && <span><Teken soort={actueel.twaalf.geschat ? "geschat" : "dicht"}/>Bij {dag(actueel.datum)}: op de laatste twaalf maanden{actueel.twaalf.geschat && ", geschat"}; einddatum en leeftijd staan eronder</span>}
          {winstjaren && <span>Onder elk jaartal: {winstjaren}, van het jaar ervoor naar het jaar zelf</span>}
        </p></AlleenScherm>
        <Historiegrafiek historie={h} actueel={actueel}/>
        <p>{historiezin(h)}</p>
        <Grenzen regels={perJaar(h.jaren.flatMap(j => [j.zelf, j.ervoor]).flatMap(c => c?.periode?.jaar == null ? [] : [{ jaar: c.periode.jaar, voorbehoud: c.voorbehoud }]))}/>
        {zonderPunt(h.jaren).map(([jaren, reden]) => <p key={reden}><strong>{jaren}</strong> · {reden}</p>)}
        {!actueel?.jaarwinst && <p><strong>{koers.datum ? dag(koers.datum) : "Laatste koers"}</strong> · {kw.reden}</p>}
        <AlleenTekst>{winstbasis(h.jaren).map(([jaren, basis]) => <p key={basis}><strong>{jaren}</strong> · winst per aandeel uit {basis}</p>)}</AlleenTekst>
        {h.voorbehoud && berekend(h.jaren.flatMap(j => [j.zelf, j.ervoor])) && <p><strong>Let op.</strong> {h.voorbehoud.join(" ")}</p>}
        <p className="muted">Een hoge waarde kan ook door een lage winst komen. De eigen historie bewijst niet dat een prijs terecht is.</p>
      </>}
      {kas.waarde != null && <p className="muted">Kasrendement: {klein(KASRENDEMENT_GRENS)}</p>}
    </div>
    {h.reden === undefined && <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> per boekjaar</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>Koers / winst aan het eind van elk boekjaar</caption>
        <tbody>
          {historieregels(h).map(r => <Rij key={r.id} plek={plek(r)} naam={r.naam} bij={r.bij} bedrag={r.bedrag} stappen={r.regels}>
            {!!r.winst?.herkomst?.feiten && <><Bronnen bronnen={r.winst.herkomst.bronnen}/>
              {(r.winst.herkomst.feiten as unknown as Feit[]).map((f, i) => <Winstbron key={i} feit={f}/>)}</>}</Rij>)}
        </tbody>
      </table></div>
    </details>}
  </div>;
}

const PUNT = <circle cx={9} cy={7} r={5}/>;

/** Een punt of pijl in de legenda, zoals in de grafiek. */
function Teken({ soort }: { soort: "open" | "dicht" | "geschat" | "pijl" }) {
  return <svg width={18} height={14} aria-hidden="true" className={{ open: styles.openpunt, dicht: styles.dichtpunt, geschat: styles.geschatpunt, pijl: styles.dichtpunt }[soort]}>
    {soort === "pijl" ? <path d="M0 6h9V2l8 5-8 5V8H0z"/> : PUNT}</svg>;
}

/** Elk voorbehoud van een jaarwinst, per jaar elke zin één keer. */
const perJaar = (bedragen: { jaar: number; voorbehoud?: string[] }[]) => [...new Map(bedragen.flatMap(({ jaar, voorbehoud = [] }) =>
  voorbehoud.map((zin): [string, [number, string]] => [`${jaar} ${zin}`, [jaar, zin]]))).values()].toSorted(([a], [b]) => a - b);

/** Elke rij van de tabel, met de bedragen van de laatste uitkering vóór het rendement daarop. */
function prijsregels(a: Prijsuitkomst): (Tabelregel | Jaarregel)[] {
  const verhouding = "boekwaarde" in a ? (w: string) => punt(w, 2) : (w: string, veld: string) => veld === "koers_gemiddelde_winst" ? gemiddeldgetal(a.gemiddelde_winst) : percentage(Number(w));
  return tabelregels(a.kaart.rijen, verhouding).flatMap(r => r.veld === "uitkeringsrendement" && "uitkering" in a ? [...laatsteUitkering(a.uitkering), r] : [r]);
}
/** De cijfers van de kaart in woorden, voor het gesprek. */
export const prijscijfers = (a: Prijsuitkomst) => prijsregels(a).map(r => lijstcijfer("prijsmaatstaven", r));

/** De berekening van boven naar beneden, met per bedrag zijn herkomst. */
function Bedragen({ a, verdienkracht }: { a: Prijsuitkomst; verdienkracht: string }) {
  return <Prijsbedragen voorbehoud={a.kaart.voorbehoud}
    titel={"boekwaarde" in a ? "Van koers naar koers / boekwaarde, rendement op boekwaarde en koers / winst" : "Van koers naar koers / winst, beurswaarde, kasrendement en uitkeringsrendement"}>
    {prijsregels(a).map(r => "bron" in r ? <Jaarrij key={r.id} r={r}/> : <Tabelrij key={r.id} r={r}>
      {r.veld === "kas" && <p><a href={`${verdienkracht}#kasjaren`}>Bekijk de kas per jaar</a></p>}</Tabelrij>)}
  </Prijsbedragen>;
}
