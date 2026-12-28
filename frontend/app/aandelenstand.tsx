import Link from "next/link";
import type { ReactNode } from "react";
import { adres } from "./aandeel";
import styles from "./aandelen.module.css";
import { KorteStand, type Kort } from "./beslissing/stand";
import type { Aandeel } from "./overzicht";
import type { Uitkomst } from "./verdienkracht/model";
import { dag, groot, isDag, isMoment, jarenreeks, klein, opsomming, ophaaldatum, perAandeel, punt } from "./verdienkracht/notatie";
import { achterstand } from "./verslagmelding";

export const NIEUWER = "Mogelijk niet de nieuwste indeling.";

type Notering = { id: number; isin: string; code: string };
type Koers = { waarde?: string; valuta?: string; datum?: string; reden?: string };
/** Waarom het gemiddelde een voorbehoud heeft. Zonder `jaren` geldt het voor alle meegetelde jaren. */
type Voorbehoud = { tekst: string; jaren?: number[]; /** Tussen twee meegetelde jaren. */ overgang?: true };
/** Het gemiddelde rendement volgens het eigen model met zijn boekjaren, en `waarde` of `reden` van het laatste boekjaar.
    Zonder jaarcijfers alleen de reden daarvan. */
type Cijfer = {
  naam?: string; afkorting?: string | null; formule?: string; grondslag?: string | null; opgehaald_op?: string;
  gemiddeld?: string; gemiddeld_jaren?: number[]; jaar?: number; waarde?: string; reden?: string; voorbehoud?: Voorbehoud[];
};
type Kwaliteit = { status: "gereed" | "bezig" | "mislukt"; fout: string | null; jaarverslag?: Uitkomst["analyse"]["jaarverslag"]; cijfer: Cijfer | null };
/** Wat voor één notering is opgeslagen. `fouten`: de velden die de server niet kon lezen; null is anders: er is niets opgeslagen. */
type Stand = Omit<Notering, "id"> & {
  koers: Koers | null; kwaliteit: Kwaliteit | null; besluit: Kort | null; fouten: ("koers" | "kwaliteit" | "besluit")[];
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
  return mist.length ? `De opgeslagen koers mist ${opsomming.format(mist)}. Open Prijs om haar opnieuw vast te leggen.` : undefined;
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
function rendement({ cijfer, fout }: Kwaliteit): [waarde: string, eronder: ReactNode] {
  if (cijfer?.gemiddeld) return [`${punt(cijfer.gemiddeld)}%`, <>{boekjaren(cijfer)}{!!cijfer.voorbehoud?.length && <> · <span className={styles.let}>met voorbehoud</span></>}</>];
  return ["–", cijfer?.jaar ? `${cijfer.jaar} · staat niet vast` : cijfer || fout ? "geen jaarcijfers" : "nog geen jaarcijfers"];
}

/** De boekjaren waarop het gemiddelde rust: “2021–2022 en 2024”, of “alleen 2025”. */
const boekjaren = ({ gemiddeld_jaren: jaren = [] }: Cijfer) => `${jaren.length === 1 ? "alleen " : ""}${jarenreeks(jaren)}`;

/** Wat er bij een aandeel te lezen staat, in elke weergave met dezelfde woorden. */
function velden({ aandeel: { indeling }, stand, mislukt }: Vlak) {
  const [koersstand, cijferstand, besluitstand] = (["koers", "kwaliteit", "besluit"] as const).map(veld => leesstand(veld, stand, mislukt));
  const { koers, kwaliteit } = stand ?? {};
  const [waarde, eronder] = kwaliteit ? rendement(kwaliteit) : [];
  // Zonder gelezen jaarcijfers zegt de indeling nog hoe de laatste opvraag staat.
  const bezig = (kwaliteit?.status ?? indeling.stand) === "bezig";
  const fout = kwaliteit ? kwaliteit.fout : indeling.stand === "mislukt";
  const signalen = [
    !bezig && fout && `${kwaliteit?.cijfer ? "Jaarcijfers vernieuwen" : "Ophalen"} mislukt, zie details.`,
    achterstand(kwaliteit?.jaarverslag),
    kwaliteit?.cijfer?.gemiddeld && !kwaliteit.cijfer.waarde && `Rendement ${kwaliteit.cijfer.jaar} staat niet vast, zie details.`,
    indeling.opmerking && `${NIEUWER} Zie Herkomst per aandeel.`,
  ].filter((s): s is string => !!s);
  const prijs = bruikbareKoers(stand);
  return {
    prijs: prijs && perAandeel(prijs.waarde!, prijs.valuta!),
    geenPrijs: koersstand ? `Koers ${koersstand}` : !koers ? "nog geen koers" : "Koers ontbreekt",
    cijferstand, besluitstand, waarde, eronder, bezig, signalen,
  };
}

/** Op de bovenrand van de treffer die Enter opent, vóór de naam. Alleen beeld: de naam van de link blijft die van het aandeel. */
const Toets = () => <kbd aria-hidden="true" className={styles.toets}>Enter</kbd>;

const Besluit = ({ s, naam, id, kort }: { s: Kort; naam: string; id: number; kort?: boolean }) =>
  <KorteStand s={s} naam={naam} kort={kort} adres={adres("beslissing", id)} className={`${styles.besluit} ${s.stand === "buiten" ? styles.buiten : ""}`}/>;

/** Eén aandeel: twee regels die samen Verdienkracht openen, en alleen meer regels als iets aandacht vraagt. In de `lijst` op een smal
    scherm ook de industrie, met de beslissing in de woorden van de lijst. */
export function Aandeelvlak({ lijst, treffer, ...vlak }: Vlak & { lijst?: boolean; treffer?: boolean }) {
  const { aandeel: { id, naam, ticker, indeling }, stand, mislukt } = vlak;
  const { prijs, geenPrijs, cijferstand, besluitstand, waarde, eronder, bezig, signalen } = velden(vlak);
  const besluit = stand?.besluit;
  return <>
    <Link href={adres("verdienkracht", id)} className={styles.open}>
      <span className={styles.paar}><span className={styles.naam}>{treffer && <Toets/>}{naam}</span>
        {cijferstand ? <span className={styles.stil}>{groot(cijferstand)}</span> : <strong>{waarde}</strong>}</span>
      <span className={`${styles.paar} ${styles.stil}`}>
        <span>{ticker} · {prijs ?? geenPrijs}</span>
        {!stand && !mislukt ? <span>Beslissing laden…</span> : eronder && <span>{eronder}</span>}
      </span>
      {lijst && <span className={styles.stil}>{indeling.industrie ?? (indeling.sector ? "Industrie ontbreekt" : "Sector ontbreekt")}</span>}
      {bezig && <span className={styles.stil}>Bezig met ophalen</span>}
      {signalen.map(s => <span key={s} className={styles.let}>{s}</span>)}
      {(stand || mislukt) && besluitstand && <span className={styles.let}>Beslissing {besluitstand}.</span>}
    </Link>
    {besluit && <Besluit s={besluit} naam={naam} id={id} kort={lijst}/>}
  </>;
}

/** Eén aandeel als regel van de lijst, met dezelfde velden als het vlak. De link vult de hele rij. */
export function Aandeelrij({ treffer, children, ...vlak }: Vlak & { treffer?: boolean; children: ReactNode }) {
  const { aandeel: { id, naam, ticker, indeling }, stand } = vlak;
  const { prijs, geenPrijs, cijferstand, besluitstand, waarde, eronder, bezig, signalen } = velden(vlak);
  return <tr className={`${styles.rij} ${treffer ? styles.treffer : ""}`}>
    <th scope="row">
      {treffer && <Toets/>}<Link href={adres("verdienkracht", id)} className={styles.open}>{naam}</Link> <span className={styles.stil}>{ticker}</span>
      {bezig && <small className={styles.stil}>Bezig met ophalen</small>}
      {signalen.map(s => <small key={s} className={styles.let}>{s}</small>)}
    </th>
    <td>{indeling.industrie ?? <span className={styles.stil}>Ontbreekt</span>}</td>
    <td className={styles.getal}>{prijs ?? <span className={styles.stil}>{geenPrijs}</span>}</td>
    <td className={styles.getal}><strong>{waarde}</strong></td>
    <td className={styles.stil}>{cijferstand ? groot(cijferstand) : eronder}</td>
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

/** De rendementsmaat met haar afkorting. Alleen gemiddelden met dezelfde maat zijn te vergelijken. */
export const maatVan = (cijfer?: Cijfer | null) => cijfer?.naam && (cijfer.afkorting ? `${cijfer.naam} (${cijfer.afkorting})` : cijfer.naam);

type Rij = { naam: string; stand?: Stand };
/** Elke rendementsmaat met de aandelen die haar gebruiken, de meest voorkomende eerst. */
export function maten(rijen: Rij[]) {
  const uit = new Map<string, string[]>();
  for (const { naam, stand } of rijen) {
    const maat = maatVan(stand?.kwaliteit?.cijfer);
    if (maat) uit.set(maat, [...uit.get(maat) ?? [], naam]);
  }
  return [...uit].sort(([, a], [, b]) => b.length - a.length);
}

/** Welke rendementsmaten de lijst toont en van wanneer de koersen zijn. */
export function Voetregel({ rijen }: { rijen: Rij[] }) {
  const [eerste, ...andere] = maten(rijen);
  const datums = rijen.flatMap(({ stand }) => bruikbareKoers(stand)?.datum ?? []).sort();
  return <p>{eerste && `Gemiddeld ${klein(eerste[0])} over de genoemde boekjaren. `}
    {andere.map(([maat, namen]) => `Bij ${opsomming.format(namen)}: ${klein(maat)}. `)}
    {datums.length > 0 && `Slotkoersen van ${koersdagen(datums)}.`}</p>;
}

/** Wat het vlak kort meldt, voluit: waar het getal voor staat, wat het begrenst en waarom iets ontbreekt. */
export function Toelichting({ stand }: { stand?: Stand }) {
  if (!stand) return null;
  const { koers, kwaliteit, fouten } = stand;
  const { cijfer, status, fout } = kwaliteit ?? {};
  const leesfout = (wat: string, tabblad: string) => `AIMM kon ${wat} niet lezen. Laad de pagina opnieuw of open ${tabblad}.`;
  return <>
    <dt>Koers</dt><dd>{fouten.includes("koers") ? leesfout("de opgeslagen koers", "Prijs")
      : koers ? koersgebrek(koers) ?? `Laatst opgeslagen slotkoers, van ${dag(koers.datum!)}.` : "Nog niet opgehaald voor deze notering. Open Prijs om haar op te halen."}</dd>
    <dt>Rendement</dt><dd>
      {fouten.includes("kwaliteit") && leesfout("de opgeslagen jaarcijfers", "Verdienkracht")}
      {cijfer?.gemiddeld && <p>{cijfer.gemiddeld_jaren!.length > 1 ? "Gemiddeld" : "Eén bekend jaar:"} {punt(cijfer.gemiddeld)}% over {jarenreeks(cijfer.gemiddeld_jaren!)}.
        {cijfer.waarde && ` Laatste boekjaar ${cijfer.jaar}: ${punt(cijfer.waarde)}%.`}</p>}
      {cijfer?.naam && <p>{cijfer.naam}{cijfer.afkorting && ` (${cijfer.afkorting})`} = {klein(cijfer.formule!)}. {cijfer.grondslag ?? "Grondslag open"},
        {" "}{isMoment(cijfer.opgehaald_op) ? `opgehaald op ${ophaaldatum(cijfer.opgehaald_op)}` : "ophaaldatum onbekend"}.</p>}
      {cijfer?.reden && <p>{cijfer.jaar && `${cijfer.jaar}: `}{cijfer.reden}</p>}
      {cijfer?.voorbehoud?.map(({ tekst, jaren, overgang }) => <p key={`${jaren} ${tekst}`}><strong>Let op.</strong>
        {jaren && ` ${overgang ? "Overgang " : ""}${jarenreeks(jaren)}:`} {tekst}</p>)}
      {fout && <p className={styles.regels}>{fout}</p>}
      {status === "bezig" ? <p>De jaarcijfers worden opgehaald.</p> : status && !cijfer && !fout && <p>Nog niet opgevraagd. Open Verdienkracht om de jaarcijfers op te halen.</p>}
    </dd>
    {fouten.includes("besluit") && <><dt>Beslissing</dt><dd>{leesfout("je opgeslagen beslissing", "Beslissing")} Zij is niet gewijzigd.</dd></>}
  </>;
}
