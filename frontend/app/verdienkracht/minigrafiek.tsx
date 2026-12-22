import { useBreedte, vrijePlek, type Punt, type Vak } from "./grafieken";
import { punt } from "./notatie";
import styles from "../verdienkracht.module.css";

/** Eén jaar in een tegel. Met `winst` staat er een punt tegenover een streep, anders hoort het punt bij een lijn. */
export type Minijaar = { jaar: number; waarde?: number; winst?: number;
  /** Een open punt en, in een lijn, een gestippeld stuk ernaartoe. */
  open?: boolean;
  /** Of de lijn van het vorige jaar hier doorloopt. */
  sluitAan?: boolean };

/** Eén waarde heeft geen verloop. */
export const heeftVerloop = (jaren: Minijaar[]) => jaren.filter(j => j.waarde != null).length > 1;

const [PLOT, REGEL] = [56, 12];

/** Het verloop in een tegel, vanaf nul en zonder waarden bij de punten; het label noemt ze allemaal. */
export function Minigrafiek({ jaren, gemiddeld, uitschieters = [], allePunten, label }: {
  jaren: Minijaar[]; gemiddeld?: number; uitschieters?: number[]; allePunten?: boolean; label: string;
}) {
  const [svg, breed] = useBreedte(220, 100);
  const kolom = breed / jaren.length;
  const waarden = jaren.flatMap(j => [j.waarde, j.winst]).concat(gemiddeld).filter(w => w != null);
  const [hoog, laag] = [Math.max(0, ...waarden), Math.min(0, ...waarden)];
  const y = (w: number) => (hoog - w) / (hoog - laag || 1) * PLOT;
  const punten = jaren.flatMap((j, i) => j.waarde == null ? [] : [{ ...j, i, waarde: j.waarde, x: (i + 0.5) * kolom, y: y(j.waarde) }]);
  const paren = punten.some(p => p.winst != null);
  const stukken = paren ? [] : punten.slice(1).flatMap((p, n) => p.sluitAan && punten[n]!.i === p.i - 1 ? [[punten[n]!, p] as const] : []);
  const lijnen: Punt[][] = stukken.map(([a, b]) => [[a.x, a.y], [b.x, b.y]]);
  const straal = Math.min(4, kolom * 0.3);
  /** Een jaar zonder lijn naar een buurjaar is alleen als punt te zien. */
  const los = (p: typeof punten[number]) => !stukken.some(([a, b]) => a === p || b === p);

  // Het jaartal van een uitschieter staat aan de buitenkant van zijn punt, het gemiddelde waar het dicht bij zijn lijn past.
  const bezet: Vak[] = punten.map(p => ({ x: p.x, y: p.y, b: 2 * straal, h: 2 * straal }));
  const jaartallen = punten.filter(p => uitschieters.includes(p.jaar)).map(p => {
    const kant = p.waarde >= (gemiddeld ?? 0) ? -1 : 1;
    const vak = vrijePlek({ tekst: String(p.jaar), x: Math.min(Math.max(p.x, 14), breed - 14), y: p.y + kant * (straal + 6), b: 28, h: REGEL - 2 },
      kant, lijnen, bezet);
    bezet.push(vak);
    return vak;
  });
  const gem = gemiddeld == null ? [] : [gemiddeldLabel(`gem. ${punt(gemiddeld)}%`, y(gemiddeld))];

  function gemiddeldLabel(tekst: string, lijn: number) {
    const b = tekst.length * 7;
    const plekken = [1, 0.75, 0.5, 0.25, 0].flatMap(deel => ([-1, 1] as const).map(kant => {
      const vak = vrijePlek({ tekst, x: b / 2 + deel * (breed - b), y: lijn + kant * (REGEL / 2 + 1), b, h: REGEL - 2 }, kant, lijnen, bezet);
      return { vak, ver: Math.abs(vak.y - lijn) + (1 - deel) * 4 };
    }));
    return plekken.reduce((a, c) => c.ver < a.ver ? c : a).vak;
  }

  const labels = [...jaartallen, ...gem];
  const boven = Math.max(14, ...labels.map(l => REGEL / 2 - l.y));
  const onder = Math.max(6, ...labels.map(l => l.y + REGEL / 2 - PLOT));
  const hoogte = boven + PLOT + onder + 14;
  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.mini} role="img" aria-label={label}>
    <rect x={breed - kolom} width={kolom} height={hoogte - 14} className={styles.nieuwstejaar}/>
    <g transform={`translate(0 ${boven})`}>
      {laag < 0 && <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>}
      {gemiddeld != null && <line x1={0} x2={breed} y1={y(gemiddeld)} y2={y(gemiddeld)} className={styles.minigemiddeld}/>}
      {stukken.map(([a, b]) => <line key={b.jaar} x1={a.x} y1={a.y} x2={b.x} y2={b.y}
        className={`${styles.minilijn} ${b.open ? styles.gestippeld : ""}`}/>)}
      {punten.map(p => <g key={p.jaar}>
        {p.winst != null && <>
          <line x1={p.x} x2={p.x} y1={p.y} y2={y(p.winst)} className={`${styles.miniverschil} ${p.open ? styles.gestippeld : ""}`}/>
          <line x1={p.x - straal * 1.8} x2={p.x + straal * 1.8} y1={y(p.winst)} y2={y(p.winst)} className={styles.miniwinst}/>
        </>}
        {(allePunten || p.i === jaren.length - 1 || los(p)) && <circle cx={p.x} cy={p.y} r={straal}
          className={p.open ? styles.openpunt : styles.dichtpunt}/>}
      </g>)}
      {labels.map(l => <text key={l.tekst} x={l.x} y={l.y + 4} textAnchor="middle" className={styles.minilabel}>{l.tekst}</text>)}
    </g>
    <text x={0} y={hoogte - 2}>{jaren[0]?.jaar}</text>
    <text x={breed} y={hoogte - 2} textAnchor="end">{jaren.at(-1)?.jaar}</text>
  </svg>;
}
