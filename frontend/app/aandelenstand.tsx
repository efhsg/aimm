import Link from "next/link";
import type { ReactNode } from "react";
import { adres } from "./aandeel";
import styles from "./aandelen.module.css";
import { KorteStand, type Kort } from "./beslissing/stand";
import { dag, isDag, isMoment, klein, opsomming, ophaaldatum, perAandeel, punt } from "./verdienkracht/notatie";
import { achterstand } from "./verslagmelding";

type Notering = { id: number; isin: string; code: string };
type Koers = { waarde?: string; valuta?: string; datum?: string; reden?: string };
/** Het rendement van het laatste boekjaar volgens het eigen model, of alleen de reden waarom er geen jaarcijfers zijn. */
type Cijfer = {
  naam?: string; afkorting?: string | null; formule?: string; grondslag?: string | null; opgehaald_op?: string;
  jaar?: number; waarde?: string; reden?: string; voorbehoud?: string[];
};
type Kwaliteit = { status: "gereed" | "bezig" | "mislukt"; fout: string | null; jaarverslag?: Kort["jaarverslag"]; cijfer: Cijfer | null };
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

type Cel = { aandeel: Notering & { naam: string }; stand?: Stand; /** Of het lezen van alle standen mislukte. */ mislukt: boolean };
const van = (naam: string) => <span className="visually-hidden"> van {naam}</span>;

/** Laden, een leesfout en ontbreken zien er verschillend uit; alleen `children` toont een opgeslagen gegeven. */
function Veld({ veld, stand, mislukt, children }: Omit<Cel, "aandeel"> & { veld: Stand["fouten"][number]; children: (s: Stand) => ReactNode }) {
  if (!stand) return <span className="muted">{mislukt ? "Niet geladen" : "Laden…"}</span>;
  return stand.fouten.includes(veld) ? <span className={styles.leesfout}>Niet te lezen</span> : children(stand);
}

export function Koerscel({ aandeel: { id, naam }, ...rest }: Cel) {
  return <Veld veld="koers" {...rest}>{({ koers }) => {
    const gebrek = koers && koersgebrek(koers);
    return <>
      <Link href={adres("prijs", id)}>{!koers ? "Nog geen koers" : gebrek ? "Koers ontbreekt" : perAandeel(koers.waarde!, koers.valuta!)}{van(naam)}</Link>
      {koers && <small className="muted">{gebrek ? "reden bij details" : dag(koers.datum!)}</small>}
    </>;
  }}</Veld>;
}

export function Kwaliteitcel({ aandeel: { id, naam }, ...rest }: Cel) {
  return <Veld veld="kwaliteit" {...rest}>{({ kwaliteit }) => {
    const { cijfer, status, fout, jaarverslag } = kwaliteit!;
    const signalen = [
      !cijfer?.afkorting && cijfer?.naam,
      status === "bezig" ? "bezig met ophalen" : fout && (cijfer ? "vernieuwen mislukt, zie details" : "ophalen mislukt, zie details"),
      achterstand(jaarverslag)?.replace(/\.$/, ""),
      cijfer?.reden ? "reden bij details" : !!cijfer?.voorbehoud?.length && "met voorbehoud, zie details",
    ].filter(Boolean).join(" · ");
    return <>
      <Link href={adres("verdienkracht", id)}>{cijfer?.waarde ? <>{cijfer.afkorting} <strong>{punt(cijfer.waarde)}%</strong> · {cijfer.jaar}</>
        : cijfer?.jaar ? `${cijfer.afkorting ?? "Rendement"} ontbreekt · ${cijfer.jaar}` : cijfer || fout ? "Geen jaarcijfers" : "Nog geen jaarcijfers"}{van(naam)}</Link>
      {signalen && <small className="muted">{signalen}</small>}
    </>;
  }}</Veld>;
}

export function Beslissingcel({ aandeel: { id, naam }, ...rest }: Cel) {
  return <Veld veld="besluit" {...rest}>{({ besluit }) => besluit ? <KorteStand s={besluit} naam={naam} adres={adres("beslissing", id)}/>
    : <><span aria-hidden="true">—</span><span className="visually-hidden">Nog geen beslissing</span></>}</Veld>;
}

/** Wat een cel kort meldt, voluit: waar het getal voor staat, wat het begrenst en waarom iets ontbreekt. */
export function Toelichting({ stand }: { stand?: Stand }) {
  if (!stand) return null;
  const { koers, kwaliteit, fouten } = stand;
  const { cijfer, status, fout } = kwaliteit ?? {};
  const leesfout = (wat: string, tabblad: string) => `AIMM kon ${wat} niet lezen. Laad de pagina opnieuw of open ${tabblad}.`;
  return <>
    <dt>Koers</dt><dd>{fouten.includes("koers") ? leesfout("de opgeslagen koers", "Prijs")
      : koers ? koersgebrek(koers) ?? `Laatst opgeslagen slotkoers, van ${dag(koers.datum!)}.` : "Nog niet opgehaald voor deze notering. Open Prijs om haar op te halen."}</dd>
    <dt>Kwaliteit</dt><dd>
      {fouten.includes("kwaliteit") && leesfout("de opgeslagen jaarcijfers", "Verdienkracht")}
      {cijfer?.naam && <p>{cijfer.naam}{cijfer.afkorting && ` (${cijfer.afkorting})`} = {klein(cijfer.formule!)}. {cijfer.grondslag ?? "Grondslag open"},
        {" "}{isMoment(cijfer.opgehaald_op) ? `opgehaald op ${ophaaldatum(cijfer.opgehaald_op)}` : "ophaaldatum onbekend"}.</p>}
      {cijfer?.reden && <p>{cijfer.jaar && `${cijfer.jaar}: `}{cijfer.reden}</p>}
      {cijfer?.voorbehoud?.map(tekst => <p key={tekst}><strong>Let op.</strong> {tekst}</p>)}
      {fout && <p className={styles.regels}>{fout}</p>}
      {status === "bezig" ? <p>De jaarcijfers worden opgehaald.</p> : status && !cijfer && !fout && <p>Nog niet opgevraagd. Open Verdienkracht om de jaarcijfers op te halen.</p>}
    </dd>
    {fouten.includes("besluit") && <><dt>Beslissing</dt><dd>{leesfout("je opgeslagen beslissing", "Beslissing")} Zij is niet gewijzigd.</dd></>}
  </>;
}
