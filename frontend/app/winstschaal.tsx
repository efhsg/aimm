import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { jarenreeks, percentage } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Koers / winst aan het eind van eerdere boekjaren, op de winst van het jaar zelf. */
export type Band = { laagste: string; mediaan: string; hoogste: string; jaren: number[] };
export type Schaalpunt = { waarde: string; naam: string; leeftijd: string };

const getal = (w: string | number) => percentage(Number(w));
const [RAND, LIJN, STRAAL] = [12, 80, 8];

/** De laatste koers / winst op een schaal vanaf nul, naast de band van de eigen historie. */
export function Winstschaal({ punt, band }: { punt?: Schaalpunt; band?: Band }) {
  const [svg, breed] = useBreedte(640);
  if (!punt && !band) return null;
  const smal = breed < 480;
  const max = Math.max(Number(punt?.waarde ?? 0), Number(band?.hoogste ?? 0)) * 1.04;
  const x = (w: string | number) => RAND + Number(w) / max * (breed - 2 * RAND);
  /** Een gecentreerde tekst van ongeveer deze breedte blijft binnen de tegel. */
  const binnen = (plek: number, breedte: number) => Math.min(Math.max(plek, breedte / 2), breed - breedte / 2);
  const stap = rondeStap(max / (smal ? 3 : 6));
  const streepjes = Array.from({ length: Math.floor(max / stap) + 1 }, (_, i) => i * stap);
  const midden = band && binnen(x(band.mediaan), 76);
  const historie = band && `eigen historie ${jarenreeks(band.jaren)}: ${getal(band.laagste)} tot ${getal(band.hoogste)}`;
  // Op een smal scherm staan de waarde en de naam van het punt in de regel eronder.
  const inBeeld = smal ? undefined : punt;
  const boven = inBeeld ? 0 : 38;

  return <>
    <svg ref={svg} viewBox={`0 ${boven} ${breed} ${(inBeeld ? 162 : 122) - boven}`} height={(inBeeld ? 162 : 122) - boven} className={styles.index} role="img"
      aria-label={`Koers / winst op een schaal vanaf nul.${punt ? ` ${getal(punt.waarde)} op de ${punt.naam}, ${punt.leeftijd}.` : ""}${
        band ? ` De ${historie}, met ${getal(band.mediaan)} in het midden.` : ""}`}>
      {band && <>
        <rect x={x(band.laagste)} width={x(band.hoogste) - x(band.laagste)} y={LIJN - 18} height={36} rx={4} className={styles.schaalband}/>
        <text x={Math.min(x(band.laagste), breed - historie!.length * 6.6)} y={LIJN - 24}>{historie}</text>
      </>}
      <line x1={RAND} x2={breed - RAND} y1={LIJN} y2={LIJN} className={styles.nullijn}/>
      {streepjes.map(w => <g key={w}>
        <line x1={x(w)} x2={x(w)} y1={LIJN - 6} y2={LIJN + 6} className={styles.nullijn}/>
        {(midden == null || Math.abs(x(w) - midden) > 52) && <text x={x(w)} y={LIJN + 36} textAnchor="middle">{w.toLocaleString("nl-NL")}</text>}
      </g>)}
      {band && <>
        <line x1={x(band.mediaan)} x2={x(band.mediaan)} y1={LIJN - 18} y2={LIJN + 22} className={styles.minigemiddeld}/>
        <text x={midden} y={LIJN + 36} textAnchor="middle">midden {getal(band.mediaan)}</text>
      </>}
      {punt && <circle cx={x(punt.waarde)} cy={LIJN} r={STRAAL} className={styles.dichtpunt}/>}
      {inBeeld && <g textAnchor="middle">
        <text x={binnen(x(inBeeld.waarde), 64)} y={32} fontSize={20} className={styles.vet}>{getal(inBeeld.waarde)}</text>
        <text x={binnen(x(inBeeld.waarde), 150)} y={LIJN + 58} className={styles.naam}>{inBeeld.naam}</text>
        <text x={binnen(x(inBeeld.waarde), 150)} y={LIJN + 74}>{inBeeld.leeftijd}</text>
      </g>}
    </svg>
    {punt && smal && <span className={styles.schaalregel}>
      <svg width={16} height={16} aria-hidden="true"><circle cx={8} cy={8} r={7} className={styles.dichtpunt}/></svg>
      <b>{getal(punt.waarde)}</b> <span>{punt.naam}<br/><small className="muted">{punt.leeftijd}</small></span>
    </span>}
  </>;
}
