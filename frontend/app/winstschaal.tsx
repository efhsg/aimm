import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { jarenreeks, percentage } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Koers / winst aan het eind van eerdere boekjaren, op de winst van het jaar zelf. */
export type Band = { laagste: string; mediaan: string; hoogste: string; jaren: number[] };
export type Schaalpunt = { waarde: string; naam: string; leeftijd: string;
  /** Een som van gemelde perioden: open, gestreept en met een ongeveerteken. */
  geschat?: boolean };

const getal = (w: string | number) => percentage(Number(w));
const metCirca = (p: Schaalpunt) => `${p.geschat ? "≈ " : ""}${getal(p.waarde)}`;
const soort = (p: Schaalpunt) => p.geschat ? styles.geschatpunt : styles.dichtpunt;
const [RAND, LIJN, STRAAL] = [12, 80, 8];

/** De laatste koers / winst op een schaal vanaf nul, met een punt per winst, naast de band van de eigen historie. */
export function Winstschaal({ punten, band }: { punten: Schaalpunt[]; band?: Band }) {
  const [svg, breed] = useBreedte(640);
  if (!punten.length && !band) return null;
  const smal = breed < 480;
  const max = Math.max(...punten.map(p => Number(p.waarde)), Number(band?.hoogste ?? 0)) * 1.04;
  const x = (w: string | number) => RAND + Number(w) / max * (breed - 2 * RAND);
  /** Een gecentreerde tekst van ongeveer deze breedte blijft binnen de tegel. */
  const binnen = (plek: number, breedte: number) => Math.min(Math.max(plek, breedte / 2), breed - breedte / 2);
  const stap = rondeStap(max / (smal ? 3 : 6));
  const streepjes = Array.from({ length: Math.floor(max / stap) + 1 }, (_, i) => i * stap);
  const midden = band && binnen(x(band.mediaan), 76);
  const historie = band && `eigen historie ${jarenreeks(band.jaren)}: ${getal(band.laagste)} tot ${getal(band.hoogste)}`;
  // Op een smal scherm staan de waarde en de naam van elk punt in de regels eronder.
  const inBeeld = smal ? [] : plaats(punten, x, binnen);
  const boven = inBeeld.length ? 0 : 38;
  const hoogte = (inBeeld.length ? 162 + Math.max(...inBeeld.map(p => p.zakt)) : 122) - boven;

  return <>
    <svg ref={svg} viewBox={`0 ${boven} ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
      aria-label={`Koers / winst op een schaal vanaf nul.${punten.map(p => ` ${metCirca(p)} op de ${p.naam}, ${p.leeftijd}.`).join("")}${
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
      {punten.map(p => <circle key={p.naam} cx={x(p.waarde)} cy={LIJN} r={STRAAL} className={soort(p)}/>)}
      {inBeeld.map(p => <g key={p.naam} textAnchor="middle">
        <text x={p.boven} y={32} fontSize={20} className={styles.vet}>{metCirca(p)}</text>
        <text x={p.onder} y={LIJN + 58 + p.zakt} className={styles.naam}>{p.naam}</text>
        <text x={p.onder} y={LIJN + 74 + p.zakt}>{p.leeftijd}</text>
      </g>)}
    </svg>
    {smal && punten.map(p => <span key={p.naam} className={styles.schaalregel}>
      <svg width={18} height={18} aria-hidden="true"><circle cx={9} cy={9} r={7} className={soort(p)}/></svg>
      <b>{metCirca(p)}</b> <span>{p.naam}<br/><small className="muted">{p.leeftijd}</small></span>
    </span>)}
  </>;
}

/** Van links naar rechts de plek van waarde en naam. Waarden wijken opzij uit; raken twee namen elkaar, dan zakt de tweede. */
function plaats(punten: Schaalpunt[], x: (w: string) => number, binnen: (plek: number, breedte: number) => number) {
  const uit: (Schaalpunt & { boven: number; onder: number; zakt: number; naambreedte: number; waardebreedte: number })[] = [];
  for (const p of punten.toSorted((a, b) => Number(a.waarde) - Number(b.waarde))) {
    const [naambreedte, waardebreedte] = [Math.max(p.naam.length, p.leeftijd.length) * 7, metCirca(p).length * 12.5];
    const nieuw = { ...p, naambreedte, waardebreedte, zakt: 0, boven: binnen(x(p.waarde), waardebreedte), onder: binnen(x(p.waarde), naambreedte) };
    const vorig = uit.at(-1);
    if (vorig) {
      const afstand = (vorig.waardebreedte + waardebreedte) / 2 + 12;
      if (nieuw.boven - vorig.boven < afstand) {
        nieuw.boven = binnen(binnen((vorig.boven + nieuw.boven - afstand) / 2, vorig.waardebreedte) + afstand, waardebreedte);
        vorig.boven = nieuw.boven - afstand;
      }
      if (nieuw.onder - vorig.onder < (vorig.naambreedte + naambreedte) / 2 + 12) nieuw.zakt = vorig.zakt ? 0 : 36;
    }
    uit.push(nieuw);
  }
  return uit;
}
