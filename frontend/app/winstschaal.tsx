import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { jarenreeks, klein, percentage } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Koers / winst aan het eind van eerdere boekjaren op één soort winst; `naam` zegt welke. */
export type Band = { naam: string; laagste: string; mediaan: string; hoogste: string; jaren: number[] };
export type Schaalpunt = { waarde: string; naam: string; leeftijd?: string;
  /** `twaalf`: een som van gemelde perioden, open en gestreept als zij geschat is; `gemiddeld`: licht gevuld; anders dicht. */
  soort: "jaar" | "twaalf" | "gemiddeld";
  /** Met een ongeveerteken. */
  geschat?: boolean;
  grens?: "minstens" | "hoogstens";
  /** De waarde en de naam in woorden, als die afwijken van wat hier vanzelf volgt. */
  getal?: string; voluit?: string };

const getal = (w: string | number) => percentage(Number(w));
const metCirca = (p: Schaalpunt) => `${p.grens ? `${p.grens} ` : ""}${p.geschat ? "≈ " : ""}${p.getal ?? getal(p.waarde)}`;
const soort = (p: Schaalpunt) => ({ jaar: styles.dichtpunt, twaalf: p.geschat ? styles.geschatpunt : styles.dichtpunt, gemiddeld: styles.gemiddeldpunt })[p.soort];
const [RAND, STRAAL, RIJ] = [12, 8, 66];

/** De laatste koers / winst op een schaal vanaf nul, met een punt per winst, naast de banden van de eigen historie. Elke band heeft een
    eigen rij op dezelfde schaal, en elk punt staat in elke rij op dezelfde plek. */
export function Winstschaal({ punten, banden }: { punten: Schaalpunt[]; banden: Band[] }) {
  const [svg, breed] = useBreedte(640);
  if (!punten.length && !banden.length) return null;
  const smal = breed < 480;
  // De tekst van een band staat links van haar rij, op een smal scherm erboven.
  const links = banden.length && !smal ? 232 : RAND;
  const max = Math.max(...punten.map(p => Number(p.waarde)), ...banden.map(b => Number(b.hoogste))) * 1.04;
  const x = (w: string | number) => links + Number(w) / max * (breed - links - RAND);
  /** Een gecentreerde tekst van ongeveer deze breedte blijft binnen de tegel. */
  const binnen = (plek: number, breedte: number) => Math.min(Math.max(plek, breedte / 2), breed - breedte / 2);
  const stap = rondeStap(max / (smal ? 3 : 6));
  const streepjes = Array.from({ length: Math.floor(max / stap) + 1 }, (_, i) => i * stap);
  // Op een smal scherm staan de waarde en de naam van elk punt in de regels eronder.
  const inBeeld = smal ? [] : plaats(punten, x, binnen);
  const boven = inBeeld.length ? 42 : 0;
  const rijhoogte = RIJ + (smal && banden.length ? 30 : 0);
  const lijnen = (banden.length ? banden : [undefined]).map((band, i) => ({ band, y: boven + rijhoogte * (i + 1) - 28 }));
  const as = lijnen.at(-1)!.y + 28;
  const hoogte = as + (inBeeld.length ? 66 + Math.max(...inBeeld.map(p => p.zakt)) : 22);
  const reeks = (b: Band) => `${getal(b.laagste)} tot ${getal(b.hoogste)}`;

  return <>
    <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
      aria-label={`Koers / winst op een schaal vanaf nul.${punten.map(p => ` ${metCirca(p)} op de ${p.voluit ?? p.naam}${p.leeftijd ? `, ${p.leeftijd}` : ""}.`).join("")}${
        banden.map(b => ` Eigen historie ${klein(b.naam)}, ${jarenreeks(b.jaren)}: ${reeks(b)}, met ${getal(b.mediaan)} in het midden.`).join("")}`}>
      {inBeeld.map(p => <line key={p.naam} x1={x(p.waarde)} x2={x(p.waarde)} y1={boven} y2={as} className={styles.peillijn}/>)}
      {lijnen.map(({ band, y }) => <g key={band?.naam ?? ""}>
        {band && <>
          {/* Een regel breekt hier niet af: de jaren staan los van de getallen, zodat ook een onderbroken reeks past. */}
          <g transform={`translate(0 ${smal ? y - 55 : y - 14})`}>
            <text className={styles.naam}>{band.naam}</text>
            <text y={17}>{jarenreeks(band.jaren)}</text>
            <text y={34}>{reeks(band)} · midden <tspan className={styles.vet}>{getal(band.mediaan)}</tspan></text>
          </g>
          <rect x={x(band.laagste)} width={x(band.hoogste) - x(band.laagste)} y={y - 14} height={28} rx={4} className={styles.schaalband}/>
        </>}
        <line x1={links} x2={breed - RAND} y1={y} y2={y} className={styles.nullijn}/>
        {band && <line x1={x(band.mediaan)} x2={x(band.mediaan)} y1={y - 18} y2={y + 18} className={styles.minigemiddeld}/>}
        {punten.map(p => <circle key={p.naam} cx={x(p.waarde)} cy={y} r={STRAAL} className={soort(p)}/>)}
      </g>)}
      {streepjes.map(w => <text key={w} x={x(w)} y={as + 14} textAnchor="middle">{w.toLocaleString("nl-NL")}</text>)}
      {inBeeld.map(p => <g key={p.naam} textAnchor="middle">
        <text x={p.boven} y={32} fontSize={20} className={styles.vet}>{metCirca(p)}</text>
        <text x={p.onder} y={as + 38 + p.zakt} className={styles.naam}>{p.naam}</text>
        {p.leeftijd && <text x={p.onder} y={as + 54 + p.zakt}>{p.leeftijd}</text>}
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
