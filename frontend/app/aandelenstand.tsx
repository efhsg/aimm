import Link from "next/link";
import type { ReactNode } from "react";
import { adres } from "./aandeel";
import styles from "./aandelen.module.css";
import { KorteStand, type Kort } from "./beslissing/stand";
import type { Uitkomst } from "./verdienkracht/model";
import { dag, groot, isDag, isMoment, klein, opsomming, ophaaldatum, perAandeel, punt } from "./verdienkracht/notatie";
import { achterstand } from "./verslagmelding";

export const NIEUWER = "Mogelijk niet de nieuwste indeling.";

type Notering = { id: number; isin: string; code: string };
type Koers = { waarde?: string; valuta?: string; datum?: string; reden?: string };
/** Het rendement van het laatste boekjaar volgens het eigen model, of alleen de reden waarom er geen jaarcijfers zijn. */
type Cijfer = {
  naam?: string; afkorting?: string | null; formule?: string; grondslag?: string | null; opgehaald_op?: string;
  jaar?: number; waarde?: string; reden?: string; voorbehoud?: string[];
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
const leesstand = (veld: Stand["fouten"][number], stand: Stand | undefined, mislukt: boolean) =>
  !stand ? mislukt ? "niet geladen" : "laden…" : stand.fouten.includes(veld) ? "niet te lezen" : undefined;

type Vlak = {
  aandeel: Notering & { naam: string; ticker: string; indeling: { stand: string; opmerking: string | null } };
  stand?: Stand; /** Of het lezen van alle standen mislukte. */ mislukt: boolean; beheren: boolean;
};

/** Rechts in het vlak: het rendement met zijn boekjaar, of een streep met de reden. */
function rendement({ cijfer, fout }: Kwaliteit): [waarde: string, eronder: ReactNode] {
  if (cijfer?.waarde) return [`${punt(cijfer.waarde)}%`, <>{cijfer.jaar}{!!cijfer.voorbehoud?.length && <> · <span className={styles.let}>met voorbehoud</span></>}</>];
  return ["–", cijfer?.jaar ? `${cijfer.jaar} · ${cijfer.reden ?? "rendement ontbreekt"}`
    : cijfer ? "geen jaarcijfers, zie Beheren" : fout ? "geen jaarcijfers" : "nog geen jaarcijfers"];
}

/** Eén aandeel: twee regels die samen Verdienkracht openen, en alleen meer regels als iets aandacht vraagt. */
export function Aandeelvlak({ aandeel: { id, naam, ticker, indeling }, stand, mislukt, beheren }: Vlak) {
  const [koersstand, cijferstand, besluitstand] = (["koers", "kwaliteit", "besluit"] as const).map(veld => leesstand(veld, stand, mislukt));
  const { koers, kwaliteit, besluit } = stand ?? {};
  const [waarde, eronder] = kwaliteit ? rendement(kwaliteit) : [];
  const zie = `mislukt, zie ${beheren ? "de details" : "Beheren"}.`;
  // Zonder gelezen jaarcijfers zegt de indeling nog hoe de laatste opvraag staat.
  const bezig = (kwaliteit?.status ?? indeling.stand) === "bezig";
  const fout = kwaliteit ? kwaliteit.fout : indeling.stand === "mislukt";
  const signalen = [
    !bezig && fout && (kwaliteit?.cijfer ? `Jaarcijfers vernieuwen ${zie}` : `Ophalen ${zie}`),
    achterstand(kwaliteit?.jaarverslag),
    indeling.opmerking && `${NIEUWER} Zie Herkomst per aandeel.`,
    stand || mislukt ? besluitstand && `Beslissing ${besluitstand}.` : undefined,
  ].filter((s): s is string => !!s);
  return <>
    <Link href={adres("verdienkracht", id)} className={styles.open}>
      <span className={styles.paar}><span className={styles.naam}>{naam}</span>
        {!beheren && (cijferstand ? <span className={styles.stil}>{groot(cijferstand)}</span> : <strong>{waarde}</strong>)}</span>
      <span className={`${styles.paar} ${styles.stil}`}>
        <span>{ticker} · {koersstand ? `Koers ${koersstand}` : !koers ? "nog geen koers"
          : bruikbareKoers(stand) ? perAandeel(koers.waarde!, koers.valuta!) : "Koers ontbreekt"}</span>
        {!stand && !mislukt ? <span>Beslissing laden…</span> : !beheren && eronder && <span>{eronder}</span>}
      </span>
      {bezig && <span className={styles.stil}>Bezig met ophalen</span>}
      {signalen.map(s => <span key={s} className={styles.let}>{s}</span>)}
    </Link>
    {besluit && <KorteStand s={besluit} naam={naam} adres={adres("beslissing", id)} className={`${styles.besluit} ${besluit.stand === "buiten" ? styles.buiten : ""}`}/>}
  </>;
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

/** Welke rendementsmaten de lijst toont, de meest voorkomende eerst, en van wanneer de koersen zijn. */
export function Voetregel({ rijen }: { rijen: { naam: string; stand?: Stand }[] }) {
  const maten = new Map<string, string[]>();
  for (const { naam, stand } of rijen) {
    const cijfer = stand?.kwaliteit?.cijfer;
    if (!cijfer?.naam) continue;
    const maat = cijfer.afkorting ? `${cijfer.naam} (${cijfer.afkorting})` : cijfer.naam;
    maten.set(maat, [...maten.get(maat) ?? [], naam]);
  }
  const [eerste, ...andere] = [...maten].sort(([, a], [, b]) => b.length - a.length);
  const datums = rijen.flatMap(({ stand }) => bruikbareKoers(stand)?.datum ?? []).sort();
  return <p>{eerste && `${eerste[0]} over het laatste boekjaar. `}
    {andere.map(([maat, namen]) => `Bij ${opsomming.format(namen)}: ${klein(maat)}. `)}
    {datums.length > 0 && `Slotkoersen van ${koersdagen(datums)}. `}
    Details en redenen per aandeel staan onder Beheren.</p>;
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
