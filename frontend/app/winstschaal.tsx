import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { jarenreeks, percentage } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Koers / winst aan het eind van eerdere boekjaren, op de winst van het jaar zelf. */
export type Band = { laagste: string; mediaan: string; hoogste: string; jaren: number[] };
export type Schaalpunt = { waarde: string; naam: string; leeftijd?: string;
  /** `twaalf`: een som van gemelde perioden, open en gestreept; `gemiddeld`: licht gevuld; anders dicht. */
  soort: "jaar" | "twaalf" | "gemiddeld";
  /** Met een ongeveerteken. */
  geschat?: boolean;
  /** De waarde en de naam in woorden, als die afwijken van wat hier vanzelf volgt. */
  getal?: string; voluit?: string };

const getal = (w: string | number) => percentage(Number(w));
const metCirca = (p: Schaalpunt) => `${p.geschat ? "≈ " : ""}${p.getal ?? getal(p.waarde)}`;
const soort = (p: Schaalpunt) => ({ jaar: styles.dichtpunt, twaalf: styles.geschatpunt, gemiddeld: styles.gemiddeldpunt })[p.soort];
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
      aria-label={`Koers / winst op een schaal vanaf nul.${punten.map(p => ` ${metCirca(p)} op de ${p.voluit ?? p.naam}${p.leeftijd ? `, ${p.leeftijd}` : ""}.`).join("")}${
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
        {p.leeftijd && <text x={p.onder} y={LIJN + 74 + p.zakt}>{p.leeftijd}</text>}
      </g>)}
    </svg>
    {smal && punten.map(p => <span key={p.naam} className={styles.schaalregel}>
      <svg width={18} height={18} aria-hidden="true"><circle cx={9} cy={9} r={7} className={soort(p)}/></svg>
      <b>{metCirca(p)}</b> <span>{p.naam}{p.leeftijd && <><br/><small className="muted">{p.leeftijd}</small></>}</span>
    </span>)}
  </>;
}

const TUSSEN = 12;

/** Van links naar rechts de plek van waarde en naam. Waarden wijken opzij uit; een naam zakt tot hij geen andere naam raakt. */
function plaats(punten: Schaalpunt[], x: (w: string) => number, binnen: (plek: number, breedte: number) => number) {
  const rij = punten.toSorted((a, b) => Number(a.waarde) - Number(b.waarde)).map(p => ({ ...p,
    naambreedte: Math.max(p.naam.length, p.leeftijd?.length ?? 0) * 7, waardebreedte: metCirca(p).length * 12.5 }));
  // Elke waarde minus de ruimte van haar voorgangers: waar die daalt, raken buren elkaar en delen zij hun gemiddelde plek.
  const ruimte = rij.map((_, i) => rij.slice(1, i + 1).reduce((som, p, n) => som + (rij[n]!.waardebreedte + p.waardebreedte) / 2 + TUSSEN, 0));
  const groepen: { som: number; aantal: number }[] = [];
  rij.forEach((p, i) => {
    let groep = { som: x(p.waarde) - ruimte[i]!, aantal: 1 };
    for (let vorig = groepen.at(-1); vorig && vorig.som / vorig.aantal > groep.som / groep.aantal; vorig = groepen.at(-1)) {
      groep = { som: vorig.som + groep.som, aantal: vorig.aantal + groep.aantal };
      groepen.pop();
    }
    groepen.push(groep);
  });
  const plekken = groepen.flatMap(g => Array.from({ length: g.aantal }, () => g.som / g.aantal));
  // Binnen de tegel: links tellen de eerste waarden, rechts de laatste, telkens met hun onderlinge ruimte.
  const eerste = (rij[0]?.waardebreedte ?? 0) / 2;
  const laatste = binnen(Infinity, rij.at(-1)?.waardebreedte ?? 0) - (ruimte.at(-1) ?? 0);
  const rechts: number[] = [];
  return rij.map((p, i) => {
    const onder = binnen(x(p.waarde), p.naambreedte);
    const vrij = rechts.findIndex(r => onder - p.naambreedte / 2 >= r + TUSSEN);
    const regel = vrij < 0 ? rechts.length : vrij;
    rechts[regel] = onder + p.naambreedte / 2;
    return { ...p, boven: Math.max(eerste, Math.min(plekken[i]!, laatste)) + ruimte[i]!, onder, zakt: regel * 36 };
  });
}
