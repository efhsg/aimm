import Link from "next/link";
import { useId, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { adres } from "./aandeel";
import { zetBij } from "./aandeelmenu";
import styles from "./aandelen.module.css";
import { KorteStand, type Kort } from "./beslissing/stand";
import { gemiddeldgetal, kwstatus, metStatus, staafnaam, staventekst, verschilzin, type Gemiddeldekw, type Winstreeks } from "./gemiddeldewinst";
import type { Aandeel } from "./overzicht";
import type { Uitkomst } from "./verdienkracht/model";
import { dag, groot, isDag, isMoment, jarenreeks, klein, opsomming, ophaaldatum, perAandeel, percentage, punt, terugvalzin } from "./verdienkracht/notatie";
import { achterstand } from "./verslagmelding";
import { Winststaven, staafruimte } from "./winststaven";

export const NIEUWER = "Mogelijk niet de nieuwste indeling.";

type Notering = { id: number; isin: string; code: string };
export type Koers = { waarde?: string; valuta?: string; datum?: string; opgehaald_op?: string; reden?: string };
/** Waarom het gemiddelde een voorbehoud heeft. Zonder `jaren` geldt het voor alle meegetelde jaren. */
type Voorbehoud = { tekst: string; jaren?: number[]; /** Tussen twee meegetelde jaren. */ overgang?: true };
/** Wat de belegger moet weten voor hij het gemiddelde naast een ander legt. Met `let_op` is het niet zonder meer te vergelijken.
    `aanvulling` is wat de uitleg toevoegt aan maat en voorbehoud. */
type Regel = { tekst: string; waarde?: string; let_op?: true; uitleg: Voorbehoud[]; aanvulling?: Voorbehoud };
/** Het gemiddelde met het resultaat uit deelnemingen erbij, en per meegeteld boekjaar het rendement zonder en met. */
type Metdeelnemingen = { gemiddeld: string; tekst: string; jaren: { jaar: number; zonder: string; met: string }[] };
/** De rendementsmaat voluit en haar plaats in de hele lijst: 0 is de gewone maat. */
type Maat = { naam: string; plaats: number };
/** Het gemiddelde rendement volgens het eigen model met zijn boekjaren, en `waarde` of `reden` van het laatste boekjaar.
    Zonder jaarcijfers alleen de reden daarvan. */
type Cijfer = {
  naam?: string; afkorting?: string | null; formule?: string; grondslag?: string | null; opgehaald_op?: string;
  gemiddeld?: string; gemiddeld_jaren?: number[]; jaar?: number; waarde?: string; reden?: string; voorbehoud?: Voorbehoud[];
  maat?: Maat; regel?: Regel | null; met_deelnemingen?: Metdeelnemingen | null;
};
type Kwaliteit = { status: "gereed" | "bezig" | "mislukt"; fout: string | null; jaarverslag?: Uitkomst["analyse"]["jaarverslag"]; cijfer: Cijfer | null };
/** Koers / winst op de winst van het laatste boekjaar volgens Prijs, met `waarde` of `reden`, en als Prijs die geeft ook op de gemiddelde winst
    en de winst per jaar. */
export type Koerswinst = { jaar: number | null; waarde?: string; reden?: string; niet_zinvol?: boolean; datum?: string; terugval?: string; gemiddeld?: Gemiddeldekw; reeks?: Winstreeks };
/** Wat voor één notering is opgeslagen. `fouten`: de velden die de server niet kon lezen; null is anders: er is niets opgeslagen. */
type Stand = Omit<Notering, "id"> & {
  koers: Koers | null; /** Of de koers volgens de ophaalregel van Prijs aan een opvraag toe is. */ koersopvraag: boolean;
  /** Hoe het bijwerken van de koers nu staat, als daar een opvraag voor nodig is. */ bijwerken?: "bezig" | "klaar";
  /** Waarom het bijwerken van de koers deze keer niet lukte. */ koersfout?: string;
  /** Null als er geen uitkomst is die bij de koers en de jaarcijfers van nu past. */ prijs: Koerswinst | null;
  /** De uitkomst van Prijs kan nog veranderen: zij wordt bijgewerkt of aangevuld. */ aanvullen: boolean;
  kwaliteit: Kwaliteit | null; besluit: Kort | null; fouten: ("koers" | "prijs" | "kwaliteit" | "besluit")[];
};
export type Standen = Record<number, Stand>;

const hoortBij = (a: Notering, s?: Stand) => s?.isin === a.isin && s.code === a.code;
/** Koers en besluit horen bij een notering. Wisselt een aandeel van notering, dan geldt de stand van de vorige niet meer. */
export const standVan = (standen: Standen | undefined, a: Notering) => hoortBij(a, standen?.[a.id]) ? standen![a.id] : undefined;
/** Noemt de server dezelfde aandelen met dezelfde noteringen? Zo niet, dan is de lijst elders gewijzigd. */
export const zelfdeLijst = (standen: Standen, lijst: Notering[]) => Object.keys(standen).length === lijst.length && lijst.every(a => hoortBij(a, standen[a.id]));

/** Waarom de koers niet te tonen is, of undefined als waarde, valuta en koersdatum er alle drie zijn. */
function koersgebrek({ waarde, valuta, datum, reden }: Koers) {
  if (waarde == null && reden) return reden;
  const mist = [(waarde == null || !Number.isFinite(Number(waarde))) && "een geldige waarde", !valuta && "de valuta", !isDag(datum) && "een geldige koersdatum"].filter(m => m !== false);
  return mist.length ? `De opgeslagen koers mist ${opsomming.format(mist)}.` : undefined;
}

/** De koers als zij te tonen is. */
const bruikbareKoers = (stand?: Stand) => stand?.koers && !koersgebrek(stand.koers) ? stand.koers : undefined;

/** Waarom er van een veld geen opgeslagen gegeven te tonen is, of undefined als het gelezen is. */
export const leesstand = (veld: Stand["fouten"][number], stand: Stand | undefined, mislukt: boolean) =>
  !stand ? mislukt ? "niet geladen" : "laden…" : stand.fouten.includes(veld) ? "niet te lezen" : undefined;

type Vlak = {
  aandeel: Aandeel;
  stand?: Stand; /** Of het lezen van alle standen mislukte. */ mislukt: boolean;
};

/** Rechts in het vlak: het gemiddelde rendement met zijn boekjaren, of een streep met kort waarom. De reden voluit staat alleen in Toelichting. */
function rendement({ cijfer, fout }: Kwaliteit): [waarde: string, eronder: string] {
  if (cijfer?.gemiddeld) return [`${punt(cijfer.gemiddeld)}%`, boekjaren(cijfer)];
  return ["–", cijfer?.jaar ? `${cijfer.jaar} · staat niet vast` : cijfer || fout ? "geen jaarcijfers" : "nog geen jaarcijfers"];
}

/** Een reden, met haar jaren ervoor als zij niet voor alle meegetelde jaren geldt. */
const redentekst = ({ tekst, jaren, overgang }: Voorbehoud) => `${jaren ? `${overgang ? "Overgang " : ""}${jarenreeks(jaren)}: ` : ""}${tekst}`;

/** Het gemiddelde rendement: vet, of licht als Analyse er een regel bij geeft. Aanwijzen toont dan de regel met haar uitleg. Het kaartje
    staat buiten de lijst, die anders zijn rand afsnijdt. Bij aanraken of met het toetsenbord staat de uitleg achter ⋮. */
function Rendement({ waarde, regel }: { waarde?: string; regel?: Regel | null }) {
  const [open, zetOpen] = useState(false);
  const getal = useRef<HTMLSpanElement>(null), kaartje = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const anker = getal.current, kaart = kaartje.current;
    if (!open || !anker || !kaart) return;
    // Past het niet in de hoogte, zoals na inzoomen, dan wordt het breder en compacter. Wat dan nog te lang is, schuift met het muiswiel.
    const plaats = () => {
      kaart.classList.remove(styles.krap!);
      kaart.classList.toggle(styles.krap!, kaart.scrollHeight > kaart.clientHeight);
      zetBij(kaart, anker);
    };
    const wiel = (event: WheelEvent) => {
      const was = kaart.scrollTop;
      if (!event.ctrlKey) kaart.scrollTop += event.deltaY;
      if (kaart.scrollTop !== was) event.preventDefault();
    };
    // Vóór het zoekveld: Escape sluit eerst het kaartje en wist de zoekterm niet.
    const toets = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      event.preventDefault();
      zetOpen(false);
    };
    plaats();
    window.addEventListener("resize", plaats);
    anker.addEventListener("wheel", wiel, { passive: false });
    document.addEventListener("keydown", toets, true);
    return () => {
      window.removeEventListener("resize", plaats);
      anker.removeEventListener("wheel", wiel);
      document.removeEventListener("keydown", toets, true);
    };
  }, [open, regel]);
  if (!regel) return <strong>{waarde}</strong>;
  const kop = `${regel.tekst}${regel.waarde ? ` ${punt(regel.waarde)}%` : ""}`;
  return <>
    <span ref={getal} className={styles.licht} onPointerEnter={event => { if (event.pointerType !== "touch") zetOpen(true); }}
      onPointerLeave={() => zetOpen(false)}>{waarde}</span><span className="visually-hidden"> {kop}</span>
    {open && createPortal(<div ref={kaartje} role="tooltip" className={styles.kaartje}>
      <strong className={regel.let_op && styles.let}>{kop}</strong>
      {regel.uitleg.map(redentekst).map(tekst => <p key={tekst}>{tekst}</p>)}
      <p>Meer achter ⋮.</p>
    </div>, document.body)}
  </>;
}

/** Kort waarom koers / winst er niet staat, in het vlak korter dan in de lijst. De reden voluit staat alleen in Toelichting. */
function geenKoerswinst({ aanvullen, koers, prijs, fouten }: Stand, vlak?: boolean) {
  if (aanvullen) return vlak ? "bijwerken…" : "bezig met bijwerken";
  if (koers?.waarde == null && !fouten.includes("koers")) return "nog geen koers";
  return prijs?.niet_zinvol ? "niet zinvol" : "staat niet vast";
}

/** De boekjaren waarop het gemiddelde rust: “2021–2022 en 2024”, of “alleen 2025”. */
const boekjaren = ({ gemiddeld_jaren: jaren = [] }: Cijfer) => `${jaren.length === 1 ? "alleen " : ""}${jarenreeks(jaren)}`;

/** Wat er bij een aandeel te lezen staat, in elke weergave met dezelfde woorden. */
function velden({ aandeel: { indeling }, stand, mislukt }: Vlak) {
  const [prijsstand, cijferstand, besluitstand] = (["prijs", "kwaliteit", "besluit"] as const).map(veld => leesstand(veld, stand, mislukt));
  const kwaliteit = stand?.kwaliteit;
  const [waarde, eronder] = kwaliteit ? rendement(kwaliteit) : [];
  // Zonder gelezen jaarcijfers zegt de indeling nog hoe de laatste opvraag staat.
  const bezig = (kwaliteit?.status ?? indeling.stand) === "bezig";
  const fout = kwaliteit ? kwaliteit.fout : indeling.stand === "mislukt";
  const koers = bruikbareKoers(stand);
  const signalen = [
    stand?.koersfout && (koers ? `Koers van ${dag(koers.datum!).split(" ").slice(0, 2).join(" ")} niet bijgewerkt.` : "Koers ophalen mislukt."),
    fout && `${kwaliteit?.cijfer ? "Jaarcijfers vernieuwen" : kwaliteit ? "Jaarcijfers laden" : "Ophalen"} mislukt, zie details.`,
    achterstand(kwaliteit?.jaarverslag),
    kwaliteit?.cijfer?.gemiddeld && !kwaliteit.cijfer.waarde && `Rendement ${kwaliteit.cijfer.jaar} staat niet vast, zie details.`,
    indeling.opmerking && `${NIEUWER} Zie Herkomst per aandeel.`,
  ].filter((s): s is string => !!s);
  return { prijsstand, cijferstand, besluitstand, waarde, eronder, regel: kwaliteit?.cijfer?.regel, bezig, signalen };
}

/** Koers / winst in het vlak, of kort waarom zij er niet staat. Elke uitkomst krijgt evenveel breedte, zodat het bijwerken de boekjaren
    niet naar een andere regel duwt. Een langer getal staat daarom iets dichter op elkaar. */
function Vlakprijs({ stand }: { stand: Stand }) {
  const { waarde, jaar } = stand.prijs ?? {};
  const getal = waarde != null && percentage(Number(waarde));
  return <span className={styles.prijs} style={getal && getal.length > 4 ? { letterSpacing: `${-0.02 * (getal.length - 4)}em` } : undefined}>
    {getal ? <><strong>{getal}</strong> × winst {jaar}</> : geenKoerswinst(stand, true)}
  </span>;
}

const Besluit = ({ s, naam, id, kort }: { s: Kort; naam: string; id: number; kort?: boolean }) =>
  <KorteStand s={s} naam={naam} kort={kort} adres={adres("beslissing", id)} className={`${styles.besluit} ${s.stand === "buiten" ? styles.buiten : ""}`}/>;

/** Eén aandeel: twee regels die samen Verdienkracht openen, en alleen meer regels als iets aandacht of uitleg vraagt. Tijdens het laden vragen
    zij dezelfde ruimte als daarna. In de `lijst` op een smal scherm ook de industrie, met de beslissing in de woorden van de lijst. */
export function Aandeelvlak({ lijst, ...vlak }: Vlak & { lijst?: boolean }) {
  const { aandeel: { id, naam, ticker, indeling }, stand, mislukt } = vlak;
  const { prijsstand, cijferstand, besluitstand, waarde, eronder, regel, bezig, signalen } = velden(vlak);
  const besluit = stand?.besluit;
  return <>
    <Link href={adres("verdienkracht", id)} className={styles.open}>
      <span className={styles.paar}><span className={styles.naam}>{naam}</span>
        <span className={styles.maat}>{cijferstand ? <small className={styles.stil}>{groot(cijferstand)}</small> : <Rendement waarde={waarde} regel={regel}/>}</span></span>
      <span className={`${styles.paar} ${styles.stil}`}>
        <span>{ticker} · {prijsstand ? <span className={!stand && !mislukt ? styles.prijs : undefined}>Koers{stand && " / winst"} {prijsstand}</span> : <Vlakprijs stand={stand!}/>}</span>
        {eronder && <span>{eronder}</span>}
      </span>
      {lijst && <span className={styles.stil}>{indeling.industrie ?? (indeling.sector ? "Industrie ontbreekt" : "Sector ontbreekt")}</span>}
      {bezig && <span className={styles.stil}>Bezig met ophalen</span>}
      {signalen.map(s => <span key={s} className={styles.let}>{s}</span>)}
      {(stand || mislukt) && besluitstand && <span className={styles.let}>Beslissing {besluitstand}.</span>}
    </Link>
    {besluit && <Besluit s={besluit} naam={naam} id={id} kort={lijst}/>}
  </>;
}

/** Eén staafje per boekjaar op de eigen schaal van het aandeel, in hele pixels. Alleen bij verlies is er een nullijn, van 1 px. De staafjes
    liggen boven de link van de rij, zodat aanwijzen de bedragen toont, en openen daarom zelf dezelfde pagina. */
function Staafjes({ reeks, id }: { reeks: Winstreeks; id: number }) {
  const waarden = reeks.jaren.map(j => Number(j.waarde ?? 0));
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  // Bij verlies gaan er 2 px af: de nullijn, en wat naar boven afronden aan beide kanten kan vragen.
  const lengte = (w: number) => w && Math.max(1, Math.round(Math.abs(w) / (hoog - laag) * (laag < 0 ? 13 : 15)));
  const nul = laag < 0 ? lengte(hoog) : 15;
  const tekst = staventekst(reeks);
  return <Link href={adres("verdienkracht", id)} tabIndex={-1} title={tekst} className={styles.staafjes}>
    <svg width={waarden.length * 5 - 1} height={15} role="img" aria-label={tekst}>
      {waarden.map((w, i) => <rect key={i} x={i * 5} width={4} y={w < 0 ? nul + 1 : nul - lengte(w)} height={lengte(w)}
        className={i === waarden.length - 1 ? styles.laatste : undefined}/>)}
      {laag < 0 && <rect y={nul} width="100%" height={1}/>}
    </svg>
  </Link>;
}

/** Eén aandeel als regel van de lijst, met dezelfde velden als het vlak. De link vult de hele rij. */
export function Aandeelrij({ rijId, treffer, positie, children, ...vlak }: Vlak & { rijId: string; treffer?: boolean; positie: ReactNode; children: ReactNode }) {
  const { aandeel: { id, naam, ticker, indeling }, stand } = vlak;
  const { prijsstand, cijferstand, besluitstand, waarde, eronder, regel, bezig, signalen } = velden(vlak);
  const prijs = stand?.prijs;
  return <tr id={rijId} className={`${styles.rij} ${treffer ? styles.treffer : ""}`}>
    <th scope="row">
      <Link href={adres("verdienkracht", id)} className={styles.open}>{naam}</Link> <span className={styles.stil}>{ticker}</span>
      {bezig && <small className={styles.stil}>Bezig met ophalen</small>}
      {signalen.map(s => <small key={s} className={styles.let}>{s}</small>)}
    </th>
    <td>{positie}</td>
    <td>{indeling.industrie ?? <span className={styles.stil}>Ontbreekt</span>}</td>
    <td className={styles.getal}>{regel
      // Boven de link van de rij, zodat aanwijzen de uitleg toont; daarom opent het getal zelf dezelfde pagina.
      ? <Link href={adres("verdienkracht", id)} tabIndex={-1} className={styles.getallink}><Rendement waarde={waarde} regel={regel}/></Link>
      : <Rendement waarde={waarde}/>}</td>
    <td className={styles.stil}>{cijferstand ? groot(cijferstand) : eronder}</td>
    {prijs?.waarde != null ? <>
      <td className={styles.getal}><strong>{percentage(Number(prijs.waarde))}</strong></td>
      <td className={`${styles.stil} ${styles.winstjaar}`}>{prijs.jaar}{prijs.reeks && <Staafjes reeks={prijs.reeks} id={id}/>}</td>
    </> : <td colSpan={2} className={styles.stil}>{prijsstand ? groot(prijsstand) : geenKoerswinst(stand!)}</td>}
    <td>{besluitstand ? <span className={styles.stil}>{groot(besluitstand)}</span> : stand?.besluit && <Besluit s={stand.besluit} naam={naam} id={id} kort/>}</td>
    <td>{children}</td>
  </tr>;
}

/** De datum van de opgeslagen koers, of waarom die er niet is. */
export function koersdatum(stand: Stand | undefined, mislukt: boolean) {
  const gebrek = leesstand("koers", stand, mislukt);
  return gebrek ? groot(gebrek) : !stand!.koers ? "Nog geen koers" : isDag(stand!.koers.datum) ? dag(stand!.koers.datum) : "Ontbreekt";
}

/** “22 tot en met 24 december 2026”: wat beide dagen delen, staat er één keer. */
function koersdagen(datums: string[]) {
  const [eerste, laatste] = [datums[0]!, datums.at(-1)!];
  if (eerste === laatste) return dag(laatste);
  const gedeeld = eerste.slice(0, 7) === laatste.slice(0, 7) ? 1 : eerste.slice(0, 4) === laatste.slice(0, 4) ? 2 : 3;
  return `${dag(eerste).split(" ").slice(0, gedeeld).join(" ")} tot en met ${dag(laatste)}`;
}

type Rij = { naam: string; stand?: Stand };
/** De rendementsmaten van de lijst op de plaats die Analyse ze gaf, de gewone eerst. */
export const matenVan = (standen: (Stand | undefined)[]) =>
  [...new Map(standen.flatMap(s => s?.kwaliteit?.cijfer?.maat ?? []).map(m => [m.plaats, m])).values()].sort((a, b) => a.plaats - b.plaats);

/** “vandaag om 18:04” of “op 27 december 2026 om 18:04”. */
function bijgewerkt(moment: string) {
  const datum = ophaaldatum(moment);
  return datum === ophaaldatum(new Date().toISOString()) ? ophaaldatum(moment, "short").replace(datum, "vandaag") : `op ${ophaaldatum(moment, "short")}`;
}

/** Van welke dagen de koersen van de getoonde aandelen zijn en wanneer zij zijn opgehaald, of hoever het bijwerken is. */
export function Koersregel({ rijen }: { rijen: Rij[] }) {
  const standen = rijen.flatMap(({ stand }) => stand ?? []);
  const datums = standen.flatMap(s => bruikbareKoers(s)?.datum ?? []).sort();
  const opvragen = standen.filter(s => s.bijwerken), klaar = opvragen.filter(s => s.bijwerken === "klaar").length;
  const bezig = klaar < opvragen.length;
  const mislukt = standen.filter(s => s.koersfout).length;
  if (!datums.length && !bezig && !mislukt) return null;
  // Het oudste moment geldt voor alle koersen; een koers die nu niet lukte, heeft haar eigen melding.
  const [oudste] = standen.flatMap(s => s.koersfout ? [] : bruikbareKoers(s)?.opgehaald_op ?? []).filter(isMoment)
    .sort((a, b) => Date.parse(a) - Date.parse(b));
  return <p role="status">{datums.length > 0 && `Slotkoersen van ${koersdagen(datums)}${!bezig && oudste ? `, bijgewerkt ${bijgewerkt(oudste)}` : ""}. `}
    {bezig ? `Koersen bijwerken: ${klaar} van ${opvragen.length}.`
      : mislukt > 0 && <span className={styles.let}>{mislukt} {mislukt === 1 ? "koers" : "koersen"} niet bijgewerkt.</span>}</p>;
}

/** Ingeklapt: welke rendementsmaten de lijst toont, en wat koers / winst, in de `tabel` de staafjes en een licht rendement betekenen. */
export function Uitleg({ rijen, tabel }: { rijen: Rij[]; tabel: boolean }) {
  const maten = matenVan(rijen.map(r => r.stand)).map(({ naam, plaats }) => plaats
    ? `Bij ${opsomming.format(rijen.filter(r => r.stand?.kwaliteit?.cijfer?.maat?.plaats === plaats).map(r => r.naam))}: ${klein(naam)}.`
    : `Gemiddeld ${klein(naam)} over de genoemde boekjaren.`);
  const zinnen = [maten.join(" "),
    "Koers / winst: de slotkoers gedeeld door de winst per aandeel over het genoemde boekjaar.",
    tabel && "Staafjes: de winst per jaar over vijf boekjaren; het donkere staafje is het jaar van koers / winst.",
    "Licht rendement: er hoort een opmerking bij. Wijs het getal aan of open ⋮."];
  return <details className={styles.uitleg}>
    <summary>Uitleg van de kolommen</summary>
    {zinnen.map(z => z && <p key={z}>{z}</p>)}
  </details>;
}

/** Koers / winst in woorden, of waarom zij er niet is. */
function Prijstoelichting({ stand: { koers, prijs, aanvullen } }: { stand: Stand }) {
  const gemiddeld = prijs?.gemiddeld, datum = prijs?.datum ?? gemiddeld?.koers_winst?.datum;
  if (prijs?.waarde == null && aanvullen) return <p>Bezig met bijwerken.</p>;
  return <>
    <p>{prijs?.waarde != null ? `${percentage(Number(prijs.waarde))} keer de winst per aandeel over ${prijs.jaar}.` : prijs?.reden
        ?? (koers ? "Nog niet berekend met deze koers en jaarcijfers. Open Prijs." : "Nog geen koers voor deze notering.")}
      {gemiddeld && ` ${prijs.waarde != null ? "Dat" : "De koers"} is ${metStatus(kwstatus(gemiddeld), gemiddeldgetal(gemiddeld))} keer de gemiddelde winst over ${jarenreeks(gemiddeld.mee!)}.`}</p>
    {datum && isDag(koers?.datum) && datum !== koers.datum && <p>{terugvalzin(datum, koers.datum)}.</p>}
  </>;
}

/** De winst per jaar met de staven van de tegel op Prijs, en hoe ver het laatste jaar van het gemiddelde afwijkt. Het beeld schaalt mee
    met het venster; vragen de bedragen meer dan de 258 px naast de koppen, dan wordt het geheel kleiner. */
function Winstperjaar({ reeks }: { reeks: Winstreeks }) {
  const verschil = verschilzin(reeks);
  return <>
    <figure className={styles.winstperjaar}>
      <Winststaven id={useId()} staven={reeks.jaren} breed={Math.max(258, staafruimte(reeks.jaren))} plot={44} label={staventekst(reeks)}/>
      <figcaption className={styles.stil}>{staafnaam(reeks)}, in {reeks.valuta}.</figcaption>
    </figure>
    {verschil && <p>{verschil}</p>}
  </>;
}

/** Per meegeteld boekjaar het rendement zonder en met het resultaat uit deelnemingen, met het gemiddelde van beide. */
function Zonderenmet({ zonder, met: { gemiddeld, tekst, jaren } }: { zonder: string; met: Metdeelnemingen }) {
  return <>
    <p>Met het resultaat uit deelnemingen is het gemiddelde {punt(gemiddeld)}%. {tekst}</p>
    <table className={styles.zonderenmet}>
      <thead><tr><th scope="col">Boekjaar</th><th scope="col">Zonder</th><th scope="col">Met deelnemingen</th></tr></thead>
      <tbody>{jaren.map(j => <tr key={j.jaar}><th scope="row">{j.jaar}</th><td>{punt(j.zonder)}%</td><td>{punt(j.met)}%</td></tr>)}</tbody>
      <tfoot><tr><th scope="row">Gemiddeld</th><td>{punt(zonder)}%</td><td>{punt(gemiddeld)}%</td></tr></tfoot>
    </table>
  </>;
}

/** Wat het vlak kort meldt, voluit: waar het getal voor staat, wat het begrenst en waarom iets ontbreekt. */
export function Toelichting({ stand }: { stand?: Stand }) {
  if (!stand) return null;
  const { koers, koersfout, kwaliteit, fouten } = stand;
  const { cijfer, status, fout } = kwaliteit ?? {};
  const leesfout = (wat: string, tabblad: string) => `AIMM kon ${wat} niet lezen. Laad de pagina opnieuw of open ${tabblad}.`;
  return <>
    <dt>Koers</dt><dd>{fouten.includes("koers") ? leesfout("de opgeslagen koers", "Prijs")
      : koers ? koersgebrek(koers) ?? `Slotkoers ${perAandeel(koers.waarde!, koers.valuta!)} van ${dag(koers.datum!)}${isMoment(koers.opgehaald_op) ? `, bijgewerkt ${bijgewerkt(koers.opgehaald_op)}` : ""}.`
      : "Nog niet opgehaald voor deze notering."}
      {koersfout && <p>Bijwerken mislukt: {koersfout.replace(/\.$/, "")}.</p>}</dd>
    <dt>Koers / winst</dt><dd>{fouten.includes("prijs") ? leesfout("de opgeslagen koers / winst", "Prijs") : <>
      <Prijstoelichting stand={stand}/>{stand.prijs?.reeks && <Winstperjaar reeks={stand.prijs.reeks}/>}</>}</dd>
    <dt>Rendement</dt><dd>
      {fouten.includes("kwaliteit") && leesfout("de opgeslagen jaarcijfers", "Verdienkracht")}
      {cijfer?.gemiddeld && <p>{cijfer.gemiddeld_jaren!.length > 1 ? "Gemiddeld" : "Eén bekend jaar:"} {punt(cijfer.gemiddeld)}% over {jarenreeks(cijfer.gemiddeld_jaren!)}.
        {cijfer.waarde && ` Laatste boekjaar ${cijfer.jaar}: ${punt(cijfer.waarde)}%.`}</p>}
      {cijfer?.naam && <p>{cijfer.naam}{cijfer.afkorting && ` (${cijfer.afkorting})`} = {klein(cijfer.formule!)}. {cijfer.grondslag ?? "Grondslag open"},
        {" "}{isMoment(cijfer.opgehaald_op) ? `opgehaald op ${ophaaldatum(cijfer.opgehaald_op)}` : "ophaaldatum onbekend"}.</p>}
      {cijfer?.reden && <p>{cijfer.jaar && `${cijfer.jaar}: `}{cijfer.reden}</p>}
      {cijfer?.voorbehoud?.map(redentekst).map(tekst => <p key={tekst}><strong>Let op.</strong> {tekst}</p>)}
      {cijfer?.regel?.aanvulling && <p>{redentekst(cijfer.regel.aanvulling)}</p>}
      {cijfer?.met_deelnemingen && <Zonderenmet zonder={cijfer.gemiddeld!} met={cijfer.met_deelnemingen}/>}
      {fout && <p className={styles.regels}>{fout}</p>}
      {status === "bezig" ? <p>De jaarcijfers worden opgehaald.</p> : status && !cijfer && !fout && <p>Nog niet opgevraagd. Open Verdienkracht om de jaarcijfers op te halen.</p>}
    </dd>
    {fouten.includes("besluit") && <><dt>Beslissing</dt><dd>{leesfout("je opgeslagen beslissing", "Beslissing")} Zij is niet gewijzigd.</dd></>}
  </>;
}
