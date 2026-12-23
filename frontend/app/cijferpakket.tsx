import { useLayoutEffect, useMemo, useRef, useState } from "react";
import { Melding } from "./melding";
import { Koersverloop, Mislukt, Prijsmaten, type Prijsstand } from "./prijs";
import { Slotkoersbron } from "./prijstabel";
import { alsTekst } from "./tekstvorm";
import { Uitkomsten, overPeriode } from "./verdienkracht";
import type { Jaarcijfers } from "./verdienkracht/jaarcijfers";
import { bereik, dag, dagen, ophaaldatum, perTekst } from "./verdienkracht/notatie";
import { Ophaalmelding, Verslagmelding, Verslagverwachting, achterstand } from "./verslagmelding";
import styles from "./aandeel.module.css";

type Aandeel = { naam: string; isin: string; ticker: string; beurs: string; beursnaam: string | null; valuta: string };
type Gegevens = { aandeel: Aandeel; cijfers: Jaarcijfers; prijs: Prijsstand; periode: number };

/** De cijfers van beide tabbladen als tekst, om te bekijken en te kopiëren. */
export function Cijferpakket({ sluit, ...gegevens }: Gegevens & { sluit: () => void }) {
  const dialoog = useRef<HTMLDialogElement>(null);
  const veld = useRef<HTMLTextAreaElement>(null);
  const [uitslag, meld] = useState<{ tekst: string; gelukt: boolean }>();
  const { aandeel, cijfers, prijs, periode } = gegevens;
  const { volledig, status, fout, opmerking } = cijfers;
  // Tot beide opgeslagen uitkomsten bij elkaar horen, is er geen pakket.
  const tekst = useMemo(() => prijs.gelezen ? alsTekst(<Inhoud {...gegevens}/>) : undefined,
    [aandeel, volledig, status, fout, opmerking, prijs.gelezen, prijs.passend, prijs.fout, prijs.werkt, periode]);

  // Sluit vóór het venster verdwijnt, zodat de browser de focus teruggeeft aan de knop.
  useLayoutEffect(() => {
    const venster = dialoog.current!;
    venster.showModal();
    return () => venster.close();
  }, []);

  async function kopieer() {
    if (!tekst) return;
    let gelukt = true;
    try {
      await navigator.clipboard.writeText(tekst);
    } catch {
      gelukt = false;
      veld.current?.focus();
      veld.current?.select();
    }
    meld({ tekst, gelukt });
  }

  // Een melding hoort bij de tekst die is gekopieerd; na een wijziging geldt zij niet meer.
  const melding = uitslag?.tekst === tekst ? uitslag : undefined;
  return <dialog ref={dialoog} className={styles.pakket} aria-labelledby="pakkettitel" onCancel={sluit}>
    <h2 id="pakkettitel">Cijferpakket {aandeel.naam}</h2>
    {tekst == null ? <p role="status" className="muted">Cijfers laden…</p>
      : <textarea ref={veld} readOnly value={tekst} aria-label="Cijferpakket als tekst"/>}
    <div role="status">{melding && (melding.gelukt ? <strong>Gekopieerd.</strong>
      : <><strong>Kopiëren is niet gelukt.</strong> De tekst is geselecteerd; kopieer haar zelf.</>)}</div>
    <div className={styles.knoppen}>
      <button onClick={sluit}>Sluiten</button>
      <button className="btn-primary" disabled={tekst == null} onClick={kopieer}>Kopiëren</button>
    </div>
  </dialog>;
}

function Inhoud({ aandeel, cijfers, prijs, periode }: Gegevens) {
  const analyse = cijfers.volledig && overPeriode(cijfers.volledig, periode);
  const jaren = analyse?.jaren ?? [];
  const verslag = analyse?.jaarverslag;
  const a = prijs.passend?.analyse;
  const valutas = perTekst(jaren.flatMap(r => r.valuta ? [[String(r.jaar), r.valuta] as [string, string]] : []));
  return <>
    <h1>Cijferpakket {aandeel.naam}</h1>
    <p>Notering: {aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs} · ISIN {aandeel.isin}</p>
    <p>Koersvaluta: {aandeel.valuta}{a?.koers.valuta && a.koers.valuta !== aandeel.valuta && ` (koersen hieronder in ${a.koers.valuta})`}</p>
    {valutas.length > 0 && <p>Verslagvaluta: {valutas.length > 1 ? valutas.map(([reeks, valuta]) => `${valuta} (${reeks})`).join(", ") : valutas[0]![1]}</p>}
    <p>≈ is geschat. Minstens (≥) en hoogstens (≤) geven een grens, geen precies bedrag. Open of ontbreekt betekent niet vastgesteld, niet nul.</p>

    {cijfers.bezig && <Melding soort="info" kop={cijfers.status === "onbekend" ? "Geen verbinding; onbekend of er nieuwe jaarcijfers zijn."
      : analyse ? "Nieuwe jaarcijfers ophalen…" : "Jaarcijfers ophalen…"}>
      {analyse && `De uitkomsten hieronder rekenen nog met de jaarcijfers van ${ophaaldatum(analyse.opgehaald_op, "short")}.`}</Melding>}

    <h1>Verdienkracht{jaren.length > 0 && ` · boekjaren ${bereik(jaren.map(r => r.jaar))}`}</h1>
    <Ophaalmelding cijfers={cijfers} getroffen="Alle uitkomsten hieronder rekenen"/>
    {analyse ? <>
      <p>Jaarcijfers opgehaald op {ophaaldatum(analyse.opgehaald_op, "short")}</p>
      <Verslagverwachting verslag={verslag}/>
      <Verslagmelding cijfers={cijfers}/>
      {analyse.kerncijfers?.afsluitmaand && <p>Boekjaar loopt tot eind {analyse.kerncijfers.afsluitmaand}</p>}
      {jaren.length > 0 && jaren.length < periode && <p>Geen {periode} boekjaren beschikbaar</p>}
      <Uitkomsten analyse={analyse} periode={periode}/>
      <h2>Boekjaren en verslagen</h2>
      <ul>{jaren.map(r => <li key={r.jaar}>{r.jaar}: {r.start && r.datum ? dagen(r.start, r.datum) : "periode onbekend"}
        {r.referentie && ` · uit ${r.referentie}${r.publicatie ? `, gepubliceerd ${dag(r.publicatie.slice(0, 10))}` : ""}`}</li>)}</ul>
    </> : <p>Er zijn nog geen jaarcijfers om te tonen.</p>}

    <h1>Prijs{a?.koers.datum && ` · koers van ${dag(a.koers.datum)}`}</h1>
    {prijs.werkt && <p>Koers bijwerken…</p>}
    {prijs.fout && <Melding soort="fout" kop={a ? "Prijs bijwerken mislukt." : "Prijs laden mislukt."}>{prijs.fout}</Melding>}
    {a ? <>
      <Mislukt fouten={prijs.passend!.fouten} a={a}/>
      <Slotkoersbron a={a}/>
      <Koersverloop a={a}/>
      <Prijsmaten a={a} naam={aandeel.naam} achterstand={achterstand(verslag)} verdienkracht=""/>
    </> : !prijs.fout && <p>Er is nog geen opgeslagen prijs bij deze notering en deze jaarcijfers.</p>}
  </>;
}
