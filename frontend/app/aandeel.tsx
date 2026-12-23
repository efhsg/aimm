import Link from "next/link";
import { useState } from "react";
import { Cijferpakket } from "./cijferpakket";
import { Prijs, usePrijs } from "./prijs";
import { Verdienkracht } from "./verdienkracht";
import { useJaarcijfers } from "./verdienkracht/jaarcijfers";
import styles from "./aandeel.module.css";

const tabbladen = { verdienkracht: "Verdienkracht", prijs: "Prijs" };
type Tabblad = keyof typeof tabbladen;
type Aandeel = { id: number; code: string; isin: string; naam: string; ticker: string; beurs: string; beursnaam: string | null; valuta: string };

/** Het vaste adres van een tabblad van één aandeel. */
export function adres(tabblad: Tabblad, id: number) {
  return `/?${tabblad}=${id}`;
}

/** Eén kop per aandeel met een tabblad per vraag. Wat bij het wisselen moet blijven, staat hier. */
export function Aandeelpagina({ aandeel, tabblad }: { aandeel: Aandeel; tabblad: Tabblad }) {
  const cijfers = useJaarcijfers(aandeel);
  const [periode, kiesPeriode] = useState(5);
  const [pakket, toonPakket] = useState(false);
  // Het pakket leest alleen de opgeslagen prijs; bijwerken hoort bij het tabblad Prijs.
  const prijs = usePrijs(aandeel, cijfers, tabblad === "prijs" ? "bijwerken" : pakket ? "lezen" : undefined);
  const afsluitmaand = cijfers.volledig?.kerncijfers?.afsluitmaand;

  return <>
    <header className={styles.kop}>
      <nav className={styles.kruimelpad} aria-label="Kruimelpad">
        <Link href="/">Mijn aandelen</Link> <span aria-hidden="true">/</span> <span>{aandeel.naam}</span>
      </nav>
      <h1>{aandeel.naam}</h1>
      <p className="muted">{aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs} · noteert in {aandeel.valuta}
        {afsluitmaand && ` · boekjaar loopt tot eind ${afsluitmaand}`}</p>
      <button className={styles.pakketknop} onClick={() => toonPakket(true)}>Cijferpakket bekijken</button>
      <nav className={styles.tabbladen} aria-label="Tabbladen">
        {(Object.keys(tabbladen) as Tabblad[]).map(naam => <Link key={naam} href={adres(naam, aandeel.id)}
          aria-current={naam === tabblad ? "page" : undefined}>{tabbladen[naam]}</Link>)}
      </nav>
    </header>
    {tabblad === "prijs"
      ? <Prijs aandeel={aandeel} cijfers={cijfers} prijs={prijs} verdienkracht={adres("verdienkracht", aandeel.id)}/>
      : <Verdienkracht cijfers={cijfers} periode={periode} kiesPeriode={kiesPeriode}/>}
    {pakket && <Cijferpakket aandeel={aandeel} cijfers={cijfers} prijs={prijs} periode={periode} sluit={() => toonPakket(false)}/>}
  </>;
}
