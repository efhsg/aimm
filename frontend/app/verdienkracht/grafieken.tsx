import { useLayoutEffect, useState } from "react";
import styles from "../verdienkracht.module.css";

/** Eén staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje.
    Met een geheel staat elke staaf in een kader van die hoogte. */
export function Staven({ staven, hoogte = 64, geheel = 0 }: {
  hoogte?: number;
  geheel?: number;
  staven: { jaar: number; waarde?: string | null; tekst?: string; breuk?: boolean; klasse?: string }[];
}) {
  const waarden = staven.flatMap(s => s.waarde == null ? [] : [Number(s.waarde)]);
  const max = Math.max(geheel, ...waarden);
  const min = Math.min(0, ...waarden);
  const schaal = hoogte / (max - min || 1);
  const nul = 28 + max * schaal;

  return <ol className={styles.staven}>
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

/** Breedte van het element in pixels, zodat tekst op elk scherm even groot blijft. */
export function useBreedte<T extends Element = SVGSVGElement>(standaard: number) {
  // Het element als state: verschijnt het pas later, bijvoorbeeld na een verversing, dan start de meting alsnog.
  const [element, ref] = useState<T | null>(null);
  const [breedte, zetBreedte] = useState(standaard);
  // Vóór de eerste weergave gemeten, zodat een smal scherm niet eerst de standaardbreedte toont.
  useLayoutEffect(() => {
    if (!element) return;
    const meet = (w: number) => zetBreedte(Math.max(280, Math.round(w)));
    meet(element.getBoundingClientRect().width);
    const waarnemer = new ResizeObserver(([meting]) => {
      if (meting) meet(meting.contentRect.width);
    });
    waarnemer.observe(element);
    return () => waarnemer.disconnect();
  }, [element]);
  return [ref, breedte] as const;
}

/** 1, 2 of 5 maal een macht van tien, zodat de rasterlijnen op ronde waarden liggen. */
export function rondeStap(ruw: number) {
  if (!(ruw > 0)) return 1;
  const macht = 10 ** Math.floor(Math.log10(ruw));
  return [1, 2, 5, 10].map(f => f * macht).find(s => s >= ruw) ?? 10 * macht;
}
