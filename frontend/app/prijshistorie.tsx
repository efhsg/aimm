import { getalOfDeel } from "./koersgrafiek";
import { useBreedte } from "./verdienkracht/grafieken";
import { dag, jarenreeks, opsomming, perAandeel, percentage, perTekst } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

export type Splitsing = { datum: string; nieuw: string; oud: string };
export type Boekjaar<Feit = unknown> = {
  jaar: number; eind?: string;
  winst?: { waarde: string | null; valuta?: string; voortgezet?: boolean; verslag?: number; feit?: Feit; reden?: string };
  /** De geleverde slotkoers en, als er een verhouding is, de koers op de aandelenbasis van de winst. */
  koers?: { datum: string; waarde: string; valuta: string; vergelijkbaar?: string; splitsingen?: Splitsing[] };
  wisselkoers?: { van: string; naar: string; waarde: string };
  waarde?: string; reden?: string; niet_zinvol?: boolean;
  /** Splitsingen die deze winst per aandeel wel bevat en die van het jaar ervoor niet. */
  overgang?: Splitsing[];
};
export type Historie<Feit = unknown> = { reden: string } | {
  reden?: undefined; jaren: Boekjaar<Feit>[]; laagste?: string; mediaan?: string; hoogste?: string;
};
/** Het punt van nu; zonder `vandaag` hoort het bij een eerdere dag en staat die erbij. */
export type Actueel = { waarde: string; datum: string; vandaag: boolean; winst: string; valuta: string; jaar: number };

export const verhouding = (s: Splitsing) => `${getalOfDeel(s.nieuw)} voor ${getalOfDeel(s.oud)}`;
const getal = (w: string | number) => percentage(Number(w));

const [BOVEN, PLOT, REGEL, STRAAL] = [24, 170, 16, 5];

/** Koers / winst aan het eind van elk boekjaar en nu. Losse punten: tussen twee boekjaren is niets gemeten. */
export function Historiegrafiek({ historie: { jaren, mediaan }, actueel }: { historie: Exclude<Historie, { reden: string }>; actueel?: Actueel }) {
  const [svg, breed] = useBreedte(640);
  const kolommen = [
    ...jaren.map(j => ({ sleutel: String(j.jaar), kop: [String(j.jaar)], waarde: j.waarde, winst: j.winst?.waarde, overgang: j.overgang,
      leeg: !j.niet_zinvol ? "open" : Number(j.winst!.waarde) < 0 ? "verlies" : "geen winst" })),
    ...actueel ? [{ sleutel: "nu", kop: actueel.vandaag ? ["vandaag"] : kort(actueel.datum), waarde: actueel.waarde, winst: actueel.winst,
      overgang: undefined, leeg: "" }] : [],
  ];
  // In de laatste kolom past ook op een telefoon het woord "vandaag".
  const laatste = actueel ? Math.max(58, breed / kolommen.length) : 0;
  const kolom = (breed - laatste) / jaren.length;
  const x = (i: number) => i < jaren.length ? (i + 0.5) * kolom : breed - laatste / 2;
  const max = Math.max(...kolommen.map(k => Number(k.waarde ?? 0))) || 1;
  const y = (w: number) => BOVEN + (1 - w / max) * PLOT;
  const midden = mediaan == null ? undefined : Number(mediaan);
  // Onder het jaartal de winst per aandeel en daaronder de splitsing; elke regel alleen als hij ergens voorkomt.
  const jaarregel = BOVEN + PLOT + 34;
  const winstregel = jaarregel + REGEL * Math.max(...kolommen.map(k => k.kop.length));
  const splitsregels = Math.max(0, ...kolommen.map(k => k.overgang ? k.overgang.length + 1 : 0));
  const hoogte = winstregel + splitsregels * REGEL + 8;

  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
    aria-label={`Koers / winst aan het eind van elk boekjaar${actueel ? " en nu" : ""}. ${jaren.map(j => `${j.jaar}: ${
      j.waarde ? getal(j.waarde) : j.niet_zinvol ? "niet zinvol" : "open"}${
      j.winst?.waarde != null ? `, winst per aandeel ${perAandeel(j.winst.waarde, j.winst.valuta!)}` : ""}${
      j.overgang ? `, na splitsing ${opsomming.format(j.overgang.map(verhouding))}` : ""}`).join(". ")}.${
      actueel ? ` ${actueel.vandaag ? "Vandaag" : dag(actueel.datum)}: ${getal(actueel.waarde)}, winst per aandeel ${perAandeel(actueel.winst, actueel.valuta)}.` : ""}${
      mediaan ? ` Middelste waarde van de boekjaren: ${getal(mediaan)}.` : ""}`}>
    {actueel && <rect x={breed - laatste} width={laatste} height={hoogte} className={styles.nieuwstejaar}/>}
    <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
    {midden != null && <line x1={0} x2={breed} y1={y(midden)} y2={y(midden)} className={styles.minigemiddeld}/>}
    {kolommen.map((k, i) => {
      const nu = k.sleutel === "nu";
      const w = k.waarde == null ? undefined : Number(k.waarde);
      // Het getal staat aan de kant van zijn punt die van de streeplijn af ligt. Is daar geen plaats tot de nullijn, dan boven de streeplijn.
      const laag = w != null && midden != null && w < midden;
      const onder = laag && y(w) + STRAAL + 18 < y(0);
      const vet = nu ? styles.vet : undefined;
      return <g key={k.sleutel} textAnchor="middle">
        {w == null ? <>
          <rect x={x(i) - kolom / 2 + 2} width={kolom - 4} y={BOVEN} height={PLOT} className={styles.ontbreekvlak}/>
          <text x={x(i)} y={BOVEN + PLOT / 2 + 4} className={styles.ontbreektekst}>{k.leeg}</text>
        </> : <>
          <circle cx={x(i)} cy={y(w)} r={STRAAL} className={nu ? "price-dot" : styles.dichtpunt}/>
          <text x={x(i)} y={onder ? y(w) + STRAAL + 14 : y(laag ? midden : w) - STRAAL - 5} className={`${styles.waardelabel} ${vet ?? ""}`}>{getal(w)}</text>
        </>}
        {k.kop.map((regel, n) => <text key={regel} x={x(i)} y={jaarregel + n * REGEL} className={vet}>{regel}</text>)}
        <text x={x(i)} y={winstregel} className={vet}>{k.winst == null ? "—" : perAandeel(k.winst, "").trim()}</text>
        {k.overgang && ["splitsing", ...k.overgang.map(verhouding)].map((regel, n) =>
          <text key={regel} x={Math.min(Math.max(x(i), 32), breed - 32)} y={winstregel + (n + 1) * REGEL}>{regel}</text>)}
      </g>;
    })}
  </svg>;
}

/** 21 dec en 2026 op twee regels, zodat de datum in één kolom past. */
function kort(datum: string) {
  const deel = (opties: Intl.DateTimeFormatOptions) =>
    new Intl.DateTimeFormat("nl-NL", { ...opties, timeZone: "UTC" }).format(new Date(`${datum}T00:00:00Z`));
  return [deel({ day: "numeric", month: "short" }), deel({ year: "numeric" })];
}

/** Wat de grafiek laat zien, in één zin. */
export function historiezin({ jaren, laagste, mediaan, hoogste }: Exclude<Historie, { reden: string }>, actueel?: Actueel) {
  const nu = actueel && `${actueel.vandaag ? "Vandaag" : `Op ${dag(actueel.datum)}`} ${getal(actueel.waarde)}.`;
  const berekend = jaren.filter(j => j.waarde).map(j => j.jaar);
  const toen = mediaan ? `Aan het eind van de boekjaren ${jarenreeks(berekend)} lag koers / winst tussen ${getal(laagste!)} en ${
    getal(hoogste!)}, met ongeveer ${getal(mediaan)} in het midden.`
    : berekend.length ? `Alleen ${jarenreeks(berekend)} ${berekend.length > 1 ? "zijn" : "is"} te berekenen. Een laagste, middelste en hoogste waarde vraagt drie boekjaren.`
      : "Voor geen van deze boekjaren is koers / winst te berekenen.";
  return [nu, toen].filter(Boolean).join(" ");
}

/** De jaren zonder punt, per reden. */
export const zonderPunt = (jaren: Boekjaar[]) =>
  perTekst(jaren.filter(j => j.reden).map(j => [String(j.jaar), j.reden!]));

/** De winst per aandeel staat in de valuta van het verslag; wisselt die, dan staat zij per jaar erbij. */
export function winstvaluta(jaren: Boekjaar[]) {
  const per = perTekst(jaren.filter(j => j.winst?.valuta).map(j => [String(j.jaar), j.winst!.valuta!]));
  return per.length > 1 ? per.map(([reeks, valuta]) => `${valuta} (${reeks})`).join(", ") : per[0]?.[1];
}
