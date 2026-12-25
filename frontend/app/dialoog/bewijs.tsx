import { Component, useEffect, useLayoutEffect, useRef, useState, type MouseEvent, type ReactNode } from "react";
import { uitBasis } from "../cijferpakket";
import { Melding } from "../melding";
import { KOERSBEGIN, koersperiode } from "../koersgrafiek";
import { Koersverloop, Mislukt, type Prijsuitkomst } from "../prijs";
import { Uitkomstnoot, overPeriode } from "../verdienkracht";
import { Ophaalmelding, Verslagmelding } from "../verslagmelding";
import paginastijl from "../verdienkracht.module.css";
import { bestek, noteringstekst } from "./basis";
import { cijfernaam, leesCijfers, vasteKaarten, type Cijferverwijzing } from "./cijfers";
import { reden, vraag, type Basis, type Beurt, type Meegestuurd } from "./gegevens";
import { KAARTEN, type Gekozen, type Kaart } from "./kaarten";
import styles from "./dialoog.module.css";

/** De vastgelegde cijfers van een nog niet verstuurd bericht. Hoort een ingevoegd cijfer daar niet bij, dan staat in `eerder` waar
    de cijfers staan waar het wel uit komt; `periode` is dan zijn eigen periode. */
export type Concept = { periode: number; kaarten: Gekozen[] } & ({ basis: Basis; eerder?: undefined } | { basis?: undefined; eerder: string });

/** De cijfers van één beurt zoals zij toen zijn vastgelegd, met hun oorspronkelijke herkomst en de modelinvoer, of die van een concept.
    `cijfer` opent de herkomst van precies dat cijfer. */
export function Bewijs({ gesprek, beurt, concept, kaart, cijfer, sluit }: {
  gesprek: string; beurt?: Beurt; concept?: Concept; kaart?: string; cijfer?: Cijferverwijzing; sluit: () => void;
}) {
  const venster = useRef<HTMLDialogElement>(null);
  const [opgehaald, zet] = useState<Meegestuurd>();
  const [eerdere, zetEerdere] = useState<Basis>();
  const [onvindbaar, meldOnvindbaar] = useState(false);
  const basis = beurt ? opgehaald?.basis : concept?.basis ?? eerdere;
  const beurtId = beurt?.id, eerder = concept?.eerder;
  const [fout, meld] = useState("");

  useLayoutEffect(() => {
    const element = venster.current!;
    element.showModal();
    return () => element.close();
  }, []);
  useEffect(() => {
    if (!beurtId) return;
    const controller = new AbortController();
    vraag<Meegestuurd>(`/api/v1/gesprekken/${gesprek}/beurten/${beurtId}`, undefined, controller.signal)
      .then(zet, f => { if (!controller.signal.aborted) meld(reden(f)); });
    return () => controller.abort();
  }, [gesprek, beurtId]);
  useEffect(() => {
    if (!eerder) return;
    const controller = new AbortController();
    vraag<Basis>(eerder, undefined, controller.signal).then(zetEerdere, f => { if (!controller.signal.aborted) meld(reden(f)); });
    return () => controller.abort();
  }, [eerder]);
  useEffect(() => {
    if (!basis) return;
    if (!cijfer) return venster.current!.querySelector(`[data-bewijs="${kaart}"]`)?.scrollIntoView({ block: "start" });
    const vak = [...venster.current!.querySelectorAll<HTMLElement>("[data-bewijs]")].find(v => v.dataset.bewijs === cijfer.id.split("|")[0]);
    const element = vak && leesCijfers(vak, vak.dataset.bewijs as Kaart).find(([c]) => c.id === cijfer.id && c.tekst === cijfer.tekst)?.[1];
    meldOnvindbaar(!element);
    if (!element) return;
    // Open alles waar het cijfer in zit en daarna zijn eigen herkomst.
    for (let e = element.parentElement; e; e = e.parentElement) if (e instanceof HTMLDetailsElement) e.open = true;
    const herkomst = element.querySelector("details");
    if (herkomst) herkomst.open = true;
    element.classList.add(styles.aangewezen!);
    element.scrollIntoView({ block: "center" });
    (herkomst?.querySelector("summary") ?? venster.current!).focus({ preventScroll: true });
  }, [basis, kaart, cijfer]);

  /** Een sprong binnen de cijfers blijft bij deze vastgelegde kaarten; op de pagina erachter staan dezelfde namen. */
  function spring(event: MouseEvent) {
    const doel = (event.target as Element).closest('a[href^="#"]')?.getAttribute("href");
    if (!doel) return;
    event.preventDefault();
    venster.current!.querySelector(`[id="${CSS.escape(doel.slice(1))}"]`)?.scrollIntoView({ block: "start" });
  }

  const ontbreekt = fout || opgehaald?.fout || (opgehaald && !opgehaald.basis && "De vastgelegde cijfers zijn niet gevonden.");
  return <dialog ref={venster} className={styles.bewijs} aria-labelledby="bewijstitel" onClickCapture={spring}
    onCancel={event => { event.stopPropagation(); sluit(); }}>
    <div className={styles.bewijskop}>
      <h2 id="bewijstitel">Gebruikte cijfers</h2>
      <button type="button" onClick={sluit}>Sluiten</button>
    </div>
    {ontbreekt ? <Melding soort="fout" kop="De gebruikte cijfers zijn niet te tonen.">{ontbreekt}</Melding>
      : !basis && <p role="status" className="muted">Cijfers laden…</p>}
    {onvindbaar && cijfer && <Melding soort="fout" kop={`${cijfernaam(cijfer)} is niet te vinden.`}>Deze vastgelegde cijfers tonen het niet met de waarde “{cijfer.tekst}”.</Melding>}
    {basis && <Vangnet><Vastgelegd basis={basis} periode={(beurt ?? concept!).periode} kaarten={(beurt ?? concept!).kaarten}
      van={beurt ? "Vastgelegd toen je deze vraag verstuurde." : eerder ? "Vastgelegd toen je dit cijfer koos. Het hoort niet bij je volgende bericht."
        : "Vastgelegd voor je volgende bericht."} cijfer={cijfer}/></Vangnet>}
    {opgehaald && beurt && <details className="card-b">
      <summary>Wat ging er naar {beurt.rol}?</summary>
      <p className="muted">De letterlijke modelinvoer van deze beurt · instructieversie {opgehaald.instructieversie}</p>
      <textarea className={styles.modelinvoer} readOnly value={opgehaald.modelinvoer} aria-label="Modelinvoer"/>
    </details>}
  </dialog>;
}

function Vastgelegd({ basis: { inhoud }, periode: gespreksperiode, kaarten: besproken, van, cijfer }: {
  basis: Basis; periode: number; kaarten: Gekozen[]; van: string; cijfer?: Cijferverwijzing;
}) {
  const { aandeel, cijfers, prijs, periode } = uitBasis(inhoud, gespreksperiode);
  const analyse = cijfers.volledig && overPeriode(cijfers.volledig, periode);
  const a = prijs.passend?.analyse;
  const kaarten = vasteKaarten(inhoud, gespreksperiode, a => <Koersbewijs a={a}
    begin={cijfer?.id.startsWith("koers|") ? koersperiode(a.verloop, cijfer.jaar) : besproken.find(k => k.id === "koers")?.keuze}/>);
  const gekozen = besproken.flatMap(k => kaarten.filter(([id, inhoud]) => id === k.id && inhoud));
  const overig = kaarten.filter(([id]) => !gekozen.some(([g]) => g === id));
  const toon = ([id, inhoud]: [Kaart, ReactNode]) => inhoud && <section key={id} data-bewijs={id} aria-label={KAARTEN[id][1]}>{inhoud}</section>;
  return <div className={paginastijl.pagina}>
    <p><strong>{aandeel.naam}</strong> · {noteringstekst(aandeel)}<br/>{Object.values(bestek(inhoud, periode)).join(" · ")}</p>
    <p className="muted">{van} Latere cijfers veranderen dit niet. Open <strong>Herkomst</strong> bij
      een bedrag voor de bronposten.</p>
    <Ophaalmelding cijfers={cijfers} getroffen="Alle uitkomsten hieronder rekenen"/>
    <Verslagmelding cijfers={cijfers}/>
    {prijs.fout && <Melding soort="fout" kop={a ? "Prijs bijwerken mislukt." : "Prijs laden mislukt."}>{prijs.fout}</Melding>}
    {a && <Mislukt fouten={prijs.passend!.fouten} a={a}/>}
    {gekozen.map(toon)}
    {gekozen.length > 0 && <h2>Overige cijfers uit hetzelfde pakket</h2>}
    {overig.map(toon)}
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
