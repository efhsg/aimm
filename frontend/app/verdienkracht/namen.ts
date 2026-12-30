import { vind } from "./herkomst";
import type { Uitkomstcijfer } from "../cijfer";
import type { Jaar, Kaart, Kasbrug, Maat, Uitkomst } from "./model";
import { klein } from "./notatie";

type Analyse = Uitkomst["analyse"];

/** Noemt de uitkomst een bedrag niet, dan blijft het staan en is zichtbaar dat de naam ontbreekt. */
export const ONBENOEMD = "Onbenoemd bedrag";
const ONBENOEMDE_MAAT = "Onbenoemde maat";
const ONBENOEMDE_CONCLUSIE = "Onbenoemde conclusie";

const mapWaarden = <K extends PropertyKey, V, W>(deel: Record<K, V>, maak: (waarde: V) => W) =>
  Object.fromEntries(Object.entries<V>(deel).map(([sleutel, waarde]) => [sleutel, maak(waarde)])) as Record<K, W>;
const metNaam = <C extends { begrip: string }>(c: C, anders = ONBENOEMD): C => ({ ...c, begrip: c.begrip || anders });
/** De conclusie over de periode of een jaar, als de uitkomst haar heeft. */
const metConclusie = <D extends { conclusie?: Uitkomstcijfer }>(deel: D): D =>
  deel.conclusie ? { ...deel, conclusie: metNaam(deel.conclusie, ONBENOEMDE_CONCLUSIE) } : deel;

/** De uitkomst met een tekst op elke plek waar zij een veld meldt zonder naam. Elke kaart leest de uitkomst na deze stap,
    ook als zij de regels zelf doorloopt. */
export function metNamen(analyse: Analyse): Analyse {
  const benoem = <R extends [string, string, ...string[]]>(regels: R[], anders = ONBENOEMD) =>
    regels.map(([veld, naam, ...rest]) => [veld, naam || anders, ...rest] as R);
  const { winstkwaliteit: kas, kaskaart, kasbrug, herinvestering, kapitaal } = analyse;
  const cijfers = <K extends string, C extends { begrip: string }>(deel?: Record<K, C>) => deel && mapWaarden(deel, metNaam);
  return { ...analyse, ..."maat" in analyse && { maat: analyse.maat || ONBENOEMDE_MAAT },
    ...kas && { winstkwaliteit: { ...kas, regels: benoem(kas.regels) } },
    ...kaskaart && { kaskaart: { perioden: mapWaarden(kaskaart.perioden, p => ({ ...metConclusie(p), jaren: mapWaarden(p.jaren, metConclusie), reeksen: mapWaarden(p.reeksen, metNaam), verhouding: metNaam(p.verhouding),
      totalen: cijfers(p.totalen), buiten: cijfers(p.buiten), verdeling: cijfers(p.verdeling), waterval: { ...p.waterval, titel: p.waterval.titel || ONBENOEMD, stappen: p.waterval.stappen?.map(stap => metNaam(stap)) } })) } },
    ...kasbrug && { kasbrug: { perioden: mapWaarden(kasbrug.perioden, p => ({ ...metConclusie(p), totalen: mapWaarden(p.totalen, metNaam),
      ...p.posten && { posten: mapWaarden(p.posten, post => ({ ...post, reeks: metNaam(post.reeks) })) },
      ...p.per_jaar && { per_jaar: mapWaarden(p.per_jaar, j => mapWaarden(j, metNaam)) } }) as Kasbrug) } },
    ...herinvestering && { herinvestering: { perioden: mapWaarden(herinvestering.perioden, p => ({ ...p,
      reeksen: mapWaarden(p.reeksen, metNaam), gemiddelden: mapWaarden(p.gemiddelden, metNaam) })) } },
    ...kapitaal && { kapitaal: { ...kapitaal, basis: kapitaal.basis || klein(ONBENOEMD), maten: benoem(kapitaal.maten, ONBENOEMDE_MAAT),
      ..."posten" in kapitaal && { posten: benoem(kapitaal.posten), titel: kapitaal.titel || ONBENOEMDE_MAAT } } } };
}

/** Hoe de uitkomst een maat van het kapitaal noemt, met haar eenheid. */
export const maatregel = (kaart: Kaart | undefined, maat: Maat) => kaart?.maten.find(([veld]) => veld === maat) ?? [maat, ONBENOEMDE_MAAT, ""] as const;
export const maatnaam = (analyse: Analyse | undefined, maat: Maat) => maatregel(analyse?.kapitaal, maat)[1];

/** De namen uit de regels van een kaart. Elk veld dat de kaart zelf noemt, heeft altijd een tekst. */
const benoemd = <V extends string>(velden: readonly V[], regels: [string, string][] = []) =>
  Object.fromEntries([...velden.map(veld => [veld, ONBENOEMD]), ...regels]) as Record<V, string> & Record<string, string>;

/** Hoe de uitkomst elk bedrag van winst en kas noemt. */
export const kasnamen = (analyse?: Analyse) => benoemd(["groepswinst", "operationeel", "investeringen", "na_investeringen", "leases", "rente", "rente_ontvangen",
  "dividend_ontvangen", "saldo_rente", "vrij", "overige_ontvangsten", "beloning"], analyse?.winstkwaliteit?.regels);
export type Kasnamen = ReturnType<typeof kasnamen>;

/** De maat die de kas tegenover de winst zet, met de namen van beide bedragen. */
export const kasPerWinstnaam = (namen: Kasnamen) => `${namen.vrij} / ${klein(namen.groepswinst)}`;

/** De berekening achter een uitkomst in het recentste jaar dat haar heeft; een open jaar heeft er geen. */
const berekening = (reeks: Jaar[], pad: string[]) => reeks.map(r => vind(r, pad)).findLast(h => h?.formule);
/** De formule waarmee de uitkomst is berekend. */
export const formuleVan = (reeks: Jaar[], pad: string[]) => berekening(reeks, pad)?.formule;
/** Hoe die berekening de post op `plek` noemt. Is geen enkel jaar berekend, dan noemt de uitkomst haar niet en geldt `anders`. */
export const invoernaam = (reeks: Jaar[], pad: string[], plek: string, anders: string) =>
  berekening(reeks, pad)?.invoer?.find(i => i.pad.join(".").endsWith(plek))?.naam ?? anders;

/** Hoe de uitkomst de inkomsten, het resultaat en de groepswinst noemt, op elke kaart die ze toont. Een verzekeraar heeft eigen posten. */
export function postnamen(analyse?: Analyse) {
  const kaart = analyse?.kapitaal && "teller" in analyse.kapitaal ? analyse.kapitaal : undefined;
  return { inkomsten: kaart?.inkomsten ?? ONBENOEMD, resultaat: kaart?.teller ?? ONBENOEMD, groepswinst: kasnamen(analyse).groepswinst };
}
