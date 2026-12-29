import type { Jaar, Uitkomst } from "./model";
import { MIN, afgerond, bedragNotatie, jarenreeks, klein, metTeken, miljoen, ongeveer, opsomming, perTekst } from "./notatie";
import { kasbedrag } from "./kasmaat";
import { formuleVan, herinvesteringsnamen } from "./namen";
import { Opbouwzinnen, kasopbouw, Herkomst } from "./herkomst";
import { Sluiting, bedragsom } from "./optelsom";
import { Verschilgrafiek, verschiltekst, type Verschiljaar } from "./verschilgrafiek";
import { AlleenScherm } from "../tekstvorm";
import { Bespreek } from "../dialoog/kaarten";
import { cijfer } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

/** Bruto kasinvesteringen tegenover de geschatte vervangingsbehoefte: het verschil per jaar en gemiddeld over de periode. */
export function Herinvestering({ analyse, periode }: Uitkomst & { periode: number }) {
  const { regels, perioden } = analyse.herinvestering ?? {};
  const selectie = perioden?.[periode];
  if (!regels || !selectie) return null;
  const reeks = analyse.jaren;
  const namen = herinvesteringsnamen(analyse);
  const waarde = ({ kas, herinvestering }: Jaar, veld: string) =>
    veld === "verschil" ? herinvestering?.verschil : kasbedrag(kas, veld);
  const notatie = bedragNotatie(reeks.flatMap(r => regels.map(([veld]) => waarde(r, veld))));
  const bedrag = (w?: string) => notatie(w).replace(/^-/, MIN);
  const grens = ({ herinvestering }: Jaar, veld: string) =>
    herinvestering?.grenzen?.[veld] ? `${herinvestering.grenzen[veld]} ` : "";
  const bekend = reeks.filter(r => regels.some(([veld]) => waarde(r, veld) != null));
  const valutas = new Set(bekend.map(r => r.kas?.valuta));
  const grafiek = valutas.size === 1;
  const getal = (w?: string) => w == null ? undefined : Number(w);
  const kolommen: Verschiljaar[] = reeks.map(r => ({ jaar: r.jaar, grenzen: r.herinvestering?.grenzen ?? {}, betekenis: r.herinvestering?.betekenis,
    investeringen: getal(waarde(r, "investeringen")), vervanging: getal(waarde(r, "vervanging")), verschil: getal(waarde(r, "verschil")), geschat: r.herinvestering?.geschat }));
  const beantwoord = grafiek && selectie.beantwoord;
  const jaarzin = (r: Jaar) => `${r.jaar}: ${regels.map(([veld, naam]) => {
    const w = getal(waarde(r, veld));
    return `${naam.toLowerCase()} ${w == null ? "ontbreekt" : grens(r, veld) + ongeveer({ geschat: r.herinvestering?.geschat?.[veld] }) + (veld === "verschil" ? verschiltekst(w, grens(r, veld)) : miljoen(w))}`;
  }).join(", ")}`;
  // Regels met dezelfde status staan samen; geldt zij voor elk jaar met een vervangingsbehoefte, dan zonder jaren.
  const statussen = perTekst(reeks.flatMap(({ jaar, herinvestering }) => {
    const status = herinvestering?.status ?? {};
    return [...new Set(Object.values(status))].map(tekst => [String(jaar), `${opsomming.format(regels
      .filter(([veld]) => status[veld] === tekst).map(([, naam], i) => i ? naam.toLowerCase() : naam))} · ${tekst}`] as [string, string]);
  }));
  const metStatus = jarenreeks(reeks.filter(r => waarde(r, "vervanging") != null).map(r => r.jaar));
  const formule = formuleVan(reeks, ["herinvestering", "verschil"]) ?? `${namen.investeringen} − ${klein(namen.vervanging)}`;
  const { gemiddelden, jaren, valuta } = selectie;
  const gemiddeld = Number(gemiddelden?.verschil);
  // Per jaar en gemiddeld: investeringen min vervanging is het verschil.
  const sommen = [...reeks.map(r => [r.kas?.valuta, ...["verschil", "investeringen", "vervanging"].map(veld => waarde(r, veld))]),
    [valuta, gemiddelden?.verschil, gemiddelden?.investeringen, gemiddelden?.vervanging]].flatMap(([munt, saldo, op, af]) =>
    saldo == null || op == null || af == null ? [] : [bedragsom(munt, saldo, [op, -Number(af)])]);
  return <div className="card" id="herinvestering">
    <div className="card-h"><h2>{beantwoord ? "Investeert het bedrijf meer dan vervanging vraagt?" : "Groei en herinvestering"}</h2><Bespreek kaart="herinvestering"/></div>
    <div className="card-b">
      <div className={styles.kerncijfer}>
        <div className="muted">Gemiddeld {namen.verschil.toLowerCase()}{gemiddelden && ` · ${jarenreeks(jaren)}`}</div>
        {gemiddelden ? <>
          <div><strong>{ongeveer({ geschat: selectie.geschat?.verschil })}{metTeken(gemiddeld, afgerond(gemiddelden.verschil))}</strong> miljoen {valuta} per jaar</div>
          <div className="muted">{miljoen(gemiddelden.investeringen)} geïnvesteerd tegenover {ongeveer({ geschat: selectie.geschat?.vervanging })}{miljoen(gemiddelden.vervanging)} {namen.vervanging.toLowerCase()}</div>
        </> : <><div className={styles.ontbreekt}>Ontbreekt</div><div>{selectie.reden}</div></>}
      </div>
      {grafiek ? <>
        <AlleenScherm><p className="muted">Bedragen in miljoenen {[...valutas][0]}</p></AlleenScherm>
        <Verschilgrafiek kolommen={kolommen} namen={namen} basis={analyse.herinvestering!.basis}
          label={`Bedragen in miljoenen ${[...valutas][0]}. ${reeks.map(jaarzin).join(". ")}.`}/>
      </> : bekend.map(r => <p key={r.jaar}>{jaarzin(r)} · miljoenen {r.kas?.valuta}</p>)}
      <Sluiting sommen={sommen}/>
      {gemiddelden && <p><strong>Wat vaststaat:</strong> over {jarenreeks(jaren)} investeerde het bedrijf gemiddeld {gemiddeld === 0 ? "evenveel als"
        : `${ongeveer({ geschat: selectie.geschat?.verschil })}${miljoen(Math.abs(gemiddeld))} miljoen ${valuta} per jaar ${gemiddeld > 0 ? "meer" : "minder"} dan`} het afschreef op dezelfde soorten activa.</p>}
      {selectie.geschat && <p>≈ staat bij de {klein(namen.vervanging)}, die uit de afschrijvingen komt, en bij het {klein(namen.verschil)}.</p>}
      {(selectie.voorbehoud || kolommen.some(k => k.verschil != null)) && <p><strong>Let op:</strong> het {klein(namen.verschil)} bewijst geen
        groei of onderinvestering. Een positief verschil kan ook duurdere vervanging zijn en een tekort kan tijdelijk
        zijn.{selectie.voorbehoud && ` ${selectie.voorbehoud}`}</p>}
      {selectie.grens_uitleg && <p>{selectie.grens_uitleg}</p>}
      {/* Bij een open verschil noemt de analyse de grens van de investeringen niet in haar reden per jaar. */}
      {perTekst(reeks.flatMap(({ jaar, kas, herinvestering }) => herinvestering?.reden && kas?.grenzen?.investeringen
        ? [[String(jaar), kas.grenzen.investeringen.reden] as [string, string]] : [])).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · {namen.investeringen} minstens · {reden}</p>)}
      {perTekst(Object.entries(selectie.uitgesloten)).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Telt niet mee in de gemiddelden · {reden}</p>)}
      {statussen.map(([jaar, tekst]) => <p key={tekst} className="muted">{jaar !== metStatus && `${jaar} · `}{tekst}</p>)}
      <Opbouwzinnen reeks={reeks} posten={regels} opbouw={kasopbouw}/>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
      <div className="card-b">
        <p className="muted">{namen.vervanging} = afschrijvingen op dezelfde soorten activa als de {klein(namen.investeringen)}, zonder bijzondere waardeverminderingen. {namen.verschil} = {klein(formule)}. Door inflatie en veroudering is dit een ruwe schatting: vervanging kan meer kosten dan de
          afschrijving. De aankoop van hele ondernemingen telt niet mee.</p>
        {reeks.toReversed().map(rij => <section key={rij.jaar} className={styles.kasbron}>
          <h3>{[rij.jaar, ...(rij.kas?.bedragen ? [rij.kas.basis, rij.kas.valuta, `${rij.kas.start} t/m ${rij.kas.datum}`] : [])].join(" · ")}</h3>
          <ul>{regels.map(([veld, naam]) => <li key={veld} {...cijfer(naam, rij.jaar, { status: rij.herinvestering?.geschat?.[veld], geschat: !!rij.herinvestering?.geschat?.[veld],
            voorbehoud: veld !== "investeringen" && [`De ${klein(namen.vervanging)} komt uit de afschrijvingen op dezelfde soorten activa. Vervanging kan meer kosten dan de afschrijving.`,
              selectie.voorbehoud].filter(Boolean).join(" ") })}>{naam} · {waarde(rij, veld) == null ? "—"
            : `${grens(rij, veld)}${bedrag(waarde(rij, veld))} miljoen ${rij.kas?.valuta}`}{rij.herinvestering?.status?.[veld] && ` · ${rij.herinvestering.status[veld]}`}{waarde(rij, veld) != null && rij.herinvestering?.geschat?.[veld] && ` · ${rij.herinvestering.geschat[veld]}`}
            <Herkomst rij={rij} pad={veld === "verschil" ? ["herinvestering", veld] : ["kas", veld]} naam={`${naam} ${rij.jaar}`}
              eenheid={rij.kas?.valuta && `miljoenen ${rij.kas.valuta}`}/></li>)}</ul>
        </section>)}</div>
    </details>
  </div>;
}
