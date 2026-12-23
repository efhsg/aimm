import { useLayoutEffect, useState } from "react";
import { reeksregel, useTekstvorm } from "../tekstvorm";
import styles from "../verdienkracht.module.css";

/** Eén staaf per jaar op een gedeelde schaal vanaf nul; zonder waarde staat er een streepje.
    Met een geheel staat elke staaf in een kader van die hoogte. */
export function Staven({ staven, hoogte = 64, geheel = 0 }: {
  hoogte?: number;
  geheel?: number;
  staven: { jaar: number; waarde?: string | null; tekst?: string; breuk?: boolean; klasse?: string }[];
}) {
  const alsTekst = useTekstvorm();
  if (alsTekst) return <p>{reeksregel(staven.map(s => [s.jaar, s.tekst ?? "open"]))}</p>;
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
export function useBreedte<T extends Element = SVGSVGElement>(standaard: number, minimum = 280) {
  // Het element als state: verschijnt het pas later, bijvoorbeeld na een verversing, dan start de meting alsnog.
  const [element, ref] = useState<T | null>(null);
  const [breedte, zetBreedte] = useState(standaard);
  // Vóór de eerste weergave gemeten, zodat een smal scherm niet eerst de standaardbreedte toont.
  useLayoutEffect(() => {
    if (!element) return;
    const meet = (w: number) => zetBreedte(Math.max(minimum, Math.round(w)));
    meet(element.getBoundingClientRect().width);
    const waarnemer = new ResizeObserver(([meting]) => {
      if (meting) meet(meting.contentRect.width);
    });
    waarnemer.observe(element);
    return () => waarnemer.disconnect();
  }, [element, minimum]);
  return [ref, breedte] as const;
}

/** 1, 2 of 5 maal een macht van tien, zodat de rasterlijnen op ronde waarden liggen. */
export function rondeStap(ruw: number) {
  if (!(ruw > 0)) return 1;
  const macht = 10 ** Math.floor(Math.log10(ruw));
  return [1, 2, 5, 10].map(f => f * macht).find(s => s >= ruw) ?? 10 * macht;
}

export type Punt = readonly [x: number, y: number];
/** Een rechthoek om zijn midden. */
export type Vak = { x: number; y: number; b: number; h: number };

/** Tussen welke hoogten een lijnstuk loopt binnen de breedte van een vak; niets als het ernaast ligt. */
function binnenBreedte(vak: Vak, een: Punt, ander: Punt) {
  const [p, q] = een[0] <= ander[0] ? [een, ander] : [ander, een];
  const [a, c] = [Math.max(vak.x - vak.b / 2, p[0]), Math.min(vak.x + vak.b / 2, q[0])];
  if (a > c) return [];
  const op = (x: number) => p[1] + (x - p[0]) / (q[0] - p[0]) * (q[1] - p[1]);
  const [y1, y2] = p[0] === q[0] ? [p[1], q[1]] : [op(a), op(c)];
  return [[Math.min(y1, y2), Math.max(y1, y2)] as const];
}

const hoogten = (vak: Vak, lijnen: Punt[][]) =>
  lijnen.flatMap(lijn => lijn.slice(1).flatMap((q, i) => binnenBreedte(vak, lijn[i]!, q)));

const overlapt = (vak: Vak, y: number, [boven, onder]: readonly [number, number]) => boven < y + vak.h / 2 && onder > y - vak.h / 2;

/** Of een lijn door het vak loopt. */
export const raaktLijn = (vak: Vak, lijnen: Punt[][]) => hoogten(vak, lijnen).some(h => overlapt(vak, vak.y, h));

/** Schuift een label langs zijn eigen kolom naar buiten (-1 omhoog, 1 omlaag) tot het geen lijn, punt of ander label raakt. */
export function vrijePlek<T extends Vak>(vak: T, kant: -1 | 1, lijnen: Punt[][], vakken: Vak[]): T {
  const bezet = [
    ...vakken.filter(v => Math.abs(v.x - vak.x) < (v.b + vak.b) / 2).map(v => [v.y - v.h / 2, v.y + v.h / 2] as const),
    ...hoogten(vak, lijnen),
  ];
  let y = vak.y;
  while (bezet.some(h => overlapt(vak, y, h))) y += kant;
  return { ...vak, y };
}
