import { useId } from "react";
import { Melding } from "../melding";
import { dag, klein, opsomming, ophaaldatum, perAandeel } from "../verdienkracht/notatie";
import type { Waarderingsstand } from "./gegevens";
import { Formulier, Keuze, Veldje } from "./invoer";
import { OORDELEN, PADEN, PADNAMEN, verschillen, type Basis, type Invoer, type Pad, type Uitkomst } from "./model";
import { Aanloop, Aannames, Concurrentievoordeel, Financierbaarheid, Jaarpaden, Kapitaalkosten, Koerseis, Schuldvariant, Waarden, koerstekst, pct } from "./uitkomst";
import styles from "./waardering.module.css";

/** Economische waarde en prijsoordeel: wat de koers vraagt, wat vier paden waard zijn en wat de belegger daarvan vindt.
    Alle uitkomsten komen uit de analyse; deze kaart toont ze en legt de invoer vast. */
export function Waarderingskaart({ w }: { w: Waarderingsstand }) {
  const { concept: c, uitkomst: u, bewaard } = w;
  const keuze = useId();
  // Bij een bank of verzekeraar past deze berekening niet; dan is er geen kaart.
  if (w.reden && !c && !bewaard.length) return null;
  if (!c) return w.fout ? <div className="card" id="waardering"><div className="card-b"><Melding soort="fout" kop="Economische waarde laden mislukt.">{w.fout}</Melding></div></div> : null;
  const { invoer: i, basis } = c;
  const anders = w.nu ? verschillen(basis, w.nu.basis) : [];
  const moment = bewaard.find(b => b.id === c.van);
  const leeg = c.van === undefined && !PADNAMEN.some(([pad]) => u?.paden[pad].waarde);
  return <div className="card" id="waardering">
    <div className="card-h"><h2>Is de koers verdedigbaar?</h2>
      <div className={styles.knoppen}>
        {bewaard.length > 0 && <><label htmlFor={keuze} className="visually-hidden">Bewaarde berekening</label>
          <select id={keuze} value={c.van ?? ""} disabled={!!w.bezig} onChange={e => { if (e.target.value && weggooien(c.gewijzigd)) w.open(Number(e.target.value)); }}>
            {c.van === undefined && <option value="">Nieuwe berekening</option>}
            {bewaard.map(b => <option key={b.id} value={b.id}>{ophaaldatum(b.bewaard_op, "short")} · {b.naam || (b.soort === "eigen" ? "eigen verwachting" : "rekenproef")}</option>)}
          </select></>}
        {(c.van !== undefined || c.gewijzigd) && w.nu && <button type="button" onClick={() => { if (weggooien(c.gewijzigd)) w.begin(); }}>Nieuwe berekening</button>}
        <button type="button" className="btn-primary" disabled={!c.gewijzigd || !w.bijgewerkt || !!w.bezig || w.onleesbaar.length > 0} onClick={w.bewaar}>{w.bezig === "bewaren" ? "Bewaren…" : "Bewaar"}</button>
      </div></div>
    <div className={`card-b ${styles.kaart}`}>
      <p><strong>Economische waarde en prijsoordeel</strong> · {i.soort === "rekenproef" ? <mark>Rekenproef, geen taxatie</mark> : "eigen verwachting"}{i.naam && ` · ${i.naam}`}
        <br/><span role="status" className="muted">{w.onleesbaar.length ? "Wacht op leesbare invoer" : w.rekent ? "Rekent…" : c.gewijzigd ? "Berekend, nog niet bewaard" : moment ? `Bewaard op ${ophaaldatum(moment.bewaard_op, "short")}` : "Vul je aannames in om te rekenen"}
          {" · koers van "}{i.start.koersdatum ? dag(i.start.koersdatum) : "onbekende datum"}</span></p>
      {w.fout && <Melding soort="fout" kop="Dat lukte niet.">{w.fout}</Melding>}
      {w.onleesbaar.length > 0 && <Melding soort="fout" kop="Deze invoer is niet te lezen.">{opsomming.format(w.onleesbaar)}. De uitkomst hieronder hoort bij je vorige invoer.</Melding>}
      {anders.length > 0 && <Melding soort="info" kop="De opgeslagen cijfers zijn sindsdien veranderd." knop={<button type="button" onClick={w.neemNieuweBasis}>Reken met de nieuwe cijfers</button>}>
        Deze berekening staat nog op de oude: {anders.map(([naam, oud, nieuw]) => `${klein(naam)} ${oud} → ${nieuw}`).join("; ")}. Wat je zelf invulde, blijft staan.</Melding>}
      {w.reden && <Melding soort="info" kop="Geen nieuwe berekening mogelijk.">{w.reden}</Melding>}
      {u && <div className={w.bijgewerkt ? undefined : styles.oud} aria-busy={w.rekent}>
        <div className={styles.naast}><Koerseis u={u} basis={basis} invoer={i}/><Waarden u={u} basis={basis} invoer={i}/></div>
        <Financierbaarheid u={u} basis={basis}/>
        <Concurrentievoordeel u={u} basis={basis} invoer={i}/>
        <Schuldvariant u={u} basis={basis} invoer={i}/>
      </div>}
      {u && !leeg && <Oordeel u={u} i={i} basis={basis} wijzig={w.wijzig} bijgewerkt={w.bijgewerkt} verouderd={anders.length > 0}/>}
    </div>
    <Formulier i={i} basis={basis} wijzig={w.wijzig} begin={leeg && !c.gewijzigd}/>
    <Aanloop basis={basis} invoer={i}/>
    {u && <><Kapitaalkosten u={u} invoer={i}/><Aannames invoer={i}/><Jaarpaden u={u} basis={basis}/></>}
  </div>;
}

const weggooien = (gewijzigd: boolean) => !gewijzigd || confirm("Je wijzigingen zijn niet bewaard. Toch doorgaan?");

/** Het oordeel is van de belegger. AIMM toont wat het draagt, wat het kan keren en of het nog bij de berekening hoort. */
function Oordeel({ u, i, basis, wijzig, bijgewerkt, verouderd }: { u: Uitkomst; i: Invoer; basis: Basis; wijzig: Waarderingsstand["wijzig"]; bijgewerkt: boolean; verouderd: boolean }) {
  const o = i.oordeel;
  // Een ander oordeel is nog niet bevestigd bij deze berekening.
  const zet = (deel: Partial<Invoer["oordeel"]>) => wijzig(v => ({ ...v, oordeel: { ...v.oordeel, bij: null, ...deel } }));
  const paden: [Pad | "", string][] = [["", "Nog geen keuze"], ...PADNAMEN];
  const { stand, redenen } = u.oordeel;
  return <section className={styles.oordeel}>
    <h3>Jouw prijsoordeel</h3>
    {o.label && bijgewerkt && <p>{stand === "geldig" ? <><strong>{OORDELEN[o.label]}</strong> bij een koers van {koerstekst(i, basis)}.{verouderd && " Dit oordeel hoort bij de oude cijfers."}</>
      : stand === "te bevestigen" ? <><strong>Nog te bevestigen: {klein(OORDELEN[o.label])}.</strong> Je oordeel hoort nog niet bij deze berekening. Kijk of het nog klopt.</>
        : <><strong>Oordeel open.</strong> Je koos {klein(OORDELEN[o.label])}, maar {opsomming.format(redenen ?? [])}.</>}
      {" "}{stand === "te bevestigen" && <button type="button" onClick={() => wijzig(v => ({ ...v, oordeel: { ...v.oordeel, bij: u.kenmerk } }))}>Bevestig bij deze berekening</button>}</p>}
    {o.voorkeur && <Draagt u={u} i={i} basis={basis} voorkeur={o.voorkeur}/>}
    <div className={styles.velden}>
      <Keuze naam="Centraal pad" waarde={o.voorkeur} zet={voorkeur => zet({ voorkeur })} opties={paden} uitleg="het pad dat je het aannemelijkst vindt"/>
      <Keuze naam="Prijsoordeel" waarde={o.label} zet={label => zet({ label })} opties={[["", "Nog geen oordeel"], ...Object.entries(OORDELEN) as [keyof typeof OORDELEN, string][]]}/>
      <Keuze naam="Sterkste alternatief" waarde={o.alternatief} zet={alternatief => zet({ alternatief })} opties={paden}/>
    </div>
    <Veldje naam="Waarom dit oordeel?" lang waarde={o.motivering} zet={motivering => zet({ motivering })} uitleg="weeg de vereiste marge, de financiering en de waarden samen"/>
    <Veldje naam="Waarom kan het alternatief gelijk krijgen?" lang waarde={o.tegenargument} zet={tegenargument => zet({ tegenargument })}/>
    <Veldje naam="Wanneer verander je van oordeel?" lang waarde={o.omslag} zet={omslag => zet({ omslag })} uitleg="een waarneembaar feit, met een moment"/>
    <p className="muted">AIMM kiest geen oordeel en geeft geen koopadvies.</p>
  </section>;
}

function Draagt({ u, i, basis, voorkeur }: { u: Uitkomst; i: Invoer; basis: Basis; voorkeur: Pad }) {
  const p = u.paden[voorkeur];
  if (!p.waarde || !p.tegenover_koers) return <p><strong>Draagt nog geen oordeel.</strong> {p.waarde ? u.koers.reden : p.reden}</p>;
  const boven = Number(p.tegenover_koers) > 0;
  const bedrag = (pad: Pad) => perAandeel(u.paden[pad].in_koersvaluta ?? u.paden[pad].waarde!, basis.koersvaluta);
  const keert = PADNAMEN.filter(([pad]) => u.paden[pad].tegenover_koers && Number(u.paden[pad].tegenover_koers) > 0 !== boven);
  const onbekend = PADNAMEN.filter(([pad]) => !u.paden[pad].waarde).map(([, naam]) => naam);
  const f = p.financiering!;
  return <ul>
    <li><strong>Dit draagt je oordeel:</strong> het pad {PADEN[voorkeur]} geeft {bedrag(voorkeur)}, {boven ? "boven" : "onder"} de koers van {koerstekst(i, basis)}.
      {u.vereist.marge && ` De koers vraagt ${pct(u.vereist.marge)} marge.`} Financiering: {{ tekort: "ongedekt tekort", buffertekort: "tijdelijk onder de buffer", voldoet: "buffer gehaald" }[f.stand]}{f.tussentijds_open.length > 0 && ", binnen het jaar niet volledig getoetst"}.</li>
    <li><strong>Dit kan het keren:</strong> {keert.length ? `${opsomming.format(keert.map(([pad, naam]) => `${naam} (${bedrag(pad)})`))} ligt${keert.length > 1 ? "en" : ""} aan de andere kant van de koers.` : "geen van de andere berekende paden ligt aan de andere kant van de koers."}
      {onbekend.length > 0 && ` Zonder waarde: ${opsomming.format(onbekend)}.`}</li>
  </ul>;
}
