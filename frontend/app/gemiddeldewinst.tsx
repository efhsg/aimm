import { getalOfDeel } from "./koersgrafiek";
import type { Splitsing } from "./prijshistorie";
import type { Schaalpunt } from "./winstschaal";
import { Winststaven, eps, staafruimte } from "./winststaven";
import { useBreedte } from "./verdienkracht/grafieken";
import { groot, jarenreeks, klein, opsomming, perAandeel, percentage, perTekst } from "./verdienkracht/notatie";
import { AlleenScherm } from "./tekstvorm";
import styles from "./verdienkracht.module.css";

export type Winstjaar<Feit = unknown> = { jaar: number;
  /** Zoals gemeld, ook als het jaar niet meetelt. */
  gemeld?: string; valuta?: string; voortgezet?: boolean; verslag?: number; feit?: Feit;
  /** Op de aandelenbasis van de koers. */
  waarde?: string; splitsingen?: Splitsing[]; reden?: string };
/** De winst per aandeel van de laatste boekjaren, hun gemiddelde en koers / winst daarop. */
export type Gemiddeldewinst<Feit = unknown> = {
  valuta?: string; jaren: Winstjaar<Feit>[]; mee?: number[]; waarde?: string; reden?: string;
  /** De afronding van de gemelde bedragen kan de verhouding met meer dan 1% veranderen. */
  geschat?: boolean;
  koers_winst?: { waarde?: string; reden?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null };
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

export const metCirca = (g: Gemiddeldewinst, tekst: string) => `${g.geschat ? "≈ " : ""}${tekst}`;

/** Een uitkomst van 100 of meer die op afronding rust, heeft geen betekenisvolle decimaal. */
export function gemiddeldgetal(g: Gemiddeldewinst) {
  const waarde = Number(g.koers_winst!.waarde);
  return percentage(waarde, g.geschat && waarde >= 100 ? 0 : 1);
}

export const gemiddeldpunt = (g: Gemiddeldewinst): Schaalpunt[] => g.koers_winst?.waarde == null ? [] : [{
  waarde: g.koers_winst.waarde, getal: gemiddeldgetal(g), naam: `gemiddeld ${jarenreeks(g.mee!)}`,
  voluit: `gemiddelde winst over ${jarenreeks(g.mee!)}`, soort: "gemiddeld", geschat: g.geschat }];

/** Wat de tegel koers / winst over de gemiddelde winst zegt. `bekend`: een reden die er al staat. */
export function gemiddeldregel(g: Gemiddeldewinst, bekend?: string) {
  const { koers_winst: kw, mee = [] } = g;
  if (kw?.waarde) return g.geschat && `≈ ${gemiddeldgetal(g)}: afronding van de gemelde jaarwinsten kan dit meer dan 1% veranderen`;
  if (kw?.niet_zinvol) return `Niet zinvol op de gemiddelde winst over ${jarenreeks(mee)}: ${perAandeel(g.waarde!, g.valuta!)} per aandeel`;
  const reden = kw?.reden ?? g.reden!;
  if (reden === bekend) return undefined;
  return `gemiddelde winst open: ${kw || !g.valuta ? "" : `${mee.length ? `alleen ${jarenreeks(mee)} ${mee.length > 1 ? "tellen" : "telt"} mee` : "geen enkel jaar telt mee"}; `}${zin(reden)}`;
}

/** Wat het gemiddelde en de staven begrenst: omrekening, verlies, afronding en elk jaar dat niet meetelt. */
export function jaarregels(g: Gemiddeldewinst) {
  const splitsing = perTekst(g.jaren.filter(j => j.splitsingen?.length).map(j => [String(j.jaar), `omgerekend voor ${splitsingnaam(j.splitsingen!)}`]));
  const verlies = g.waarde == null ? [] : g.jaren.filter(j => Number(j.waarde) < 0).map(j => j.jaar);
  return [
    ...splitsing.map(([jaren, tekst]) => `${jaren} ${tekst}`),
    verlies.length > 0 && `met het verlies van ${jarenreeks(verlies)}`,
    g.geschat && "≈: afronding van de gemelde jaarwinsten weegt zwaar",
    ...perTekst(g.jaren.filter(j => j.waarde == null).map(j => [String(j.jaar), zin(j.reden!)]))
      .map(([jaren, reden]) => `${jaren} ${/[^0-9]/.test(jaren) ? "tellen" : "telt"} niet mee: ${reden}`),
  ];
}

/** Eén staaf per boekjaar met het gemiddelde als streeplijn. De legendaregel erboven noemt het gemiddelde. */
export function Jaarstaven({ winst: g }: { winst: Gemiddeldewinst }) {
  const ruimte = staafruimte(g.jaren);
  const [ref, breed] = useBreedte<HTMLSpanElement>(ruimte, 0);
  return <span ref={ref} style={{ flexBasis: ruimte }}>
    {g.waarde != null && <AlleenScherm><span className={styles.gemiddeldlegenda}>
      <svg width={26} height={10} aria-hidden="true"><line x1={0} x2={26} y1={5} y2={5} className={styles.minigemiddeld}/></svg>
      <span>gemiddeld {metCirca(g, eps(g.waarde))} over {jarenreeks(g.mee!)}</span></span></AlleenScherm>}
    <Winststaven id="jaarwinst-verlies" staven={g.jaren} breed={breed || ruimte} plot={96} gemiddeld={g.waarde}
      label={`Verwaterde winst per aandeel per boekjaar. ${g.jaren.map(j => `${j.jaar}: ${j.waarde == null ? "open" : perAandeel(j.waarde, g.valuta!)}`).join("; ")}.${
        g.waarde == null ? "" : ` ${groot(metCirca(g, `gemiddeld ${perAandeel(g.waarde, g.valuta!)}`))} over ${jarenreeks(g.mee!)}.`}`}/>
  </span>;
}
