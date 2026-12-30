import type { Jaar, Uitkomst } from "./model";
import { klein, percentage, perTekst } from "./notatie";
import { Bedragen, Bronpost, Grenzen, kolompaden, posttekst, type Kolom } from "./bronverantwoording";
import { Herkomst, herkomstVan } from "./herkomst";
import { Staven } from "./grafieken";
import type { Uitkomstcijfer } from "../cijfer";
import { AlleenScherm, openTekst } from "../tekstvorm";
import { getalnotatie, metVelden, plaatsVan, type Jaarkaart } from "./jaarkaart";
import { Bespreek } from "../dialoog/kaarten";
import { voorbehoudregels } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

const VELDEN = ["omzet", "kostprijs", "kostprijs_per_100"] as const;
export const KLANTKAART: Jaarkaart = { kaart: "klant", velden: VELDEN };
/** Hoe de maat van deze kaart heet, met de namen van beide bedragen uit de uitkomst. */
export const kostprijsnamen = (analyse?: Uitkomst["analyse"]) => {
  const c = analyse?.jaren.at(-1)?.cijfers;
  return { kostprijs: c?.kostprijs?.begrip ?? "", maat: c?.kostprijs_per_100?.begrip ?? "" };
};

/** De kostprijs per 100 omzet van een jaar, of niets als zij open is. */
export const per100 = ({ cijfers }: Jaar) => cijfers?.kostprijs_per_100?.waarde == null ? undefined : percentage(Number(cijfers.kostprijs_per_100.waarde), 2);

/** Wat er van elke 100 omzet naar de kostprijs gaat, en de ingang naar het gesprek over klant en concurrentie. Zonder kostprijs
    blijft alleen de maat open; het gesprek kan dan nog steeds. */
export function Klant({ analyse }: Uitkomst) {
  if (analyse.model !== "onderneming" || analyse.reden || !analyse.jaren.length) return null;
  const reeks = metVelden(analyse.jaren, VELDEN);
  const nu = reeks.at(-1)?.cijfers;
  if (!nu) return null;
  const bekend = reeks.filter(r => per100(r));
  const [eerste, laatste] = [bekend[0], bekend.at(-1)];
  const maatregels = (tekst: (c: Uitkomstcijfer) => string | undefined) => perTekst(reeks.flatMap(r => {
    const zin = tekst(r.cijfers.kostprijs_per_100);
    return zin ? [[String(r.jaar), zin] as [string, string]] : [];
  }));
  const redenen = maatregels(c => c.reden), voorbehouden = maatregels(c => c.voorbehoud?.join(" "));
  const { omzet: { begrip: omzetnaam }, kostprijs: { begrip: kostprijsnaam }, kostprijs_per_100: { begrip: maatnaam, eenheid } } = nu;
  const formule = reeks.map(r => r.cijfers.kostprijs_per_100.herkomst?.formule).findLast(Boolean);
  const notatie = getalnotatie(reeks, KLANTKAART.velden), plek = plaatsVan(KLANTKAART, reeks);
  const post = (veld: "omzet" | "kostprijs", naam: string): Kolom => [naam,
    r => <>{notatie(r.cijfers![veld]!) ?? "—"}<Bronpost rij={r} veld={veld} naam={naam} omzetnaam=""/></>, posttekst(veld), veld, r => plek(veld, r)];
  const kolommen: Kolom[] = [post("omzet", omzetnaam), post("kostprijs", kostprijsnaam), [maatnaam, r => <div className={styles.uitkomst}>
    {per100(r) ? <strong>{per100(r)}</strong> : <><span className={styles.ontbreekt}>Ontbreekt</span><small>{r.cijfers!.kostprijs_per_100!.reden}</small></>}
    <Herkomst rij={r} bron={herkomstVan(r.cijfers!.kostprijs_per_100!)} naam={`${maatnaam} ${r.jaar}`} eenheid={eenheid}/></div>,
    r => per100(r) ?? openTekst(r.cijfers!.kostprijs_per_100!.reden), "kostprijs_per_100", r => plek("kostprijs_per_100", r)]];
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
            jaar: r.jaar, waarde: r.cijfers.kostprijs_per_100.waarde, tekst: per100(r), breuk: i > 0 && !!r.kostprijs_per_100?.breuk }))}/>
        </AlleenScherm>
      </> : <p><strong>De {klein(maatnaam)} is open.</strong></p>}
      <Grenzen regels={voorbehoudregels(analyse, reeks.map(r => r.jaar), kolompaden(kolommen))} genoemd={reeks.flatMap(r => r.cijfers.kostprijs_per_100.voorbehoud ?? [])}/>
      {redenen.length > 0 && <ul>{redenen.map(([jaren, reden]) => <li key={reden}>{jaren}: {reden}</li>)}</ul>}
      {voorbehouden.map(([jaren, tekst]) => <p key={tekst}><strong>Voorbehoud</strong> bij de {klein(omzetnaam)} van {jaren} · {tekst}.</p>)}
      {laatste && <p><strong>Let op:</strong> dit cijfer bewijst op zichzelf geen prijszettingsmacht. Ook de productmix of de inkoopkosten
        kunnen het verklaren.</p>}
      <AlleenScherm><p className="muted">Wat klanten kiezen en waarom, staat niet in de cijfers. Bespreek deze kaart met een specialist. Je ziet
        vooraf welke tekst uit het jaarverslag meegaat, of waarom die ontbreekt.</p></AlleenScherm>
    </div>
    <Bedragen reeks={reeks} analyse={analyse} uitleg={formule ? `${maatnaam} = ${klein(formule)}` : maatnaam}
      kolommen={kolommen}/>
  </div>;
}
