import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { Cijferpakket } from "./cijferpakket";
import { Dialoog, type Oproep } from "./dialoog";
import { Besprekingsbron, KAARTEN, toonKaart, type Gekozen } from "./dialoog/kaarten";
import { KOERSBEGIN } from "./koersgrafiek";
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
  const koersperiode = useState(KOERSBEGIN);
  const [inGesprek, meldGesprek] = useState(false);
  const [alleenLezen, zetAlleenLezen] = useState(false);
  const [oproep, roep] = useState<Oproep>();
  const [kaarten, meldKaarten] = useState<Gekozen[]>([]);
  const bespreking = useMemo(() => ({ inGesprek: kaarten, bespreek: (kaart: Gekozen, weg: boolean) => roep({ kaart, weg }) }), [kaarten]);
  const router = useRouter();
  // Bijwerken hoort bij het tabblad Prijs. Het pakket en een gesprek lezen alleen de opgeslagen prijs, ook als het gesprek
  // mij naar dat tabblad brengt.
  const prijs = usePrijs(aandeel, cijfers, tabblad === "prijs" && !alleenLezen ? "bijwerken" : tabblad === "prijs" || pakket || inGesprek ? "lezen" : undefined);
  useEffect(() => { if (tabblad !== "prijs") zetAlleenLezen(false); }, [tabblad]);
  const afsluitmaand = cijfers.volledig?.kerncijfers?.afsluitmaand;

  /** Breng de besproken kaart in beeld, met de periode van het gesprek. */
  function toon(kaart: Gekozen | undefined, jaren: number) {
    kiesPeriode(jaren);
    if (!kaart) return;
    if (kaart.keuze) koersperiode[1](kaart.keuze);
    const [doel] = KAARTEN[kaart.id];
    if (doel !== tabblad) {
      zetAlleenLezen(doel === "prijs");
      router.push(adres(doel, aandeel.id));
    }
    toonKaart(kaart.id);
  }

  /** Toon wat intussen is opgeslagen, zonder bronopvraag. */
  function herlees() {
    zetAlleenLezen(tabblad === "prijs");
    cijfers.herlees();
    prijs.opnieuw();
  }

  return <>
    <header className={styles.kop}>
      <nav className={styles.kruimelpad} aria-label="Kruimelpad">
        <Link href="/">Mijn aandelen</Link> <span aria-hidden="true">/</span> <span>{aandeel.naam}</span>
      </nav>
      <h1>{aandeel.naam}</h1>
      <p className="muted">{aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs} · noteert in {aandeel.valuta}
        {afsluitmaand && ` · boekjaar loopt tot eind ${afsluitmaand}`}</p>
      <div className={styles.kopknoppen}>
        <button onClick={() => roep({})}>Dialoog</button>
        <button onClick={() => toonPakket(true)}>Cijferpakket bekijken</button>
      </div>
      <nav className={styles.tabbladen} aria-label="Tabbladen">
        {(Object.keys(tabbladen) as Tabblad[]).map(naam => <Link key={naam} href={adres(naam, aandeel.id)}
          aria-current={naam === tabblad ? "page" : undefined}>{tabbladen[naam]}</Link>)}
      </nav>
    </header>
    <Besprekingsbron value={bespreking}>{tabblad === "prijs"
      ? <Prijs aandeel={aandeel} cijfers={cijfers} prijs={prijs} alleenLezen={alleenLezen} koersperiode={koersperiode}
          werkBij={() => { zetAlleenLezen(false); prijs.opnieuw(); }} verdienkracht={adres("verdienkracht", aandeel.id)}/>
      : <Verdienkracht cijfers={cijfers} periode={periode} kiesPeriode={kiesPeriode}/>}</Besprekingsbron>
    <Dialoog aandeel={aandeel} oproep={oproep} toon={toon} herlees={herlees} meldOpen={meldGesprek} meldKaarten={meldKaarten} scherm={{
      klaar: cijfers.status !== "controleren" && prijs.gelezen && !prijs.werkt, periode,
      versie: { verdienkracht: cijfers.versie, prijs: prijs.antwoord?.versie ?? null },
      inhoud: { aandeel, verdienkracht: cijfers.volledig ?? null, prijs: prijs.antwoord?.analyse ?? null, status: cijfers.status,
        fout: cijfers.fout, opmerking: cijfers.opmerking, prijsfout: prijs.fout, fouten: prijs.antwoord?.fouten ?? {} } }}/>
    {pakket && <Cijferpakket aandeel={aandeel} cijfers={cijfers} prijs={prijs} periode={periode} sluit={() => toonPakket(false)}/>}
  </>;
}
