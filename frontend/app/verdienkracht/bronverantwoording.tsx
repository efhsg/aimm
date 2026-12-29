import type { Jaar, Post, Uitkomst } from "./model";
import { bedragNotatie, jarenreeks, klein, miljoen, opsomming, procent } from "./notatie";
import { postnamen } from "./namen";
import { Herkomst, Status } from "./herkomst";
import { openTekst, reeksregel, useTekstvorm } from "../tekstvorm";
import { BEWIJS, cijfer, jaargrens, type Jaargrens } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

/** Waarom jaren aan weerszijden van een stippellijn niet zomaar vergelijkbaar zijn. */
export function Breuken({ reeks }: { reeks: Pick<Jaar, "jaar" | "breuk" | "waarschuwing">[] }) {
  return reeks.slice(1).map(({ jaar, breuk, waarschuwing }) => {
    const uitleg = breuk ? <><strong>{breuk.van}–{breuk.tot}</strong> · {breuk.uitleg}</> : waarschuwing;
    return uitleg && <p key={jaar} className={styles.breukuitleg}>{uitleg}</p>;
  });
}

/** Dezelfde breuken en waarschuwingen bij de cijfers zelf; het eerste jaar heeft geen voorganger in deze periode. */
export const breukgrenzen = (reeks: Pick<Jaar, "jaar" | "breuk" | "waarschuwing">[], begrippen: string[]): Jaargrens[] =>
  reeks.slice(1).flatMap(({ jaar, breuk, waarschuwing }) => breuk ? [{ begrippen, jaren: [breuk.van, breuk.tot], tekst: `Beperkt vergelijkbaar, ${breuk.van}–${breuk.tot}: ${breuk.uitleg}` }]
    : waarschuwing ? [{ begrippen, jaren: [jaar], tekst: waarschuwing }] : []);
/** Een voorbehoud per jaar, samengevoegd tot één grens voor alle jaren waarvoor het geldt. */
export const voorbehoudgrenzen = (reeks: Jaar[], begrippen: string[], voorbehoud: (r: Jaar) => string | undefined): Jaargrens[] =>
  [...Map.groupBy(reeks.filter(voorbehoud), voorbehoud)].map(([tekst, rijen]) => {
    const jaren = rijen.map(r => r.jaar);
    return { begrippen, jaren, tekst: `${jarenreeks(jaren)}: ${tekst}` };
  });

/** `tekst` geeft de waarde zonder herkomst; een kolom zonder `tekst` is alleen bewijs. */
export type Kolom = [naam: string, cel: (r: Jaar) => React.ReactNode, tekst?: (r: Jaar, valuta?: string) => string];

/** Een bedrag uit het verslag met zijn herkomst. `omzetnaam` staat in de rekenwijze van het resultaat. */
export function postkolom(veld: Bedragveld, naam: string, bedrag: (w?: string | null) => string, omzetnaam = ""): Kolom {
  return [naam, r => <>{bedrag(r[veld])}<Bronpost rij={r} veld={veld} naam={naam} omzetnaam={omzetnaam}/></>, (r, valuta) => {
    const h = r.herkomst?.[veld];
    const { reden, voorbehoud } = h ?? {};
    // De reden bij het jaar staat al bij de maatstaf.
    if (r[veld] == null) return openTekst(r.reden ? undefined : reden);
    const munt = r.perioden?.[veld]?.valuta ?? r.valuta;
    return `${miljoen(r[veld])}${munt && munt !== valuta ? ` ${munt}` : ""}${h?.merk ? ` (${h.merk})` : ""}${
      voorbehoud ? ` (voorbehoud: ${voorbehoud.tekst}: ${opsomming.format(voorbehoud.posten)})` : ""}`;
  }];
}
type Bedragveld = Post | "kostprijs" | "brutowinst" | "rente" | "overig" | "kosten";

export function Bronpost({ rij, veld, naam, omzetnaam }: { rij: Jaar; veld: string; naam: string; omzetnaam: string }) {
  const periode = rij.perioden?.[veld];
  const herkomst = <><Status tekst={rij.herkomst?.[veld]?.voorbehoud && "met voorbehoud"}/>
    <Herkomst rij={rij} pad={[veld]} naam={naam} eenheid={`miljoenen ${periode?.valuta ?? rij.valuta ?? ""}`}/></>;
  const afwijkend = periode && (periode.valuta !== rij.valuta || periode.start !== rij.start || periode.datum !== rij.datum);
  const keuze = veld === "resultaat" && rij.onderbouwing?.resultaat;
  // Een open bedrag toont zijn technische reden alleen in de herkomst.
  if (keuze && !keuze.status) return herkomst;
  if (keuze && keuze.opbouw) {
    const tags = rij.bronposten?.[veld] ?? [];
    const bedragen = tags.map(tag => keuze.posten?.[tag]);
    const bedrag = bedragNotatie(bedragen);
    const formule = (termen: [string, number][] = []) => termen.map(([tag, teken], i) => {
      const waarde = keuze.posten?.[tag];
      const getal = Number(waarde) < 0 ? `(${bedrag(waarde)})` : bedrag(waarde);
      return (teken < 0 ? " − " : i ? " + " : "") + getal;
    }).join("");
    // De namen uit de publicatie, zoals de herkomst ze vastlegt.
    const h = rij.herkomst?.[veld];
    const namen = new Map([...h?.feiten ?? [], ...h?.tegenproef?.feiten ?? []].map(f => [f.begrip, f.naam]));
    const begripnaam = (tag: string) => namen.get(tag) ?? tag;
    return <><small className={styles.herkomst}>
      {keuze.opbouw}
      {keuze.reden && <> · {keuze.reden}</>}
      {keuze.controle ? <>
        {keuze.methode === "uitsplitsing" ? <>
          <br/>{naam} uit de operationele posten
          <br/>{formule(keuze.berekening)} = {bedrag(rij.resultaat)}
          <br/>Controle vanuit de gerapporteerde winst
          <br/>{formule(keuze.tegenproef)} = {bedrag(keuze.controle)}
        </> : keuze.methode === "omzet_min_lasten_exclusief_rente" ? <>
          <br/>Geen afzonderlijk {klein(naam)} gerapporteerd. AIMM laat in {rij.jaar} {opsomming.format(
            (keuze.buiten ?? []).map(tag => `${begripnaam(tag)} van ${bedrag(keuze.posten?.[tag])} miljoen ${rij.valuta ?? ""}`))} buiten
          de berekening.
          <br/>{omzetnaam} − totale lasten + uitgesloten lasten
          <br/>{formule(keuze.berekening)} = {bedrag(rij.resultaat)}
          <br/>Vóór belasting + uitgesloten lasten − baten buiten de {klein(omzetnaam)}
          <br/>{formule(keuze.tegenproef)} = {bedrag(keuze.controle)}
        </> : <>
          <br/>Brutowinst − operationele lasten
          <br/>{bedrag(bedragen[0])} − ({bedrag(bedragen[1])})
          <br/>Vóór belasting − netto niet-operationeel
          <br/>{bedrag(bedragen[2])} − ({bedrag(bedragen[3])}) = {bedrag(keuze.controle)}
        </>}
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

/** Eén rij per boekjaar, het nieuwste bovenaan, zodat ook een lange reeks leesbaar blijft. */
export function Bedragen({ reeks, kolommen, analyse, open, uitleg, grenzen = [] }: Uitkomst & {
  reeks: Jaar[]; kolommen: Kolom[]; open?: boolean; uitleg?: string; /** Wat de vergelijking tussen deze jaren begrenst. */ grenzen?: Jaargrens[];
}) {
  const bron = analyse.verslag ?? "Publicatie";
  if (useTekstvorm()) {
    const valuta = reeks.findLast(r => r.valuta)?.valuta;
    // Een post zonder één bedrag en zonder reden zegt niets.
    const posten = kolommen.flatMap(([naam, , tekst]) => tekst && reeks.some(r => tekst(r) !== openTekst()) ? [[naam, tekst] as const] : []);
    return <>
      {posten.length > 0 && <p>Bedragen per boekjaar in miljoenen {valuta}</p>}
      <ul>{posten.map(([naam, tekst]) => <li key={naam}>{naam} · {reeksregel(reeks.map(r => [r.jaar, tekst(r, valuta)]))}</li>)}
        {!uitleg && <li>{analyse.maat} · {reeksregel(reeks.map(r => [r.jaar, procent(r, analyse.eenheid) ?? openTekst(r.reden)]))}</li>}</ul>
    </>;
  }
  return <details className={styles.bedragen} open={open}><summary>Bekijk bedragen</summary><div className="table-box">
      <table className={`table ${styles.tabel}`}>
        <caption>Bedragen in miljoenen · {uitleg ?? analyse.uitleg}</caption>
        <thead><tr>
          <th scope="col">Boekjaar</th>
          {kolommen.map(([naam]) => <th scope="col" className={styles.waarde} key={naam}>{naam}</th>)}
          {!uitleg && <th scope="col" className={styles.waarde}>{analyse.maat}</th>}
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
          {kolommen.map(([naam, cel]) => <td className={styles.waarde} data-label={naam} key={naam} {...cijfer(naam, r.jaar, { voorbehoud: jaargrens(grenzen, naam, r.jaar) })}><div>{cel(r)}</div></td>)}
          {!uitleg && <td className={styles.waarde} data-label={analyse.maat} {...cijfer(analyse.maat ?? "", r.jaar, { voorbehoud: jaargrens(grenzen, analyse.maat ?? "", r.jaar) })}><div className={styles.uitkomst}>
            {r.reden ? <><span className={styles.ontbreekt}>Ontbreekt</span><small>{r.reden}</small></>
              : <strong>{procent(r, analyse.eenheid, 2) ?? "—"}</strong>}
            <Herkomst rij={r} pad={[r.ratio != null ? "ratio" : "marge"]} naam={analyse.maat} eenheid={analyse.eenheid}/></div></td>}
          <td data-label={bron}><div>{r.referentie
            ? <>{r.publicatie}<small className={`muted ${styles.herkomst}`}>{r.referentie}</small></> : "—"}</div></td>
        </tr>)}</tbody>
      </table>
    </div></details>;
}
