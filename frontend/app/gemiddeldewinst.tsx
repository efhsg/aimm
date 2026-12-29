import type { Splitsing } from "./prijshistorie";
import type { Schaalpunt } from "./winstschaal";
import { Winststaven, eps, staafruimte } from "./winststaven";
import { useBreedte } from "./verdienkracht/grafieken";
import { getalOfDeel, jarenreeks, klein, opsomming, perAandeel, percentage, perTekst } from "./verdienkracht/notatie";
import { AlleenScherm } from "./tekstvorm";
import styles from "./verdienkracht.module.css";

/** Hoe zeker een berekend bedrag is: `ruim` als afronding het met meer dan 1% kan veranderen. */
export type Status = { geschat?: boolean; ruim?: boolean; grens?: "minstens" | "hoogstens" };
export type Jaarwinst<Feit = unknown> = { waarde?: string; valuta?: string; reden?: string;
  /** Hoe het bedrag is vastgesteld, en of vaststaat dat het de hele winst voor gewone aandeelhouders is. */
  status?: string; zekerheid?: "bewezen" | "onzeker" | "hoogstens"; geschat?: true;
  feiten?: (Feit & { teken?: number })[]; aanwijzing?: Feit;
  /** Wat bewijst dat de winst alleen voortgezette activiteiten omvat, zoals de winst per aandeel. */
  voortgezet?: { feiten: (Feit & { teken?: number })[] };
  /** Het verslag dat de winst als vergelijkend cijfer meldt. */
  verslag?: number; /** Wat het bedrag begrenst, zoals een langer boekjaar. */ voorbehoud?: string[] };
export type Winstjaar<Feit = unknown> = Status & { jaar: number;
  /** Per bedrag hoe het is vastgesteld. */ status?: { gemeld?: string; waarde?: string };
  /** De winst per aandeel zoals gemeld, ook als het jaar niet meetelt, en op de aandelenbasis van de koers. */
  gemeld?: string; valuta?: string; voortgezet?: boolean; verslag?: number; feit?: Feit; omgerekend?: string; splitsingen?: Splitsing[];
  /** Waarom de gemelde winst per aandeel ontbreekt of haar aandelenbasis onzeker is. */
  aandeelreden?: string;
  winst?: Jaarwinst<Feit>;
  /** Wat de gemelde winst per aandeel begrenst. */ voorbehoud?: string[];
  /** De winst per aandeel van `basisjaar`; zonder `basisjaar` de gemelde winst per aandeel op de aandelenbasis van de koers. */
  waarde?: string; reden?: string };
/** De winst van de laatste boekjaren, hun gemiddelde per aandeel van het laatste boekjaar en koers / winst daarop. */
export type Gemiddeldewinst<Feit = unknown> = Status & {
  status?: string; valuta?: string; jaren: Winstjaar<Feit>[]; mee?: number[]; waarde?: string; reden?: string;
  /** Het boekjaar waarvan het aantal aandelen voor elk jaar geldt. Ontbreekt bij een open aantal en in een gesprek van vóór deze maat. */
  basisjaar?: number;
  /** Het gewogen gemiddelde aantal verwaterde aandelen van dat boekjaar. */
  aantal?: Status & { waarde?: string; status?: string; merk?: string; onzeker?: boolean; verlies?: boolean; splitsingen?: Splitsing[]; feit?: Feit; reden?: string };
  /** De laatste winst tegenover het gemiddelde, in procenten. */
  verschil?: (Status & { jaar: number; status?: string; waarde?: string; onbeslist?: boolean; zonder_winst?: string;
    /** Wat het verschil bewijst; `grens` geldt voor de afstand en `ook` is de kant die zij openlaat. Ontbreekt in een ouder gesprek. */
    conclusie?: { plaats: "boven" | "onder" | "gelijk"; grens?: Status["grens"]; ook?: "erboven" | "eronder" } }) | null;
  voorbehoud?: string[];
  koers_winst?: Status & { waarde?: string; status?: string; reden?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null };
};

const zin = (tekst: string) => klein(tekst).replace(/\.$/, "");
const TELWOORD = ["", "één", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien", "elf", "twaalf"];
const telwoord = (w: string | number) => TELWOORD[Number(w)] ?? getalOfDeel(String(w));

/** "de splitsing van tien voor één"; gelijke splitsingen staan er één keer, met hun aantal. */
function splitsingnaam(splitsingen: Splitsing[]) {
  const soorten = [...new Set(splitsingen.map(s => `${telwoord(s.nieuw)} voor ${telwoord(s.oud)}`))];
  const aantal = splitsingen.length;
  return `${aantal === 1 ? "de splitsing" : `${telwoord(aantal)} splitsingen`} van ${opsomming.format(soorten)}`;
}

/** Een bedrag met zijn grens en ongeveerteken ervoor. */
export const metStatus = ({ grens, geschat }: Status, tekst: string) => `${grens ? `${grens} ` : ""}${geschat ? "≈ " : ""}${tekst}`;
const jaarbasis = (g: Gemiddeldewinst) => g.basisjaar ? `, per aandeel van ${g.basisjaar}` : "";
export const staafnaam = (g: Gemiddeldewinst) => g.basisjaar ? `Winst per jaar, per aandeel van ${g.basisjaar}` : "Verwaterde winst per aandeel";
/** Wat het getal en zijn status vraagt; meer krijgt Mijn aandelen niet. */
export type Gemiddeldekw = Status & Pick<Gemiddeldewinst, "basisjaar" | "mee" | "koers_winst">;
/** De winst per jaar, per aandeel van `basisjaar`, die Mijn aandelen toont. */
export type Winstreeks = Pick<Gemiddeldewinst, "basisjaar" | "valuta" | "jaren" | "mee" | "verschil">;
export const kwstatus = (g: Gemiddeldekw): Status => g.basisjaar ? g.koers_winst! : g;

/** Een uitkomst van 100 of meer die op afronding rust, heeft geen betekenisvolle decimaal. */
export function gemiddeldgetal(g: Gemiddeldekw) {
  const waarde = Number(g.koers_winst!.waarde), { ruim, geschat } = kwstatus(g);
  return percentage(waarde, (ruim ?? geschat) && waarde >= 100 ? 0 : 1);
}

export const gemiddeldpunt = (g: Gemiddeldewinst): Schaalpunt[] => g.koers_winst?.waarde == null ? [] : [{
  waarde: g.koers_winst.waarde, getal: gemiddeldgetal(g), naam: `gemiddeld ${jarenreeks(g.mee!)}`,
  voluit: `gemiddelde winst over ${jarenreeks(g.mee!)}${jaarbasis(g)}`, soort: "gemiddeld", geschat: kwstatus(g).geschat, grens: kwstatus(g).grens }];

/** Hoeveel de winst van het laatste boekjaar van de gemiddelde winst afwijkt, in één zin. */
export function verschilzin({ verschil: v, mee = [] }: Gemiddeldewinst) {
  if (!v) return undefined;
  const gemiddelde = `het gemiddelde over ${jarenreeks(mee)}`;
  if (v.zonder_winst) return `Over ${v.jaar} is er ${v.zonder_winst}; gemiddeld is er winst over ${jarenreeks(mee)}.`;
  if (v.onbeslist) return `Of de winst over ${v.jaar} boven of onder ${gemiddelde} ligt, is door afronding niet vast te stellen.`;
  if (!v.conclusie) return undefined;
  const { plaats, grens, ook } = v.conclusie, slot = `${gemiddelde}${ook ? ` en kan ook ${ook} liggen` : ""}.`;
  if (plaats === "gelijk") return `De winst over ${v.jaar} is ${grens ? `${grens} ` : ""}${v.geschat ? "naar schatting " : ""}vrijwel gelijk aan ${slot}`;
  return `De winst over ${v.jaar} ligt ${metStatus({ grens, geschat: v.geschat }, `${verschilgetal(v.waarde!)}%`)} ${plaats} ${slot}`;
}
/** Zonder teken; vanaf 100 zegt een decimaal niets meer. */
export const verschilgetal = (waarde: string) => percentage(Math.abs(Number(waarde)), Math.abs(Number(waarde)) >= 100 ? 0 : 1);

/** Wat het gemiddelde begrenst, voor beide tegels: het afgeleide aantal, een grove afronding en een mogelijke vergoeding. */
function onderbouwing(g: Gemiddeldewinst, ruim?: boolean) {
  const feiten = [g.aantal?.merk && `aantal aandelen over ${g.basisjaar} ${g.aantal.merk}`,
    !!g.aantal?.splitsingen?.length && `aantal aandelen omgerekend voor ${splitsingnaam(g.aantal.splitsingen)}`,
    g.aantal?.verlies && `in verliesjaar ${g.basisjaar} tellen mogelijke aandelen niet mee`,
    ruim && "afronding van de gemelde bedragen kan dit meer dan 1% veranderen"].filter(Boolean).join(", ");
  return klein([feiten, ...(g.voorbehoud ?? []).map(t => t.replace(/\.$/, ""))].filter(Boolean).join(". "));
}

/** Wat de tegel koers / winst over de gemiddelde winst zegt. `bekend`: een reden die er al staat. */
export function gemiddeldregel(g: Gemiddeldewinst, bekend?: string) {
  const { koers_winst: kw, mee = [] } = g;
  if (kw?.waarde) {
    const uitleg = g.basisjaar ? onderbouwing(g, kw.ruim) : g.geschat ? "afronding van de gemelde jaarwinsten kan dit meer dan 1% veranderen" : "";
    return uitleg && `${metStatus(kwstatus(g), gemiddeldgetal(g))}: ${uitleg}`;
  }
  if (kw?.niet_zinvol) return `Niet zinvol op de gemiddelde winst over ${jarenreeks(mee)}: ${metStatus(g, perAandeel(g.waarde!, g.valuta!))} per aandeel${g.basisjaar ? ` van ${g.basisjaar}` : ""}`;
  const reden = kw?.reden ?? g.reden!;
  if (reden === bekend) return undefined;
  return `gemiddelde winst open: ${kw || !g.valuta || g.aantal?.reden ? "" : `${mee.length ? `alleen ${jarenreeks(mee)} ${mee.length > 1 ? "tellen" : "telt"} mee` : "geen enkel jaar telt mee"}; `}${zin(reden)}`;
}

/** Wat het gemiddelde en de staven begrenst: het aantal aandelen, verlies, afronding en elk jaar dat niet meetelt. */
export function jaarregels(g: Gemiddeldewinst) {
  // Met één aantal aandelen voor elk jaar hoeft de gemelde winst per aandeel niet te worden omgerekend.
  const splitsing = g.basisjaar ? [] : perTekst(g.jaren.filter(j => j.splitsingen?.length).map(j => [String(j.jaar), `omgerekend voor ${splitsingnaam(j.splitsingen!)}`]));
  const verlies = g.waarde == null ? [] : g.jaren.filter(j => Number(j.waarde) < 0).map(j => j.jaar);
  const uitleg = g.basisjaar ? onderbouwing(g, g.ruim || g.jaren.some(j => j.ruim))
    : g.geschat && "≈: afronding van de gemelde jaarwinsten weegt zwaar";
  const gemeld = (j: Winstjaar) => g.basisjaar && j.gemeld != null
    ? `; ${Number(j.gemeld) < 0 ? "gemeld verlies" : "gemelde winst"} per aandeel ${perAandeel(Math.abs(Number(j.gemeld)), j.valuta!)}${
      j.splitsingen?.length ? `, vóór ${splitsingnaam(j.splitsingen)}` : ""}` : "";
  return [
    ...splitsing.map(([jaren, tekst]) => `${jaren} ${tekst}`),
    verlies.length > 0 && `met het verlies van ${jarenreeks(verlies)}`,
    uitleg,
    ...buitenGemiddelde(g, gemeld),
  ];
}

/** Elk jaar dat niet in het gemiddelde telt, met de reden. */
export const buitenGemiddelde = (g: Gemiddeldewinst, bij: (j: Winstjaar) => string = () => "") =>
  perTekst(g.jaren.filter(j => j.waarde == null).map(j => [String(j.jaar), zin(j.reden!) + bij(j)]))
    .map(([jaren, reden]) => `${jaren} ${/[^0-9]/.test(jaren) ? "tellen" : "telt"} niet mee: ${reden}`);

/** De staven in woorden: de naam van de tegel met elk boekjaar en zijn bedrag. */
export const staventekst = (g: Winstreeks) => `${g.basisjaar ? staafnaam(g) : "Verwaterde winst per aandeel per boekjaar"}. ${
  g.jaren.map(j => `${j.jaar}: ${j.waarde == null ? "open" : metStatus(j, perAandeel(j.waarde, g.valuta!))}`).join("; ")}.`;

/** Eén staaf per boekjaar met het gemiddelde als streeplijn. De legendaregel erboven noemt het gemiddelde. */
export function Jaarstaven({ winst: g }: { winst: Gemiddeldewinst }) {
  const ruimte = staafruimte(g.jaren);
  const [ref, breed] = useBreedte<HTMLSpanElement>(ruimte, 0);
  const over = `over ${jarenreeks(g.mee ?? [])}${jaarbasis(g)}`;
  return <span ref={ref} style={{ flexBasis: ruimte }}>
    {g.waarde != null && <AlleenScherm><span className={styles.gemiddeldlegenda}>
      <svg width={26} height={10} aria-hidden="true"><line x1={0} x2={26} y1={5} y2={5} className={styles.minigemiddeld}/></svg>
      <span>gemiddeld {metStatus(g, eps(g.waarde))} {over}</span></span></AlleenScherm>}
    <Winststaven id="jaarwinst-verlies" staven={g.jaren} breed={breed || ruimte} plot={96} gemiddeld={g.waarde}
      label={`${staventekst(g)}${
        g.waarde == null ? "" : ` Gemiddeld ${metStatus(g, perAandeel(g.waarde, g.valuta!))} ${over}.`}`}/>
  </span>;
}
