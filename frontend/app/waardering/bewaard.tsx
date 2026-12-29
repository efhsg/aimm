import { useRef } from "react";
import { dag, opsomming, ophaaldatum, perAandeel } from "../verdienkracht/notatie";
import type { Bewaard } from "./gegevens";
import type { Invoer } from "./model";
import styles from "./waardering.module.css";

/** Waaraan de belegger een bewaarde berekening herkent; de naam staat voorop. */
export const kenmerken = (w: Bewaard) => [w.naam || (w.soort === "eigen" ? "eigen verwachting" : w.soort === "rekenproef" ? "rekenproef" : `berekening ${w.id}`), `bewaard op ${ophaaldatum(w.bewaard_op, "short")}`,
  w.koers && `koers ${perAandeel(w.koers, w.koersvaluta ?? "(valuta onbekend)")}${w.koersdatum ? ` van ${dag(w.koersdatum)}` : ""}`, w.horizon && `horizon ${w.horizon} jaar`,
  w.ontbreekt.length > 0 && `niet te lezen: ${opsomming.format(w.ontbreekt)}`].filter(Boolean) as string[];

/** Wat voor berekening dit is. Is dat bij een bewaarde berekening niet te lezen, dan staat dat er. */
export const Soort = ({ soort, rekenproef }: { soort: Invoer["soort"]; rekenproef: string }) =>
  soort === "rekenproef" ? <mark>{rekenproef}</mark> : soort === "eigen" ? "eigen verwachting" : <strong>soort onbekend</strong>;

/** Kiest een bewaarde berekening. Geen select: een telefoon kapt lange opties af, en dan is vóór het kiezen niet te zien welke het is.
    `leeg`: de keuze voor geen berekening, als die er is. */
export function Berekeningkeuze({ titel, bewaard, gekozen, kies, leeg, bezig }: {
  titel: string; bewaard: Bewaard[]; gekozen?: number; kies: (id?: number) => void; leeg?: string; bezig?: boolean;
}) {
  const vak = useRef<HTMLDetailsElement>(null);
  const opties: [number | undefined, string[]][] = [...(leeg ? [[undefined, [leeg]] as [undefined, string[]]] : []), ...bewaard.map((w): [number, string[]] => [w.id, kenmerken(w)])];
  const neem = (id?: number) => {
    vak.current!.open = false;
    vak.current!.querySelector("summary")!.focus();
    if (id !== gekozen) kies(id);
  };
  return <details ref={vak} className={styles.berekeningen}>
    <summary className="btn">{titel}<span aria-hidden="true">▾</span></summary>
    <ul>{opties.map(([id, [naam, ...rest]]) => <li key={id ?? "leeg"}>
      <button type="button" disabled={bezig} aria-current={id === gekozen || undefined} onClick={() => neem(id)}>
        <span>{id === gekozen && "✓ "}{naam}</span>{rest.length > 0 && <small className="muted">{rest.join(" · ")}</small>}</button></li>)}</ul>
  </details>;
}
