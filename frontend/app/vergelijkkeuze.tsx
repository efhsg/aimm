import Link from "next/link";
import styles from "./vergelijking.module.css";

type Keuze = { id: number; naam: string };

/** Het vaste adres van twee aandelen naast elkaar. */
const vergelijkadres = (links: number, rechts: number) => `/?vergelijk=${links}&met=${rechts}`;

/** Kies uit Mijn aandelen waarmee ik dit aandeel vergelijk. `met`: het aandeel dat er nu al naast staat. */
export function Vergelijkkeuze({ aandeel, lijst, met }: { aandeel: Keuze; lijst: Keuze[]; met?: Keuze }) {
  const andere = lijst.filter(a => a.id !== aandeel.id && a.id !== met?.id);
  return <details className={styles.keuze}>
    <summary>{met ? `Vergelijk ${aandeel.naam} met een ander aandeel…` : "Vergelijk met…"}</summary>
    {andere.length ? <ul>{andere.map(a => <li key={a.id}><Link href={vergelijkadres(aandeel.id, a.id)}>{a.naam}</Link></li>)}</ul>
      : <p>Er staat geen ander aandeel in <Link href="/">Mijn aandelen</Link>.</p>}
  </details>;
}
