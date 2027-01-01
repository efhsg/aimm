import { Fragment } from "react";
import type { Jaar, Jaarveld, Post, Uitkomst } from "./model";
import { bedragNotatie, miljoen, opsomming, perTekst } from "./notatie";
import { postnamen } from "./namen";
import { Herkomst, Status } from "./herkomst";
import { openTekst, reeksregel, useTekstvorm } from "../tekstvorm";
import { BEWIJS } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

/** Wat bij de bedragen van een kaart is voorbehouden, bij de grafiek: elke zin één keer, met de jaren waarvoor zij geldt. `genoemd`: zinnen die de kaart
    al ergens anders toont. */
export const Grenzen = ({ regels, genoemd = [] }: { regels: [jaar: number, tekst: string][]; genoemd?: (string | undefined)[] }) =>
  perTekst(regels.filter(([, tekst]) => !genoemd.includes(tekst)).map(([jaar, tekst]) => [String(jaar), tekst]))
    .map(([jaren, tekst]) => <p key={tekst} className={styles.breukuitleg}><strong>{jaren}</strong> · {tekst}</p>);

/** De plaatsen in de jaarrij van de bedragen in `Bedragen` met deze kolommen. */
export const kolompaden = (kolommen: Kolom[]) => kolommen.flatMap(([, , , pad]) => pad ?? []);

/** `tekst` geeft de waarde zonder herkomst; een kolom zonder `tekst` is alleen bewijs. `pad` is de plaats van het cijfer in de jaarrij. */
export type Kolom = [naam: string, cel: (r: Jaar) => React.ReactNode, tekst?: (r: Jaar, valuta?: string) => string, pad?: string,
  /** Waar het cijfer staat, als elke lezer het rechtstreeks uit de uitkomst haalt. */ plek?: (r: Jaar) => object];

/** Een bedrag uit het verslag met zijn herkomst. */
export function postkolom(veld: Bedragveld, naam: string, bedrag: (w?: string | null) => string, plek?: Kolom[4]): Kolom {
  return [naam, r => <>{bedrag(r.cijfers?.[veld]?.waarde)}<Bronpost rij={r} veld={veld} naam={naam}/></>, posttekst(veld), veld, plek];
}
/** Het bedrag van een jaar in de tekstvorm, met zijn valuta als die afwijkt en met zijn voorbehoud. */
export function posttekst(veld: Bedragveld): NonNullable<Kolom[2]> {
  return (r, valuta) => {
    const h = r.herkomst?.[veld];
    const { reden, voorbehoud } = h ?? {}, eerder = r.cijfers?.[veld]?.eerder;
    // De reden bij het jaar staat al bij de maatstaf.
    if (r[veld] == null) return openTekst(r.reden ? undefined : reden);
    const munt = r.perioden?.[veld]?.valuta ?? r.valuta;
    return `${miljoen(r[veld])}${munt && munt !== valuta ? ` ${munt}` : ""}${h?.merk ? ` (${h.merk})` : ""}${
      voorbehoud ? ` (voorbehoud: ${voorbehoud.tekst}: ${opsomming.format(voorbehoud.posten)})` : ""}${eerder ? ` (${eerder.replace(/\.$/, "")})` : ""}`;
  };
}
export type Bedragveld = Post | "kostprijs" | "brutowinst" | "rente" | "overig" | "kosten";

export function Bronpost({ rij, veld, naam }: { rij: Jaar; veld: string; naam: string }) {
  const periode = rij.perioden?.[veld], eerder = rij.cijfers?.[veld as Jaarveld]?.eerder;
  const herkomst = <>{eerder && <small className={styles.herkomst}>{eerder}</small>}<Status tekst={rij.herkomst?.[veld]?.voorbehoud && "met voorbehoud"}/>
    <Herkomst rij={rij} pad={[veld]} naam={naam} eenheid={`miljoenen ${periode?.valuta ?? rij.valuta ?? ""}`}/></>;
  const afwijkend = periode && (periode.valuta !== rij.valuta || periode.start !== rij.start || periode.datum !== rij.datum);
  const keuze = veld === "resultaat" && rij.onderbouwing?.resultaat;
  // Een open bedrag toont zijn technische reden alleen in de herkomst.
  if (keuze && !keuze.status) return herkomst;
  if (keuze && keuze.opbouw) {
    const tags = rij.bronposten?.[veld] ?? [];
    const bedrag = bedragNotatie(tags.map(tag => keuze.posten?.[tag]));
    const { stappen, uitleg } = rij.cijfers?.resultaat?.herkomst ?? {};
    return <><small className={styles.herkomst}>
      {keuze.opbouw}
      {keuze.reden && <> · {keuze.reden}</>}
      {stappen ? <>
        {keuze.buiten && <><br/>{uitleg}</>}
        {stappen.map(stap => <Fragment key={stap}><br/>{stap}</Fragment>)}
        <br/>{keuze.rol}
        {tags.map(tag => <span key={tag}><br/>{tag} · {bedrag(keuze.posten?.[tag])}</span>)}
      </> : tags.length > 0 && <> · {tags.join(", ")}</>}
      {keuze.referentie && keuze.referentie !== rij.referentie && <><br/>{keuze.referentie} · {keuze.publicatie}</>}
      {afwijkend && <><br/>{periode.valuta} · {periode.start} t/m {periode.datum}</>}
    </small>{herkomst}</>;
  }
  const bronnen = rij.bronnen?.[veld];
  const namen = rij.bronposten?.[veld];
  return <>
    {keuze && <small className={styles.herkomst}>{keuze.status}{keuze.reden && <> · {keuze.reden}</>}</small>}
    {keuze && keuze.van && Object.entries(keuze.herindeling ?? {}).map(([post, waarde]) =>
      <small key={post} className={styles.herkomst}>{keuze.van} → {post} · {miljoen(waarde)} miljoen {rij.valuta}</small>)}
    {afwijkend && <small className={styles.herkomst}>{periode.valuta} · {periode.start} t/m {periode.datum}</small>}
    {bronnen && (bronnen.length > 1 || bronnen[0] !== rij.referentie)
      ? rij.opgaven?.filter(o => bronnen.includes(o.referentie) && o.bronposten[veld]).map(o =>
        <small key={o.referentie} {...BEWIJS} className={styles.herkomst}>
          {o.bronposten[veld]?.join(", ")} · {o.referentie} {o.publicatie}
        </small>)
      : namen?.length ? <small {...BEWIJS} className={`muted ${styles.herkomst}`}>{namen.join(", ")}</small> : null}
    {herkomst}
  </>;
}

/** Eén rij per boekjaar, het nieuwste bovenaan, zodat ook een lange reeks leesbaar blijft. `maat`: de kolom die ook zonder één bedrag blijft staan. */
export function Bedragen({ reeks, kolommen, analyse, open, uitleg, maat }: Uitkomst & {
  reeks: Jaar[]; kolommen: Kolom[]; open?: boolean; uitleg?: string; maat?: Kolom;
}) {
  const bron = analyse.verslag ?? "Publicatie";
  if (useTekstvorm()) {
    const valuta = reeks.findLast(r => r.valuta)?.valuta;
    // Een post zonder één bedrag en zonder reden zegt niets.
    const posten = kolommen.flatMap(([naam, , tekst]) => tekst && reeks.some(r => tekst(r) !== openTekst()) ? [[naam, tekst] as const] : []);
    return <>
      {posten.length > 0 && <p>Bedragen per boekjaar in miljoenen {valuta}</p>}
      <ul>{posten.map(([naam, tekst]) => <li key={naam}>{naam} · {reeksregel(reeks.map(r => [r.jaar, tekst(r, valuta)]))}</li>)}
        {maat && <li>{maat[0]} · {reeksregel(reeks.map(r => [r.jaar, maat[2]!(r)]))}</li>}</ul>
    </>;
  }
  const alle = [...kolommen, ...maat ? [maat] : []];
  return <details className={styles.bedragen} open={open}><summary>Bekijk bedragen</summary><div className="table-box">
      <table className={`table ${styles.tabel}`}>
        <caption>Bedragen in miljoenen · {uitleg ?? analyse.uitleg}</caption>
        <thead><tr>
          <th scope="col">Boekjaar</th>
          {alle.map(([naam]) => <th scope="col" className={styles.waarde} key={naam}>{naam}</th>)}
          <th scope="col">{bron}</th>
        </tr></thead>
        <tbody>{reeks.toReversed().map(r => <tr key={r.jaar}>
          <th scope="row">{r.jaar} {r.afwijkende_perioden && "Groep · "}{r.valuta}
            {r.start && <small className={`muted ${styles.herkomst}`}>{r.start} t/m {r.datum}</small>}
            {r.omloopbasis && r.omzet != null && <small className={styles.herkomst}>{postnamen(analyse).inkomsten} · {r.omloopbasis.valuta} ·
              {" "}{r.omloopbasis.start} t/m {r.omloopbasis.datum}</small>}
            {r.afwijkende_perioden?.ratio && <small className={styles.herkomst}>Inkomsten en kosten · {r.afwijkende_perioden.ratio.valuta} ·
              {" "}{r.afwijkende_perioden.ratio.start} t/m {r.afwijkende_perioden.ratio.datum}</small>}
            {r.afwijkende_perioden?.marge && <small className={styles.herkomst}>Marge · {r.afwijkende_perioden?.marge.valuta} ·
              {" "}{r.afwijkende_perioden?.marge.start} t/m {r.afwijkende_perioden?.marge.datum}</small>}</th>
          {alle.map(([naam, cel, , , plek]) => <td className={styles.waarde} data-label={naam} key={naam} {...plek?.(r)}><div>{cel(r)}</div></td>)}
          <td data-label={bron}><div>{r.referentie
            ? <>{r.publicatie}<small className={`muted ${styles.herkomst}`}>{r.referentie}</small></> : "—"}</div></td>
        </tr>)}</tbody>
      </table>
    </div></details>;
}
