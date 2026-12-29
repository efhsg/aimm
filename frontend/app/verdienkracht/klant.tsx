import type { Jaar, Uitkomst } from "./model";
import { formuleVan, invoernaam, postnamen } from "./namen";
import { bedragNotatie, klein, percentage, perTekst } from "./notatie";
import { Bedragen, breukgrenzen, Breuken, postkolom, voorbehoudgrenzen, type Kolom } from "./bronverantwoording";
import { Herkomst } from "./herkomst";
import { Staven } from "./grafieken";
import { AlleenScherm, openTekst } from "../tekstvorm";
import { Bespreek } from "../dialoog/kaarten";
import styles from "../verdienkracht.module.css";

const PAD = ["kostprijs_per_100", "waarde"];
const eenheidnaam = (analyse?: Uitkomst["analyse"]) => `per 100 ${klein(postnamen(analyse).inkomsten)}`;
/** Hoe de maat van deze kaart heet, met de namen van beide bedragen uit de uitkomst. */
export const kostprijsnamen = (analyse?: Uitkomst["analyse"]) => {
  const kostprijs = invoernaam(analyse?.jaren ?? [], PAD, "kostprijs", "Kostprijs");
  return { kostprijs, maat: `${kostprijs} ${eenheidnaam(analyse)}` };
};

/** De kostprijs per 100 omzet van een jaar, of niets als zij open is. */
export const per100 = ({ kostprijs_per_100: k }: Jaar) => k?.waarde == null ? undefined : percentage(Number(k.waarde), 2);

/** Wat er van elke 100 omzet naar de kostprijs gaat, en de ingang naar het gesprek over klant en concurrentie. Zonder kostprijs
    blijft alleen de maat open; het gesprek kan dan nog steeds. */
export function Klant({ analyse }: Uitkomst) {
  if (analyse.model !== "onderneming" || analyse.reden || !analyse.jaren.length) return null;
  const reeks = analyse.jaren;
  const bekend = reeks.filter(r => per100(r));
  const [eerste, laatste] = [bekend[0], bekend.at(-1)];
  const redenen = perTekst(reeks.flatMap(r => r.kostprijs_per_100?.reden ? [[String(r.jaar), r.kostprijs_per_100.reden] as [string, string]] : []));
  const voorbehouden = perTekst(reeks.flatMap(r => r.kostprijs_per_100?.voorbehoud ? [[String(r.jaar), r.kostprijs_per_100.voorbehoud] as [string, string]] : []));
  const bedrag = bedragNotatie(reeks.flatMap(r => [r.omzet, r.kostprijs]));
  const { inkomsten: omzetnaam } = postnamen(analyse);
  const { kostprijs: kostprijsnaam, maat: maatnaam } = kostprijsnamen(analyse);
  const eenheid = eenheidnaam(analyse);
  const formule = formuleVan(reeks, PAD);
  const maat: Kolom = [maatnaam, r => <div className={styles.uitkomst}>
    {per100(r) ? <strong>{per100(r)}</strong> : <><span className={styles.ontbreekt}>Ontbreekt</span><small>{r.kostprijs_per_100?.reden}</small></>}
    <Herkomst rij={r} pad={PAD} naam={`${maatnaam} ${r.jaar}`} eenheid={eenheid}/></div>,
    r => per100(r) ?? openTekst(r.kostprijs_per_100?.reden)];
  return <div className="card" id="klant">
    <div className="card-h"><h2>Klant en concurrentie</h2><Bespreek kaart="klant"/></div>
    <div className="card-b">
      {laatste ? <>
        <div className={styles.kerncijfer}>
          <div className="muted">{maatnaam} · {laatste.jaar}</div>
          <div><strong>{per100(laatste)}</strong> {eenheid}</div>
          {eerste !== laatste && <div className="muted">In {eerste!.jaar} was dat {per100(eerste!)}.</div>}
        </div>
        <AlleenScherm>
          <p className={styles.legenda}>
            <span><i className={styles.staaf}/>{kostprijsnaam}</span>
            <span><i className={styles.geheel}/>{omzetnaam} = 100</span>
          </p>
          <Staven hoogte={140} geheel={100} staven={reeks.map((r, i) => ({
            jaar: r.jaar, waarde: r.kostprijs_per_100?.waarde, tekst: per100(r), breuk: i > 0 && !!r.kostprijs_per_100?.breuk }))}/>
        </AlleenScherm>
      </> : <p><strong>De {klein(maatnaam)} is open.</strong></p>}
      <Breuken reeks={reeks.map(r => ({ jaar: r.jaar, breuk: r.kostprijs_per_100?.breuk }))}/>
      {redenen.length > 0 && <ul>{redenen.map(([jaren, reden]) => <li key={reden}>{jaren}: {reden}</li>)}</ul>}
      {voorbehouden.map(([jaren, tekst]) => <p key={tekst}><strong>Voorbehoud</strong> bij de {klein(omzetnaam)} van {jaren} · {tekst}.</p>)}
      {laatste && <p><strong>Let op:</strong> dit cijfer bewijst op zichzelf geen prijszettingsmacht. Ook de productmix of de inkoopkosten
        kunnen het verklaren.</p>}
      <AlleenScherm><p className="muted">Wat klanten kiezen en waarom, staat niet in de cijfers. Bespreek deze kaart met een specialist. Je ziet
        vooraf welke tekst uit het jaarverslag meegaat, of waarom die ontbreekt.</p></AlleenScherm>
    </div>
    <Bedragen reeks={reeks} analyse={analyse} grenzen={[
      ...breukgrenzen(reeks.map(r => ({ jaar: r.jaar, breuk: r.kostprijs_per_100?.breuk })), [maatnaam]),
      ...voorbehoudgrenzen(reeks, [omzetnaam, maatnaam], r => r.kostprijs_per_100?.voorbehoud)]} uitleg={`${maatnaam} = ${formule ? klein(formule) : `${klein(kostprijsnaam)} / ${klein(omzetnaam)} × 100`}`}
      kolommen={[postkolom("omzet", omzetnaam, bedrag), postkolom("kostprijs", kostprijsnaam, bedrag), maat]}/>
  </div>;
}
