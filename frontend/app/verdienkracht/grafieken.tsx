import { useEffect, useRef, useState } from "react";
import styles from "../verdienkracht.module.css";

/** Eén staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje.
    Met een geheel staat elke staaf in een kader van die hoogte. */
export function Staven({ staven, hoogte = 64, geheel = 0, eenRij = false }: {
  hoogte?: number;
  eenRij?: boolean;
  geheel?: number;
  staven: { jaar: number; waarde?: string | null; tekst?: string; breuk?: boolean; klasse?: string }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(geheel, ...waarden);
  const min = Math.min(0, ...waarden);
  const schaal = hoogte / (max - min || 1);
  const nul = 28 + max * schaal;

  return <ol className={`${styles.staven}${eenRij ? ` ${styles.eenrij}` : ""}`}>
    {staven.map(({ jaar, waarde, tekst, breuk, klasse }) => {
      const getal = waarde == null ? undefined : Number(waarde);
      const lengte = Math.abs(getal ?? 0) * schaal;
      const onder = getal != null && getal < 0;
      return <li key={jaar} className={breuk ? styles.breuk : undefined}>
        <div className={styles.vak} style={{ height: hoogte + (min < 0 ? 56 : 32) }}>
          <i className={styles.nul} style={{ top: nul }}/>
          {getal != null && geheel > 0 && <i className={styles.geheel}
            style={{ top: nul - geheel * schaal, height: geheel * schaal }}/>}
          {getal != null && <i className={`${styles.staaf} ${klasse ?? ""}`}
            style={{ top: onder ? nul : nul - lengte, height: Math.max(lengte, 1) }}/>}
          <span style={{ top: onder ? nul + lengte + 4 : nul - Math.max(lengte, getal == null ? 0 : geheel * schaal) - 25 }}>{getal == null ? "—" : tekst}</span>
        </div>
        {jaar}
      </li>;
    })}
  </ol>;
}

/** Breedte van het element in pixels, zodat tekst in een SVG op elk scherm even groot blijft. */
export function useBreedte(standaard: number) {
  const ref = useRef<SVGSVGElement>(null);
  const [breedte, zetBreedte] = useState(standaard);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const waarnemer = new ResizeObserver(([meting]) => {
      if (meting) zetBreedte(Math.max(280, Math.round(meting.contentRect.width)));
    });
    waarnemer.observe(element);
    return () => waarnemer.disconnect();
  }, []);
  return [ref, breedte] as const;
}

/** Smalle grafiek: staande staven vanaf één nullijn; jaar- en bedraglabels staan verticaal en passen zo in elke kolom. */
export function Smal({ staven }: { staven: { jaar: number; waarde?: string | null; tekst?: string; klasse?: string }[] }) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const hoog = Math.max(0, ...waarden);
  const laag = Math.min(0, ...waarden);
  const [plot, label] = [120, 64];
  const schaal = plot / (hoog - laag || 1);
  const nul = label + hoog * schaal;
  const totaal = nul + Math.abs(laag) * schaal + (laag < 0 ? label : 8);
  return <ol className={styles.smal}>
    {staven.map(({ jaar, waarde, tekst, klasse }) => {
      const getal = waarde == null ? undefined : Number(waarde);
      const lengte = Math.abs(getal ?? 0) * schaal;
      const onder = getal != null && getal < 0;
      return <li key={jaar}>
        <div className={styles.vak} style={{ height: totaal }}>
          <i className={styles.nul} style={{ top: nul }}/>
          {getal != null && <i className={`${styles.staaf} ${klasse ?? ""}`}
            style={{ top: onder ? nul : nul - lengte, height: Math.max(lengte, 1) }}/>}
          {/* Een gedraaid ▼ wijst omhoog: hier geven de neerwaartse staaf en het minteken de richting. */}
          {getal == null ? <span className={styles.leeg} style={{ top: nul - 20 }}>—</span>
            : <span className={styles.staand_label} style={onder ? { top: nul + lengte + 4 } : { bottom: totaal - (nul - lengte) + 4 }}>
              {tekst?.replace(/^[▲▼] /, "")}</span>}
        </div>
        <span className={styles.staand_label}>{jaar}</span>
      </li>;
    })}
  </ol>;
}
