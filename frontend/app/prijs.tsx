import { Fragment, useEffect, useState, type ReactNode } from "react";
import { haal } from "./toegang";
import { Boekbedragen, Boektegels, type Boekanalyse } from "./boekwaarde";
import { Koersgrafiek, type Koerskeuze } from "./koersgrafiek";
import { Bespreek, Kaartvak, type Kaart } from "./dialoog/kaarten";
import { Melding, Vang } from "./melding";
import { Historiegrafiek, berekend, historiebanden, historiezin, oud, splitsstappen, winstvaluta, zonderPunt, type Actueel, type Boekjaar, type Historie, type Spreiding,
  type Verhouding } from "./prijshistorie";
import { Winstschaal, type Schaalpunt } from "./winstschaal";
import { Jaarstaven, buitenGemiddelde, gemiddeldgetal, gemiddeldpunt, gemiddeldregel, jaarregels, kwstatus, metStatus, staafnaam, verschilgetal, verschilzin, type Gemiddeldewinst, type Winstjaar } from "./gemiddeldewinst";
import { Koppelbewijs, Tussenwinst, tussenregel, tussentijds, twaalfregels, twaalfTot, zoekdatum, type Twaalfmaanden } from "./twaalfmaanden";
import { Aantalrij, Koersbron, Prijsbedragen, Rij, Slotkoersbron, WINST, Winstbron, aandelen, aantalverschil, miljoenbedrag, type Aandeeldeel, type Feit, type Koersdeel } from "./prijstabel";
import { BEURSWAARDE, Rekendagrij, Uitkeringskaart, Uitkeringsrendement, Uitkeringsrijen, type Rekendag, type Uitkering } from "./uitkering";
import { VereisteGroeikaart, type VereisteGroei } from "./vereistegroei";
import { Ophaalmelding, Verslagmelding, achterstand } from "./verslagmelding";
import { Grenzen } from "./verdienkracht/bronverantwoording";
import { Tegel, type Tegelinhoud } from "./verdienkracht/kerncijfers";
import { VERWERKEN, type Jaarcijfers } from "./verdienkracht/jaarcijfers";
import { afleiding, geschat, markering, ontbrekendeBetalingen, voorbehoud } from "./verdienkracht/kasmaat";
import type { Kasmaat } from "./verdienkracht/model";
import { dag, dagen, groot, jarenreeks, klein, metTeken, MIN, miljoen, miljoenen, ongeveer, ophaaldatum, perAandeel, percentage, perTekst, punt, terugvalzin } from "./verdienkracht/notatie";
import { AlleenScherm } from "./tekstvorm";
import { Waarderingsfout, Waarderingskaart } from "./waardering";
import { Positiekaart } from "./waardering/positie";
import { Prijsgrenzenkaart } from "./waardering/prijsgrenzen";
import type { Waarderingsstand } from "./waardering/gegevens";
import styles from "./verdienkracht.module.css";

export type Prijsanalyse = Aandeeldeel & {
  twaalf_maanden: Twaalfmaanden<Feit> | null;
  gemiddelde_winst: Gemiddeldewinst<Feit>;
  historie: Historie<Feit>;
  uitkering: Uitkering;
  /** Ontbreekt in een gesprek dat vóór stap 13 is vastgelegd. */
  vereiste_groei?: VereisteGroei;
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
        na={{ vereistegroei: <>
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
    maatstaven(<Boektegels a={a} achterstand={melding} verdienkracht={verdienkracht}/>, <Boekbedragen a={a}/>),
  ] : [
    maatstaven(<Tegels a={a} achterstand={melding} verdienkracht={verdienkracht}/>, null),
    ["uitkering", <Uitkeringskaart u={a.uitkering} naam={naam}/>],
    ...a.vereiste_groei ? [["vereistegroei", <VereisteGroeikaart a={a} v={a.vereiste_groei}/>] as [Kaart, ReactNode]] : [],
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
  const { koers, winst, koers_winst: kw, twaalf_maanden: twaalf, gemiddelde_winst: gem, aantal, beurswaarde: bw } = a;
  const { reden: jaarreden, terugval, voortgezet } = jaarwinst(a);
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
        {!kw.waarde && <>{kw.niet_zinvol ? nietZinvol : ontbreekt}<span>{jaarreden}</span></>}
      </>}
      beeld={<Winstschaal banden={banden} punten={punten}/>}
      vergelijking={[verschilzin(gem), banden.length > 0 && "Aan het eind van een boekjaar was het jaar zelf net afgelopen; de winst van het jaar ervoor was toen ongeveer twaalf maanden oud."].filter(Boolean).join(" ")}
      status={[zonderBand, terugval, voortgezet, ...twaalfregels(twaalf, kw.reden), gemiddeldregel(gem, kw.reden), kw.nieuwer_verslag, achterstand]}
      link={twaalf?.ophalen ? [verdienkracht, "Opnieuw ophalen op Verdienkracht"] : undefined}/>
    <Tegel naam={staafnaam(gem)} periode={gem.valuta}
      getal={<div className={styles.metvlak}>
        {gem.jaren.length > 0 ? <Jaarstaven winst={gem}/> : <span>{ontbreekt}<span>{gem.reden}</span></span>}
        {deel && <Tussenwinst winst={deel}/>}
      </div>}
      status={[voortgezet, ...jaarregels(gem), deel && tussenregel(deel), deel && "niet op jaarbasis"]}/>
    <Tegel naam="Beurswaarde" periode={bw.waarde && `koers van ${dag(koers.datum!)}`}
      getal={bw.waarde ? <strong>{ongeveer(bw)}{miljoen(bw.waarde)} <small>miljoen {bw.valuta}</small></strong> : ontbreekt}
      vergelijking={bw.waarde ? `${perAandeel(koers.waarde!, koers.valuta!)} × ${aandelen(aantal.waarde!)} aandelen` : bw.reden}
      status={[bw.waarde && `Aantal ${aantal.peildatum ? `per ${dag(aantal.peildatum)}` : "zonder peildatum"}${aantalverschil(aantal)}`]}/>
    <Kasrendement k={a.kasrendement} koersdag={koers.datum}/>
    <Uitkeringsrendement u={a.uitkering} kas={a.kasrendement} koersdag={koers.datum}/>
  </ul>;
}

const nietZinvol = <span className={styles.ontbreekt}>Niet zinvol</span>;

/** Waarom koers / winst op de jaarwinst openblijft, en wat haar begrenst. */
function jaarwinst({ koers, winst, koers_winst: kw }: Prijsanalyse) {
  const { jaar } = winst;
  return {
    reden: kw.waarde ? undefined : `${kw.reden}${kw.niet_zinvol ? ` Winst per aandeel over ${jaar!.jaar}: ${perAandeel(jaar!.waarde!, winst.valuta!)}.` : ""}`,
    terugval: kw.terugval && `De wisselkoers van ${dag(koers.datum!)} ontbreekt nog`,
    voortgezet: winst.voortgezet && jaar?.waarde != null && "Winst uit voortgezette activiteiten",
  };
}

/** De prijsmaatstaven van een reguliere onderneming zonder beeld: elk getal apart, met wat het begrenst. */
export function prijsmaatstaven(a: Prijsanalyse): Record<"jaarwinst" | "gemiddelde" | "kasrendement", Tegelinhoud> {
  const { koers, winst, koers_winst: kw, gemiddelde_winst: gem, kasrendement: kas } = a;
  const { reden, terugval, voortgezet } = jaarwinst(a);
  const eerder = (datum?: string) => datum && datum !== koers.datum && `koers van ${dag(datum)}`;
  const gkw = gem.koers_winst;
  return {
    jaarwinst: { periode: winst.boekjaar && `winst ${winst.boekjaar}`, vergelijking: reden,
      getal: kw.waarde ? <strong>{percentage(Number(kw.waarde))}</strong> : kw.niet_zinvol ? nietZinvol : ontbreekt,
      status: [kw.waarde && `winst ${oud(kw.leeftijd!)}`, eerder(kw.datum), terugval, voortgezet, kw.nieuwer_verslag] },
    gemiddelde: { periode: !!gem.mee?.length && `gemiddelde winst ${jarenreeks(gem.mee)}`, vergelijking: verschilzin(gem),
      getal: gkw?.waarde ? <strong>{metStatus(kwstatus(gem), gemiddeldgetal(gem))}</strong> : gkw?.niet_zinvol ? nietZinvol : ontbreekt,
      status: [gemiddeldregel(gem), gkw?.waarde && eerder(gkw.datum), voortgezet, ...buitenGemiddelde(gem)] },
    kasrendement: { ...kasrendement(kas, koers.datum),
      ...kas.waarde != null && { status: [...kasrendement(kas, koers.datum).status, ...buitenKas(kas).map(regel => `gemiddelde: ${regel}`)] } },
  };
}

/** Elk jaar dat niet in de gemiddelde kas telt, met de reden. */
const buitenKas = (k: Prijsanalyse["kasrendement"]) =>
  perTekst(Object.entries(k.gemiddeld?.uitgesloten ?? {})).map(([jaren, reden]) => `${jaren} telt niet mee: ${klein(reden)}`);

const Kasrendement = ({ k, koersdag }: { k: Prijsanalyse["kasrendement"]; koersdag?: string }) => <Tegel naam="Kasrendement" {...kasrendement(k, koersdag)}/>;

/** De kas van het laatste boekjaar en van gemiddeld vijf jaar tegenover dezelfde beurswaarde, met elk voorbehoud van de kas. */
function kasrendement(k: Prijsanalyse["kasrendement"], koersdag?: string): Tegelinhoud {
  const { kasmaat: maat, gemiddeld: gem } = k;
  const vergeleken = gem?.waarde != null;
  const markeringen = [...new Set([...maat?.markeringen ?? [], ...vergeleken ? gem.kasmaat?.markeringen ?? [] : []])];
  // Het gemiddelde bevat het laatste jaar; zijn ontbrekende betalingen noemen dus ook die van dat jaar.
  const betalingen = vergeleken ? ontbrekendeBetalingen(gem.kasmaat, gem.jaren!.length) : ontbrekendeBetalingen(maat, 1);
  const overig = [...voorbehoud(maat && { ...maat, voor: [] }, k.valuta),
    ...vergeleken ? (gem.kasmaat?.onzeker ?? []).filter(t => !maat?.onzeker.includes(t)).map(t => `gemiddelde: ${klein(t)}`) : []];
  return { periode: k.jaar && `kas ${k.jaar}`,
    getal: k.waarde == null ? ontbreekt
      : <strong>{k.grens && <small>{k.grens} </small>}{ongeveer(k)}{punt(k.waarde)}%</strong>,
    vergelijking: k.waarde == null ? k.reden : vergeleken
      ? `${gem.kasmaat?.grens ? `${groot(gem.kasmaat.grens)} ` : ""}${ongeveer(gem)}${punt(gem.waarde!)}% met de gemiddelde kas over ${jarenreeks(gem.jaren!)}`
      : gem?.reden,
    status: k.waarde == null ? [] : [
      k.terugval && terugvalzin(k.datum!, koersdag!),
      k.beurs_geschat && `≈: ${k.beurs_geschat}`, geschat(markeringen) && `≈: ${k.beurs_geschat ? "ook de kas is " : ""}geschat`, afleiding(markeringen), betalingen, ...overig, k.grens_reden && klein(k.grens_reden)] };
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
          {berekend(h.jaren.map(j => j.voor)) && <span><Teken soort="open"/>Op de winst van het jaar ervoor, toen ongeveer twaalf maanden oud</span>}
          {berekend(h.jaren) && <span><Teken soort="dicht"/>Op de winst van het jaar zelf, dat toen net was afgelopen</span>}
          {h.jaren.some(j => j.waarde && j.voor?.waarde) && <span><Teken soort="pijl"/>Van de winst van het jaar ervoor naar die van het jaar zelf</span>}
          {actueel?.jaarwinst && <span><Teken soort="open"/>Bij {dag(actueel.datum)}: op de laatst bekende jaarwinst, die over {actueel.jaarwinst.jaar}; haar leeftijd staat eronder</span>}
          {actueel?.twaalf && <span><Teken soort={actueel.twaalf.geschat ? "geschat" : "dicht"}/>Bij {dag(actueel.datum)}: op de laatste twaalf maanden{actueel.twaalf.geschat && ", geschat"}; einddatum en leeftijd staan eronder</span>}
          {winstjaren && <span>Onder elk jaartal: verwaterde winst per aandeel in {winstjaren}, van het jaar ervoor naar het jaar zelf</span>}
        </p></AlleenScherm>
        <Historiegrafiek historie={h} actueel={actueel}/>
        <p>{historiezin(h)}</p>
        <Grenzen regels={perJaar(h.jaren.flatMap(j => [j, ...j.voor ? [j.voor] : []]))}/>
        {zonderPunt(h.jaren).map(([jaren, reden]) => <p key={reden}><strong>{jaren}</strong> · {reden}</p>)}
        {!actueel?.jaarwinst && <p><strong>{koers.datum ? dag(koers.datum) : "Laatste koers"}</strong> · {kw.reden}</p>}
        {a.begin.soort === "onbevestigd" && berekend(h.jaren.flatMap(j => [j, j.voor])) && <p><strong>Let op.</strong> Het begin van deze notering is
          niet bevestigd; oudere koersen kunnen bij een voorganger horen.</p>}
        <p className="muted">Een hoge waarde kan ook door een lage winst komen. De eigen historie bewijst niet dat een prijs terecht is.</p>
      </>}
      {kas.waarde != null && <p className="muted">Kasrendement: {klein(KASRENDEMENT_GRENS)}</p>}
    </div>
    {h.reden === undefined && <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> per boekjaar</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>Koers / winst aan het eind van elk boekjaar</caption>
        <tbody>
          {h.jaren.toReversed().flatMap(j => [
            <Jaarrij key={j.jaar} j={j} v={j} winstjaar={j.jaar}/>,
            j.voor && <Jaarrij key={`${j.jaar} ervoor`} j={j} v={j.voor} winstjaar={j.voor.jaar}/>])}
          {([["het jaar zelf", h], ["het jaar ervoor", h.voor]] as [string, Spreiding][]).map(([wat, s]) => s.mediaan &&
            <Rij key={wat} naam="Laagste, middelste en hoogste" bij={`op de winst van ${wat}`}
              bedrag={[s.laagste, s.mediaan, s.hoogste].map(w => percentage(Number(w), 2)).join(" · ")}/>)}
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

/** Koers / winst aan het eind van één boekjaar op één jaarwinst, stap voor stap na te rekenen. */
function Jaarrij({ j, v, winstjaar }: { j: Boekjaar<Feit>; v: Verhouding<Feit>; winstjaar: number }) {
  const { koers } = j;
  const { winst, wisselkoers: wissel } = v;
  return <Rij status={v.status} voorbehoud={v.voorbehoud} naam={`Koers / winst ${j.jaar}, op de winst over ${winstjaar}`} bij={j.eind && `boekjaar tot en met ${dag(j.eind)}`} reden={v.reden}
    bedrag={v.waarde && percentage(Number(v.waarde))} stappen={[
      koers && `slotkoers ${dag(koers.datum)}: ${perAandeel(koers.waarde, koers.valuta, 8)}`,
      ...splitsstappen(v.splitsingen),
      wissel && `× wisselkoers ${miljoenen.format(Number(wissel.waarde))} ${wissel.naar} per ${wissel.van}`,
      winst?.waarde != null && `${v.waarde ? "÷ " : ""}verwaterde winst per aandeel ${winstjaar} ${perAandeel(winst.waarde, winst.valuta!, 8)}${
        winst.voortgezet ? " uit voortgezette activiteiten" : ""}`]}>
    {winst?.feit && <>
      {winst.verslag !== winstjaar && <p>Vergelijkend cijfer uit het jaarverslag over {winst.verslag}; dat over {winstjaar} ontbreekt.</p>}
      <Winstbron feit={winst.feit}/></>}
  </Rij>;
}

/** Het voorbehoud van elke jaarwinst of uitkering, per jaar elke zin één keer. */
const perJaar = (bedragen: { jaar: number; voorbehoud?: string[] }[]) => [...new Map(bedragen.flatMap(({ jaar, voorbehoud = [] }) =>
  voorbehoud.map((zin): [string, [number, string]] => [`${jaar} ${zin}`, [jaar, zin]]))).values()].toSorted(([a], [b]) => a - b);

/** De berekening van boven naar beneden, met per bedrag zijn herkomst. */
function Bedragen({ a, verdienkracht }: { a: Prijsanalyse; verdienkracht: string }) {
  const { koers, winst, wisselkoers: wissel, koers_winst: kw, gemiddelde_winst: gem, beurswaarde: bw, kasrendement: kas, uitkering } = a;
  const laatste = gem.jaren.find(j => j.jaar === winst.jaar?.jaar);
  // Koers / winst rekent met de jaarwinst uit het laatste verslag zelf. Wijkt de keuze voor de historie af, dan staat zij apart.
  const gelijk = laatste?.gemeld != null && Number(laatste.gemeld) === Number(winst.jaar?.waarde ?? NaN);
  const apart = winst.jaar?.waarde != null && !gelijk ? winst.jaar : undefined;
  const uitgekeerd = uitkering.reden === undefined ? uitkering.jaren.slice(-1) : [];
  return <Prijsbedragen titel="Van koers naar koers / winst, beurswaarde, kasrendement en uitkeringsrendement"
    voorbehoud={perJaar([...gem.jaren.flatMap(j => [j, { ...j.winst, jaar: j.jaar }]), ...uitgekeerd.flatMap(j => [j.dividend, j.inkoop].map(d => ({ ...d, jaar: j.jaar })))])}>
    <Rij naam="Koers" bij={koers.datum && `slotkoers ${dag(koers.datum)}`} reden={koers.reden}
      bedrag={koers.waarde && <>{perAandeel(koers.waarde, koers.valuta!, 8)}
        {koers.bronvaluta !== koers.valuta && <><br/>{miljoenen.format(Number(koers.bronwaarde))} {koers.bronvaluta}</>}</>}>
      <Koersbron a={a}/>
    </Rij>
    {gem.jaren.length === 0 && <Rij naam={WINST} reden={gem.reden}/>}
    {apart && <Rij status={apart.status} voorbehoud={laatste?.voorbehoud} naam={`${WINST} ${apart.jaar}`} bij={`${winst.voortgezet ? "voortgezette activiteiten, " : ""}gebruikt voor koers / winst`}
      bedrag={perAandeel(apart.waarde!, winst.valuta!, 8)} reden={laatste?.gemeld == null ? laatste && aandeelreden(gem, laatste) : undefined}>
      {apart.feit && <Winstbron feit={apart.feit}/>}</Rij>}
    {gem.jaren.toReversed().filter(j => !apart || j !== laatste || j.gemeld != null).map(j => <Rij key={j.jaar} status={j.status?.gemeld} voorbehoud={j.voorbehoud} naam={`${WINST} ${j.jaar}`}
      bij={[j.voortgezet && "voortgezette activiteiten", apart && j === laatste && "volgens de historie"].filter(Boolean).join(", ")}
      bedrag={j.gemeld != null && perAandeel(j.gemeld, j.valuta!, 8)} reden={aandeelreden(gem, j)}
      stappen={!gem.basisjaar && j.waarde != null && j.splitsingen?.length ? [...splitsstappen(j.splitsingen), `= ${perAandeel(j.waarde, gem.valuta!, 8)} op de aandelenbasis van de koers`] : []}>
      {j.feit && <>{j.verslag !== j.jaar && <p>Vergelijkend cijfer uit het jaarverslag over {j.verslag}; dat over {j.jaar} ontbreekt.</p>}
        <Winstbron feit={j === laatste && gelijk && winst.jaar?.feit || j.feit}/></>}</Rij>)}
    {kw.terugval && <Rij grondslag naam="Koers op de rekendatum" bij={`slotkoers ${dag(kw.datum!)}`} bedrag={perAandeel(kw.koers!, kw.valuta!, 8)}>
      <p>De laatste dag met een slotkoers én een wisselkoers waarop deze winst al bekend was. De nieuwste koers en de tegel Beurswaarde
        gebruiken deze dag niet.</p></Rij>}
    {wissel && <Rij grondslag naam="Wisselkoers" bij={wissel.datum && dag(kw.datum ?? wissel.datum)}
      reden={kw.terugval && wissel.datum ? `Die van ${dag(wissel.datum)} ontbreekt nog.` : wissel.reden}
      bedrag={kw.wisselkoers && `${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`}>
      {wissel.opgehaald_op && <p>Slotkoers van {wissel.van}{wissel.naar} bij EODHD, opgehaald op {ophaaldatum(wissel.opgehaald_op, "short")}.</p>}
    </Rij>}
    {wissel && kw.winst && <Rij status={kw.status} naam={`${WINST} in ${kw.valuta}`} bedrag={perAandeel(kw.winst, kw.valuta!, 4)}>
      <p>{WINST} ÷ wisselkoers.</p></Rij>}
    <Rij status={kw.status} naam="Koers / winst" reden={kw.reden} bij={kw.terugval && `laatst berekenbaar op ${dag(kw.datum!)}`}
      bedrag={kw.waarde && percentage(Number(kw.waarde))}>
      {kw.waarde && <p>Koers{wissel && " × wisselkoers"} ÷ verwaterde winst per aandeel, met onafgeronde bedragen.</p>}
      {kw.controle && <p>Geen splitsing bij EODHD van{" "}
        {dag(kw.controle.vanaf)} ({winst.controle_soort === "publicatie" ? "publicatie van het jaarverslag"
          : "einde van het boekjaar; de publicatiedatum is onzeker"}) tot en met {dag(kw.controle.tot)}.</p>}
    </Rij>
    <Twaalfrijen a={a}/>
    <Gemiddelderijen a={a}/>
    <Aantalrij a={a}/>
    <Rij status={bw.status} naam="Beurswaarde van de gewone aandelen" geschat={bw.geschat} reden={bw.reden}
      bedrag={bw.waarde && `${ongeveer(bw)}${miljoenbedrag(bw.waarde)} ${bw.valuta}`}>
      {bw.controle && <p>Koers × aantal gewone aandelen, met onafgeronde bedragen.
        <br/>Geen splitsing bij EODHD na {dag(bw.controle.vanaf)} tot en met {dag(bw.controle.tot)}.</p>}
    </Rij>
    {kas.bedrag && <Rij grondslag status={kas.status} naam={`Kas na leases en rente ${kas.jaar}`} uit={[["kas", "Kas na leases en rente", kas.jaar!]]} bij={markering(kas.kasmaat?.markeringen)} geschat={geschat(kas.kasmaat?.markeringen)}
      bedrag={`${kas.grens ? `${kas.grens} ` : ""}${miljoenbedrag(kas.bedrag)} ${kas.valuta}`}
      stappen={[...voorbehoud(kas.kasmaat, kas.valuta), kas.grens_reden]}>
      <p>Hetzelfde bedrag als op Verdienkracht. <a href={`${verdienkracht}#kasjaren`}>Bekijk de kas per jaar</a></p>
    </Rij>}
    {kas.gemiddeld?.bedrag && <Rij grondslag status={kas.gemiddeld.status} naam={`Gemiddelde kas ${jarenreeks(kas.gemiddeld.jaren!)}`} uit={kas.gemiddeld.jaren!.map(j => ["kas", "Kas na leases en rente", j])} bij={markering(kas.gemiddeld.kasmaat?.markeringen)} geschat={geschat(kas.gemiddeld.kasmaat?.markeringen)}
      bedrag={`${kas.gemiddeld.kasmaat?.grens ? `${kas.gemiddeld.kasmaat.grens} ` : ""}${miljoenbedrag(kas.gemiddeld.bedrag)} ${kas.valuta}`}
      stappen={[ontbrekendeBetalingen(kas.gemiddeld.kasmaat, kas.gemiddeld.jaren!.length),
        ...buitenKas(kas)]}/>}
    <Rekendagrij r={kas.beurswaarde || uitkering.reden !== undefined ? kas : uitkering.rendement}
      valuta={kas.valuta ?? (uitkering.reden === undefined ? uitkering.jaren.at(-1)!.valuta : undefined)}/>
    <Rij status={kas.status} naam="Kasrendement" geschat={kas.geschat} uit={[["prijsmaatstaven", `Kas na leases en rente ${kas.jaar}`],
      ...kas.gemiddeld?.waarde ? [["prijsmaatstaven", `Gemiddelde kas ${jarenreeks(kas.gemiddeld.jaren!)}`] as const] : [], BEURSWAARDE]} reden={kas.reden ?? kas.gemiddeld?.reden} bij={kas.terugval && `berekend op ${dag(kas.datum!)}`}
      bedrag={kas.waarde && `${kas.grens ? `${kas.grens} ` : ""}${ongeveer(kas)}${punt(kas.waarde, 2)}%`}
      stappen={[kas.gemiddeld?.waarde && `${kas.gemiddeld.kasmaat?.grens ? `${kas.gemiddeld.kasmaat.grens} ` : ""}${
        ongeveer(kas.gemiddeld)}${punt(kas.gemiddeld.waarde, 2)}% met de gemiddelde kas`, kas.beurs_geschat && `≈: ${kas.beurs_geschat}`]}>
      {kas.waarde && <p>Kas{kas.wisselkoers && " ÷ wisselkoers"} ÷ beurswaarde × 100%, met onafgeronde bedragen.</p>}
    </Rij>
    <Uitkeringsrijen u={uitkering}/>
  </Prijsbedragen>;
}

/** De drie bedragen van de laatste twaalf maanden, hun som en koers / winst daarop. */
function Twaalfrijen({ a: { twaalf_maanden: t, winst, koers, wisselkoers: wissel } }: { a: Prijsanalyse }) {
  if (!t) return null;
  const { koers_winst: kw, koppeling } = t;
  const deel = tussentijds(t);
  const gezocht = t.gezocht_op && <p>{zoekdatum(t.gezocht_op)}.</p>;
  return <>
    {(["lopend", "vorig"] as const).map(welk => {
      const term = t.termen?.[welk];
      const naam = deel ? `${deel.naam} ${deel[welk].jaar}` : welk === "lopend" ? "lopend boekjaar" : "zelfde periode een jaar eerder";
      return term && <Rij key={welk} status={term.status} naam={`${WINST}, ${naam}`} bij={dagen(term.start, term.eind)}
        bedrag={term.waarde != null && perAandeel(term.waarde, t.valuta!, 8)}
        stappen={[term.waarde != null && t.bericht && `${t.bericht.soort} van ${dag(t.bericht.bekend_op)}${welk === "vorig" ? ", vergelijkend cijfer" : ""}`]}>
        {term.feit && <Winstbron feit={term.feit}/>}</Rij>;
    })}
    {koppeling && <Rij naam="Koppeling aan de SEC" bij={koppeling.referentie && `${koppeling.soort} over ${koppeling.jaar}`}
      bedrag={koppeling.bedragen && "Bevestigd"} reden={koppeling.bedragen ? undefined : t.reden}>
      {(koppeling.bedragen || koppeling.referentie) && <Koppelbewijs koppeling={koppeling}/>}</Rij>}
    <Rij naam="Winst per aandeel over twaalf maanden" geschat={t.geschat} bij={t.eind && `tot en met ${dag(t.eind)}`} reden={t.reden}
      bedrag={t.waarde != null && `${ongeveer(t)}${perAandeel(t.waarde, t.valuta!, 8)}`}
      stappen={t.waarde == null ? [] : [
        `jaarwinst ${winst.boekjaar}: ${perAandeel(winst.jaar!.waarde!, winst.valuta!, 8)}`,
        ...splitsstappen(t.splitsingen),
        `+ ${perAandeel(t.termen!.lopend!.waarde!, t.valuta!, 8)} ${deel!.naam} ${deel!.lopend.jaar}`,
        `${MIN} ${perAandeel(t.termen!.vorig!.waarde!, t.valuta!, 8)} ${deel!.naam} ${deel!.vorig.jaar}`]}>
      {t.geschat ? <><p>Geschat: elke periode heeft een eigen gemiddeld aantal aandelen.</p>{gezocht}</> : gezocht}</Rij>
    {kw && <Rij naam="Koers / winst op twaalf maanden" geschat={kw.geschat} reden={kw.reden} bedrag={kw.waarde && `${ongeveer(kw)}${percentage(Number(kw.waarde))}`}
      stappen={kw.waarde ? [
        `slotkoers ${dag(kw.datum!)}: ${perAandeel(kw.koers!, koers.valuta!, 8)}`, ...splitsstappen(kw.splitsingen),
        wissel && kw.wisselkoers && `× wisselkoers ${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`,
        `÷ winst per aandeel over twaalf maanden ${ongeveer(t)}${perAandeel(t.waarde!, t.valuta!, 8)}`] : []}/>}
  </>;
}

/** Waarom de gemelde winst per aandeel ontbreekt of haar aandelenbasis onzeker is. Een gesprek van vóór 07i noemt dat alleen bij het jaar. */
const aandeelreden = (g: Gemiddeldewinst, j: Winstjaar) => j.aandeelreden
  ?? (j.winst || !j.reden ? undefined : j.gemeld == null ? j.reden : `Telt niet mee in het gemiddelde. ${j.reden}`);

const winstrij = (jaar: number) => `Winst voor gewone aandeelhouders ${jaar}`;
const deelrij = (jaar: number, basisjaar: number) => `Winst ${jaar} per aandeel van ${basisjaar}`;
const ZEKERHEID = { bewezen: undefined, onzeker: "Een vergoeding op andere instrumenten is niet uitgesloten.", hoogstens: "Bovengrens: het verslag wijst op andere eigenvermogensinstrumenten." };

/** Per boekjaar de winst voor gewone aandeelhouders, het ene aantal aandelen en hun deling, dan het gemiddelde, het verschil en koers / winst. */
function Gemiddelderijen({ a: { gemiddelde_winst: gem, koers, wisselkoers: wissel } }: { a: Prijsanalyse }) {
  const { koers_winst: kw, valuta, waarde, basisjaar, aantal, mee = [], verschil } = gem;
  if (!valuta) return null;
  const jaren = gem.jaren.toReversed();
  const waarden = gem.jaren.filter(j => j.waarde != null).toSorted((x, y) => Number(x.waarde) - Number(y.waarde))
    .map(j => metStatus(j, perAandeel(j.waarde!, valuta, 4)));
  const gemiddeld = `Gemiddelde winst per aandeel${basisjaar ? ` van ${basisjaar}` : ""}`;
  const aantalrij = `Gemiddeld aantal aandelen ${basisjaar}`;
  const aantalstatus = { grens: aantal?.grens, geschat: aantal?.geschat };
  const aantaltekst = aantal?.waarde && metStatus(aantalstatus, aandelen(String(Math.round(Number(aantal.waarde)))));
  const laatste = gem.jaren.at(-1);
  return <>
    {jaren.map(({ jaar, winst }) => winst && <Rij key={jaar} naam={winstrij(jaar)} voorbehoud={winst.voorbehoud} reden={winst.reden} geschat={winst.geschat}
      status={winst.status}
      bedrag={winst.waarde != null && `${winst.zekerheid === "hoogstens" ? "hoogstens " : ongeveer(winst)}${miljoenbedrag(winst.waarde)} ${winst.valuta}`}
      stappen={[winst.waarde != null && ZEKERHEID[winst.zekerheid!]]}>
      {!!winst.feiten?.length && <>
        {winst.verslag != null && winst.verslag !== jaar && <p>Vergelijkend cijfer uit het jaarverslag over {winst.verslag}.</p>}
        {winst.feiten.map((f, i) => <Fragment key={i}>{f.teken === -1 && <p>Daarvan afgetrokken:</p>}<Winstbron feit={f}/></Fragment>)}
        {winst.aanwijzing && <><p>Wijst op andere eigenvermogensinstrumenten:</p><Winstbron feit={winst.aanwijzing}/></>}
        {winst.voortgezet && <><p>Alleen voortgezette activiteiten, zoals de winst per aandeel. Dat volgt uit:</p>
          {winst.voortgezet.feiten.map((f, i) => <Fragment key={i}>{f.teken === -1 && <p>Daarvan afgetrokken:</p>}<Winstbron feit={f}/></Fragment>)}</>}</>}
    </Rij>)}
    {basisjaar && laatste && aantal && <Rij naam={aantalrij} bij="gewogen gemiddelde, verwaterd" status={aantal.status}
      geschat={aantalstatus.geschat} bedrag={aantaltekst} uit={aantal.merk ? [["prijsmaatstaven", winstrij(basisjaar)], ["prijsmaatstaven", `${WINST} ${basisjaar}`]] : undefined}
      stappen={[aantal.merk && `${ongeveer(laatste.winst)}${miljoenbedrag(laatste.winst!.waarde!)} ${valuta} ÷ ${perAandeel(laatste.gemeld!, valuta, 8)}`,
        ...splitsstappen(aantal.splitsingen?.map(s => ({ ...s, terug: !s.terug }))),
        aantal.verlies && "Bij verlies tellen mogelijke aandelen niet mee."]}>
      {aantal.feit && <Winstbron feit={aantal.feit}/>}
      {aantal.merk && <p>Het verslag meldt geen totaal. {groot(aantal.merk)}: winst voor gewone aandeelhouders ÷ verwaterde winst per aandeel over {basisjaar},
        met onafgeronde bedragen.</p>}</Rij>}
    {basisjaar && jaren.map(j => <Rij key={j.jaar} status={j.status?.waarde} naam={deelrij(j.jaar, basisjaar)} geschat={j.geschat}
      reden={j.waarde == null ? "Telt niet mee in het gemiddelde." : undefined} bedrag={j.waarde != null && metStatus(j, perAandeel(j.waarde, valuta, 4))}
      uit={j.waarde == null ? undefined : [["prijsmaatstaven", winstrij(j.jaar)], ["prijsmaatstaven", aantalrij]]}
      stappen={[j.waarde != null && `${ongeveer(j.winst)}${miljoenbedrag(j.winst!.waarde!)} ${valuta} ÷ ${aantaltekst} aandelen`]}>
      {j.waarde != null && <p>Winst voor gewone aandeelhouders over {j.jaar} ÷ gemiddeld aantal aandelen over {basisjaar}, met onafgeronde bedragen.</p>}</Rij>)}
    <Rij status={gem.status} naam={gemiddeld} geschat={gem.geschat} bij={mee.length > 0 && jarenreeks(mee)} reden={gem.reden}
      uit={waarde != null && basisjaar ? mee.map(j => ["prijsmaatstaven", deelrij(j, basisjaar)]) : undefined}
      bedrag={waarde != null && metStatus(gem, perAandeel(waarde, valuta, 4))} stappen={waarde == null ? [] : [
        `(${gem.jaren.flatMap(j => j.waarde == null ? [] : [metStatus(j, perAandeel(j.waarde, "", 4).trim())]).map(w => w.includes(MIN) ? `(${w})` : w).join(" + ")}) ÷ ${waarden.length}`,
        `laagste ${waarden[0]}, hoogste ${waarden.at(-1)}`]}/>
    {verschil?.waarde != null && <Rij status={verschil.status} naam={`Winst ${verschil.jaar} tegenover het gemiddelde`} geschat={verschil.geschat} bij={jarenreeks(mee)}
      uit={mee.map(j => ["prijsmaatstaven", winstrij(j)])}
      reden={verschil.onbeslist ? verschilzin(gem) : undefined}
      bedrag={!verschil.onbeslist && metStatus(verschil, `${metTeken(/[1-9]/.test(verschilgetal(verschil.waarde)) ? Number(verschil.waarde) : 0, verschilgetal(verschil.waarde))}%`)}>
      <p>Winst voor gewone aandeelhouders over {verschil.jaar} ÷ gemiddelde winst over {jarenreeks(mee)} − 1. Het aantal aandelen valt weg.</p></Rij>}
    {kw && <Rij status={kw.status} naam="Koers / gemiddelde winst" geschat={kwstatus(gem).geschat} bij={kw.niet_zinvol && "Niet zinvol"} reden={kw.reden}
      uit={kw.waarde ? [["prijsmaatstaven", gemiddeld]] : undefined}
      bedrag={kw.waarde && metStatus(kwstatus(gem), gemiddeldgetal(gem))} stappen={kw.waarde ? [
        `slotkoers ${dag(kw.datum!)}: ${perAandeel(kw.koers!, koers.valuta!, 8)}`,
        wissel && kw.wisselkoers && `× wisselkoers ${miljoenen.format(Number(kw.wisselkoers))} ${wissel.naar} per ${wissel.van}`,
        `÷ ${klein(gemiddeld)} ${metStatus(gem, perAandeel(waarde!, valuta, 4))}`] : []}/>}
  </>;
}
