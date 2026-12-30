import type { Uitkomst } from "./model";
import { MIN, afgerond, bedragNotatie, jarenreeks, klein, metTeken, miljoen, ongeveer, opsomming, perTekst } from "./notatie";
import { Opbouwzinnen, Herkomst, herkomstVan, toelichting } from "./herkomst";
import { Sluiting, bedragsom } from "./optelsom";
import { VELDEN, Verschilgrafiek, verschiltekst, type Veld } from "./verschilgrafiek";
import { AlleenScherm } from "../tekstvorm";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Cijfer } from "../dialoog/cijfers";
import { grenswoord, inMiljoenen, metStatus, samenstelling, uitReeks, type Uitkomstcijfer } from "../cijfer";
import { plaats } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import styles from "../verdienkracht.module.css";

const open = (c: Uitkomstcijfer) => c.waarde == null;
const eenheidskop = ({ eenheid }: Uitkomstcijfer) => eenheid && `miljoenen ${eenheid}`;

/** Per boekjaar de cijfers van de kaart, compleet met wat hun reeks deelt. */
function cijferjaren({ jaren, herinvestering }: Uitkomst["analyse"], periode: number) {
  const reeksen = herinvestering?.perioden[periode]?.reeksen;
  return reeksen ? jaren.flatMap(rij => rij.herinvestering ? [{ jaar: rij.jaar, rij, cijfers: Object.fromEntries(VELDEN.map(veld =>
    [veld, uitReeks(reeksen[veld], rij.herinvestering![veld])])) as Record<Veld, Uitkomstcijfer> }] : []) : [];
}
type Cijferjaar = ReturnType<typeof cijferjaren>[number];

/** Een bedrag voluit; alle bedragen van de kaart hebben evenveel decimalen. */
function voluit(jaren: Cijferjaar[]) {
  const notatie = bedragNotatie(jaren.flatMap(({ cijfers }) => VELDEN.map(veld => cijfers[veld].waarde)));
  return (c: Uitkomstcijfer) => grenswoord(c) + inMiljoenen(notatie(c.waarde).replace(/^-/, MIN), c);
}

/** De cijfers van de kaart in woorden, voor het cijferpakket en het gesprek: rechtstreeks uit de uitkomst. */
export function herinvesteringscijfers(analyse: Uitkomst["analyse"], periode: number): Cijfer[] {
  const jaren = cijferjaren(analyse, periode), bedrag = voluit(jaren);
  return jaren.toReversed().flatMap(({ jaar, rij, cijfers }) => VELDEN.map(veld => {
    const c = cijfers[veld], herkomst = herkomstVan(c);
    return { id: sleutel(veld, jaar), begrip: c.begrip, jaar: String(jaar), kaart: KAARTEN.herinvestering[1], tekst: open(c) ? "open" : metStatus(bedrag(c), c), geschat: !!c.geschat,
      toelichting: [...new Set([...herkomst ? toelichting(rij, herkomst, `${c.begrip} ${jaar}`, eenheidskop(c)) : [],
        ...(c.voorbehoud ?? []).map(zin => `Voorbehoud · ${zin}`)])] };
  }));
}
/** Een cijfer is te herkennen aan zijn veld en periode, hoe het ook heet. */
const sleutel = (veld: Veld, jaar: number) => `herinvestering|${veld}|${jaar}`;
/** Hoe het gemiddelde verschil in de zin staat; wat het bewijst, zegt de uitkomst. */
const VERGELEKEN: Record<string, string> = { overschot: "meer dan", tekort: "minder dan", gelijk: "evenveel als" };

/** Bruto kasinvesteringen tegenover de geschatte vervangingsbehoefte: het verschil per jaar en gemiddeld over de periode. */
export function Herinvestering({ analyse, periode }: Uitkomst & { periode: number }) {
  const selectie = analyse.herinvestering?.perioden[periode];
  if (!selectie) return null;
  const { reeksen, gemiddelden } = selectie;
  const reeks = cijferjaren(analyse, periode);
  const bedrag = voluit(reeks);
  const bekend = reeks.filter(({ cijfers }) => VELDEN.some(veld => !open(cijfers[veld])));
  const valutas = new Set(bekend.map(({ cijfers }) => cijfers.investeringen.eenheid));
  const grafiek = valutas.size === 1;
  const jaarzin = ({ jaar, cijfers }: Cijferjaar) => `${jaar}: ${VELDEN.map(veld => {
    const c = cijfers[veld];
    return `${c.begrip.toLowerCase()} ${open(c) ? "ontbreekt" : grenswoord(c) + ongeveer(c) + (veld === "verschil" ? verschiltekst(c) : miljoen(c.waarde))}`;
  }).join(", ")}`;
  // Bij een schatting staat in woorden hoe zij is vastgesteld; de status van een gemeld bedrag staat bij zijn herkomst.
  const status = (c: Uitkomstcijfer) => c.geschat ? c.status : undefined;
  // Cijfers met dezelfde status staan samen; geldt zij voor elk jaar met een schatting, dan zonder jaren.
  const statussen = perTekst(reeks.flatMap(({ jaar, cijfers }) => [...new Set(VELDEN.flatMap(veld => status(cijfers[veld]) ?? []))].map(tekst =>
    [String(jaar), `${opsomming.format(VELDEN.filter(veld => status(cijfers[veld]) === tekst).map((veld, i) =>
      i ? cijfers[veld].begrip.toLowerCase() : cijfers[veld].begrip))} · ${tekst}`] as [string, string])));
  const metSchatting = jarenreeks(reeks.filter(({ cijfers }) => VELDEN.some(veld => cijfers[veld].geschat)).map(({ jaar }) => jaar));
  const { investeringen, vervanging, verschil } = gemiddelden;
  const gemiddeld = Number(verschil.waarde);
  const over = jarenreeks(verschil.periode.jaren ?? []);
  const kort = (c: Uitkomstcijfer, tekst = miljoen(c.waarde)) => ongeveer(c) + tekst;
  const vergeleken = VERGELEKEN[verschil.betekenis ?? ""];
  // Per jaar en gemiddeld: of de getoonde invoer met zijn teken optelt tot het verschil.
  const sommen = [...reeks.map(({ cijfers }) => cijfers), gemiddelden].flatMap(cijfers => {
    const { waarde, eenheid, herkomst } = cijfers.verschil;
    const delen = herkomst?.invoer?.map(({ pad, teken }) => (teken ?? NaN) * Number(cijfers[pad.at(-1) as Veld]?.waarde ?? NaN)) ?? [];
    return waarde == null || !delen.length || delen.some(Number.isNaN) ? [] : [bedragsom(eenheid, waarde, delen)];
  });
  return <div className="card" id="herinvestering">
    <div className="card-h"><h2>{grafiek && selectie.beantwoord ? "Investeert het bedrijf meer dan vervanging vraagt?" : "Groei en herinvestering"}</h2><Bespreek kaart="herinvestering"/></div>
    <div className="card-b">
      <div className={styles.kerncijfer}>
        <div className="muted">{verschil.begrip}{!open(verschil) && ` · ${over}`}</div>
        {!open(verschil) ? <>
          <div><strong>{kort(verschil, metTeken(gemiddeld, afgerond(verschil.waarde)))}</strong>{inMiljoenen("", verschil)}</div>
          <div className="muted">{kort(investeringen)} geïnvesteerd tegenover {kort(vervanging)} {vervanging.begrip.toLowerCase()}</div>
        </> : <><div className={styles.ontbreekt}>Ontbreekt</div><div>{verschil.reden}</div></>}
      </div>
      {grafiek ? <>
        <AlleenScherm><p className="muted">Bedragen in miljoenen {[...valutas][0]}</p></AlleenScherm>
        <Verschilgrafiek jaren={reeks} reeksen={reeksen}
          label={`Bedragen in miljoenen ${[...valutas][0]}. ${reeks.map(jaarzin).join(". ")}.`}/>
      </> : bekend.map(r => <p key={r.jaar}>{jaarzin(r)} · miljoenen {r.cijfers.investeringen.eenheid}</p>)}
      <Sluiting sommen={sommen}/>
      {!open(verschil) && vergeleken && <p><strong>Wat vaststaat:</strong> over {over} investeerde het bedrijf gemiddeld {verschil.betekenis !== "gelijk"
        && `${inMiljoenen(kort(verschil, miljoen(Math.abs(gemiddeld))), verschil)} `}{vergeleken} het afschreef op dezelfde soorten activa.</p>}
      {selectie.merk_uitleg && <p>{selectie.merk_uitleg}</p>}
      {selectie.let_op && <p><strong>Let op:</strong> {klein(selectie.let_op)}{verschil.voorbehoud && ` ${verschil.voorbehoud.join(" ")}`}</p>}
      <Grenzen regels={reeks.flatMap(({ jaar, cijfers }) => [...new Set(VELDEN.flatMap(veld => open(cijfers[veld]) ? [] : cijfers[veld].voorbehoud ?? []))].map((zin): [number, string] => [jaar, zin]))}
        genoemd={selectie.let_op ? verschil.voorbehoud : []}/>
      {selectie.grens_uitleg && <p>{selectie.grens_uitleg}</p>}
      {/* Bij een open verschil noemt de analyse de grens van de investeringen niet in haar reden per jaar. */}
      {perTekst(reeks.flatMap(({ jaar, cijfers: { investeringen: c, verschil: saldo } }) => open(saldo) && c.grens && c.reden
        ? [[String(jaar), `${c.begrip} ${c.grens} · ${c.reden}`] as [string, string]] : [])).map(([jaar, tekst]) => <p key={tekst}>{jaar} · {tekst}</p>)}
      {perTekst(Object.entries(selectie.uitgesloten)).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Telt niet mee in de gemiddelden · {reden}</p>)}
      {statussen.map(([jaar, tekst]) => <p key={tekst} className="muted">{jaar !== metSchatting && `${jaar} · `}{tekst}</p>)}
      <Opbouwzinnen reeks={reeks} posten={VELDEN.map(veld => [veld, reeksen[veld].begrip] as const)} opbouw={({ cijfers }, veld) => samenstelling(cijfers[veld as Veld])}/>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
      <div className="card-b">
        <p className="muted">{VELDEN.map(veld => reeksen[veld]).filter(r => r.formule).map(r => `${r.begrip} = ${klein(r.formule!)}. `)}Door inflatie en veroudering is dit een ruwe schatting: vervanging kan meer kosten dan de
          afschrijving. De aankoop van hele ondernemingen telt niet mee.</p>
        {reeks.toReversed().map(({ jaar, rij, cijfers }) => {
          const { basis, eenheid, periode: { start, eind } } = cijfers.investeringen;
          return <section key={jaar} className={styles.kasbron}>
            <h3>{[jaar, ...start ? [basis, eenheid, `${start} t/m ${eind}`] : []].join(" · ")}</h3>
            <ul>{VELDEN.map(veld => {
              const c = cijfers[veld];
              const waarde = open(c) ? undefined : bedrag(c);
              return <li key={veld} {...plaats(sleutel(veld, jaar), waarde ?? "open")}>{c.begrip} · {waarde ? c.geschat ? metStatus(waarde, c) : waarde : "—"}
                <Herkomst rij={rij} bron={herkomstVan(c)} naam={`${c.begrip} ${jaar}`} eenheid={eenheidskop(c)}/></li>;
            })}</ul>
          </section>;
        })}</div>
    </details>
  </div>;
}
