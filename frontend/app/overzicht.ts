import { useState, useSyncExternalStore } from "react";
import { leesstand, matenVan, standVan, type Standen } from "./aandelenstand";
import { isNul, metStukken, type Posities, type Positie } from "./bezit";
import { gelijkvormig } from "./dialoog/keuzelijst";
import { klein } from "./verdienkracht/notatie";

export type Notering = { naam: string; isin: string; ticker: string; beurs: string; valuta: string };
/** De indeling van de onderneming met haar bron en ophaaldatum. Zonder sector zegt `stand` waarom, met de `reden` van de server. */
export type Indeling = {
  sector: string | null; industrie: string | null; bron: string | null; opgehaald_op: string | null;
  stand: "bekend" | "nieuw" | "bezig" | "mislukt" | "onbekend"; reden: string | null; opmerking: string | null;
};
export type Aandeel = Notering & { id: number; code: string; beursnaam: string | null; indeling: Indeling };
/** Een persoonlijke lijst met de nummers van haar aandelen. */
export type Lijst = { id: number; naam: string; aandelen: number[] };
/** De lijsten van één moment, met in `aandelen` de nummers van alle aandelen waarvoor zij gelden. */
export type Indelingen = { aandelen: number[]; lijsten: Lijst[] };
/** Aandelen die bij elkaar staan, met wat hen onderscheidt als kop. In Per groep ook `lijst`, de sleutel van de lijst of de positie: een aandeel kan daar in
    meer blokken staan. */
export type Blok = { kop?: string; lijst?: string; /** Volgt uit de positie en is dus geen eigen lijst. */ automatisch?: true; rijen: Aandeel[] };
/** Waar een aandeel staat. Zonder lijst volgt de plek het aandeel naar een ander blok. */
export const plekId = ({ lijst }: Blok, a: Aandeel) => lijst ? `${lijst}-${a.id}` : String(a.id);

export const aandelen = (n: number) => `${n} ${n === 1 ? "aandeel" : "aandelen"}`;

export const vergelijkNaam = new Intl.Collator("nl").compare;
/** Op alfabet; wat ontbreekt staat onderaan. */
const vergelijkBegrip = (a: string | null, b: string | null) => a === b ? 0 : a === null ? 1 : b === null ? -1 : vergelijkNaam(a, b);
export const SECTOR_ONBEKEND = "Sector nog onbekend";

/** De sorteerbare kolommen: de kop, hoe een regel de volgorde noemt en de volgorde zelf, eerst die van de eerste klik. */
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
function rangschik(rijen: Aandeel[], standen: Standen | undefined, mislukt: boolean, kolom: Kolom, omgekeerd: boolean): Blok[] {
  const stand = (a: Aandeel) => standVan(standen, a);
  const waar = (past: (a: Aandeel) => boolean, kop?: string): Blok => ({ kop, rijen: rijen.filter(past) });
  const blokken = {
    naam: () => [{ rijen }],
    industrie: () => [{ rijen: rijen.filter(a => a.indeling.industrie !== null).sort((a, b) => vergelijkBegrip(a.indeling.industrie, b.indeling.industrie)) },
      waar(a => a.indeling.industrie === null)],
    rendement: () => {
      const cijfer = (a: Aandeel) => stand(a)?.kwaliteit?.cijfer;
      const gemiddeld = (a: Aandeel) => cijfer(a)?.gemiddeld;
      // Wat nog niet is gelezen, ontbreekt niet: het staat onder zijn leesstand.
      const gelezen = (a: Aandeel) => leesstand("kwaliteit", stand(a), mislukt);
      return [...matenVan(rijen.map(stand)).map(({ naam, plaats }) => ({
        kop: plaats ? `Andere maat: ${klein(naam)}` : undefined,
        rijen: rijen.filter(a => gemiddeld(a) && cijfer(a)?.maat?.plaats === plaats).sort((a, b) => Number(cijfer(b)!.gemiddeld) - Number(cijfer(a)!.gemiddeld)),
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

export type Keuze = { sleutel: string; naam: string; /** Wat de knop toont in plaats van de naam. */ knop?: string; /** Springt in: de keuze valt binnen die erboven. */ onder?: boolean; /** Alleen wat bij deze broker staat. */ broker?: string;
  past: (a: Aandeel) => boolean };
const ALLE: Keuze = { sleutel: "", naam: "Alle sectoren", past: () => true };
const ALLE_LIJSTEN: Keuze = { sleutel: "", naam: "Alle lijsten", past: () => true };
/** Zonder gelezen indeling is niet bekend wie op een lijst staat; dat is iets anders dan Zonder lijst. */
const NIET_GELADEN: Keuze = { ...ALLE_LIJSTEN, naam: "Lijsten niet geladen" };

function lijstkeuzesVan(lijsten: Lijst[] | undefined): Keuze[] {
  if (!lijsten) return [NIET_GELADEN];
  return [ALLE_LIJSTEN, ...lijsten.map(l => ({ sleutel: String(l.id), naam: l.naam, past: (a: Aandeel) => l.aandelen.includes(a.id) })),
    { sleutel: "zonder", naam: "Zonder lijst", past: a => !lijsten.some(l => l.aandelen.includes(a.id)) }];
}

/** De keuzes op bezit. Een onzekere positie valt nooit bij Niet of Eerder in portefeuille; wat zeker in bezit is, telt wel. Een verkocht aandeel
    verdwijnt alleen als vaststaat dat het op geen lijst staat en de belegger het niet blijft volgen. */
function positiekeuzesVan(posities: Posities | undefined, lijsten: Lijst[] | undefined): Keuze[] {
  if (!posities) return [{ sleutel: "", naam: "Posities niet geladen", past: () => true }];
  const bij = (past: (p: Positie) => boolean) => (a: Aandeel) => !!posities.aandelen[a.id] && past(posities.aandelen[a.id]!);
  return [
    { sleutel: "", naam: "Standaard", knop: "Positie", past: a => {
      const p = posities.aandelen[a.id];
      return p?.status !== "gesloten" || p.volgen || !lijsten || lijsten.some(l => l.aandelen.includes(a.id));
    } },
    { sleutel: "open", naam: "In portefeuille", past: bij(p => !isNul(p.bekend)) },
    ...posities.brokers.map(broker => ({ sleutel: `broker ${broker}`, naam: broker, onder: true, broker, past: bij(p => metStukken(p).some(b => b.broker === broker)) })),
    { sleutel: "niet", naam: "Niet in portefeuille", past: bij(p => p.status === "geen" || p.status === "gesloten") },
    { sleutel: "eerder", naam: "Eerder in portefeuille", past: bij(p => p.status === "gesloten") },
  ];
}

/** Een blok per lijst, met Zonder lijst onderaan, of alleen de gekozen lijst. Bij alle lijsten staat het blok van de positie bovenaan. */
function perLijst(rijen: Aandeel[], keuzes: Keuze[], keuze: Keuze, positiekeuzes: Keuze[], positie: Keuze): Blok[] {
  const bezit = keuze === ALLE_LIJSTEN && (positie.sleutel === "eerder" ? positie : positiekeuzes.find(k => k.sleutel === "open"));
  return [...bezit ? [{ kop: bezit.naam, lijst: bezit.sleutel, automatisch: true as const, rijen: rijen.filter(bezit.past) }] : [],
    ...(keuze === ALLE_LIJSTEN ? keuzes.filter(k => k !== keuze) : [keuze])
      .map(k => ({ kop: k.naam, lijst: k.sleutel, rijen: rijen.filter(k.past) }))].filter(b => b.rijen.length);
}

/** Elke sector uit de lijst, met haar industrieën als zij er meer dan één heeft. */
function keuzesVan(rijen: Aandeel[]): Keuze[] {
  return [ALLE, ...sectorenVan(rijen).flatMap(sector => {
    const binnen = rijen.filter(a => a.indeling.sector === sector);
    const industrieen = [...new Set(binnen.map(a => a.indeling.industrie))].filter(i => i !== null).sort(vergelijkNaam);
    return [{ sleutel: JSON.stringify([sector]), naam: sector ?? SECTOR_ONBEKEND, past: (a: Aandeel) => a.indeling.sector === sector },
      ...industrieen.length > 1 ? industrieen.map(naam => ({ sleutel: JSON.stringify([sector, naam]), naam, onder: true,
        past: (a: Aandeel) => a.indeling.sector === sector && a.indeling.industrie === naam })) : []];
  })];
}

/** Een stand die de browser onthoudt zodra de belegger iets kiest. Zonder opslag geldt zij zolang de pagina open is. */
export function useBewaard<T extends object>(opslag: "localStorage" | "sessionStorage", sleutel: string, begin: T) {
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
const SMAL = "(max-width: 1119px)";
export function useSmal(breedte = SMAL) {
  return useSyncExternalStore(meld => {
    const vraag = window.matchMedia(breedte);
    vraag.addEventListener("change", meld);
    return () => vraag.removeEventListener("change", meld);
  }, () => window.matchMedia(breedte).matches, () => false);
}

export type Overzicht = ReturnType<typeof useOverzicht>;

/** Wat Mijn aandelen toont: de gekozen weergave en volgorde, de zoekterm en de filters, en de aandelen die daarbij horen. De selectie is in
    elke weergave dezelfde. `lijsten` en `posities` ontbreken als zij niet zijn gelezen. */
export function useOverzicht(lijst: Aandeel[] = [], lijsten: Lijst[] | undefined, posities: Posities | undefined, standen: Standen | undefined, mislukt: boolean, /** Of de lijst zelf in beeld is. */ opLijst: boolean) {
  // Onder de oude sleutel "aimm-aandelen" staat ook een weergave die niemand koos; die telt niet meer.
  const [beeld, zetBeeld] = useBewaard("localStorage", "aimm-mijn-aandelen", { weergave: "lijst" as "sector" | "groep" | "lijst", kolom: "naam" as Kolom, omgekeerd: false });
  const [zoek, zetZoek] = useBewaard("sessionStorage", "aimm-aandelen", { term: "", keuze: "", lijst: "", positie: "" });
  /** De plek die de belegger met de pijltjes koos, en waarbij die keuze hoort. */
  const [gekozen, kies] = useState<{ id: string; bij: string }>();
  const smal = useSmal();
  const { weergave, kolom, omgekeerd } = beeld;
  const alle = lijst.toSorted((a, b) => vergelijkNaam(a.naam, b.naam));
  // Een keuze geldt zolang zij bestaat: de sector zolang er een aandeel bij hoort, de lijst tot zij is verwijderd.
  const keuzes = keuzesVan(alle), lijstkeuzes = lijstkeuzesVan(lijsten), positiekeuzes = positiekeuzesVan(posities, lijsten);
  const keuze = keuzes.find(k => k.sleutel === zoek.keuze) ?? ALLE;
  const lijstkeuze = lijstkeuzes.find(k => k.sleutel === zoek.lijst) ?? lijstkeuzes[0]!;
  const positie = positiekeuzes.find(k => k.sleutel === zoek.positie) ?? positiekeuzes[0]!;
  const term = gelijkvormig(zoek.term);
  const gevonden = alle.filter(a => [a.naam, a.ticker].some(tekst => gelijkvormig(tekst).includes(term)));
  const rijen = gevonden.filter(a => keuze.past(a) && lijstkeuze.past(a) && positie.past(a));
  const status = (a: Aandeel) => posities?.aandelen[a.id]?.status;
  const gefilterd = !!(keuze.sleutel || lijstkeuze.sleutel || positie.sleutel);
  const blokken = weergave === "sector" ? perSector(rijen) : weergave === "groep" ? perLijst(rijen, lijstkeuzes, lijstkeuze, positiekeuzes, positie)
    : rangschik(rijen, standen, mislukt, kolom, omgekeerd);
  const volgorde = blokken.flatMap(b => b.rijen.map(aandeel => ({ id: plekId(b, aandeel), aandeel, /** De lijst waarin het vlak staat. */ in: b.lijst && b.kop })));
  // Een andere term, keuze, weergave of sortering, een geopend aandeel of een verdwenen rij maakt de keuze ongeldig, ook als dat later terugdraait.
  const bij = JSON.stringify([opLijst, zoek.term, keuze.sleutel, lijstkeuze.sleutel, positie.sleutel, weergave, kolom, omgekeerd]);
  const gemarkeerd = gekozen?.bij === bij ? volgorde.find(p => p.id === gekozen.id) : undefined;
  if (gekozen && !gemarkeerd) kies(undefined);
  const treffer = gemarkeerd ?? (term ? volgorde[0] : undefined);
  const plaats = treffer ? volgorde.indexOf(treffer) : -1;
  return {
    weergave, kolom, omgekeerd, zetBeeld, /** Of de lijst in kolommen staat. */ tabel: weergave === "lijst" && !smal, term: zoek.term, zetZoek, smal, alle,
    keuzes, keuze, lijstkeuzes, lijstkeuze, positiekeuzes, positie, /** Of een van de filters iets weglaat. */ gefilterd, blokken,
    /** Wat de selectie op bezit onvolledig maakt. */ onzeker: alle.filter(a => status(a) === "onbekend"),
    /** Of er buiten de selectie een verkocht aandeel bij de term past. */ verkocht: gevonden.some(a => status(a) === "gesloten" && !rijen.includes(a)),
    /** Elk getoond aandeel één keer, ook als het op meer lijsten staat. */ rijen,
    aantal: rijen.length, beperkt: !!term || gefilterd, /** Of de term wel buiten de filters past. */ elders: gevonden.length > 0,
    /** De gemarkeerde plek, waarvan Enter het aandeel opent. */ treffer,
    /** Wijzigt zodra de markering een andere plaats in beeld kan hebben. */ plek: treffer && JSON.stringify([bij, smal, treffer.id, plaats]),
    /** Verplaatst de markering naar de volgende of vorige plek in beeld. */
    verplaats: (stap: 1 | -1) => {
      const naar = volgorde[plaats + stap];
      if (naar) kies({ id: naar.id, bij });
    },
    /** Wist de zoekterm en de markering. */ wis: () => { zetZoek({ term: "" }); kies(undefined); },
    /** Zet de drie filters terug en behoudt de zoekterm. */ wisFilters: () => zetZoek({ keuze: "", lijst: "", positie: "" }),
  };
}
