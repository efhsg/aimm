import type { Splitsing } from "./prijshistorie";
import type { Schaalpunt } from "./winstschaal";
import { Winststaven, eps, staafruimte } from "./winststaven";
import { useBreedte } from "./verdienkracht/grafieken";
import { jarenreeks, perAandeel, percentage } from "./verdienkracht/notatie";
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
  verschil?: (Status & { jaar: number; status?: string; waarde?: string; onbeslist?: boolean; zonder_winst?: string; /** Het verschil in woorden. */ zin?: string;
    /** Wat het verschil bewijst; `grens` geldt voor de afstand en `ook` is de kant die zij openlaat. Ontbreekt in een ouder gesprek. */
    conclusie?: { plaats: "boven" | "onder" | "gelijk"; grens?: Status["grens"]; ook?: "erboven" | "eronder" } }) | null;
  voorbehoud?: string[];
  koers_winst?: Status & { waarde?: string; status?: string; reden?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null };
};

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

/** Hoeveel de winst van het laatste boekjaar van de gemiddelde winst afwijkt, in de zin van Analyse. */
export const verschilzin = ({ verschil }: Pick<Gemiddeldewinst, "verschil">) => verschil?.zin;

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
