import { useState, useSyncExternalStore } from "react";
import { leesstand, maten, maatVan, standVan, type Standen } from "./aandelenstand";
import { gelijkvormig } from "./dialoog/keuzelijst";
import { klein } from "./verdienkracht/notatie";

export type Notering = { naam: string; isin: string; ticker: string; beurs: string; valuta: string };
/** De GICS-indeling van de onderneming. Zonder sector zegt `stand` waarom, met de `reden` van de server. */
export type Indeling = {
  sector: string | null; industrie: string | null; opgehaald_op: string | null;
  stand: "bekend" | "nieuw" | "bezig" | "mislukt" | "onbekend"; reden: string | null; opmerking: string | null;
};
export type Aandeel = Notering & { id: number; code: string; beursnaam: string | null; indeling: Indeling };
/** Aandelen die bij elkaar staan, met wat hen onderscheidt als kop. */
export type Blok = { kop?: string; rijen: Aandeel[] };

export const vergelijkNaam = new Intl.Collator("nl").compare;
/** Op alfabet; wat ontbreekt staat onderaan. */
const vergelijkBegrip = (a: string | null, b: string | null) => a === b ? 0 : a === null ? 1 : b === null ? -1 : vergelijkNaam(a, b);
export const SECTOR_ONBEKEND = "Sector nog onbekend";

/** De sorteerbare kolommen: de kop, hoe een regel de volgorde noemt en de volgorde zelf, eerst die van de eerste klik. De telefoonweergave
    toont geen koers / winst en sorteert er dus niet op. */
export const KOLOMMEN = {
  naam: { kop: "Aandeel", op: "op naam", volgorde: ["A–Z", "Z–A"], aflopend: false },
  industrie: { kop: "Industrie", op: "op industrie", volgorde: ["A–Z", "Z–A"], aflopend: false },
  rendement: { kop: "Gem. rendement", op: "op rendement", volgorde: ["hoog naar laag", "laag naar hoog"], aflopend: true },
  koerswinst: { kop: "Koers / winst", op: "op koers / winst", volgorde: ["laag naar hoog", "hoog naar laag"], aflopend: false },
  beslissing: { kop: "Beslissing", op: "op beslissing", volgorde: ["aandacht eerst", "aandacht laatst"], aflopend: false },
} as const;
export type Kolom = keyof typeof KOLOMMEN;
const AANDACHT = ["buiten", "open", "binnen", "geen"];

/** De volgorde van de lijst. Omkeren draait elk blok om; de blokken houden hun plaats, zodat onderaan blijft wat ontbreekt. */
function rangschik(rijen: Aandeel[], alle: Aandeel[], standen: Standen | undefined, mislukt: boolean, kolom: Kolom, omgekeerd: boolean): Blok[] {
  const stand = (a: Aandeel) => standVan(standen, a);
  const waar = (past: (a: Aandeel) => boolean, kop?: string): Blok => ({ kop, rijen: rijen.filter(past) });
  const blokken = {
    naam: () => [{ rijen }],
    industrie: () => [{ rijen: rijen.filter(a => a.indeling.industrie !== null).sort((a, b) => vergelijkBegrip(a.indeling.industrie, b.indeling.industrie)) },
      waar(a => a.indeling.industrie === null)],
    rendement: () => {
      const cijfer = (a: Aandeel) => stand(a)?.kwaliteit?.cijfer;
      const gemiddeld = (a: Aandeel) => maatVan(cijfer(a)) && cijfer(a)?.gemiddeld;
      // Wat nog niet is gelezen, ontbreekt niet: het staat onder zijn leesstand.
      const gelezen = (a: Aandeel) => leesstand("kwaliteit", stand(a), mislukt);
      // Alle aandelen samen bepalen wat de gewone maat is, zoals in de voetregel. Een filter verandert dat niet.
      return [...maten(alle.map(a => ({ naam: a.naam, stand: stand(a) }))).map(([maat], i) => ({
        kop: i ? `Andere maat: ${klein(maat)}` : undefined,
        rijen: rijen.filter(a => gemiddeld(a) && maatVan(cijfer(a)) === maat).sort((a, b) => Number(cijfer(b)!.gemiddeld) - Number(cijfer(a)!.gemiddeld)),
      })), ...[...new Set(rijen.map(gelezen))].filter(s => s !== undefined).map(s => waar(a => gelezen(a) === s, `Rendement ${s}`)),
        waar(a => !gelezen(a) && !gemiddeld(a), "Zonder rendement")];
    },
    koerswinst: () => {
      const getal = (a: Aandeel) => Number(stand(a)!.prijs!.waarde), zonder = (a: Aandeel) => stand(a)?.prijs?.waarde == null;
      // Ook na het omkeren staan gelijke getallen op naam.
      return [{ rijen: rijen.filter(a => !zonder(a)).sort((a, b) => getal(a) - getal(b) || vergelijkNaam(a.naam, b.naam) * (omgekeerd ? -1 : 1)) }, waar(zonder)];
    },
    beslissing: () => {
      const rang = (a: Aandeel) => AANDACHT.indexOf(stand(a)!.besluit!.stand);
      const gelezen = (a: Aandeel) => !leesstand("besluit", stand(a), mislukt);
      return [{ rijen: rijen.filter(a => stand(a)?.besluit).sort((a, b) => rang(a) - rang(b)) },
        waar(a => !gelezen(a)), waar(a => gelezen(a) && !stand(a)!.besluit)];
    },
  }[kolom]();
  const uit = blokken.map(b => omgekeerd ? { ...b, rijen: b.rijen.toReversed() } : b);
  // Zonder koppen is er niets dat blokken onderscheidt en is het één lijst.
  return (kolom === "rendement" ? uit : [{ rijen: uit.flatMap(b => b.rijen) }]).filter(b => b.rijen.length);
}

/** De aandelen per sector op alfabet. Zonder sector staan ze onderaan. */
function perSector(rijen: Aandeel[]): Blok[] {
  return sectorenVan(rijen).map(sector => ({ kop: sector ?? SECTOR_ONBEKEND, rijen: rijen.filter(a => a.indeling.sector === sector) }));
}
const sectorenVan = (rijen: Aandeel[]) => [...new Set(rijen.map(a => a.indeling.sector))].sort(vergelijkBegrip);

export type Keuze = { sleutel: string; naam: string; industrie: boolean; past: (a: Aandeel) => boolean };
const ALLE: Keuze = { sleutel: "", naam: "Alle sectoren", industrie: false, past: () => true };

/** Elke sector uit de lijst, met haar industrieën als zij er meer dan één heeft. */
function keuzesVan(rijen: Aandeel[]): Keuze[] {
  return [ALLE, ...sectorenVan(rijen).flatMap(sector => {
    const binnen = rijen.filter(a => a.indeling.sector === sector);
    const industrieen = [...new Set(binnen.map(a => a.indeling.industrie))].filter(i => i !== null).sort(vergelijkNaam);
    return [{ sleutel: JSON.stringify([sector]), naam: sector ?? SECTOR_ONBEKEND, industrie: false, past: (a: Aandeel) => a.indeling.sector === sector },
      ...industrieen.length > 1 ? industrieen.map(naam => ({ sleutel: JSON.stringify([sector, naam]), naam, industrie: true,
        past: (a: Aandeel) => a.indeling.sector === sector && a.indeling.industrie === naam })) : []];
  })];
}

/** Een stand die de browser onthoudt zodra de belegger iets kiest. Zonder opslag geldt zij zolang de pagina open is. */
function useBewaard<T extends object>(opslag: "localStorage" | "sessionStorage", sleutel: string, begin: T) {
  const [stand, zet] = useState<T>(() => {
    try {
      return { ...begin, ...JSON.parse(window[opslag].getItem(sleutel) ?? "{}") };
    } catch { return begin; }
  });
  return [stand, (deel: Partial<T>) => {
    const nieuw = { ...stand, ...deel };
    zet(nieuw);
    try {
      window[opslag].setItem(sleutel, JSON.stringify(nieuw));
    } catch { /* de stand blijft dan alleen in deze pagina */ }
  }] as const;
}

/** Onder deze breedte passen de kolommen van de lijst niet naast elkaar en geldt de telefoonweergave. */
const SMAL = "(max-width: 999px)";
function useSmal() {
  return useSyncExternalStore(meld => {
    const vraag = window.matchMedia(SMAL);
    vraag.addEventListener("change", meld);
    return () => vraag.removeEventListener("change", meld);
  }, () => window.matchMedia(SMAL).matches, () => false);
}

export type Overzicht = ReturnType<typeof useOverzicht>;

/** Wat Mijn aandelen toont: de gekozen weergave en volgorde, de zoekterm en de keuze, en de aandelen die daarbij horen. */
export function useOverzicht(lijst: Aandeel[] = [], standen: Standen | undefined, mislukt: boolean) {
  // Onder de oude sleutel "aimm-aandelen" staat ook een weergave die niemand koos; die telt niet meer.
  const [beeld, zetBeeld] = useBewaard("localStorage", "aimm-mijn-aandelen", { weergave: "lijst" as "sector" | "lijst", kolom: "naam" as Kolom, omgekeerd: false });
  const [zoek, zetZoek] = useBewaard("sessionStorage", "aimm-aandelen", { term: "", keuze: "" });
  const smal = useSmal();
  const { weergave, kolom, omgekeerd } = smal && beeld.kolom === "koerswinst" ? { ...beeld, kolom: "naam" as Kolom, omgekeerd: false } : beeld;
  const alle = lijst.toSorted((a, b) => vergelijkNaam(a.naam, b.naam));
  const keuzes = keuzesVan(alle);
  // De keuze geldt alleen in de lijst, en alleen zolang er een aandeel bij hoort.
  const keuze = weergave === "lijst" && keuzes.find(k => k.sleutel === zoek.keuze) || ALLE;
  const term = gelijkvormig(zoek.term);
  const gevonden = alle.filter(a => [a.naam, a.ticker].some(tekst => gelijkvormig(tekst).includes(term)));
  const rijen = gevonden.filter(keuze.past);
  const blokken = weergave === "sector" ? perSector(rijen) : rangschik(rijen, alle, standen, mislukt, kolom, omgekeerd);
  return {
    weergave, kolom, omgekeerd, zetBeeld, /** Of de lijst in kolommen staat. */ tabel: weergave === "lijst" && !smal, term: zoek.term, zetZoek, smal, alle, keuzes, keuze, blokken,
    aantal: rijen.length, beperkt: !!term || keuze !== ALLE, /** Of de term wel buiten de keuze past. */ elders: gevonden.length > 0,
    /** Het aandeel dat Enter opent. */ treffer: term ? blokken[0]?.rijen[0] : undefined,
  };
}
