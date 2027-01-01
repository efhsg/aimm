import type { Punt, Reeks, Uitkomstcijfer } from "../cijfer";
import type { Feit as Aandeelfeit } from "../prijstabel";
import type { Veld } from "./verschilgrafiek";
import type { Jaargrenzen } from "../cijferkenmerk";

export type Maat = "rendement" | "marge" | "omloop";
export type Feit = {
  begrip: string; naam: string | null; id: string | null; start: string | null; eind: string; valuta: string;
  waarde: string; teken: number | null; referentie: string; publicatie: string | null; bekend_op: string | null;
  link: string | null; link_reden: string | null; lid?: string;
  /** De plaats van een bedrag in een tabel of zin van een XBRL-tekstblok; een deelbedrag kan in de voetnoot staan. */
  tabel?: { regel: string; status: string; gedrukt?: string; voetnoot?: string }
    & ({ kolom: string; eenheid: string; zin?: undefined } | { zin: string });
  regel?: { tabel: string; pad: string };
  /** Waarom AIMM een gemelde post niet gebruikt. */
  reden?: string;
  bewijs?: { ankers: [string, string][]; rekenrelaties: [string, string, string][] };
};
/** De herkomst van één bedrag: feiten uit de jaarcijfers, of een formule met de plaats van haar invoer. */
export type Herkomst = {
  /** Hoe het bedrag is vastgesteld, in de woorden van Analyse. `rechtstreeks`: het staat zo in het verslag. `opbouw`: hoe AIMM het uit
      posten samenstelde, ook als het bedrag zelf openblijft. `merk`: hetzelfde in één woord. `uit_posten`: het woord voor de zin die de posten noemt. */
  status?: string; rechtstreeks?: true; opbouw?: string; merk?: string; uit_posten?: string;
  /** Waar de herkomst in de jaarrij staat, als zij daar al staat. */ pad?: string[];
  /** Uit welk verslag het bedrag komt en welke posten het daarin telt. */ verslag?: { publicatie?: string; referentie?: string }; posten?: { begrip: string; waarde: string }[];
  reden?: string; strategie?: string | null; feiten?: Feit[]; bevestigd?: string[]; uitleg?: string;
  tegenproef?: { uitkomst: string; feiten: Feit[] };
  /** Feiten die het bedrag bevestigen, en posten waarin een niet gemelde betaling kan zitten. */ bevestiging?: Feit[]; mogelijk?: Feit[];
  /** Een voorbehoud bij een gebruikt bedrag, de posten die er al in zitten en de gemelde posten die niet meetellen. */
  voorbehoud?: { tekst: string; posten: string[] }; onderdelen?: Feit[]; niet_gebruikt?: Feit[];
  formule?: string; /** `jaar`: de jaarrij van het pad, als dat niet dezelfde is. `teken`: 1 of -1 als de invoer optelt tot de uitkomst, 0 als het bedrag daarin niet meetelt. */ invoer?: { naam: string; pad: string[]; jaar?: number; teken?: number }[];
  /** De berekening uitgeschreven met haar bedragen, en wie een gegeven leverde. */
  stappen?: string[]; bronnen?: Bron[];
  /** Uit welk verslag de posten komen, en elke post met zijn rol en wat AIMM ermee deed. */
  regels?: string[]; groepen?: { kop?: string; posten: { zinnen: string[]; feiten: (Aandeelfeit & { rol?: string })[] }[] }[];
  /** Wat het verslag meldt, als dat bedrag niet telt. */ gemeld?: Punt;
};
/** Een bron: `naam` en `opgehaald_op` om op te zoeken, `regels` om te lezen. Tussen accenten graves staat een technische naam. */
export type Bron = { naam: string; kop?: string; opgehaald_op?: string; regels: (string | { tekst: string; link?: string; linktekst?: string })[] };
/** Een grens telt nooit als volledig bedrag: `minstens` of `hoogstens`, met de reden. */
export type Grens = { soort: "minstens" | "hoogstens"; bedrag: string; reden: string };
type Grenssoorten = Record<string, Grens["soort"]>;
type Voorbehoud = { jaren: number[]; tekst: string };
type MetHerkomst = { herkomst?: Record<string, Herkomst> };
export type Post = "voor_belasting" | "belasting" | "na_belasting" | "groepswinst" | "verzekeringsresultaat" |
  "verzekeringsopbrengsten" | "resultaat" | "omzet" | "inkomsten";
export type Kaart = {
  basis: string; toelichting: string;
  /** Alleen in een oudere uitkomst: het voorbehoud bij het rendement, over alle boekjaren. */ voorbehoud?: string;
  maten: [Maat, string, string][];
} & ({ titel: string; posten: [Post, string][]; uitleg: string } | {
  teller: string; inkomsten: string;
  resultaat: "resultaat" | "voor_belasting"; baten: "omzet" | "inkomsten";
});
type Balansposten = { activa: string; kortlopend: string };
type Stand = MetHerkomst & {
  leaseverschil?: boolean;
  kwartaal?: MetHerkomst & { datum: string; referentie: string; publicatie: string; bronposten: Record<string, string> };
  segmentactiva?: MetHerkomst & { groep: string; afgestoten: string; voortgezet: string; referentie: string; valuta: string };
  voortgezet?: (MetHerkomst & Balansposten & { referentie: string; afgestoten: Balansposten}) | null;
  opgaven?: Stand[]; bekend_op?: string; valuta?: string;
  datum: string; referentie: string; publicatie?: string;
  vermogen?: string; activa?: string; kortlopend?: string; bronposten: Record<string, string>;
};
type Standen = { begin?: string; eind?: string; gemiddeld?: string;
  /** Per balans de begrippen achter de uitsplitsing en wat de kortlopende verplichtingen omvatten. */
  toelichting?: Partial<Record<"begin" | "eind", { uitsplitsing?: string; kortlopend?: string }>> };
/** De plaats van een gedeeld jaarcijfer in de jaarrij; daar staan ook zijn `jaargrenzen`. */
export type Jaarveld = Post | "kostprijs" | "kostprijs_per_100" | "brutowinst" | "marge" | "rente" | "overig" | "kosten" | "ratio" | `verdeling.${"kostprijs" | "overig" | "verschil"}` | `kapitaal.${Maat | Standveld}` | `kapitaal.omloopbasis.${Standveld}` | `kapitaal.zonder_kas.${"kas_begin" | "kas_eind" | "gemiddeld" | "rendement"}`;
type Standveld = "begin" | "eind" | "gemiddeld";
export type Jaar = Partial<Record<Post, string | null>> & MetHerkomst & {
  kas?: MetHerkomst & {
    winstbron?: { referentie: string; publicatie?: string; start: string; datum: string; valuta: string };
    basis?: string; winstbasis?: string; valuta?: string; start?: string; datum?: string;
    publicatie?: string; referentie?: string; bedragen?: Record<string, string>;
    bronnen?: Record<string, Record<string, string>>; ontbreekt?: Record<string, string>; uitleg?: Record<string, string>;
    /** Posten die al in de operationele kasstroom zitten en daarom als nul meetellen. */
    verwerkt?: string[];
    /** Per post hoe een bedrag is vastgesteld, zoals "afgeleid uit toelichting" en "geschat". */
    markeringen?: Record<string, string[]>;
    /** Hetzelfde voor elk getoond bedrag, ook voor wat na leases en rente overblijft. */ bedragmarkeringen?: Record<string, string[]>;
    kasmaat?: Kasmaat;
    /** Bedragen waarvan alleen een grens vaststaat; die staan niet in `bedragen`. */
    grenzen?: Record<string, Grens>;
  };
  /** Bruto kasinvesteringen min vergelijkbare afschrijvingen. Wat elk punt met zijn reeks deelt, staat bij de periode. */
  herinvestering?: Record<Veld, Punt>;
  /** De stroom van bedrijfsresultaat naar groepswinst, elk bedrag als bijdrage aan de winst: een last is negatief. Samen sluiten ze. */
  winstbrug?: MetHerkomst & { cijfers: Record<Brugveld, Uitkomstcijfer>;
    /** De vaststelling van het jaar met wat eronder hoort, en hoe de bedragen zijn samengesteld. */ zinnen: { kern: [string, string?]; uitleg: string[] } };
  begin?: Stand;
  eind?: Stand;
  omloopbasis?: { begin: Stand; eind: Stand; valuta: string; start: string; datum: string };
  /** Het voorbehoud bij de omzet; het geldt ook voor de marge en de omloop. */
  voorbehoud?: string;
  kapitaal?: Record<Maat, { waarde?: string; reden?: string; voorbehoud?: string; breuk?: Jaar["breuk"] }> & Standen & MetHerkomst & {
    omloopbasis?: Standen & MetHerkomst };
  jaar: number;
  datum?: string;
  valuta?: string;
  kostprijs?: string | null;
  brutowinst?: string | null;
  /** De jaarbedragen die meer kaarten delen, elk in de vorm van het cijfercontract. */ cijfers?: Partial<Record<Jaarveld, Uitkomstcijfer>>;
  /** Kostprijs / netto-omzet × 100, of waarom die openblijft. */
  kostprijs_per_100?: MetHerkomst & { waarde?: string; reden?: string; voorbehoud?: string; breuk?: Jaar["breuk"] };
  marge?: string;
  kostenpercentage?: string;
  rente?: string | null;
  overig?: string | null;
  kosten?: string | null;
  ratio?: string;
  perioden?: Record<string, { start: string; datum: string; valuta: string }>;
  afwijkende_perioden?: Partial<Record<"marge" | "ratio", { start: string; datum: string; valuta: string }>>;
  start?: string;
  publicatie?: string;
  referentie?: string;
  onderbouwing?: { resultaat?: {
    /** Ontbreekt als niet vaststaat hoe het verslag aan het bedrag komt. `opbouw`: AIMM leidde het af. */
    status?: string; opbouw?: string; reden?: string; rol?: string; controle?: string; posten?: Record<string, string>;
    herindeling?: Record<string, string>; van?: string;
    methode?: "omzet_min_lasten_exclusief_rente" | "uitsplitsing";
    berekening?: [string, number][];
    tegenproef?: [string, number][];
    buiten?: string[]; uitgesloten?: string[];
    referentie?: string; publicatie?: string;
  } };
  bronposten?: Record<string, string[]>;
  bronnen?: Record<string, string[]>;
  opgaven?: { referentie: string; publicatie?: string; bronposten: Record<string, string[]> }[];
  breuk?: { van: number; tot: number; uitleg: string };
  verdeling?: { kostprijs: string; overig: string; verschil: string } | null;
  reden?: string;
};
/** De grondslag van één publicatie volgens de taxonomie van haar XBRL-feiten, en waarom zij eventueel niet meetelt. */
export type Publicatiebewijs = {
  verslag: string; referentie: string; ingediend: string; boekjaar?: number | null;
  taxonomieen: string[]; grondslag: string | null; uitgesloten: string | null;
};
export type Kaspost = "leases" | "saldo_rente";
export type Poststand = "bekend" | "ontbreekt" | "verwerkt";
/** Kas na leases en rente: wat ontbreekt, wat niet is in te delen en welke conclusie standhoudt. */
export type Kasmaat = {
  /** Ontbrekende betalingen: het bedrag is vóór deze betalingen. */
  voor: string[]; voor_jaren?: Record<string, number[]>;
  /** Waarom de omvang van mogelijke extra ontvangsten onbekend is. */
  onzeker: string[];
  /** Wat voor een post geldt, geldt ook voor het saldo, de verhouding en het oordeel die erop rusten. */
  markeringen?: string[];
  in_operationeel: string[];
  /** Per post: bekend, ontbrekend of al operationeel verwerkt; over een periode met de jaren per stand. */
  posten?: Partial<Record<Kaspost, Poststand | "deels">>;
  posten_jaren?: Partial<Record<Kaspost, Partial<Record<Poststand, number[]>>>>;
  /** Niet in te delen ontvangsten: buiten de som, wel in de toets van de conclusie. */
  ontvangsten?: string;
  conclusie?: "minder" | "meer" | "gelijk" | "open";
  grens?: Grens["soort"];
  reden?: "grens" | "onzeker" | "ontvangsten" | "betalingen";
};
export type Kasvergelijking = {
  jaren: number[]; uitgesloten: Record<string, string>; totalen?: Record<string, string>; valuta?: string;
  /** Jaren met alleen een bovengrens: apart naast volledige jaren, of meegeteld en dan zijn ook de totalen een grens. */
  grensjaren?: Record<string, string>; grens?: { soort: Grens["soort"]; jaren: number[]; velden: Grenssoorten };
};
type Kasbedrag = { bedrag: string; valuta: string; basis: string; grens?: Grens["soort"]; grens_reden?: string };
type Reeksmaat = {
  begin: string | null; eind: string | null; begin_reden?: string; eind_reden?: string;
  waarden: Record<string, string | null>;
  waarschuwingen: { jaar: number; van: number; tot: number; uitleg: string }[];
  ontbreekt: Record<string, string>;
};
/** De weken van twee vergeleken boekjaren die minstens een week in lengte verschillen: beperkt vergelijkbaar. */
export type Lengte = { van: number; tot: number };
export type Groeireeks = "omzet" | "resultaat" | "groepswinst" | "per_aandeel";
/** Wat voor de groei en voor elk punt van het verloop geldt, telkens tegenover het beginjaar. */
export type Vergeleken = { geschat?: boolean; lengte?: Lengte; vaststelling?: { van: string; tot: string }; woorden?: string };
export type Groeipunt = Vergeleken & {
  jaar: number; bedrag?: string; valuta?: string; start?: string; datum?: string; basis?: string; status?: string; soort?: string;
  /** Waarom het bedrag openblijft, of waarom het niet met het beginjaar te vergelijken is. */
  reden?: string; onvergelijkbaar?: string;
  /** Waarom de winst per aandeel niet aantoonbaar op de aandelenbasis van het laatste jaarverslag staat, per overgang. */
  basis_onzeker?: string[];
  /** Met het beginjaar op 100. */
  index?: string;
  cijfer: Uitkomstcijfer; /** Wat bij een bedrag staat dat geen gewone index heeft. */ merk?: string; /** Beperkt vergelijkbaar met het beginjaar. */ beperkt?: true;
};
export type Groei = {
  /** Waarom er geen vergelijking is. */
  reden?: string; van?: number; tot?: number; buiten?: { jaar: number; reden: string }[];
  basisverschil?: { jaar: number; groepswinst: string; per_aandeel: string }[];
  /** Wat de kaart over de periode zegt. `buiten`: de jaren buiten de vergelijking. `redenen`: waarom een jaarbedrag openblijft. De andere zinnen bestaan alleen met reeksen. */
  zinnen: { buiten: string[]; basisverschil: string[]; vaststaat?: string; redenen?: string[]; afronding?: string; voorbehoud?: { bij: string; tekst: string } };
  reeksen?: Record<Groeireeks, {
    /** Of het beginbedrag op 100 staat. */
    index: boolean; punten: Groeipunt[]; cijfer: Uitkomstcijfer; /** Hoe beide jaarbedragen zijn vastgesteld en waarover zij gaan. */ bedragstatus: string;
    groei: Vergeleken & { groei?: string; reden?: string; status?: string; merk?: string; voorbehoud?: Voorbehoud;
      tegenover_omzet?: "harder" | "minder" | "gelijk" };
  }>;
};
export type Winstbrugpost = "resultaat" | "deelnemingen" | "overig" | "belasting" | "rente" | "groepswinst";
export type Brugveld = Winstbrugpost | "per_100";
/** Waarover belasting en groepswinst gaan, en waarin de bevestigde jaren van de periode verschillen. */
export type Winstbrug = { zinnen: { basis?: string; vergelijking: string[] } };
type Groeiuitkomst = NonNullable<Groei["reeksen"]>[Groeireeks]["groei"];
/** Een bronbedrag met zijn feiten, of de reden waarom het openblijft. */
type Bronbedrag = { waarde?: string; reden?: string; status?: string; opbouw?: string; feiten?: (Aandeelfeit & { teken?: number })[] };
/** De verandering van het deel van het bedrijf per aandeel in procenten, met die van het aantal aandelen. */
export type Deelgroei = {
  groei?: string; aantal?: string; reden?: string; status?: string;
  /** Volgt uit `onzeker` en `ruim`. */ geschat?: true;
  /** Rust op de aanname dat er geen vergoeding op andere instrumenten is. */
  onzeker?: boolean;
  /** De afronding kan de uitkomst merkbaar veranderen (`ruim`), of zelfs haar richting (`onbeslist`). */
  ruim?: boolean; onbeslist?: boolean; grenzen?: [string | null, string | null];
};
export type Aandeelhoudersjaar = {
  jaar: number;
  aantal: { waarde?: string; laag?: string; hoog?: string; reden?: string; grens?: "hoogstens"; geschat?: true; onzeker?: boolean; ruim?: boolean; verlies?: boolean };
  deel: Deelgroei; inkoop: Muntbedrag; winst: Muntbedrag; maat: Inkoopmaat;
  /** Elk getoond cijfer van dit jaar. `gewoon` alleen als het verslag die winst bewijst, `deel` niet in het beginjaar. */
  cijfers: Record<"winst" | "aantal" | "inkoop" | "maat", Uitkomstcijfer> & Partial<Record<"gewoon" | "deel", Uitkomstcijfer>>;
};
/** Een bedrag in zijn eigen valuta, of de reden waarom het openblijft. */
type Muntbedrag = { waarde?: string; valuta?: string; reden?: string };
type Inkoopmaat = { waarde?: string; status?: string; reden?: string; verlies?: boolean; grens?: "minstens" };
export type Kapitaalallocatie = {
  reden?: string; van?: number; tot?: number;
  /** Hoe de aantallen zijn vastgesteld, voluit en in één woord. `merk`: AIMM stelde ze zelf samen. */
  aantal?: { status: string; kort: string; merk?: string; /** Een aantal rust op een aanname. */ geschat?: true;
    /** Door de afronding in het verslag is een getal van deze periode een schatting. */ afgerond?: true };
  keten?: { soort: "moeder" | "gewoon"; winst: Groeiuitkomst & { status?: string }; moederwinst?: Groeiuitkomst; deel: Deelgroei; per_aandeel: Groeiuitkomst & { status?: string };
    /** Waarom de verklaring openblijft, en het verschil in groei in procentpunt. */
    reden?: string; verschil?: string;
    /** De stappen zoals de kaart ze toont. `aantal` alleen als de verandering daarvan vaststaat. */
    cijfers: Record<"winst" | "deel" | "per_aandeel", Uitkomstcijfer> & Partial<Record<"moederwinst" | "aantal", Uitkomstcijfer>> };
  jaren?: Aandeelhoudersjaar[];
  totaal?: { inkoop: Muntbedrag & { grens?: "minstens" }; winst: Muntbedrag; maat: Inkoopmaat; cijfers: Record<"inkoop" | "winst" | "maat", Uitkomstcijfer> };
  /** De conclusie met de spaties ertussen, wat openblijft, en hoe het aantal is vastgesteld. */
  zinnen?: { conclusie: [string, string, string]; open: string[]; aantal: string; methode?: string; lengte?: string };
  /** Tekst, kern en vervolg. */
  conclusie?: [string, string, string]; voorbehoud?: string[];
};
/** Wat de jaarverslagen over één boekjaar melden. */
export type Aandeelhoudersbron = {
  start?: string; eind?: string; valuta?: string; alle_soorten?: boolean; moederwinst: Bronbedrag & { groepswinst?: boolean };
  teller?: Bronbedrag & { geschat?: true; zekerheid?: "bewezen" | "onzeker" | "hoogstens"; aanwijzing?: Aandeelfeit;
    /** Bewijs dat het eigen vermogen het hele jaar alleen gewoon kapitaal en reserves bevatte. */
    verloop?: { kolommen: string[]; feiten: Aandeelfeit[] } };
  aantal?: { waarde: string; feit: Aandeelfeit }; inkoop: Bronbedrag & { valuta?: string; uitleg?: string; bevestiging?: Aandeelfeit[]; mogelijk?: Aandeelfeit[]; verslag?: string };
};
/** De verwaterde winst per aandeel op de aandelenbasis van het laatste jaarverslag, tenzij `basis_onzeker`, met wat het verslag zelf meldt. */
export type Aandeelwinst = { basis_onzeker?: string[]; bedrag?: string; valuta?: string; gemeld?: string; reden?: string; verslag?: number; feit?: Aandeelfeit;
  splitsingen?: { datum: string; nieuw: string; oud: string; verslag: number; feit: Aandeelfeit }[] };
export type Plaats = "onder" | "gelijk" | "boven";
/** Het nieuwste jaar tegenover het gemiddelde van alle bekende jaren van de periode. */
export type Gemiddelde = {
  jaar: number; waarde?: string; reden?: string; vergelijking_reden?: string;
  gemiddeld?: string; gemiddeld_jaren?: number[]; verschil?: string; plaats?: Plaats;
  ontbreekt: Record<string, string>; beperkt: { van: number; tot: number }[];
  /** Bij de marge hoort de tekst bij de omzet van deze jaren; bij het rendement noemt de tekst de jaren zelf. */
  voorbehoud?: Voorbehoud;
  invloed?: { jaar: number; waarde: string; soort: "piek" | "laag" | "verlies" }[];
};
/** Een regel bij een tegel; `beeld` is dezelfde regel waar een grafiek bij staat. */
export type Tegelregel = { tekst?: string; beeld?: string };
/** Een tegel van Kerncijfers: het cijfer, één vergelijking en wat haar begrenst. `voluit` noemt ook de redenen die anders alleen op de kaart staan. */
export type Kerntegel = {
  cijfer: Uitkomstcijfer; gemiddelde?: Uitkomstcijfer; vergelijking?: string | null; /** De jaren die iets anders zeggen dan de periode. */ per_jaar?: string;
  /** Bij de marge: de grootste verandering tussen twee opeenvolgende boekjaren, met de bedragen. */ verandering?: string;
  status: Tegelregel[]; voluit?: { vergelijking?: string; status: Tegelregel[] };
  /** Het verloop in de grafiek, met wat het betekent. */ punten?: { jaar: number; waarde?: string; winst?: string; open?: true; geschat?: true; sluitAan?: true }[];
  beschrijving?: string; uitleg?: string[];
};
type Kopzin = { kop: string; tekst: string };
/** Wat de kaart Jaarcijfers en marge over de gekozen periode zegt; `backend/aimm/analyse/jaarcijfers.py` vult haar. `valuta`: die van de staven. */
export type Margekaart = {
  valuta: string | null; opmerkingen: [jaren: string, tekst: string][]; beperkt?: Kopzin; voorbehoud: Kopzin[]; /** Hoe het resultaat is vastgesteld. */ status: string;
  gemiddelde?: Uitkomstcijfer; /** Per jaar met een voorganger. */ groei: Record<string, Uitkomstcijfer>; periodegroei?: Uitkomstcijfer;
};
export type Periodecijfers = {
  tegels: Record<"marge" | "rendement" | "kas_per_winst" | "kas_na_leases", Kerntegel>;
  jaren: [number, number];
  /** Eén melding per open invoer; elders staat alleen een korte verwijzing. */
  ontbrekend: { invoer: string; jaren: number[]; maten: Maat[]; tekst: string }[];
  marge: Gemiddelde;
  rendement: Gemiddelde;
  kas_per_winst: Partial<Kasvergelijking> & {
    verhouding?: string; status?: string; reden?: string; verliesjaren?: number[]; kasmaat?: Kasmaat;
    /** De meegetelde jaren per oordeel, alleen als een jaar met een vast oordeel afwijkt van het totaal. */
    per_jaar?: Partial<Record<NonNullable<Kasmaat["conclusie"]>, number[]>>;
    /** Per totaal en per deel van de kasstroom hoe het is vastgesteld. */ bedragmarkeringen?: Record<string, string[]>;
  };
  margekaart: Margekaart;
  kas_na_leases: Partial<Kasbedrag> & {
    jaar: number; reden?: string; vorig_jaar?: number; vorige?: Kasbedrag; verschil?: string;
    verschil_reden?: string; groei?: string; groei_reden?: string; lengte?: Lengte; kasmaat?: Kasmaat;
    /** Het verschil betreft alleen de bekende posten. */
    verschil_bekend?: boolean;
    /** De jaren op één schaal; `verbonden` noemt die waarvan het bedrag hetzelfde betekent als in het jaar ervoor. */
    verloop?: { valuta: string; jaren: number[]; verbonden: number[]; andere_valuta: number[]; andere_activiteiten: number[] };
    verschil_markeringen?: string[];
  };
  ontleding: {
    eerste_jaar: number; jaar: number; maten: Record<Maat, Reeksmaat>;
    bijdrage: {
      reden?: string; verandering?: string; rendement?: "stijging" | "daling";
      /** Samen de verandering. Ontbreekt in een oudere vastgelegde uitkomst. */
      procentpunt?: Record<"marge" | "omloop", string>;
      richting?: Record<"marge" | "omloop", "hoger" | "lager" | "gelijk">;
    };
    voorbehoud?: Voorbehoud;
    beperkte_overgangen: { van: number; tot: number; maten: string[]; uitleg: string[] }[];
  };
};
/** Een stap naar wat overblijft. Een `stand` is de som van wat ervoor staat; een andere stap telt mee met zijn `teken`. Zonder bedrag zeggen de `woorden` waarom. */
export type Kasstap = { veld: string; begrip: string; stand?: true; teken?: number; woorden?: string };
/** Winst en kas over de gekozen periode, elk cijfer in de vorm van `cijfer.ts`. */
export type Kaskaart = {
  /** De velden zoals de kaart ze toont. */ volgorde: string[]; reeksen: Record<string, Reeks>;
  /** Per boekjaar het cijfer van elk veld, en de conclusie als minstens één jaar er een heeft. */ jaren: Record<string, Record<string, Punt>>;
  waterval: { titel: string; stappen?: Kasstap[]; uitleg?: string; reden?: string; /** De uitkomst die ontbreekt. */ open?: string;
    /** Een bedrag dat ernaast staat en niet is afgetrokken. */ naast?: { veld: string; uitleg: string } };
  /** Hoe de bedragen zijn berekend en wat niet meetelt. */ uitleg: string[];
  verhouding: Uitkomstcijfer; conclusie?: Uitkomstcijfer; /** De jaren die iets anders zeggen dan de periode. */ per_jaar?: string;
  totalen?: Record<string, Uitkomstcijfer>; /** Wat niet in de som telt. */ buiten?: Record<string, Uitkomstcijfer>;
  /** De posten tussen de operationele kasstroom en wat overblijft, wat bij de operationele kasstroom is opgeteld en de delen waarin beide samen uiteenvallen. */
  samenstelling?: { posten: string[]; delen: string[]; bijtelling: string[] };
  verdeling?: Record<string, Uitkomstcijfer>; geen_verdeling?: string;
  beantwoord: boolean; eenheid?: string; merk_uitleg: string[]; /** Welke jaren niet in de som tellen. */ toelichting: { kop?: string; jaren?: number[]; tekst: string }[];
};
/** Een post tussen winst en operationele kasstroom, met haar effect op de kas per jaar. `overig` is wat de grafiek samenneemt. */
export type Brugpost = { soort: "standaard" | "eigen" | "afgeleid" | "overig"; reeks: Reeks; totaal: Punt; jaren: Record<string, Punt> };
/** De brug over de jaren die tellen. Zonder uitsplitsing alleen de totalen, met per jaar de reden. */
export type Kasbrug = {
  jaren: number[]; eenheid: string; totalen: Record<"groepswinst" | "operationeel" | "verschil", Uitkomstcijfer>; conclusie: Uitkomstcijfer;
  bedragen: Record<"groepswinst" | "operationeel", Record<string, Punt>>; niet_uitgesplitst?: { woorden: string; redenen: Record<string, string> };
  /** Waarom een jaar niet meetelt. */ uitgesloten?: Record<string, string>;
  posten?: Record<string, Brugpost>; /** De posten in de volgorde van het verslag. */ volgorde?: string[]; /** De grootste posten en de rest. */ grafiek?: string[];
  per_jaar?: Record<string, Record<"meer" | "minder" | "verschil", Uitkomstcijfer>>;
};
/** Een post achter de rente, de kas of een verplichting. `waarde` is het bedrag waarmee AIMM rekent, `feiten` wat het verslag meldt.
    `bewerking`: hoe het bedrag uit die feiten volgt, als het verslag het niet zelf zo meldt. */
export type Balanspost = {
  begrip: string; naam: string; waarde: string; eenheid: string; in_post?: string; in_mogelijk?: true;
  /** De bredere begrippen waaraan het verslag dit eigen begrip koppelt, als die niet bewijzen dat het financiering is. */
  ankers?: string[];
  /** De smallere begrippen die volgens het verslag in deze post zitten, zonder eigen bedrag. */
  bevat?: string[];
  bewerking?: "teken" | "erbij" | "eraf" | "verschil" | "som" | "rest" | "onderdelen"; status?: string; feiten: (Aandeelfeit & { teken: 1 | -1; onderdeel?: string })[];
};
type Open = { reden: string };
/** Een verplichting tussen `laag` (zeker financiering) en `hoog` (wat het verslag niet uitsluit); null is geen bruikbare grens. */
export type Verplichting = (Open & { zeker?: undefined }) | {
  reden?: undefined; laag: string | null; hoog: string | null; zeker: Balanspost[]; mogelijk: Balanspost[]; niet_geteld: Balanspost[];
  /** Wat het verslag binnen een post aftrekt. */ aftrek?: Balanspost[]; /** Het gemelde totaal min zijn onderdelen, als die niet gelijk zijn. */ verschil?: Balanspost[];
  uitleg?: string; status: string; /** De aanname van AIMM waarop `hoog` rust. */ aanname?: string; /** Hoe is vastgesteld dat de leases in de leningen zitten. */ leases_in_leningen?: string;
};
/** Resultaat gedeeld door rente. Een verlies heeft geen verhouding. */
export type Rentedekking = { waarde?: string; grens?: "minstens" | "hoogstens" | "ongeveer"; verlies?: true; reden?: string; status?: string; geschat?: true };
export type Weerbaarveld = "resultaat" | "rente" | "dekking" | "kas" | "kort" | "kasdekking" | "totaal";
export type Weerbaarjaar = {
  jaar: number; eind?: string; valuta?: string; verslag?: string; vergelijkend?: true; verkoopgroep?: string;
  /** De schuld is per bedrijfsonderdeel gemeld; een deel van de rente kan dan in de bedrijfslasten zitten. */
  per_onderdeel?: true;
  resultaat: { waarde?: string; status?: string; opbouw?: string; herkomst?: Herkomst; reden?: string };
  rente: { waarde?: string; soort?: "bruto" | "financieringslasten" | "betaald"; verslag?: string; posten?: Balanspost[]; uitleg?: string; reden?: string;
    status?: string; geschat?: true;
    /** Lasten in hetzelfde saldo die rente kunnen zijn. De rente is dan minstens `waarde`. */ onbewezen?: Balanspost[] };
  dekking: Rentedekking;
  kas: { waarde?: string; /** De balans meldt alleen de kas met geblokkeerde kas samen. */ grens?: "hoogstens"; status?: string; posten?: Balanspost[]; bevat?: Balanspost[]; niet_geteld?: Balanspost[]; reden?: string };
  kort: Verplichting; totaal: Verplichting;
  /** `laag` en `hoog`: de kas gedeeld door de hoogste en de laagste verplichting. `niets`: er vervalt niets. */
  /** Elk getoond cijfer van dit jaar, het jaar in woorden, en wat het in de reeks bijzonder maakt. */
  cijfers: Record<Weerbaarveld, Uitkomstcijfer>; zin: string; merk?: string;
  kasdekking: { oordeel?: "tekort" | "onzeker" | "genoeg" | "overschot" | "niets"; laag?: string | null; hoog?: string | null; reden?: string; status?: string };
};
/** Of extra kapitaal zonder kas evenveel opleverde, over de laatste vijf boekjaren en los van de gekozen periode. */
export type ZonderKas = {
  conclusie: Uitkomstcijfer;
  zinnen: { /** Alleen als het rendement aantoonbaar daalde of steeg. */ kop?: string; tekst?: string; let_op?: string;
    /** Anders de ene regel onder de grafiek. */ onder?: string; /** Wat zonder kas betekent. */ uitleg: string };
};
/** Over alle beschikbare jaren, los van de gekozen periode. `zonder`: de jaren die in een vergelijking ontbreken. */
export type Weerbaarheid = {
  jaren: Weerbaarjaar[]; zonder: Record<"dekking" | "resultaat", number[]>;
  krapste: { jaren: number[]; soort: "verlies" | "vast" | "ondergrens" | "bovengrens" | "schatting" } | null;
  stel: { soort: "verlies"; jaren: number[] } | { soort: "nu_verlies" | "nu_open" | "te_kort" | "geen_daling" }
    | { soort: "daling"; van: number; tot: number; percentage: string; resultaat: { waarde: string }; dekking: Rentedekking;
      cijfers: Pick<Weerbaarjaar["cijfers"], "resultaat" | "rente" | "dekking"> };
  cijfers: { krapste?: Uitkomstcijfer; stel: Uitkomstcijfer };
  /** De conclusies in zinnen, per rij van `open` met de jaren waarvoor zij geldt. */
  zinnen: { opening: string[]; stel: string; open: [jaren: string, tekst: string][]; regels: string[] };
};
export type Uitkomst = { analyse: {
  weerbaarheid?: Weerbaarheid | null;
  /** Alleen bij een onderneming. Een oudere vastgelegde uitkomst heeft haar niet. */ zonder_kas?: ZonderKas;
  /** Hoe de maat van Klant en concurrentie heet en wat zij deelt. */
  klant?: { uitleg: string };
  kasbrug?: { perioden: Record<number, Kasbrug> } | null;
  kaskaart?: { perioden: Record<number, Kaskaart> } | null;
  winstkwaliteit?: {
    regels: [string, string][];
    perioden: Record<number, Kasvergelijking>;
  };
  herinvestering?: {
    perioden: Record<number, {
      reeksen: Record<Veld, Reeks>;
      /** Over de `jaren` in hun periode, de volledige paren. Zonder twee paren zijn zij open. */ gemiddelden: Record<Veld, Uitkomstcijfer>;
      uitgesloten: Record<string, string>;
      /** Of minstens één jaar zegt of het bedrijf meer investeert dan vervanging vraagt. */ beantwoord: boolean;
      /** Waarom er `≈` staat, wat het verschil niet bewijst en wat een grens betekent. */ merk_uitleg?: string; let_op?: string; grens_uitleg?: string;
    }>;
  } | null;
  groei?: { winst_per_aandeel: Record<string, Aandeelwinst>; cijfers: { per_aandeel: Record<string, Uitkomstcijfer> }; perioden: Record<number, Groei> } | null;
  winstbrug?: { perioden: Record<number, Winstbrug> } | null;
  kapitaalallocatie?: { boekjaren: Record<string, Aandeelhoudersbron>; perioden: Record<number, Kapitaalallocatie> } | null;
  kerncijfers?: { afsluitmaand: string | null; perioden: Record<number, Periodecijfers> };
  kapitaal?: Kaart;
  /** Wat voor een bedrag zelf geldt, en wat van het gekozen beginjaar afhangt. Een oudere vastgelegde uitkomst heeft ze niet. */
  jaargrenzen?: { bedragen: Jaargrenzen; perioden: Record<number, Jaargrenzen> };
  /** Beide voor de gekozen periode. */ grenzen?: Jaargrenzen[];
  /** Gepubliceerde bestanden die deze levering mist of waarvan zij een onleesbare versie heeft. */
  onbereikbaar?: { soort: string; boekjaar: number }[];
  bron: string; opgehaald_op: string; grondslag?: string | null; verslag?: string; grondslag_reden?: string;
  grondslagbewijs?: Publicatiebewijs[];
  jaarverslag: {
    stand: "actueel" | "nieuw" | "ontbreekt"; boekjaar: number; laatste: number; uiterlijk: string; uitgesloten: boolean;
  } | null;
  ontbrekend?: string | null;
  toelichting?: string; waarschuwing?: string | null;
  vraag?: string; maat: string; eenheid: string; uitleg: string; duiding?: string;
  model: string | null; reden: string | null; jaren: Jaar[];
} };
