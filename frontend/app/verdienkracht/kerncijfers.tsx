import type { Periodecijfers } from "./model";
import { bereik, metTeken, miljoen, opsomming, percentage } from "./notatie";
import { Melding } from "../melding";
import styles from "../verdienkracht.module.css";

/** Bovenaan: elk kerncijfer met een vergelijkingspunt, zodat beter of slechter ook zonder kleur leesbaar is. */
export function Kerncijfers({ cijfers }: { cijfers: Periodecijfers }) {
  const { marge, rendement, kas_per_winst: kas, vrije_kasstroom: vrij } = cijfers;
  const [eerste, laatste] = cijfers.jaren;
  const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;
  return <>{cijfers.ontbrekend.map(m => <Melding key={m.invoer} soort="info" kop="Ontbreekt.">{m.tekst}</Melding>)}
  <ul className={styles.kerncijfers} aria-label={`Kerncijfers ${eerste}–${laatste}`}>
    <li className="card">
      <span className="muted">Operationele marge {marge.jaar}</span>
      {marge.waarde ? <strong>{percentage(Number(marge.waarde))}%</strong> : ontbreekt}
      {marge.reden && <small>{marge.reden}</small>}
      {marge.verschil != null
        ? <small>{metTeken(Number(marge.verschil), percentage(Math.abs(Number(marge.verschil))))} procentpunt
          ten opzichte van {marge.vorig_jaar} ({percentage(Number(marge.vorige))}%)</small>
        : marge.verschil_reden && <small>Vergelijking met {marge.vorig_jaar} niet vast te stellen: {marge.verschil_reden}</small>}
      {marge.voorbehoud && <small className={styles.voorbehoud}>Let op: {marge.voorbehoud}</small>}
      {marge.gemiddeld && <small>Gemiddeld {percentage(Number(marge.gemiddeld))}% over {bereik(marge.gemiddeld_jaren)}
        {Object.keys(marge.ontbreekt).length > 0 && ` (zonder ${opsomming.format(Object.keys(marge.ontbreekt))})`}</small>}
    </li>
    <li className="card">
      <span className="muted">Rendement op aangewend kapitaal {rendement.jaar}</span>
      {rendement.waarde ? <strong>{percentage(Number(rendement.waarde))}%</strong> : ontbreekt}
      {rendement.waarde_reden && <small>{rendement.waarde_reden}</small>}
      {rendement.eerste_jaar !== rendement.jaar && (rendement.eerste
        ? <small>In {rendement.eerste_jaar}: {percentage(Number(rendement.eerste))}%</small>
        : rendement.eerste_reden && <small>Vergelijking met {rendement.eerste_jaar} niet vast te stellen: {rendement.eerste_reden}</small>)}
    </li>
    <li className="card">
      <span className="muted">Operationele kasstroom / groepswinst {bereik(kas.jaren)}</span>
      {kas.verhouding ? <strong>{percentage(Number(kas.verhouding))}%</strong> : ontbreekt}
      {kas.totalen && <small>{miljoen(kas.totalen.operationeel)} tegenover {miljoen(kas.totalen.groepswinst)} miljoen {kas.valuta}</small>}
      {kas.reden && <small>{kas.reden}</small>}
      {kas.uitgesloten && Object.keys(kas.uitgesloten).length > 0 &&
        <small>Telt niet mee: {opsomming.format(Object.keys(kas.uitgesloten).sort())} (zie Van winst naar kas)</small>}
    </li>
    <li className="card">
      <span className="muted">Vrije kasstroom volgens Morningstar {vrij.jaar}</span>
      {vrij.bedrag != null ? <strong>{miljoen(vrij.bedrag)} <small>miljoen {vrij.valuta}</small></strong> : ontbreekt}
      {vrij.reden && <small>{vrij.reden}</small>}
      {vrij.vorige && <small>{vrij.vorig_jaar}: {miljoen(vrij.vorige.bedrag)} miljoen {vrij.vorige.valuta}
        {vrij.verschil != null && <> · {metTeken(Number(vrij.verschil), miljoen(Math.abs(Number(vrij.verschil))))}
          {vrij.groei != null && ` (${metTeken(Number(vrij.groei), percentage(Math.abs(Number(vrij.groei)), 0))}%)`}</>}</small>}
      {vrij.verschil_reden && <small>Verandering ten opzichte van {vrij.vorig_jaar} niet vast te stellen: {vrij.verschil_reden}</small>}
      {vrij.groei_reden && <small>Groeipercentage niet te berekenen: {vrij.groei_reden}</small>}
    </li>
    <li className={`card ${styles.prijs}`}>
      <span className="muted">Prijs</span>
      <strong className={styles.ontbreekt}>Nog niet berekend</strong>
      <small>Koers en waarde per aandeel volgen in een latere stap.</small>
    </li>
  </ul></>;
}
