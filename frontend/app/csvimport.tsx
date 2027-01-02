import { useEffect, useId, useMemo, useRef, useState, type ReactNode } from "react";
import { aantalTekst, geldTekst, korteDag, stuks, type Aantal, type Posities } from "./bezit";
import { SOORTNAAM, type Soort } from "./boekingformulier";
import styles from "./csvimport.module.css";
import { Melding } from "./melding";
import { Noteringen, type Groep, type Optie } from "./noteringen";
import { useSmal } from "./overzicht";
import { haal } from "./toegang";
import { MIN } from "./verdienkracht/notatie";
import { naarVeld, uitVeld } from "./waardering/model";

export type Broker = "DEGIRO" | "ING";
/** Wat per broker te kiezen is. `periode`: het bestand noemt zijn periode niet, de belegger kan haar opgeven. */
const BROKERS: Record<Broker, { bestanden: string; periode: boolean }> = {
  DEGIRO: { bestanden: "Kies het transactieoverzicht en het rekeningoverzicht uit je DEGIRO-inbox, als Nederlandstalige CSV. Met een portefeuilleoverzicht geef je je beginposities op. Met één of meer andere controleer je je eindstanden, ook zonder andere bestanden.", periode: false },
  ING: { bestanden: "Kies de exports Beleggingen en Geld uit het transactieoverzicht van je ING-beleggingsrekening, als Nederlandstalige CSV. Je kunt ze ook los aanbieden. Met een portefeuilleoverzicht geef je je beginposities op. Met één of meer andere controleer je je eindstanden, ook zonder andere bestanden.", periode: true },
};
/** De server neemt per verzoek ongeveer 10 MB aan; in base64 is een bestand een derde groter. */
const GROOTSTE = 6_000_000;
const PER_KEER = 200;

type Vraag = { broker: string; rekening: { id: number } | { broker: string; naam: string }; peildatum: string | null; bestanden: Bestand[]; keuzes: Keuzes; herzien?: string };
type Bestand = { naam: string; inhoud: string; bevestigd: boolean; /** De periode van de export volgens de belegger. */ van?: string; tot?: string; /** De dag van een portefeuilleoverzicht, als het bestand die niet noemt. */ standdag?: string; /** Wat de belegger met een portefeuilleoverzicht wil. */ doel?: "begin" | "controle" };
/** Genoeg om dezelfde controle later te herhalen. */
export type Vorige = { rekening: number; bestanden: Bestand[]; peildatum: string };
export type Resultaat = { tekst: string; vorige?: Vorige };

type Regelkeuze = { soort?: "koppel" | "los" | "apart" | "opnieuw"; versie?: "gewijzigd" | "andere"; boeking?: number; /** Per kostenpost de eigen boeking, of 0 voor andere kosten. */ kosten?: Record<number, number>; /** Het aandeel bij een regel zonder ISIN. */ isin?: string; aard?: "dividend"; /** Het aandeel waarbij de vraag over eigen invoer is beantwoord. */ voor?: string | null };
type Beginstand = { datum: string; aantal: string };
export type Keuzes = { regels: Record<string, Regelkeuze>; noteringen: Genoteerd[]; begin: Record<string, Beginstand>;
  /** Per omschrijving wat de server daarbij vond. Het scherm geeft dat ongewijzigd door. */ zoekacties: Record<string, Zoekuitkomst[]> };
type Genoteerd = { notering: Optie["notering"]; bewijs: string | null };
type Kandidaataandeel = { isin: string; naam: string | null; code: string | null; beurs: string | null; valuta: string | null };
type Zoekuitkomst = { tekst: string; aandelen: Kandidaataandeel[]; volledig: boolean; bewijs: string };

type Status = "controleren" | "nieuw" | "verwerkt" | "geld";
type Kandidaat = { id: number; /** 0 is de boeking zelf, daarna de kosten in volgorde. */ post: number; soort: Soort; datum: string; aantal: string | null; bedrag: string | null; valuta: string | null; /** Of deze boeking de regel helemaal kan verklaren. */ past: boolean };
type Kant = { isin: string | null; aantal: string | null; plek: string } | null;
type Regel = {
  key: string; bestand: string; vindplaats: string; overzicht: string; /** Bewaard bij een eerdere import. */ eerder: boolean;
  datum: string | null; tijd: string | null; valutadatum: string | null; product: string | null; isin: string | null; /** Het ISIN dat de export zelf noemt. */ isin_bron: string | null; /** Het ISIN waaraan de regel op haar eigen dag is gekoppeld. */ isin_toen: string | null; /** Bedragen bij een mutatie in stukken. */ geld: { naam: string; bedrag: string; valuta: string | null }[]; aantal: string | null; koers: string | null; valuta: string | null;
  bedrag: string | null; kosten: { naam: string; bedrag: string; valuta: string }[]; omschrijving: string | null; beurs: string | null; soort: string; deel: [number, number] | null;
  aandeel: string | null; status: Status; reden: string | null; kandidaten: Kandidaat[]; wissel: { van: Kant; naar: Kant; /** Het beursbericht dat de wissel bevestigt. */ bron?: string; titel?: string } | null; /** Regels die bij dezelfde mutatie horen. */ samen: string[];
  acties: (NonNullable<Regelkeuze["soort"] | Regelkeuze["versie"] | Regelkeuze["aard"]> | "terug")[]; vraag: "notering" | "begin" | "aandeel" | null; wacht_op: string | null;
  /** Wat de import per post doet; leeg als er niets verandert. */ gevolgen: { post: number; gevolg: "nieuw" | "gekoppeld" | "blijft" | "verhuist" }[];
  let_op: string | null; /** Het aandeel dat de belegger eerder bij deze omschrijving koos. */ voorstel: string | null; /** Regels met dezelfde omschrijving en hetzelfde aandeel. Ontbreekt als er geen aandeel te kiezen is. */ groep: number | null;
  /** Het aandeel waarover de vraag bij deze regel gaat. */ voor: string | null;
  /** Of deze regel na de import open blijft staan. */ blijft_open: boolean; afrekening: { bedrag: string; valuta: string } | null;
};
type Stand = { totaal: Aantal | null; bekend: Aantal };
/** Wat het voorstel bij een aandeel wijzigt. */
type Positie = {
  isin: string; rekening: { was: Aantal | null; wordt: Aantal | null }; samen: { was: Stand; wordt: Stand };
  voorgeschiedenis: { datum: string; begin: Aantal; uitkomst: Aantal | null; tekort: string | null; sluit_aan: boolean }[];
};
/** Iets wat nog te controleren is of een waarschuwing, met de eerste regel waar het geldt, als die in beeld is, en het aantal regels. */
type Punt = { tekst: string; key: string | null; aantal: number };
/** Een aandeel met zijn stand op deze rekening aan het einde van de peildatum. */
type Eindstand = {
  /** Ontbreekt zolang bij de naam in de export geen aandeel is gekozen. `regel` is dan de eerste regel waarvoor dat te kiezen is. */ isin: string | null; regel: string | null; naam: string;
  /** Van het gevolgde aandeel of de keuze van de belegger. */ notering: { code: string | null; beurs: string | null; valuta: string | null } | null;
  stand: Aantal | null; /** Waarom de stand ontbreekt, als dat niet al bij `punten` staat. */ reden: string | null; punten: Punt[]; waarschuwingen: Punt[];
  /** Dezelfde waarschuwingen, gesplitst in wat nu speelt, ook een actuele afwijking van de bron, en wat er al was. */ nieuwe_waarschuwingen: Punt[]; eerdere_waarschuwingen: Punt[];
  /** De dag van de eerste boeking in stukken, als de stand op de aanname rust dat er vooraf geen stukken waren. */ aanname: string | null; /** Wat het portefeuilleoverzicht hier voorstelt of bevestigt. */ beginstand: { soort: "nieuw" | "sluit_aan"; tekst: string } | null; /** Of een beginpositie op te geven is. */ begin: boolean; /** Of er boekingen na de peildatum zijn. */ later: boolean;
  /** De ISIN-wissels die bij dit aandeel uitkomen. */ wissels: Wissel[]; /** Of er een verschil, vraag, aanname, waarschuwing of nieuwe ISIN-wissel bij staat. */ aandacht: boolean;
  /** Wat dit voorstel bij het aandeel boekt, per soort. */ nieuw: { soort: Soort; keer: number; stukken: Aantal | null; bedrag: string | null; valuta: string | null }[];
  /** Of de stand op deze rekening wijzigt, en wat zij dan was. */ gewijzigd: boolean; was: Aantal | null;
  /** Wat aan bestaande boekingen verandert, zoals een verhuizing of koppeling. */ wijzigingen: string[];
  /** Of het aandeel bij bijwerken in beeld staat: een wijziging, open vraag, nieuwe waarschuwing of actuele afwijking. */ bij_te_werken: boolean;
};
/** Een bewezen administratieve ISIN-wissel. `key`: de afboeking in de export. `status` en `tekst`: hoe ver zij is, uit de analyse. */
type Wissel = { datum: string; van: string; naar: string; bron: string; titel: string; key: string; status: "wacht_op_notering" | "nieuw" | "verwerkt"; tekst: string };
/** Een positie op een controledag. Zonder `broker` of `aimm` is dat aantal niet bekend. */
type Vergelijking = {
  soort: "verschil" | "alleen_broker" | "alleen_aimm" | "onbekend" | "sluit_aan"; isin: string | null; /** Het ISIN op de controledag. */ isin_toen: string | null; /** Het ISIN van nu, als dat sindsdien wisselde. */ isin_nu: string | null; naam: string; /** Of het overzicht dit aandeel noemt; leeg als het aandeel niet vaststaat. */ in_overzicht: boolean | null;
  broker: Aantal | null; aimm: Aantal | null; /** AIMM min broker. */ verschil: Aantal & { teken: "" | "+" | "-" } | null; tekst: string | null; /** De open regel die dit onzeker maakt. */ key: string | null;
};
type Eindcontrole = { dag: string; bestand: string; klopt: boolean; tekst: string; afwijkingen: Vergelijking[]; gelijk: Vergelijking[] };
export type Voorstel = {
  /** Wat de controle als geheel opleverde. */ status: { soort: "open" | "let_op" | "klaar"; tekst: string };
  peildatum: string; /** Per controledag de vergelijking met het portefeuilleoverzicht. */ controles: Eindcontrole[]; aandelen: Eindstand[]; /** Open punten die bij geen aandeel horen. */ punten: Punt[]; waarschuwingen: Punt[]; regels: Regel[]; posities: Positie[]; beginfouten: Record<string, string>;
  akkoord: { soort: string; tekst: string }[]; let_op: string[]; /** Gaten en tegenspraak in de opgegeven perioden. */ dekking: string[]; /** Van welke bestanden de periode niet vaststaat. */ dekking_onbekend: string | null;
  /** De bestanden waarvan de periode vaststaat. */ perioden: { naam: string; overzicht: string; van: string; tot: string }[];
  /** Per omschrijving zonder ISIN alle kandidaten, en of het zoeken is voltooid. */ zoeken: Record<string, { aandelen: Kandidaataandeel[]; volledig: boolean }>;
  /** Kandidaten van open regels die zelf niet bij `aandelen` staan. */ mogelijk: Kandidaataandeel[]; aantallen: Record<"regels" | Status | "boekingen" | "gekoppeld" | "verhuisd", number>; wijzigt: boolean;
  /** Wat bevestigen op deze rekening opslaat, in zinnen uit de analyse. Leeg als er niets wijzigt. */ opslag: string[];
};
export type Controle = {
  rekening: string; kenmerk: string; tegenspraak: string[]; /** Wat eerst op te lossen is voordat een portefeuilleoverzicht een beginstand of controle kan zijn. */ standvragen: string[]; voorstel: Voorstel | null;
  bestanden: { naam: string; overzicht: string | null; fout: string | null; regels: number; van: string | null; tot: string | null; bevestigen: boolean; elders: { rekening: string; aantal: number }[]; /** Een eerder bestand met precies dezelfde boekingen. */ herhaalt: string | null;
    /** Alleen bij een portefeuilleoverzicht: de dag van de stand en of het bestand die zelf noemt. */ stand: { datum: string | null; in_bestand: boolean } | null }[];
};

const STATUS: Record<Status, string> = { controleren: "Te controleren", nieuw: "Nieuw", verwerkt: "Al verwerkt", geld: "Buiten de selectie" };
const TEKEN: Record<Status, string> = { controleren: "!", nieuw: "+", verwerkt: "✓", geld: "–" };
export const aantalVan = (n: number, een: string, meer: string) => `${naarVeld(String(n))} ${n === 1 ? een : meer}`;
const aandelenTekst = (v: Voorstel) => [(v.aandelen.length || !v.controles.length) && aantalVan(v.aandelen.length, "aandeel", "aandelen"), v.controles.length && aantalVan(v.controles.length, "controledag", "controledagen")].filter(Boolean).join(" · ");
/** Een aantal uit de bron, zonder nullen achteraan. */
const getal = (w: string) => naarVeld(w).replace(/,0+$|(,\d*[1-9])0+$/, "$1").replace("-", MIN);
const naamVan = (r: Regel) => r.aandeel ?? r.product ?? r.omschrijving ?? "Regel zonder naam";
/** Wat de regel noemt: aantal en koers, of een bedrag. */
const inhoudVan = (r: Regel) => r.aantal && r.koers ? `${getal(r.soort === "Verkoop" ? r.aantal.replace("-", "") : r.aantal)} × ${geldTekst(r.koers, r.valuta)}` : r.aantal ? `${getal(r.aantal)} st.` : r.bedrag ? geldTekst(r.bedrag, r.valuta) : r.status === "geld" ? "Geen stukken" : "Niet te lezen";
const kostenVan = (r: Regel) => r.kosten.map(k => `${k.naam} ${geldTekst(k.bedrag, k.valuta)}`).join(" · ");

async function lees(bestand: File): Promise<string> {
  const bytes = new Uint8Array(await bestand.arrayBuffer());
  let tekst = "";
  for (let i = 0; i < bytes.length; i += 32768) tekst += String.fromCharCode(...bytes.subarray(i, i + 32768));
  return btoa(tekst);
}

async function zoekKandidaten(tekst: string): Promise<Zoekuitkomst> {
  const r = await haal(`/api/v1/import/kandidaten?${new URLSearchParams({ tekst })}`);
  if (!r.ok) throw new Error();
  return r.json();
}

/** Na het weghalen van een bestand schuiven de volgende op; hun keuzes schuiven mee. */
function zonderBestand(regels: Keuzes["regels"], weg: number) {
  return Object.fromEntries(Object.entries(regels).flatMap(([key, keuze]) => {
    const [nr, regel] = key.split(":");
    if (regel === undefined || Number(nr) < weg) return [[key, keuze]];
    return Number(nr) === weg ? [] : [[`${Number(nr) - 1}:${regel}`, keuze]];
  }));
}

/** De keuzes van de belegger bij één rekening, met het zoeken naar kandidaten dat daarbij hoort. */
export function useImportkeuzes() {
  const [keuzes, zetKeuzes] = useState<Keuzes>({ regels: {}, noteringen: [], begin: {}, zoekacties: {} });
  /** Per omschrijving of het zoeken daarop klaar is. Wat ontbreekt, is nog bezig of niet gezocht. */
  const [gezochtOp, zetGezochtOp] = useState<Record<string, "klaar" | "fout">>({});
  const [zoekt, zetZoekt] = useState(0);
  const gezocht = useRef(new Set<string>());
  useEffect(() => { noteringenBij.clear(); }, []);
  /** Zoek bij omschrijvingen zonder ISIN naar kandidaten. Wat samen wordt gezocht, gaat in één keer mee naar de controle. */
  async function zoek(teksten: string[]) {
    teksten.forEach(t => gezocht.current.add(t));
    zetZoekt(n => n + 1);
    zetGezochtOp(v => Object.fromEntries(Object.entries(v).filter(([t]) => !teksten.includes(t))));
    const rij = [...teksten], uit: [string, Zoekuitkomst][] = [], stand: Record<string, "klaar" | "fout"> = {};
    await Promise.all(Array.from({ length: 4 }, async () => {
      for (let tekst = rij.shift(); tekst !== undefined; tekst = rij.shift()) {
        const t = tekst;
        try {
          uit.push([t, await zoekKandidaten(t)]);
          stand[t] = "klaar";
        } catch { stand[t] = "fout"; }
      }
    }));
    if (uit.length) neemMee(uit);
    zetGezochtOp(v => ({ ...v, ...stand }));
    zetZoekt(n => n - 1);
  }
  const neemMee = (uit: [product: string, Zoekuitkomst][]) => zetKeuzes(k => {
    const zoekacties = { ...k.zoekacties };
    for (const [product, z] of uit) zoekacties[product] = [...(zoekacties[product] ?? []).filter(x => x.tekst !== z.tekst), z];
    return { ...k, zoekacties };
  });
  /** Zoek bij een omschrijving met een eigen zoekterm. Geeft of er iets is gevonden; wat is gevonden, telt daarna ook als kandidaat. */
  async function zoekZelf(product: string, tekst: string) {
    zetZoekt(n => n + 1);
    try {
      const z = await zoekKandidaten(tekst);
      neemMee([[product, z]]);
      return z.aandelen.length > 0;
    } finally { zetZoekt(n => n - 1); }
  }
  /** Zoek bij elke omschrijving in dit voorstel waarvan nog geen volledige zoekactie bekend is. */
  function zoekNieuw(voorstel?: Voorstel) {
    const nieuw = [...new Set(voorstel?.regels.filter(r => r.vraag === "aandeel" && r.product && !voorstel.zoeken[r.product]?.volledig).map(r => r.product!))].filter(t => !gezocht.current.has(t));
    if (nieuw.length) zoek(nieuw);
  }
  /** Het aandeel bij een of meer regels zonder ISIN. De notering van een nieuw aandeel blijft een eigen vraag. */
  const kiesAandeel = (keys: string[], isin: string) => zetKeuzes(k => ({ ...k, regels: { ...k.regels, ...Object.fromEntries(keys.map(key => [key, { ...k.regels[key], isin }])) } }));
  const kiesRegels = (keys: string[], keuze?: Regelkeuze) => zetKeuzes(k => {
    const regels = { ...k.regels };
    for (const key of keys) if (keuze) regels[key] = keuze; else delete regels[key];
    return { ...k, regels };
  });
  const kiesNotering = (isin: string, o?: Optie) => zetKeuzes(k => ({ ...k, noteringen: [...k.noteringen.filter(n => n.notering.isin !== isin), ...o ? [{ notering: o.notering, bewijs: o.bewijs }] : []] }));
  const kiesBegin = (isin: string, stand?: Beginstand) => zetKeuzes(k => {
    const { [isin]: _, ...begin } = k.begin;
    return { ...k, begin: stand ? { ...begin, [isin]: stand } : begin };
  });
  return { keuzes, zetKeuzes, zoekt, zoekNieuw, kies: { keuzes, kiesRegels, kiesNotering, kiesBegin, kiesAandeel, gezochtOp, zoek, zoekZelf } };
}

/** Lees gekozen bestanden naast wat er al is. De server neemt samen niet meer aan dan `GROOTSTE`. */
export async function leesBestanden(al: { naam: string; inhoud: string }[], lijst: File[]) {
  const namen = al.map(b => b.naam), nieuw: { naam: string; inhoud: string }[] = [];
  let omvang = al.reduce((n, b) => n + b.inhoud.length * 0.75, 0), melding: { soort: "fout"; kop: string; tekst: string } | undefined;
  try {
    for (const bestand of lijst) {
      omvang += bestand.size;
      if (omvang > GROOTSTE) {
        melding = { soort: "fout", kop: `${bestand.name} past er niet bij.`, tekst: "Samen mogen de bestanden 6 MB groot zijn. Importeer een kortere periode." };
        break;
      }
      const inhoud = await lees(bestand);
      // DEGIRO geeft elke export dezelfde naam. De vindplaats moet toch één bestand aanwijzen.
      let eigen = bestand.name.slice(0, 180);
      for (let n = 2; namen.includes(eigen); n++) eigen = bestand.name.slice(0, 180).replace(/(\.[^.]*)?$/, einde => ` (${n})${einde}`);
      namen.push(eigen);
      nieuw.push({ naam: eigen, inhoud });
    }
  } catch {
    melding = { soort: "fout", kop: "Een bestand was niet te lezen.", tekst: "Kies het opnieuw." };
  }
  return { nieuw, melding };
}

/** Overzichten van een broker toevoegen aan de boekingen: kiezen, controleren en bevestigen. De bestanden blijven in dit tabblad en gaan bij elke
    controle opnieuw mee; tot de bevestiging bewaart de server niets. Analyse beslist per regel en per aandeel, dit scherm toont dat en geeft de keuzes door.
    Controleren en Bevestigen tonen de aandelen; de bronregels staan er alleen op verzoek. */
export function Importeren({ hervat, herzien, vorige, klaar, sluit }: { /** De rekening waarvan open regels verdergaan. */ hervat?: number; /** Het ISIN waarvan ook de verwerkte regels in beeld komen. */ herzien?: string; vorige?: Vorige; klaar: (r: Resultaat) => void; sluit: () => void }) {
  const [alle, zetRekeningen] = useState<Posities["rekeningen"]>();
  const [BROKER, zetBroker] = useState<Broker>("DEGIRO");
  const rekeningen = alle?.filter(r => r.broker === BROKER);
  const [laadfout, zetLaadfout] = useState(false);
  const [rekening, zetRekening] = useState("");
  const [naam, zetNaam] = useState("");
  // Zonder rekeningkenmerk bevestigt de belegger elk bestand bij elke import opnieuw.
  const [bestanden, zetBestanden] = useState<Bestand[]>(() => vorige?.bestanden.map(b => ({ ...b, bevestigd: false })) ?? []);
  const [peildatum, zetPeildatum] = useState(vorige?.peildatum ?? "");
  const { keuzes, zetKeuzes, zoekt, zoekNieuw, kies } = useImportkeuzes();
  const [stap, zetStap] = useState<1 | 2 | 3>(hervat ? 2 : 1);
  /** De bronregels in beeld, met de regel die open gaat. Wie een verwerkte keuze herziet, vraagt daar meteen om. */
  const [transacties, zetTransacties] = useState<{ key?: string } | undefined>(herzien ? {} : undefined);
  const naarStap = (naar: 1 | 2 | 3) => { zetTransacties(undefined); zetStap(naar); };
  const [antwoord, zetAntwoord] = useState<{ bij: Vraag; controle?: Controle; fout?: string; /** Er is een nieuwe controle gevraagd. */ oud?: boolean }>();
  const [ronde, zetRonde] = useState(0);
  const [akkoord, zetAkkoord] = useState<{ bij?: string; soorten: string[] }>({ soorten: [] });
  const [bezig, zetBezig] = useState(false);
  const [melding, meld] = useState<{ soort: "fout" | "info"; kop: string; tekst: string }>();
  const kop = useRef<HTMLHeadingElement>(null);

  async function leesRekeningen() {
    zetLaadfout(false);
    try {
      const r = await haal("/api/v1/bezit");
      if (!r.ok) throw new Error();
      const gelezen = ((await r.json()) as Posities).rekeningen, verder = gelezen.find(r => r.id === (hervat ?? vorige?.rekening));
      zetRekeningen(gelezen);
      kiesBroker((verder?.broker as Broker | undefined) ?? BROKER, gelezen, verder?.id);
    } catch { zetLaadfout(true); }
  }
  useEffect(() => { leesRekeningen(); }, []);

  /** Met één rekening bij de broker staat die klaar. */
  function kiesBroker(broker: Broker, uit = alle ?? [], id?: number) {
    const bij = uit.filter(r => r.broker === broker);
    zetBroker(broker);
    wisselRekening(id ? String(id) : bij.length === 1 ? String(bij[0]!.id) : bij.length ? "" : "nieuw");
  }

  const nieuweNaam = naam.trim();
  const vraag = useMemo<Vraag | undefined>(() => !rekening || rekening === "nieuw" && !nieuweNaam ? undefined : {
    broker: BROKER, rekening: rekening === "nieuw" ? { broker: BROKER, naam: nieuweNaam } : { id: Number(rekening) }, peildatum: peildatum || null, bestanden, keuzes, herzien,
  }, [BROKER, rekening, nieuweNaam, peildatum, bestanden, keuzes, herzien]);

  // Elke keuze geeft een nieuw voorstel. Het vorige blijft in beeld tot het antwoord er is, maar is dan niet te bevestigen.
  useEffect(() => {
    if (!vraag) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      let uit: { controle?: Controle; fout?: string } = { fout: "AIMM kon de regels niet controleren. Er is niets gewijzigd." };
      try {
        const r = await haal("/api/v1/import/controle", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(vraag), signal: controller.signal });
        const inhoud = await r.json();
        if (r.ok) uit = { controle: inhoud };
        else if (typeof inhoud.detail === "string") uit = { fout: inhoud.detail };
      } catch { /* de melding staat al klaar */ }
      if (!controller.signal.aborted) zetAntwoord({ bij: vraag, ...uit });
    }, 250);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [vraag, ronde]);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
    kop.current?.focus({ preventScroll: true });
  }, [stap, !transacties]);

  const controle = vraag && antwoord?.controle, actueel = !!vraag && antwoord?.bij === vraag && !antwoord.oud;
  // Wat over een bestand is gelezen, geldt voor deze inhoud op deze rekening, ook als er intussen een ander bestand bij kwam of wegging.
  const gelezen = bestanden.map(b => vraag && antwoord?.controle && JSON.stringify(antwoord.bij.rekening) === JSON.stringify(vraag.rekening)
    ? antwoord.controle.bestanden[antwoord.bij.bestanden.findIndex(x => x.naam === b.naam && x.inhoud === b.inhoud)] : undefined);
  const fout = actueel ? antwoord?.fout : undefined;
  const voorstel = controle?.voorstel ?? undefined;
  useEffect(() => { zoekNieuw(voorstel); }, [voorstel]);

  const rekeningnaam = rekening === "nieuw" ? nieuweNaam : rekeningen?.find(r => String(r.id) === rekening)?.naam;
  const verder = actueel && !!voorstel && (voorstel.regels.length > 0 || voorstel.controles.length > 0 || voorstel.wijzigt);
  const gegeven = akkoord.bij === controle?.kenmerk ? akkoord.soorten : [];
  const besluit = (soort: string, aan: boolean) => zetAkkoord({ bij: controle?.kenmerk, soorten: aan ? [...gegeven, soort] : gegeven.filter(s => s !== soort) });

  /** De bevestiging per bestand en de keuzes per regel horen bij één rekening. */
  function wisselRekening(naar: string, nieuw = "") {
    zetRekening(naar);
    zetNaam(nieuw);
    zetBestanden(rij => rij.map(b => ({ ...b, bevestigd: false })));
    zetKeuzes(k => ({ ...k, regels: {}, begin: {} }));
  }
  async function voegToe(lijst: File[]) {
    if (!lijst.length) return;
    const { nieuw, melding } = await leesBestanden(bestanden, lijst);
    meld(melding);
    zetBestanden(rij => [...rij, ...nieuw.map(b => ({ ...b, bevestigd: false }))]);
  }
  function haalWeg(nr: number) {
    zetBestanden(rij => rij.filter((_, i) => i !== nr));
    zetKeuzes(k => ({ ...k, regels: zonderBestand(k.regels, nr) }));
  }
  async function bevestig() {
    if (!actueel || !voorstel || !vraag) return;
    zetBezig(true);
    meld(undefined);
    let r: Response | undefined, inhoud;
    try {
      r = await haal("/api/v1/import", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...vraag, kenmerk: controle!.kenmerk, akkoord: gegeven }) });
      inhoud = await r.json();
    } catch { /* zonder bruikbaar antwoord blijft `inhoud` leeg */ }
    zetBezig(false);
    if (r?.ok && inhoud) return klaar({
      tekst: `${BROKER} · ${inhoud.rekening.naam} · ${aandelenTekst(voorstel)}, stand op ${korteDag(voorstel.peildatum)}.${voorstel.status.soort === "klaar" ? "" : ` ${voorstel.status.tekst}`}`,
      vorige: { rekening: inhoud.rekening.id, bestanden, peildatum },
    });
    if (r?.status === 409) meld({ soort: "info", kop: "Er is intussen iets gewijzigd.", tekst: "Er is niets opgeslagen. Hieronder staat het nieuwe voorstel; bekijk het voordat je bevestigt." });
    else if (r && r.status < 500) meld({ soort: "fout", kop: "Niet opgeslagen.", tekst: typeof inhoud?.detail === "string" ? inhoud.detail : "Controleer je keuzes en probeer het opnieuw." });
    else meld({ soort: "fout", kop: "AIMM gaf geen antwoord.", tekst: "Hieronder staat wat er volgens je boekingen van nu nog over te nemen is. Een import is helemaal opgeslagen of helemaal niet." });
    zetRonde(n => n + 1);
    zetAntwoord(vorig => vorig && { ...vorig, oud: true });
  }

  const namen = ["Bestanden", "Controleren", "Bevestigen"];
  const onder = stap === 1 || !voorstel ? "Mijn aandelen" : `${BROKER} · ${rekeningnaam} · Peildatum ${korteDag(voorstel.peildatum)}`;
  let inhoud: ReactNode;
  if (laadfout) inhoud = <Melding soort="fout" kop="Je rekeningen zijn niet geladen." knop={<button type="button" onClick={leesRekeningen}>Opnieuw proberen</button>}>Er is niets gewijzigd.</Melding>;
  else if (!rekeningen) inhoud = <p role="status" className="muted">Rekeningen laden…</p>;
  else if (stap === 1 || !voorstel && !fout && actueel) inhoud = <Bestanden {...{ BROKER, kiesBroker, rekeningen, rekening, naam, rekeningnaam, bestanden, gelezen, controle, actueel, peildatum, zetPeildatum, wisselRekening, voegToe, haalWeg }}
    wijzig={(nr, deel) => zetBestanden(rij => rij.map((b, i) => i === nr ? { ...b, ...deel } : b))}/>;
  else if (!voorstel) inhoud = fout ? null : <p role="status" className="muted">Regels controleren…</p>;
  else {
    const delen = { BROKER, ...kies, voorstel, actueel, rekening: rekeningnaam! };
    const bijAandelen = { ...delen, open: (key?: string) => zetTransacties({ key }) };
    inhoud = transacties ? <Transacties {...delen} begin={transacties.key} herzien={herzien} terug={() => zetTransacties(undefined)}/>
      : stap === 2 ? <div className={styles.een}><Aandelen {...bijAandelen}/></div> : <Bevestigen {...bijAandelen} {...{ gegeven, besluit, bezig }}/>;
  }
  const bijBestanden = stap === 1 || !voorstel;

  return <section className={styles.import} aria-busy={!!vraag && !actueel}>
    <div className={styles.kop}>
      <div><h1 ref={kop} tabIndex={-1}>CSV importeren</h1><p className="muted">{onder}</p></div>
      <ol className={styles.stappen} aria-label="Voortgang">{namen.map((n, i) => <li key={n} aria-current={i + 1 === stap ? "step" : undefined} className={i + 1 < stap ? styles.af : undefined}>
        <i aria-hidden="true">{i + 1 < stap ? "✓" : i + 1}</i>{n}{i + 1 < stap && <span className="visually-hidden"> gedaan</span>}</li>)}</ol>
    </div>
    {melding && <Melding soort={melding.soort} kop={melding.kop}>{melding.tekst}</Melding>}
    {fout && <Melding soort="fout" kop="Controleren lukt niet." knop={<button type="button" onClick={() => { zetAntwoord(undefined); zetRonde(n => n + 1); }}>Opnieuw proberen</button>}>{fout}</Melding>}
    {inhoud}
    {rekeningen && <div className={`card ${styles.balk}`}>
      {bijBestanden ? <button type="button" onClick={sluit}>Annuleren</button>
        : <button type="button" disabled={bezig} onClick={() => transacties ? zetTransacties(undefined) : naarStap(stap === 3 ? 2 : 1)}><span aria-hidden="true">‹</span> {transacties ? "Aandelen" : namen[stap - 2]}</button>}
      <p role="status">{vraag && !actueel ? <strong>Controleren…</strong> : bijBestanden ? <strong>{bestanden.length || !voorstel?.aantallen.controleren ? aantalVan(bestanden.length, "bestand", "bestanden") : aantalVan(voorstel.aantallen.controleren, "open regel van eerder", "open regels van eerder")}</strong>
        : <strong>{aandelenTekst(voorstel)}</strong>}
        <small>{bijBestanden ? "Er wordt nog niets opgeslagen." : voorstel.status.tekst}</small></p>
      {bijBestanden ? <button type="button" className="btn-primary" disabled={!verder} onClick={() => { meld(undefined); naarStap(2); }}>Aandelen controleren <span aria-hidden="true">›</span></button>
        : stap === 2 ? <button type="button" className="btn-primary" disabled={!verder} onClick={() => { meld(undefined); naarStap(3); }}>Voorstel bekijken <span aria-hidden="true">›</span></button>
        : voorstel.wijzigt ? <button type="button" className="btn-primary" disabled={bezig || !actueel || zoekt > 0 || voorstel.akkoord.some(a => !gegeven.includes(a.soort))} onClick={bevestig}>{bezig ? "Opslaan…" : zoekt ? "Kandidaten zoeken…" : "Import bevestigen"}</button>
        : <button type="button" className="btn-primary" onClick={sluit}>Mijn aandelen</button>}
    </div>}
    {!bijBestanden && <p className={styles.annuleer}><button type="button" className={styles.link} disabled={bezig} onClick={sluit}>Import annuleren</button></p>}
  </section>;
}

export function Let({ soort = "let", children }: { soort?: "let" | "info" | "goed" | "fout"; children: ReactNode }) {
  return <div className={`${styles.let} ${styles[soort]}`}><i aria-hidden="true">{soort === "goed" ? "✓" : soort === "info" ? "i" : "!"}</i><div>{children}</div></div>;
}
/** Wat bevestigen op één rekening opslaat. */
export const Opslaguitleg = ({ kop, voorstel }: { kop?: string; voorstel: Voorstel }) => <Let soort="info">{kop && <b>{kop}</b>}
  {voorstel.opslag.length ? voorstel.opslag.map(t => <div key={t}>{t}</div>) : <div>Hier verandert niets.</div>}</Let>;
const Paar = ({ kop, children }: { kop: ReactNode; children: ReactNode }) => <div className={styles.paar}><span>{kop}</span><b>{children}</b></div>;
const Statusmerk = ({ status }: { status: Status }) => <span className={`${styles.merk} ${styles[status]}`}><i aria-hidden="true">{TEKEN[status]}</i>{STATUS[status]}</span>;

const DOELEN = [["begin", "Beginstand"], ["controle", "Eindstand controleren"]] as const;

function Bestanden({ BROKER, kiesBroker, rekeningen, rekening, naam, rekeningnaam, bestanden, gelezen, controle, actueel, peildatum, zetPeildatum, wisselRekening, voegToe, haalWeg, wijzig }: {
  BROKER: Broker; kiesBroker: (b: Broker) => void;  rekeningen: Posities["rekeningen"]; rekening: string; naam: string; rekeningnaam?: string; bestanden: Bestand[]; gelezen: (Controle["bestanden"][number] | undefined)[]; controle?: Controle; actueel: boolean;
  peildatum: string; zetPeildatum: (d: string) => void; wisselRekening: (naar: string, naam?: string) => void; voegToe: (l: File[]) => void; haalWeg: (nr: number) => void; wijzig: (nr: number, deel: Partial<Bestand>) => void;
}) {
  const kiezer = useRef<HTMLInputElement>(null);
  const voorstel = actueel ? controle?.voorstel : undefined;
  return <div className={`${styles.kolommen} ${styles.eerst}`}>
    <section className={`card ${styles.vak}`}>
      <h2>Broker en rekening</h2>
      <div className={styles.brokers} role="group" aria-label="Broker">
        {(Object.keys(BROKERS) as Broker[]).map(b => <button key={b} type="button" aria-pressed={b === BROKER} className={b === BROKER ? "btn-primary" : undefined} onClick={() => b !== BROKER && kiesBroker(b)}>{b}</button>)}
      </div>
      <label>Rekening<select value={rekening} onChange={e => wisselRekening(e.target.value)}>
        {!rekening && <option value="">Kies een rekening</option>}
        {rekeningen.map(r => <option key={r.id} value={r.id}>{r.broker} · {r.naam}</option>)}
        <option value="nieuw">Nieuwe rekening…</option>
      </select></label>
      {rekening === "nieuw" && <label>Eigen naam<input value={naam} maxLength={40} placeholder="Bijvoorbeeld Privé" autoComplete="off" onChange={e => wisselRekening("nieuw", e.target.value)}/></label>}
      <label>Peildatum van het voorstel<input type="date" value={peildatum || voorstel?.peildatum || ""} onChange={e => zetPeildatum(e.target.value)}/></label>
      <p className="muted">Kies de einddatum van je export. Een portefeuilleoverzicht dat je als controle kiest, houdt zijn eigen dag. Je ziet ook wat er nu in je hele portefeuille verandert.</p>
    </section>
    <section className={`card ${styles.vak}`}>
      <div className={styles.tussen}><h2>CSV-bestanden</h2><button type="button" onClick={() => kiezer.current?.click()}>Bestanden kiezen</button>
        <input ref={kiezer} type="file" hidden multiple accept=".csv,text/csv" aria-label="CSV-bestanden" onChange={e => { voegToe([...e.target.files ?? []]); e.target.value = ""; }}/></div>
      <p>{BROKERS[BROKER].bestanden}</p>
      {!!bestanden.length && !rekeningnaam && <Let soort="info">{rekening === "nieuw" ? "Geef de rekening een naam" : "Kies eerst de rekening"}. Daarna controleert AIMM je bestanden.</Let>}
      {bestanden.map((b, nr) => {
        const wat = gelezen[nr];
        return <div key={nr} className={styles.bestand}>
          <div>
            <b>{b.naam}</b>
            {!wat ? rekeningnaam && <small>Bestand lezen…</small> : wat.fout ? <div role="alert"><Let soort="fout">{wat.fout}</Let></div> : <>
              <small>{wat.overzicht} · {aantalVan(wat.regels, "regel", "regels")}</small>
              {wat.stand ? <small>{wat.stand.datum ? `Stand aan het einde van ${korteDag(wat.stand.datum)}` : "De dag van deze stand ontbreekt nog."}</small> : <small>{wat.van && wat.tot ? wat.van === wat.tot ? `Boekingen van ${korteDag(wat.van)}` : `Boekingen van ${korteDag(wat.van)} tot en met ${korteDag(wat.tot)}` : wat.regels ? "Geen datums gevonden" : "Dit bestand bevat geen boekingen"}</small>}
              {wat.herhaalt && <Let soort="info">Dezelfde boekingen staan ook in {wat.herhaalt}. Ze tellen eenmaal.</Let>}
              {wat.elders.map(e => <Let key={e.rekening}>Op {BROKER} · {e.rekening} {e.aantal === 1 ? "staat al 1" : `staan al ${e.aantal}`} van de {aantalVan(wat.regels, "regel", "regels")} uit dit bestand. Kies zelf welke rekening klopt.</Let>)}
              {wat.bevestigen ? <label className={styles.vink}><input type="checkbox" checked={b.bevestigd} onChange={e => wijzig(nr, { bevestigd: e.target.checked })}/>Hoort bij {BROKER} · {rekeningnaam}</label>
                : <small>Rekening {BROKER} · {rekeningnaam} is eerder bevestigd.</small>}
              {wat.stand && <div className={styles.knoppen} role="group" aria-label={`Doel van ${b.naam}`}>{DOELEN.map(([doel, tekst]) => <label key={doel} className={styles.vink}>
                <input type="radio" name={`doel ${nr}`} checked={b.doel === doel} onChange={() => wijzig(nr, { doel })}/>{tekst}</label>)}</div>}
              {wat.stand && !wat.stand.in_bestand && <div className={styles.periode}>
                <label>Stand aan het einde van<input type="date" value={b.standdag ?? ""} onChange={e => wijzig(nr, { standdag: e.target.value || undefined })}/></label></div>}
              {BROKERS[BROKER].periode && !wat.stand && <div className={styles.periode}>
                <label>Export van<input type="date" value={b.van ?? ""} onChange={e => wijzig(nr, { van: e.target.value || undefined })}/></label>
                <label>tot en met<input type="date" value={b.tot ?? ""} onChange={e => wijzig(nr, { tot: e.target.value || undefined })}/></label></div>}
            </>}
          </div>
          <button type="button" className={styles.kruis} aria-label={`${b.naam} weghalen`} onClick={() => haalWeg(nr)}>×</button>
        </div>;
      })}
      {actueel && controle?.tegenspraak.map(t => <div key={t} role="alert"><Let soort="fout">{t} Kies een andere rekening of haal het bestand weg.</Let></div>)}
      {actueel && controle?.standvragen.map(t => <div key={t} role="alert"><Let>{t}</Let></div>)}
      {!!bestanden.length && gelezen.some(w => w && !w.fout && w.bevestigen) && <Let soort="info">Bevestig per bestand bij welke rekening het hoort.</Let>}
      {!!bestanden.length && voorstel?.let_op.map(t => <Let key={t}>{t}</Let>)}
      {voorstel?.dekking.map(t => <Let key={t}>{t}</Let>)}
      {!!bestanden.length && voorstel?.dekking_onbekend && <Let soort="info">{voorstel.dekking_onbekend}{BROKERS[BROKER].periode && gelezen.some(w => w && !w.fout && !w.stand) && " Vul per export de periode in die je bij ING koos."}</Let>}
      {!bestanden.length && !!voorstel?.aantallen.controleren && <Let soort="info">Op deze rekening {voorstel.aantallen.controleren === 1 ? "staat nog 1 regel" : `staan nog ${voorstel.aantallen.controleren} regels`} open. Je kunt verder zonder nieuwe bestanden.</Let>}
    </section>
  </div>;
}

type Kies = {
  keuzes: Keuzes; kiesRegels: (keys: string[], keuze?: Regelkeuze) => void; kiesNotering: (isin: string, o?: Optie) => void; kiesBegin: (isin: string, stand?: Beginstand) => void;
  kiesAandeel: (keys: string[], isin: string) => void; gezochtOp: Record<string, "klaar" | "fout">; zoek: (teksten: string[]) => void; zoekZelf: (product: string, tekst: string) => Promise<boolean>;
};

/** Alle bronregels, op verzoek. */
export function Transacties({ BROKER, voorstel, rekening, actueel, begin, herzien, terug, ...kies }: Kies & { BROKER: Broker; voorstel: Voorstel; rekening: string; actueel: boolean; /** De regel die meteen open gaat. */ begin?: string; /** Het ISIN waarvan de belegger een regel herziet. */ herzien?: string; terug: () => void }) {
  const [filter, zetFilter] = useState<Status | "alle">("alle");
  const [gekozen, kiesRegel] = useState(begin ?? (herzien && voorstel.regels.find(r => r.isin === herzien)?.key));
  const [toon, zetToon] = useState(() => Math.max(PER_KEER, voorstel.regels.findIndex(r => r.key === begin) + 1));
  const [open, zetOpen] = useState(!!begin);
  const smal = useSmal("(max-width: 940px)");
  const passend = voorstel.regels.filter(r => filter === "alle" || r.status === filter), rijen = passend.slice(0, toon);
  // Zonder keuze gaat er geen regel open. Verdween de gekozen regel uit de selectie, dan volgt de eerste open regel.
  const regel = gekozen ? passend.find(r => r.key === gekozen) ?? rijen.find(r => r.status === "controleren") ?? rijen[0] : undefined;
  // Op een telefoon blijft een regel open die door de keuze uit de selectie verdween.
  const inVenster = smal && open ? voorstel.regels.find(r => r.key === gekozen) : undefined;
  function naar(key: string) {
    if (!passend.some(r => r.key === key)) zetFilter("alle");
    zetToon(n => Math.max(n, voorstel.regels.findIndex(r => r.key === key) + 1));
    kiesRegel(key);
  }
  // Na een keuze blijft dezelfde regel in beeld: anders staat er een andere regel onder dezelfde knop.
  const blijf = <A extends unknown[]>(r: Regel, doe: (...a: A) => void) => (...a: A) => { kiesRegel(r.key); doe(...a); };
  const detail = (r: Regel) => <Detail key={r.key} keuzes={kies.keuzes} gezochtOp={kies.gezochtOp} zoek={kies.zoek} zoekZelf={kies.zoekZelf} kiesAandeel={blijf(r, kies.kiesAandeel)} kiesRegels={blijf(r, kies.kiesRegels)} kiesNotering={blijf(r, kies.kiesNotering)} kiesBegin={blijf(r, kies.kiesBegin)} {...{ BROKER, voorstel, rekening, naar, actueel }} r={r}/>;
  return <div className={styles.kolommen}>
    <section className={`card ${styles.regels}`}>
      <div className={`${styles.tussen} ${styles.lijstkop}`}><h2>Transacties</h2><button type="button" onClick={terug}>Terug naar aandelen</button></div>
      <div className={styles.tabs} role="group" aria-label="Filter bronregels">{(["alle", "controleren", "nieuw", "verwerkt", "geld"] as const).map(f => {
        const n = voorstel.aantallen[f === "alle" ? "regels" : f];
        return <button key={f} type="button" aria-pressed={filter === f} onClick={() => { zetFilter(f); zetToon(PER_KEER); kiesRegel(undefined); }}>{f === "alle" ? "Alle regels" : STATUS[f]} <span className={f === "controleren" && n ? styles.controleren : undefined}>{n}</span></button>;
      })}</div>
      {rijen.length ? <>
        <div className={styles.koppen} aria-hidden="true"><span>Datum / bron</span><span>Boeking</span><span>Aantal en bedrag</span><span>Status</span></div>
        <ul>{rijen.map(r => <li key={r.key}><button type="button" className={styles.rij} aria-current={r === regel && !smal} onClick={() => { kiesRegel(r.key); zetOpen(true); }}>
          <span className={styles.datum}>{r.datum ? korteDag(r.datum) : "Zonder datum"}<small>{r.bestand.replace(/\.csv$/i, "")} · {r.vindplaats.replace("regel ", "")}</small></span>
          <span className={styles.wat}><b>{naamVan(r)}</b><small>{r.soort}{r.deel && ` · ${r.deel[0]} van ${r.deel[1]}`}{r.vraag === "aandeel" && " · ISIN ontbreekt"}</small></span>
          <span className={styles.waarde}>{inhoudVan(r)}<small>{kostenVan(r) || [r.tijd, r.beurs].filter(Boolean).join(" · ")}</small></span>
          <Statusmerk status={r.status}/><span aria-hidden="true" className={styles.pijl}>›</span>
        </button></li>)}</ul>
        {passend.length > toon && <p className={styles.meer}><button type="button" onClick={() => zetToon(toon + PER_KEER)}>Meer regels tonen</button> <span className="muted">{toon} van {passend.length}</span></p>}
      </> : <p className={styles.leeg}>Geen regels in deze selectie.</p>}
    </section>
    {smal ? inVenster && <Paneel sluit={() => zetOpen(false)}>{detail(inVenster)}</Paneel> : <aside className={`card ${styles.vak} ${styles.zij}`} aria-label="Gekozen regel">{regel ? detail(regel) : <p className="muted">Kies een regel voor herkomst, vergelijking en keuzes.</p>}</aside>}
  </div>;
}

function Paneel({ sluit, children }: { sluit: () => void; children: ReactNode }) {
  const venster = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const v = venster.current!;
    v.showModal();
    return () => v.close();
  }, []);
  const dicht = () => { venster.current?.close(); sluit(); };
  return <dialog ref={venster} className={styles.venster} aria-label="Gekozen regel" onCancel={e => { e.preventDefault(); dicht(); }}>
    {children}
    <button type="button" onClick={dicht}>Sluiten</button>
  </dialog>;
}

const GEVOLG = { nieuw: "nieuwe boeking", gekoppeld: "aan eigen invoer gekoppeld", blijft: "je boeking blijft staan", verhuist: "verhuist naar het gekozen aandeel" };
const ACTIE: Record<Regel["acties"][number], string> = {
  koppel: "Aan eigen invoer koppelen", apart: "Als aparte boeking opnemen", los: "Keuze ongedaan maken", terug: "Keuze ongedaan maken", opnieuw: "Opnieuw opnemen", gewijzigd: "Dezelfde boeking, nu gewijzigd", andere: "Een andere boeking", dividend: "Als dividend opnemen",
};

function Detail({ BROKER, r, voorstel, rekening, keuzes, kiesRegels, kiesNotering, kiesBegin, kiesAandeel, gezochtOp, zoek, zoekZelf, naar, actueel }: Kies & { BROKER: Broker; r: Regel; voorstel: Voorstel; rekening: string; naar: (key: string) => void; actueel: boolean }) {
  const hier = `${BROKER} · ${rekening}`, mutatie = r.kandidaten.some(k => k.soort === "splitsing" || k.soort === "overboeking");
  const [herzie, zetHerzie] = useState(false);
  const positie = r.status !== "controleren" ? voorstel.posities.find(p => p.isin === r.isin) : undefined;
  const notering = keuzes.noteringen.find(n => n.notering.isin === r.isin)?.notering;
  const open = voorstel.regels.filter(x => x.status === "controleren" && !x.wacht_op), volgende = open[(open.findIndex(x => x.key === r.key) + 1) % open.length];
  const post = r.kandidaten[0]?.post ?? 0, kosten = post ? r.kosten[post - 1] : undefined;
  // Elke vraag heeft een eigen antwoord: de andere antwoorden op deze regel blijven staan.
  const doe = (actie: Regel["acties"][number], boeking?: number) => {
    // Een antwoord over eigen invoer hoort bij het aandeel waarover de vraag ging; een ander aandeel vraagt een nieuw antwoord.
    const eerder = keuzes.regels[r.key], nu: Regelkeuze | undefined = eerder && (eerder.voor === undefined || eerder.voor === r.voor) ? eerder : eerder && { isin: eerder.isin, versie: eerder.versie, aard: eerder.aard };
    // Het gekozen aandeel blijft staan zolang er nog een ander antwoord terug te nemen is.
    const { isin, ...rest } = nu ?? {};
    if (actie === "terug") kiesRegels([r.key], isin && Object.keys(rest).length ? { isin } : undefined);
    else if (actie === "dividend") kiesRegels([r.key], { ...nu, aard: actie });
    else if (actie === "gewijzigd" || actie === "andere") kiesRegels([r.key], { ...nu, versie: actie });
    else if (post) kiesRegels([r.key], { ...nu, voor: r.voor, kosten: { ...nu?.kosten, [post]: boeking ?? 0 } });
    else kiesRegels(actie === "koppel" || actie === "los" ? [r.key, ...r.samen] : [r.key], { ...nu, voor: r.voor, soort: actie, boeking });
  };
  return <>
    <div><div className={styles.tussen}><h2>{naamVan(r)}</h2><Statusmerk status={r.status}/></div>
      <small>{r.bestand} · {r.vindplaats}{r.datum && ` · ${korteDag(r.datum)}`}{r.eerder && " · van een eerdere import"}</small></div>
    {r.kandidaten.map(k => <div key={k.id} className={styles.vergelijk}>
      <div><small>{BROKER} · {r.vindplaats}</small><b>{kosten?.naam ?? r.soort}</b><div>{kosten ? geldTekst(kosten.bedrag, kosten.valuta) : inhoudVan(r)}</div><small>{r.datum && korteDag(r.datum)}{r.tijd && ` · ${r.tijd}`}</small></div>
      <div><small>Handmatig</small><b>{SOORTNAAM[k.soort]}</b><div>{[k.aantal && (k.soort === "splitsing" ? k.aantal : k.bedrag ? k.aantal : `${k.aantal} st.`), k.bedrag && k.valuta && geldTekst(k.bedrag, k.valuta)].filter(Boolean).join(" × ")}</div><small>{korteDag(k.datum)}</small></div>
      {k.past && r.acties.includes("koppel") && <button type="button" className="btn-primary" disabled={!actueel} onClick={() => doe("koppel", k.id)}>{mutatie ? `Aan deze ${k.soort} koppelen` : kosten ? "Aan deze kosten koppelen" : ACTIE.koppel}</button>}
    </div>)}
    {r.vraag === "aandeel" && r.product && <Aandeelkeuze {...{ r, voorstel, gezochtOp, zoek, zoekZelf, kiesAandeel, actueel }}/>}
    {r.reden && !(r.vraag === "aandeel" && r.product) && <Let soort={r.status === "controleren" ? "let" : "info"}>{r.reden}</Let>}
    {r.deel && !post && r.kandidaten.length > 0 && <small>De export bevat {r.deel[1]} gelijke uitvoeringen. Koppel alleen wat bij je eigen boeking hoort.</small>}
    {r.wissel && <div className={styles.vergelijk}>{(["van", "naar"] as const).map(kant => <div key={kant}><small>{kant === "van" ? "Afgeboekt" : "Bijgeboekt"}</small>
      <b>{r.wissel![kant]?.isin ?? "ISIN onbekend"}</b><div>{r.wissel![kant]?.aantal ? `${r.wissel![kant]!.aantal} st.` : "Aantal onbekend"}</div><small>{r.wissel![kant]?.plek ?? "Vindplaats onbekend"}</small></div>)}</div>}
    {r.wissel?.bron && <a href={r.wissel.bron} target="_blank" rel="noopener noreferrer">Beursbericht van Eurex openen</a>}
    {r.wacht_op && <button type="button" onClick={() => naar(r.wacht_op!)}>Naar de regel waarop dit wacht</button>}
    {r.vraag === "notering" && r.voor && <Noteringkeuze key={r.voor} isin={r.voor} kies={o => kiesNotering(r.voor!, o)}/>}
    {(r.vraag === "begin" || r.isin && keuzes.begin[r.isin]) && r.isin && <Beginkeuze key={r.isin} {...{ voorstel, keuzes, kiesBegin }} isin={r.isin} hier={hier} dag={r.datum}/>}
    {r.acties.filter(a => a !== "koppel").map(a => <button key={a} type="button" disabled={!actueel} onClick={() => doe(a)}>{post && a === "apart" ? "Kosten apart opnemen" : ACTIE[a]}</button>)}
    {r.groep !== null && r.vraag !== "aandeel" && r.product && !r.acties.includes("koppel") && (herzie ? <Aandeelkeuze {...{ r, voorstel, gezochtOp, zoek, zoekZelf, actueel }} kiesAandeel={(...k) => { zetHerzie(false); kiesAandeel(...k); }}/>
      : <button type="button" className={styles.link} onClick={() => zetHerzie(true)}>Ander aandeel kiezen</button>)}
    {r.let_op && <Let>{r.let_op}</Let>}
    <div className={styles.feiten}>
      <Paar kop={r.soort}>{inhoudVan(r)}</Paar>
      {r.kosten.map(k => <Paar key={k.naam} kop={k.naam}>{geldTekst(k.bedrag, k.valuta)}</Paar>)}
      {r.geld.map(g => <Paar key={g.naam} kop={`${g.naam} in de export`}>{geldTekst(g.bedrag, g.valuta)}</Paar>)}
      {r.afrekening && <Paar kop="Afrekening">{geldTekst(r.afrekening.bedrag, r.afrekening.valuta)}</Paar>}
      {r.groep !== null && r.product && r.aandeel && <Paar kop="Naam in de export">{r.product}</Paar>}
      {(r.isin || r.isin_bron) && <Paar kop="ISIN in de export">{r.isin_bron ?? "Niet genoemd"}</Paar>}
      {r.isin_toen && r.isin_toen !== r.isin_bron && <Paar kop={`Gekoppeld ISIN${r.datum ? ` op ${korteDag(r.datum)}` : ""}`}>{r.isin_toen}</Paar>}
      {r.isin && r.isin !== r.isin_toen && <Paar kop="ISIN na de wissel">{r.isin}</Paar>}
      {r.beurs && <Paar kop="Beurs in de export">{r.beurs}</Paar>}
      {r.tijd && <Paar kop="Tijd">{r.tijd}</Paar>}
      {r.valutadatum && <Paar kop="Valutadatum">{korteDag(r.valutadatum)}</Paar>}
      {r.omschrijving && <Paar kop="Omschrijving">{r.omschrijving}</Paar>}
      <Paar kop="Overzicht">{r.overzicht}</Paar><Paar kop="Rekening">{hier}</Paar>
      {r.gevolgen.map(({ post, gevolg }) => <Paar key={`gevolg ${post}`} kop={`Bij import · ${r.kosten[post - 1]?.naam ?? r.soort}`}>{GEVOLG[gevolg]}</Paar>)}
    </div>
    {notering && <Paar kop="Gekozen notering"><button type="button" className={styles.link} onClick={() => kiesNotering(notering.isin)}>{notering.ticker}.{notering.beurs} wijzigen</button></Paar>}
    {positie && <div className={styles.effect}><b>Effect van het hele voorstel</b>
      <Paar kop={`${BROKER} · ${korteDag(voorstel.peildatum)}`}><Verschil was={positie.rekening.was} wordt={positie.rekening.wordt}/></Paar>
      <Paar kop="Samen nu"><Verschil was={positie.samen.was.totaal} wordt={positie.samen.wordt.totaal}/></Paar></div>}
    {volgende && volgende.key !== r.key && <button type="button" className={styles.link} onClick={() => naar(volgende.key)}>{r.status === "controleren" ? "Later controleren, naar de volgende open regel" : "Naar de volgende open regel"}</button>}
  </>;
}

const Verschil = ({ was, wordt }: { was: Aantal | null; wordt: Aantal | null }) => <span className={styles.verschil}><span>{was ? aantalTekst(was) : "onbekend"}</span> <span aria-hidden="true">→</span><span className="visually-hidden">wordt</span> <b>{wordt ? `${aantalTekst(wordt)} st.` : "Onbekend"}</b></span>;

const KANDIDATEN = 6;

/** Welk aandeel een regel zonder ISIN bedoelt. Alleen de belegger beslist; een eerdere keuze staat klaar als voorstel. */
function Aandeelkeuze({ r, voorstel, gezochtOp, zoek, zoekZelf, kiesAandeel, actueel }: Pick<Kies, "gezochtOp" | "zoek" | "zoekZelf" | "kiesAandeel"> & { r: Regel; voorstel: Voorstel; actueel: boolean }) {
  const product = r.product!, { aandelen: alle, volledig } = voorstel.zoeken[product] ?? { aandelen: [], volledig: false }, stand = gezochtOp[product], id = useId();
  const [keuze, zetKeuze] = useState(r.voorstel ?? undefined);
  const [alles, zetAlles] = useState(false);
  const [mee, zetMee] = useState<string[]>([]);
  const [tekst, zetTekst] = useState("");
  const [zelf, zetZelf] = useState<{ bezig?: boolean; melding?: string }>({});
  useEffect(() => { if (!stand && !volledig) zoek([product]); }, []);
  // Het voorstel staat vooraan, zodat het nooit achter “meer” verdwijnt.
  const aandelen = alle.filter(a => a.isin !== r.isin).sort((a, b) => Number(b.isin === r.voorstel) - Number(a.isin === r.voorstel));
  const inBeeld = aandelen.filter((a, i) => alles || i < KANDIDATEN || a.isin === keuze);
  const verwant = voorstel.regels.filter(x => x.key !== r.key && x.groep === r.groep);
  async function zoekVerder() {
    const term = tekst.trim();
    zetZelf({ bezig: true });
    try { zetZelf(await zoekZelf(product, term) ? {} : { melding: `Geen bevestigd aandeel gevonden bij “${term}”. De regel blijft open.` }); } catch { zetZelf({ melding: "Zoeken mislukt. Probeer het opnieuw." }); }
  }
  return <section className={styles.aandeelkeuze} aria-labelledby={id}>
    <b id={id}>Welk aandeel is dit?</b>
    {r.vraag === "aandeel" && r.reden && <Let>{r.reden}</Let>}
    <small>Vergelijk de kandidaten met je aankoopnota. Een aandeel kan op meer beurzen staan; het ISIN is beslissend.</small>
    {inBeeld.map(a => <label key={a.isin} className={styles.kandidaat}><input type="radio" name={id} checked={keuze === a.isin} onChange={() => zetKeuze(a.isin)}/>
      <span><b>{a.naam ?? a.isin}</b><small>{[a.code, a.beurs, a.valuta].filter(Boolean).join(" · ")}</small><small>{a.isin}</small>{a.isin === r.voorstel && <small><strong>Je eerdere keuze bij deze omschrijving</strong></small>}</span></label>)}
    {aandelen.length > inBeeld.length && <button type="button" className={styles.link} onClick={() => zetAlles(true)}>Nog {aandelen.length - inBeeld.length} tonen</button>}
    {!volledig && !stand || !actueel && !aandelen.length ? <p role="status" className="muted">Kandidaten zoeken…</p>
      : stand === "fout" && !volledig ? <Let>Het zoeken naar kandidaten is mislukt. <button type="button" className={styles.link} onClick={() => zoek([product])}>Opnieuw zoeken</button></Let>
      : !aandelen.length ? <small>Bij deze omschrijving is geen kandidaat gevonden. Zoek op de naam van het bedrijf of op het ISIN.</small>
      : !volledig && <small>Er kan een kandidaat ontbreken: niet elke notering is met een ISIN te bevestigen.</small>}
    <form className={styles.zoek} onSubmit={e => { e.preventDefault(); if (tekst.trim()) zoekVerder(); }}>
      <label>Ander aandeel, op ISIN of naam<input value={tekst} autoComplete="off" spellCheck={false} onChange={e => zetTekst(e.target.value)}/></label>
      <button disabled={!tekst.trim() || zelf.bezig}>{zelf.bezig ? "Zoeken…" : "Zoeken"}</button></form>
    {zelf.melding && <Let>{zelf.melding}</Let>}
    {verwant.length > 0 && <fieldset className={styles.verwant}><legend>Ook voor deze regels met dezelfde omschrijving</legend>
      {verwant.length > 1 && <button type="button" className={styles.link} onClick={() => zetMee(mee.length === verwant.length ? [] : verwant.map(x => x.key))}>{mee.length === verwant.length ? "Geen selecteren" : `Alle ${verwant.length} selecteren`}</button>}
      <div>{verwant.map(x => <label key={x.key} className={styles.vink}><input type="checkbox" checked={mee.includes(x.key)} onChange={e => zetMee(m => e.target.checked ? [...m, x.key] : m.filter(k => k !== x.key))}/>
        <span>{x.datum ? korteDag(x.datum) : "Zonder datum"} · {x.soort} · {inhoudVan(x)}<small>{x.bestand}, {x.vindplaats}</small></span></label>)}</div></fieldset>}
    <small>{mee.length ? `Deze keuze geldt voor ${mee.length + 1} regels.` : `Alleen ${r.vindplaats} krijgt deze keuze.`}</small>
    <button type="button" className="btn-primary" disabled={!keuze || !actueel} onClick={() => keuze && kiesAandeel([r.key, ...mee], keuze)}>Keuze toepassen</button>
  </section>;
}

/** De noteringen per ISIN zolang de import openstaat. Een import met veel nieuwe aandelen zoekt er vier tegelijk. */
const noteringenBij = new Map<string, Promise<Groep[]>>();
const wachtrij: (() => void)[] = [];
let bezigMetZoeken = 0;
function zoekNoteringen(isin: string) {
  const bekend = noteringenBij.get(isin);
  if (bekend) return bekend;
  const nieuw = (async () => {
    if (bezigMetZoeken >= 4) await new Promise<void>(klaar => wachtrij.push(klaar));
    else bezigMetZoeken++;
    try {
      const r = await haal(`/api/v1/aandelen/zoeken?${new URLSearchParams({ tekst: isin })}`);
      if (!r.ok) throw new Error();
      return ((await r.json()) as Groep[]).filter(g => g.isin === isin);
    } finally {
      // Wie wacht, neemt de plek over.
      const volgende = wachtrij.shift();
      if (volgende) volgende(); else bezigMetZoeken--;
    }
  })();
  noteringenBij.set(isin, nieuw);
  nieuw.catch(() => { if (noteringenBij.get(isin) === nieuw) noteringenBij.delete(isin); });
  return nieuw;
}

/** Zoek de noteringen bij een ISIN. Zonder bevestigde notering geeft `melding` wat er in de plaats komt. */
function useNoteringen(isin: string) {
  const [stand, zet] = useState<{ groepen?: Groep[]; fout?: boolean }>({});
  const [poging, zetPoging] = useState(0);
  useEffect(() => {
    let weg = false;
    zet({});
    zoekNoteringen(isin).then(groepen => { if (!weg) zet({ groepen }); }, () => { if (!weg) zet({ fout: true }); });
    return () => { weg = true; };
  }, [isin, poging]);
  const kiesbaar = stand.groepen?.flatMap(g => g.opties.filter(o => o.bewijs)) ?? [];
  const melding = stand.fout ? <Melding soort="fout" kop="Zoeken mislukt." knop={<button type="button" onClick={() => zetPoging(n => n + 1)}>Opnieuw proberen</button>}>Er is nog geen notering gekozen.</Melding>
    : !stand.groepen ? <p role="status" className="muted">Noteringen zoeken bij {isin}…</p>
    : !kiesbaar.length ? <Let>Voor {isin} is geen bevestigde notering te kiezen. {stand.groepen[0]?.uitleg} De regels van dit aandeel blijven open.</Let> : undefined;
  return { groepen: stand.groepen ?? [], kiesbaar, melding };
}

/** De notering die de applicatie voorstelt om het aandeel op te volgen. Zij telt pas als de belegger haar gebruikt. */
function Noteringvoorstel({ isin, kies, meer }: { isin: string; kies: (o: Optie) => void; meer: () => void }) {
  const { kiesbaar, melding } = useNoteringen(isin), voorstel = kiesbaar.find(o => o.voorstel);
  if (!voorstel) return melding;
  const { ticker, beurs, valuta } = voorstel.notering;
  return <div className={styles.knoppen}><span>Voorstel om te volgen: <b>{noteringTekst({ code: `${ticker}.${beurs}`, beurs: voorstel.beursnaam, valuta })}</b>
      <small>Je kiest hier de notering om het aandeel te volgen. Zij zegt niet waar je order is uitgevoerd.</small></span>
    <button type="button" className="btn-primary" onClick={() => kies(voorstel)}>Notering gebruiken</button>
    {kiesbaar.length > 1 && <button type="button" className={styles.link} onClick={meer}>Andere notering kiezen</button>}</div>;
}

/** Een bevestigde notering voor een ISIN dat nog niet in Mijn aandelen staat, via dezelfde zoekfunctie als bij toevoegen. */
function Noteringkeuze({ isin, nu, kies }: { isin: string; /** De notering die al is gekozen. */ nu?: Optie["notering"]; kies: (o: Optie) => void }) {
  const stand = useNoteringen(isin), [zelf, zetKeuze] = useState<Optie>();
  const keuze = zelf ?? stand.kiesbaar.find(o => o.notering.ticker === nu?.ticker && o.notering.beurs === nu.beurs) ?? stand.kiesbaar.find(o => o.voorstel);
  if (stand.melding) return stand.melding;
  return <div className={styles.noteringen}>{stand.groepen.map((g, i) => <Noteringen key={i} groep={g} alles bezig={false} keuze={keuze} kies={zetKeuze}/>)}
    <button type="button" className="btn-primary" disabled={!keuze} onClick={() => keuze && kies(keuze)}>Deze notering gebruiken</button>
    <small>Het aandeel komt pas bij de bevestiging in Mijn aandelen. Het staat dan nog op geen lijst.</small></div>;
}

/** De historie van een aandeel op deze rekening begint bij de eerste regel, of bij een aantal op een peildag. */
function Beginkeuze({ isin, hier, dag, voorstel, keuzes, kiesBegin }: { isin: string; hier: string; dag: string | null; voorstel: Voorstel; keuzes: Keuzes; kiesBegin: Kies["kiesBegin"] }) {
  const id = useId(), nu = keuzes.begin[isin], fout = voorstel.beginfouten[isin];
  const [datum, zetDatum] = useState(nu?.datum ?? "");
  const [aantal, zetAantal] = useState(nu ? naarVeld(nu.aantal) : "");
  const gelezen = uitVeld(aantal);
  return <form className={styles.begin} onSubmit={e => { e.preventDefault(); if (datum && gelezen) kiesBegin(isin, { datum, aantal: gelezen }); }}>
    <b>Beginpositie op {hier}</b>
    <small id={id}>Het aantal aan het einde van een peildag{dag && ", bijvoorbeeld de dag vóór je export begint"}. Regels tot en met die dag komen er niet bovenop.</small>
    <div><label>Peildag<input type="date" value={datum} aria-describedby={id} onChange={e => zetDatum(e.target.value)} required/></label>
      <label>Aantal stuks<input value={aantal} inputMode="decimal" autoComplete="off" onChange={e => zetAantal(e.target.value)} required/></label></div>
    {aantal && gelezen === undefined && <Let>Vul het aantal in met een komma voor decimalen.</Let>}
    {nu && fout && <Let soort="fout">{fout}</Let>}
    {nu && !fout && <Let soort="goed">Beginpositie van {getal(nu.aantal)} st. op {korteDag(nu.datum)} staat in het voorstel.</Let>}
    <div><button disabled={!datum || !gelezen}>{nu ? "Beginpositie aanpassen" : "Beginpositie opnemen"}</button>
      {nu && <button type="button" className={styles.link} onClick={() => { kiesBegin(isin); zetDatum(""); zetAantal(""); }}>Weghalen</button>}</div>
  </form>;
}

/** De rekening en de peildatum met per aandeel de eindstand, wat nog te controleren is en wat de exports niet dekken. Gelijk in Controleren en Bevestigen. */
export function Aandelen({ BROKER, voorstel, rekening, open, bijwerken = false, ...kies }: Kies & { /** Alleen wat nieuw of gewijzigd is of om aandacht vraagt staat open. */ bijwerken?: boolean; BROKER: Broker; voorstel: Voorstel; rekening: string; actueel: boolean; open: (key?: string) => void }) {
  const dag = korteDag(voorstel.peildatum), later = voorstel.aandelen.filter(a => a.later), controles = voorstel.controles;
  const rustig = bijwerken ? voorstel.aandelen.filter(a => !a.bij_te_werken) : controles.length ? voorstel.aandelen.filter(a => !a.aandacht) : [];
  const gewaarschuwd = rustig.filter(a => a.waarschuwingen.length).length;
  const rij = (a: Eindstand) => <Aandeelrij key={a.isin ?? `naam ${a.naam}`} {...{ BROKER, voorstel, rekening, open, bijwerken, a }} {...kies}/>;
  return <div>
    {controles.map(c => <Dagcontrole key={c.dag} {...{ BROKER, c, open }} kop={bijwerken ? `${BROKER} · ${rekening} · eindstand` : "Eindstand"}/>)}
    {bijwerken && !controles.length && <Let><b>De eindstand is niet getoetst.</b> Er is geen portefeuilleoverzicht van {BROKER} gekozen.</Let>}
    {(bijwerken || !controles.length || voorstel.aandelen.length > 0 || voorstel.mogelijk.length > 0) && <section className={`card ${styles.regels}`}>
      <div className={styles.vak}><div className={styles.tussen}><h2>Aandelen op {BROKER} · {rekening}</h2><button type="button" onClick={() => open()}>Transacties tonen</button></div>
        <p className="muted">Eindstand op {dag}, volgens dit voorstel. {!bijwerken && !controles.length && `Vergelijk haar met het portefeuilleoverzicht van ${BROKER}.`}</p></div>
      {bijwerken && rustig.length === voorstel.aandelen.length && <p className={styles.leeg}>Geen wijzigingen, open vragen of nieuwe waarschuwingen bij een aandeel.</p>}
      {voorstel.aandelen.length ? <>{rustig.length < voorstel.aandelen.length && <ul>{voorstel.aandelen.filter(a => !rustig.includes(a)).map(rij)}</ul>}
        {rustig.length > 0 && <details className={styles.meerstanden}><summary>{aantalVan(rustig.length, "aandeel", "aandelen")} {bijwerken ? "zonder wijziging of open vraag" : "zonder verschil of open vraag"}{gewaarschuwd > 0 && `, ${gewaarschuwd} met een eerdere waarschuwing`}</summary><ul>{rustig.map(rij)}</ul></details>}</>
        : !bijwerken && <p className={styles.leeg}>In deze selectie staat geen aandeel.</p>}
      {voorstel.mogelijk.length > 0 && <p className={styles.voetnoot}>Ook onzeker op deze rekening, tot je bij elke regel een aandeel kiest: {voorstel.mogelijk.map(k => `${k.naam ?? k.isin}${k.code ? ` (${k.code})` : ""}`).join(", ")}.</p>}
      {later.length > 0 && <p className={styles.voetnoot}>Van {later.map(a => a.naam).join(", ")} zijn er ook boekingen na {dag}. Die tellen niet mee in deze eindstand.</p>}
    </section>}
    {voorstel.punten.length > 0 && <section className={`card ${styles.vak}`}><h2>Nog te controleren, zonder aandeel</h2><Punten punten={voorstel.punten} open={open}/></section>}
    {voorstel.waarschuwingen.length > 0 && <section className={`card ${styles.vak}`}><h2>Waarschuwingen zonder aandeel</h2><Punten punten={voorstel.waarschuwingen} open={open}/></section>}
    {(voorstel.dekking.length > 0 || voorstel.let_op.length > 0 || !bijwerken && voorstel.perioden.length > 0 || voorstel.dekking_onbekend) && <section className={`card ${styles.vak}`}><h2>Dekking van de exports</h2>
      {voorstel.perioden.length > 0 && <div className={styles.feiten}>{voorstel.perioden.map(p => <Paar key={p.naam} kop={`${p.naam} · ${p.overzicht}`}>{korteDag(p.van)} – {korteDag(p.tot)}</Paar>)}</div>}
      {voorstel.dekking_onbekend && <Let>{voorstel.dekking_onbekend}</Let>}
      {[...voorstel.dekking, ...voorstel.let_op].map(t => <Let key={t}>{t}</Let>)}</section>}
  </div>;
}

const VERGELIJKING: Record<Vergelijking["soort"], (broker: Broker) => string> = {
  verschil: () => "Ander aantal", alleen_broker: b => `Alleen bij ${b}`, alleen_aimm: () => "Alleen in AIMM", onbekend: () => "Nog niet te controleren", sluit_aan: () => "Sluit aan",
};

/** De uitkomst van één controledag. Wat afwijkt staat open, wat aansluit alleen op verzoek. */
function Dagcontrole({ BROKER, c, open, kop }: { kop: string; BROKER: Broker; c: Eindcontrole; open: (key: string) => void }) {
  const id = useId();
  const rij = (p: Vergelijking, n: number) => <li key={n} className={styles.aandeel}>
    <div className={styles.aandeelkop}><div><b>{p.naam}</b><small>{p.isin_toen ?? "ISIN niet bekend"}{p.isin_nu && ` · nu ${p.isin_nu}`}</small></div>
      {p.soort !== "sluit_aan" && <b className={`${styles.eindstand} ${styles.onbekend}`}>{VERGELIJKING[p.soort](BROKER)}</b>}</div>
    <dl className={styles.standen}>
      <div><dt>{BROKER}</dt><dd>{p.broker ? stuks(p.broker) : p.in_overzicht === false ? "Niet in overzicht" : "Onbekend"}</dd></div>
      <div><dt>AIMM</dt><dd>{p.aimm ? stuks(p.aimm) : p.soort === "alleen_broker" ? "Niet geboekt" : "Onbekend"}</dd></div>
      {p.verschil && <div><dt>Verschil</dt><dd>{p.verschil.teken.replace("-", MIN)}{aantalTekst(p.verschil)}</dd></div>}</dl>
    {p.tekst && <Let>{p.tekst}{p.key !== null && <> <button type="button" className={styles.link} onClick={() => open(p.key!)}>Details openen</button></>}</Let>}
  </li>;
  return <section className={`card ${styles.regels}`} aria-labelledby={id}>
    <div className={styles.vak}><h2 id={id}>{kop} {korteDag(c.dag)}</h2><Let soort={c.klopt ? "goed" : "let"}>{c.tekst}</Let>
      {c.afwijkingen.some(p => p.verschil) && <small>Verschil is AIMM min {BROKER}.</small>}</div>
    {c.afwijkingen.length > 0 && <ul>{c.afwijkingen.map(rij)}</ul>}
    {c.gelijk.length > 0 && <details className={styles.meerstanden}><summary>Aansluitende posities bekijken ({c.gelijk.length})</summary><ul>{c.gelijk.map(rij)}</ul></details>}
  </section>;
}

/** Wat nog te controleren is, elke reden één keer, met de weg naar de eerste regel waar zij geldt. */
const Punten = ({ punten, open }: { punten: Punt[]; open: (key: string) => void }) => <>{punten.map(({ tekst, key, aantal }) => <Let key={tekst}>{tekst}{aantal > 1 && ` Dit geldt voor ${aantal} regels.`}{key !== null && <> <button type="button" className={styles.link} onClick={() => open(key)}>Details openen</button></>}</Let>)}</>;

const noteringTekst = (n: { code: string | null; beurs: string | null; valuta: string | null }) => [n.code, n.beurs, n.valuta].filter(Boolean).join(" · ");

function Aandeelrij({ BROKER, a, bijwerken, voorstel, rekening, open, keuzes, kiesNotering, kiesBegin, kiesAandeel, gezochtOp, zoek, zoekZelf, actueel }: Kies & { BROKER: Broker; a: Eindstand; bijwerken: boolean; voorstel: Voorstel; rekening: string; actueel: boolean; open: (key: string) => void }) {
  const [wijzigt, zetWijzigt] = useState<"notering" | "begin" | "aandeel">();
  const schakel = (wat: typeof wijzigt) => zetWijzigt(nu => nu === wat ? undefined : wat);
  const { isin } = a, regel = voorstel.regels.find(r => r.key === a.regel), begin = isin ? keuzes.begin[isin] : undefined, beginfout = isin ? voorstel.beginfouten[isin] : undefined;
  const gekozen = keuzes.noteringen.find(n => n.notering.isin === isin), kandidaten = regel?.product ? voorstel.zoeken[regel.product]?.aandelen.length : 0;
  const verleden = voorstel.posities.find(p => p.isin === isin)?.voorgeschiedenis ?? [];
  return <li className={styles.aandeel}>
    <div className={styles.aandeelkop}>
      <div><b>{a.naam}</b>
        {a.notering ? <small>{noteringTekst(a.notering)}{gekozen && <> <button type="button" className={styles.link} aria-expanded={wijzigt === "notering"} onClick={() => schakel("notering")}>Wijzigen<span className="visually-hidden"> van de notering van {a.naam}</span></button></>}</small>
          : isin ? <small>{isin}</small> : <small>Naam in de export, zonder ISIN</small>}</div>
      <div className={styles.eindstand}>{bijwerken && a.gewijzigd ? <Verschil was={a.was} wordt={a.stand}/> : a.stand ? <b>{stuks(a.stand)}</b> : <b className={styles.onbekend}>Stand onbekend</b>}
        {bijwerken && a.stand && !a.gewijzigd && a.nieuw.length > 0 && <small>Aantal stukken ongewijzigd</small>}</div>
    </div>
    {bijwerken && a.nieuw.length > 0 && <div className={styles.feiten}>{a.nieuw.map(n => <Paar key={n.soort + n.valuta} kop={`Nieuw · ${n.keer} × ${SOORTNAAM[n.soort].toLowerCase()}`}>{n.stukken ? stuks(n.stukken) : geldTekst(n.bedrag!, n.valuta)}</Paar>)}</div>}
    {bijwerken && a.wijzigingen.map(t => <Let key={t} soort="info">{t}</Let>)}
    {isin && !a.notering && wijzigt !== "notering" && <Noteringvoorstel isin={isin} kies={o => kiesNotering(isin, o)} meer={() => zetWijzigt("notering")}/>}
    {isin && wijzigt === "notering" && <Noteringkeuze isin={isin} nu={gekozen?.notering} kies={o => { kiesNotering(isin, o); zetWijzigt(undefined); }}/>}
    {regel && <>{wijzigt !== "aandeel" && <Let><b>Welk aandeel is dit?</b> {kandidaten ? `${aantalVan(kandidaten, "kandidaat", "kandidaten")} bij deze naam. ` : !gezochtOp[regel.product!] ? "Kandidaten zoeken… " : ""}Een gelijke naam bewijst geen gelijke klasse.{a.punten[0] && a.punten[0].aantal > 1 && ` Dit geldt voor ${a.punten[0].aantal} regels.`}</Let>}
      <div className={styles.knoppen}><button type="button" aria-expanded={wijzigt === "aandeel"} onClick={() => schakel("aandeel")}>{wijzigt === "aandeel" ? "Keuze sluiten" : "Aandeel kiezen"}</button><button type="button" className={styles.link} onClick={() => open(regel.key)}>Details openen</button></div>
      {wijzigt === "aandeel" && <Aandeelkeuze key={regel.key} r={regel} {...{ voorstel, gezochtOp, zoek, zoekZelf, kiesAandeel, actueel }}/>}</>}
    {a.wissels.map(w => <Let key={w.key} soort={w.status === "wacht_op_notering" ? "let" : "goed"}><b>Administratieve ISIN-wissel op {korteDag(w.datum)}</b>
      <div>Oud {w.van} → nieuw {w.naar}. {w.tekst}</div>
      <div className={styles.knoppen}><a href={w.bron} target="_blank" rel="noopener noreferrer">Beursbericht van Eurex openen</a>
        <button type="button" className={styles.link} onClick={() => open(w.key)}>Bronregels bekijken</button></div></Let>)}
    {a.reden && <Let>{a.reden}</Let>}
    {!regel && <Punten punten={a.punten} open={open}/>}
    {a.beginstand && <Let soort={a.beginstand.soort === "nieuw" ? "info" : "goed"}>{a.beginstand.tekst}</Let>}
    {a.aanname && <Let soort="info">Aanname: vóór {korteDag(a.aanname)}, de eerste boeking in stukken, had je hier geen stukken.</Let>}
    <Punten punten={bijwerken && a.bij_te_werken ? a.nieuwe_waarschuwingen : a.waarschuwingen} open={open}/>
    {bijwerken && a.bij_te_werken && a.eerdere_waarschuwingen.length > 0 && <details><summary>{aantalVan(a.eerdere_waarschuwingen.length, "eerdere waarschuwing", "eerdere waarschuwingen")}</summary><Punten punten={a.eerdere_waarschuwingen} open={open}/></details>}
    {begin && !beginfout && wijzigt !== "begin" && <small>Beginpositie van {getal(begin.aantal)} st. op {korteDag(begin.datum)} is meegeteld.</small>}
    {beginfout && <Let soort="fout">{beginfout}</Let>}
    {verleden.map(v => <Let key={v.datum}>De eerdere regels komen op {korteDag(v.datum)} uit op {v.uitkomst ? aantalTekst(v.uitkomst) : "minder dan nul"} van {aantalTekst(v.begin)} st. {v.tekort} De beginpositie blijft staan{v.sluit_aan && "; vervangen kan daarna bij Transacties"}.</Let>)}
    {isin && a.begin && <>
      <button type="button" className={styles.link} aria-expanded={wijzigt === "begin"} onClick={() => schakel("begin")}>{begin ? "Beginpositie aanpassen" : "Beginpositie opgeven"}<span className="visually-hidden"> voor {a.naam}</span></button>
      {wijzigt === "begin" && <Beginkeuze isin={isin} hier={`${BROKER} · ${rekening}`} dag={a.aanname} {...{ voorstel, keuzes, kiesBegin }}/>}</>}
  </li>;
}

function Bevestigen({ gegeven, besluit, bezig, ...rest }: Parameters<typeof Aandelen>[0] & { gegeven: string[]; besluit: (soort: string, aan: boolean) => void; bezig: boolean }) {
  const { voorstel } = rest, { akkoord } = voorstel;
  return <div className={styles.kolommen}>
    <Aandelen {...rest}/>
    <section className={`card ${styles.vak}`}><h2>Klopt dit?</h2>
      {voorstel.regels.some(r => r.blijft_open) && <Let>Er blijven regels open. Zij tellen nog niet mee. Je ziet ze na de import bij Mijn aandelen terug tot ze zijn opgehelderd.</Let>}
      {voorstel.wijzigt && <Opslaguitleg kop="Dit wordt opgeslagen" voorstel={voorstel}/>}
      {!voorstel.wijzigt ? <Let soort="info">Geen nieuwe gegevens om op te slaan.</Let> : akkoord.length ? akkoord.map(a => <label key={a.soort} className={styles.vink}><input type="checkbox" checked={gegeven.includes(a.soort)} disabled={bezig}
        onChange={e => besluit(a.soort, e.target.checked)}/>{a.tekst}</label>) : <Let soort="goed">Je kunt dit voorstel overnemen.</Let>}
    </section>
  </div>;
}
