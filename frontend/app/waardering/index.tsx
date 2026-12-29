import type { ReactNode } from "react";
import { Melding } from "../melding";
import { dag, klein, opsomming, ophaaldatum, perAandeel } from "../verdienkracht/notatie";
import { Berekeningkeuze, Soort } from "./bewaard";
import type { Waarderingsstand } from "./gegevens";
import { Formulier, Keuze, Veldje } from "./invoer";
import { OORDELEN, PADEN, PADNAMEN, verschillen, type Basis, type Invoer, type Pad, type Uitkomst } from "./model";
import { Aanloop, Aannames, Concurrentievoordeel, Financierbaarheid, Jaarpaden, Kapitaalkosten, Koerseis, STAND, Schuldvariant, Waarden, koerstekst, pct, verschil } from "./uitkomst";
import styles from "./waardering.module.css";

/** Economische waarde en prijsoordeel: wat de koers vraagt, wat vier paden waard zijn en wat de belegger daarvan vindt.
    Alle uitkomsten komen uit de analyse; deze kaart toont ze en legt de invoer vast. */
export function Waarderingskaart({ w }: { w: Waarderingsstand }) {
  const { concept: c, uitkomst: u, bewaard } = w;
  // Bij een bank of verzekeraar past deze berekening niet; dan is er geen kaart.
  if (w.reden && !c && !bewaard.length) return null;
  if (!c) return w.laadfout || w.fout ? <Waarderingsfout w={w} kop="Economische waarde laden mislukt.">{w.laadfout || w.fout}</Waarderingsfout> : null;
  const opnieuw = w.laadfout && <button type="button" onClick={w.opnieuw}>Opnieuw proberen</button>;
  const { invoer: i, basis } = c;
  const anders = w.nu ? verschillen(basis, w.nu.basis) : [];
  const leeg = c.van === undefined && !PADNAMEN.some(([pad]) => u?.paden[pad].waarde) && !u?.vereist.pad;
  return <div className="card" id="waardering">
    <div className="card-h"><h2>Is de koers verdedigbaar?</h2>
      <div className={styles.knoppen}>
        {bewaard.length > 0 && <Berekeningkeuze titel={`Bewaarde berekeningen (${bewaard.length})`} bewaard={bewaard} gekozen={c.van} bezig={!!w.bezig}
          kies={id => { if (id !== undefined && weggooien(c.gewijzigd)) w.open(id); }}/>}
        {(c.van !== undefined || c.gewijzigd) && w.nu && <button type="button" onClick={() => { if (weggooien(c.gewijzigd)) w.begin(); }}>Nieuwe berekening</button>}
        <Bewaarknop w={w}/>
      </div></div>
    <div className={`card-b ${styles.kaart}`}>
      <p><strong>Economische waarde en prijsoordeel</strong> · <Soort soort={i.soort} rekenproef="Rekenproef, geen taxatie"/>{i.naam && ` · ${i.naam}`}
        <br/><span role="status" className="muted">{berekeningstand(w)}
          {" · koers van "}{i.start.koersdatum ? dag(i.start.koersdatum) : "onbekende datum"}</span></p>
      {w.laadfout && <Melding soort="fout" kop={w.achter ? "Deze berekening rust op eerdere jaarcijfers." : "Niet vergeleken met de cijfers van nu."} knop={opnieuw}>{w.laadfout} De
        berekening gebruikt de jaarcijfers opgehaald op {ophaaldatum(basis.jaarcijfers, "short")}{basis.koers.datum && ` en de koers van ${dag(basis.koers.datum)}`}. Wat je zelf invulde, blijft staan.</Melding>}
      {w.fout && <Melding soort="fout" kop="Dat lukte niet.">{w.fout}</Melding>}
      {w.onleesbaar.length > 0 && <Melding soort="fout" kop="Deze invoer is niet te lezen.">{opsomming.format(w.onleesbaar)}.{!w.bijgewerkt && " De uitkomst hieronder hoort bij je vorige invoer."}</Melding>}
      {anders.length > 0 && <Melding soort="info" kop="De opgeslagen cijfers zijn sindsdien veranderd." knop={<button type="button" onClick={w.neemNieuweBasis}>Reken met de nieuwe cijfers</button>}>
        Deze berekening staat nog op de oude: {anders.map(([naam, oud, nieuw]) => `${klein(naam)} ${oud} → ${nieuw}`).join("; ")}. Wat je zelf invulde, blijft staan.</Melding>}
      {w.reden && <Melding soort="info" kop="Geen nieuwe berekening mogelijk.">{w.reden}</Melding>}
      {u && <div className={w.bijgewerkt ? undefined : styles.oud} aria-busy={w.rekent}>
        <div className={styles.naast}><Koerseis u={u} basis={basis}/><Waarden u={u} basis={basis}/></div>
        <Financierbaarheid u={u} basis={basis} jaren={Number(i.jaren)}/>
        <Concurrentievoordeel u={u} basis={basis}/>
        <Schuldvariant u={u} basis={basis} invoer={i}/>
      </div>}
      {u && !leeg && <Oordeel u={u} i={i} basis={basis} wijzig={w.wijzig} bijgewerkt={w.bijgewerkt} verouderd={anders.length > 0}/>}
    </div>
    <Formulier key={c.ronde} i={i} basis={basis} wijzig={w.wijzig} begin={leeg && !c.gewijzigd}/>
    <Aanloop basis={basis} invoer={i}/>
    {u && <><Kapitaalkosten u={u} invoer={i}/><Aannames u={u}/><Jaarpaden u={u} basis={basis}/></>}
  </div>;
}

/** In plaats van de kaart: wat er mis is, met de bewaarde berekeningen, zodat een andere te openen blijft. */
export function Waarderingsfout({ w, kop, children }: { w: Waarderingsstand; kop: string; children: ReactNode }) {
  return <div className="card" id="waardering"><div className="card-b">
    <Melding soort="fout" kop={kop} knop={w.laadfout && <button type="button" onClick={w.opnieuw}>Opnieuw proberen</button>}>{children}{w.concept && w.fout && ` ${w.fout}`}</Melding>
    {w.bewaard.length > 0 && <Berekeningkeuze titel={`Bewaarde berekeningen (${w.bewaard.length})`} bewaard={w.bewaard} bezig={!!w.bezig}
      kies={id => { if (id !== undefined && weggooien(!!w.concept?.gewijzigd)) w.open(id); }}/>}</div></div>;
}

/** Bewaart de waardering, de eigen prijsgrenzen en de positiegrootte samen: het is één berekening. */
export const Bewaarknop = ({ w }: { w: Waarderingsstand }) => <button type="button" className="btn-primary" disabled={!w.concept?.gewijzigd || !w.bijgewerkt || !!w.bezig || w.onleesbaar.length > 0}
  onClick={w.bewaar}>{w.bezig === "bewaren" ? "Bewaren…" : "Bewaar"}</button>;

/** Waar de berekening staat: leesbaar, berekend en bewaard. */
export function berekeningstand({ concept: c, achter, onleesbaar, rekent, bewaard }: Waarderingsstand) {
  const moment = bewaard.find(b => b.id === c?.van);
  const stand = onleesbaar.length ? "Wacht op leesbare invoer" : rekent ? "Rekent…" : c?.gewijzigd ? "Berekend, nog niet bewaard" : moment ? `Bewaard op ${ophaaldatum(moment.bewaard_op, "short")}` : "Vul je aannames in om te rekenen";
  // Ook de kaarten met de prijsgrenzen en de positie tonen dit.
  return achter ? `${stand} · rust op eerdere jaarcijfers, opgehaald op ${ophaaldatum(c!.basis.jaarcijfers, "short")}` : stand;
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
    {o.label && bijgewerkt && <p>{stand === "geldig" ? <><strong>{OORDELEN[o.label]}</strong> bij een koers van {koerstekst(u, basis)}.{verouderd && " Dit oordeel hoort bij de oude cijfers."}</>
      : stand === "te bevestigen" ? <><strong>Nog te bevestigen: {klein(OORDELEN[o.label])}.</strong> Je oordeel hoort nog niet bij deze berekening. Kijk of het nog klopt.</>
        : <><strong>Oordeel open.</strong> Je koos {klein(OORDELEN[o.label])}, maar {opsomming.format(redenen ?? [])}.</>}
      {" "}{stand === "te bevestigen" && <button type="button" onClick={() => wijzig(v => ({ ...v, oordeel: { ...v.oordeel, bij: u.kenmerk } }))}>Bevestig bij deze berekening</button>}</p>}
    {o.voorkeur && <Draagt u={u} basis={basis} voorkeur={o.voorkeur}/>}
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

/** Wat het oordeel draagt en welk ander pad het kan keren, zoals de analyse het vaststelde. */
function Draagt({ u, basis, voorkeur }: { u: Uitkomst; basis: Basis; voorkeur: Pad }) {
  const p = u.paden[voorkeur], { omslag } = u.oordeel, f = p.financiering;
  if (!p.plaats || !omslag || !f) return <p><strong>Draagt nog geen oordeel.</strong> {p.waarde ? u.koers.reden : p.reden ?? "De invoer van dit pad is niet volledig."}</p>;
  const ligt = (pad: Pad) => `${PADEN[pad]} (${perAandeel(u.paden[pad].in_koersvaluta ?? u.paden[pad].waarde!, basis.koersvaluta)}, ${verschil(u.paden[pad])})`;
  return <ul>
    <li><strong>Dit draagt je oordeel:</strong> {ligt(voorkeur)}, bij een koers van {koerstekst(u, basis)}.
      {u.vereist.marge && ` De koers vraagt ${pct(u.vereist.marge)} marge.`} Financiering: {klein(STAND[f.stand])}{f.tussentijds_open.length > 0 && ", binnen het jaar niet volledig getoetst"}.</li>
    <li><strong>Dit kan het keren:</strong> {omslag.keert.length ? `${opsomming.format(omslag.keert.map(ligt))}.` : "geen ander berekend pad ligt anders tegenover de koers."}
      {omslag.zonder.length > 0 && ` Zonder waarde: ${opsomming.format(omslag.zonder.map(pad => PADEN[pad]))}.`}</li>
  </ul>;
}
