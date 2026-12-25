import { perAandeel } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Zonder `waarde` blijft het jaartal staan, zonder staaf. */
export type Staaf = { jaar: number; waarde?: string; geschat?: boolean; grens?: "minstens" | "hoogstens" };

const [PLOT, TOP, LETTER] = [66, 18, 7];
export const eps = (w: string) => perAandeel(w, "").trim();
const label = (s: Staaf) => `${s.grens ? s.grens === "minstens" ? "≥ " : "≤ " : ""}${s.geschat ? "≈ " : ""}${eps(s.waarde!)}`;
/** De smalste kolommen waarin elke waarde naast haar buren past. */
export const staafruimte = (staven: Staaf[]) => staven.length * (Math.max(...staven.map(s => s.waarde == null ? 4 : label(s).length)) * LETTER + 4);

/** Winst per aandeel als staven vanaf nul: de laatste donker, eerdere licht, een verlies gearceerd onder de nullijn. `id` is uniek op de pagina. */
export function Winststaven({ id, staven, breed, plot = PLOT, gemiddeld, label: beschrijving }: {
  id: string; staven: Staaf[]; breed: number; plot?: number; gemiddeld?: string; label: string;
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  const y = (w: number) => TOP + (hoog - w) / (hoog - laag || 1) * plot;
  // Een waarde onder de nullijn heeft daar ook haar getal; het jaartal schuift dan op.
  const onder = TOP + plot + (laag < 0 ? 16 : 0) + 16;
  const kolom = breed / staven.length;
  // Breed genoeg voor een waarde in de staaf, met ruimte tussen de staven.
  const langste = Math.max(...staven.map(s => s.waarde == null ? 0 : label(s).length)) * LETTER + 4;
  const staaf = Math.max(Math.min(40, kolom * 0.7), Math.min(langste, kolom - 6));
  const lijn = gemiddeld == null ? undefined : y(Number(gemiddeld));

  return <svg viewBox={`0 0 ${breed} ${onder + 5}`} width={breed} height={onder + 5} className={styles.index} role="img" aria-label={beschrijving}>
    <defs><pattern id={id} width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="3" height="6" className={styles.kas_vrij}/></pattern></defs>
    {staven.map((s, i) => {
      const midden = kolom * (i + 0.5), w = s.waarde == null ? undefined : Number(s.waarde), nieuwste = i === staven.length - 1;
      return <g key={s.jaar} textAnchor="middle">
        {w != null && <rect x={midden - staaf / 2} width={staaf} y={Math.min(y(0), y(w))} height={Math.abs(y(w) - y(0))}
          className={w < 0 ? undefined : nieuwste ? styles.kas_vrij : styles.kas_op} fill={w < 0 ? `url(#${id})` : undefined}/>}
        {w == null && <text x={midden} y={y(0) - 5} className={styles.ontbreektekst}>open</text>}
        <text x={midden} y={onder} className={nieuwste ? styles.vet : undefined}>{s.jaar}</text>
      </g>;
    })}
    <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
    {lijn != null && <line x1={0} x2={breed} y1={lijn} y2={lijn} className={styles.minigemiddeld}/>}
    {staven.map((s, i) => {
      if (s.waarde == null) return null;
      const w = Number(s.waarde), top = y(w);
      // Een waarde die de streeplijn zou raken, staat in de staaf; past zij daar niet, dan voorbij de lijn.
      const raakt = lijn != null && (w < 0 ? lijn > top - 2 && lijn < top + 18 : lijn > top - 18 && lijn < top + 2);
      const binnen = raakt && w >= 0 && y(0) - top >= 20;
      const plek = binnen ? top + 15 : w < 0 ? (raakt ? lijn! : top) + 14 : (raakt ? Math.min(lijn!, top) : top) - 5;
      return <text key={s.jaar} x={kolom * (i + 0.5)} y={plek} textAnchor="middle"
        className={binnen ? i === staven.length - 1 ? styles.opdonker : styles.oplicht : styles.waardelabel}>{label(s)}</text>;
    })}
  </svg>;
}
