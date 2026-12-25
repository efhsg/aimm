import { Component, useEffect, useLayoutEffect, useRef, useState, type MouseEvent, type ReactNode } from "react";
import { uitBasis } from "../cijferpakket";
import { Melding } from "../melding";
import { KOERSBEGIN } from "../koersgrafiek";
import { Koersverloop, Mislukt, Prijsberekening, prijskaarten, type Prijsuitkomst } from "../prijs";
import { Slotkoersbron } from "../prijstabel";
import { Uitkomstnoot, overPeriode, verdienkrachtkaarten } from "../verdienkracht";
import { Ophaalmelding, Verslagmelding, achterstand } from "../verslagmelding";
import paginastijl from "../verdienkracht.module.css";
import { bestek, noteringstekst } from "./basis";
import { reden, vraag, type Basis, type Beurt, type Meegestuurd } from "./gegevens";
import { KAARTEN, type Kaart } from "./kaarten";
import styles from "./dialoog.module.css";

/** De cijfers en de modelinvoer van één beurt zoals zij toen zijn vastgelegd, met hun oorspronkelijke herkomst. */
export function Bewijs({ gesprek, beurt, kaart, sluit }: { gesprek: string; beurt: Beurt; kaart?: string; sluit: () => void }) {
  const venster = useRef<HTMLDialogElement>(null);
  const [gegevens, zet] = useState<Meegestuurd>();
  const [fout, meld] = useState("");

  useLayoutEffect(() => {
    const element = venster.current!;
    element.showModal();
    return () => element.close();
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    vraag<Meegestuurd>(`/api/v1/gesprekken/${gesprek}/beurten/${beurt.id}`, undefined, controller.signal)
      .then(zet, f => { if (!controller.signal.aborted) meld(reden(f)); });
    return () => controller.abort();
  }, [gesprek, beurt.id]);
  useEffect(() => {
    if (gegevens && kaart) venster.current!.querySelector(`[data-bewijs="${kaart}"]`)?.scrollIntoView({ block: "start" });
  }, [gegevens, kaart]);

  /** Een sprong binnen de cijfers blijft bij deze vastgelegde kaarten; op de pagina erachter staan dezelfde namen. */
  function spring(event: MouseEvent) {
    const doel = (event.target as Element).closest('a[href^="#"]')?.getAttribute("href");
    if (!doel) return;
    event.preventDefault();
    venster.current!.querySelector(`[id="${CSS.escape(doel.slice(1))}"]`)?.scrollIntoView({ block: "start" });
  }

  const ontbreekt = fout || gegevens?.fout || (gegevens && !gegevens.basis && "De vastgelegde cijfers zijn niet gevonden.");
  return <dialog ref={venster} className={styles.bewijs} aria-labelledby="bewijstitel" onClickCapture={spring}
    onCancel={event => { event.stopPropagation(); sluit(); }}>
    <div className={styles.bewijskop}>
      <h2 id="bewijstitel">Gebruikte cijfers</h2>
      <button type="button" onClick={sluit}>Sluiten</button>
    </div>
    {ontbreekt ? <Melding soort="fout" kop="De gebruikte cijfers zijn niet te tonen.">{ontbreekt}</Melding>
      : !gegevens && <p role="status" className="muted">Cijfers laden…</p>}
    {gegevens?.basis && <Vangnet><Vastgelegd basis={gegevens.basis} beurt={beurt}/></Vangnet>}
    {gegevens && <details className="card-b">
      <summary>Wat ging er naar {beurt.rol}?</summary>
      <p className="muted">De letterlijke modelinvoer van deze beurt · instructieversie {gegevens.instructieversie}</p>
      <textarea className={styles.modelinvoer} readOnly value={gegevens.modelinvoer} aria-label="Modelinvoer"/>
    </details>}
  </dialog>;
}

function Vastgelegd({ basis: { inhoud }, beurt }: { basis: Basis; beurt: Beurt }) {
  const { aandeel, cijfers, prijs, periode } = uitBasis(inhoud, beurt.periode);
  const analyse = cijfers.volledig && overPeriode(cijfers.volledig, periode);
  const a = prijs.passend?.analyse;
  const kaarten: [Kaart, ReactNode][] = [
    ...(analyse ? verdienkrachtkaarten({ analyse, periode }) : []),
    ...(a ? [["koers", <><Slotkoersbron a={a}/><Koersbewijs a={a} begin={beurt.kaarten.find(k => k.id === "koers")?.keuze}/></>] as [Kaart, ReactNode],
      ...prijskaarten({ a, naam: aandeel.naam, achterstand: achterstand(cijfers.volledig?.jaarverslag), verdienkracht: "" })] : []),
  ];
  const gekozen = beurt.kaarten.flatMap(k => kaarten.filter(([id, inhoud]) => id === k.id && inhoud));
  const overig = kaarten.filter(([id]) => !gekozen.some(([g]) => g === id));
  const toon = ([id, inhoud]: [Kaart, ReactNode]) => inhoud && <section key={id} data-bewijs={id} aria-label={KAARTEN[id][1]}>{inhoud}</section>;
  return <div className={paginastijl.pagina}>
    <p><strong>{aandeel.naam}</strong> · {noteringstekst(aandeel)}<br/>{Object.values(bestek(inhoud, periode)).join(" · ")}</p>
    <p className="muted">Vastgelegd toen je deze vraag verstuurde. Latere cijfers veranderen dit niet. Open <strong>Herkomst</strong> bij
      een bedrag voor de bronposten.</p>
    <Ophaalmelding cijfers={cijfers} getroffen="Alle uitkomsten hieronder rekenen"/>
    <Verslagmelding cijfers={cijfers}/>
    {prijs.fout && <Melding soort="fout" kop={a ? "Prijs bijwerken mislukt." : "Prijs laden mislukt."}>{prijs.fout}</Melding>}
    {a && <Mislukt fouten={prijs.passend!.fouten} a={a}/>}
    {gekozen.map(toon)}
    {gekozen.length > 0 && <h2>Overige cijfers uit hetzelfde pakket</h2>}
    {overig.map(toon)}
    {a && <Prijsberekening a={a} verdienkracht=""/>}
    {analyse && <Uitkomstnoot analyse={analyse}/>}
  </div>;
}

/** De koersgrafiek begint op de periode die ik besprak. */
function Koersbewijs({ a, begin }: { a: Prijsuitkomst; begin?: string | null }) {
  return <Koersverloop a={a} periode={useState(begin ?? KOERSBEGIN)}/>;
}

/** Cijfers die dit scherm niet meer kan lezen, geven een reden in plaats van een leeg venster. */
class Vangnet extends Component<{ children: ReactNode }, { stuk: boolean }> {
  state = { stuk: false };
  static getDerivedStateFromError() { return { stuk: true }; }
  render() {
    return this.state.stuk ? <Melding soort="fout" kop="De gebruikte cijfers zijn niet te tonen.">Deze versie van AIMM kan de
      vastgelegde vorm niet lezen. De modelinvoer hieronder bevat dezelfde cijfers als tekst.</Melding> : this.props.children;
  }
}
