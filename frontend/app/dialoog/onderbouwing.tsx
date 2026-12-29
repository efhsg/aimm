import { Component, useEffect, useLayoutEffect, useMemo, useRef, useState, type MouseEvent, type ReactNode, type RefObject } from "react";
import { uitBasis } from "../cijferpakket";
import { KOERSBEGIN, koersperiode } from "../koersgrafiek";
import { Melding } from "../melding";
import { Koersverloop, type Prijsuitkomst } from "../prijs";
import paginastijl from "../verdienkracht.module.css";
import { Jaarreeks, jaarreeks } from "./jaarreeks";
import { afwijking, bestek, opScherm, peildatum } from "./basis";
import { cijfernaam, isGeschat, vasteKaarten, vindCijfers, waardetekst, type Cijfer, type Gegeven } from "./cijfers";
import type { Scherm, Vast } from "./gegevens";
import type { Kaart } from "./kaarten";
import styles from "./dialoog.module.css";

/** Een gegeven waarnaar een antwoord aantoonbaar verwijst. Zonder `gegeven` is alleen het vastgelegde bedrag nog leesbaar. */
export type Doel = { cijfer: Cijfer; gegeven?: Gegeven };
/** Het cijfer dat ik in een antwoord controleer, met de andere gegevens waar dat antwoord naar verwijst. */
export type Controle = {
  nummer: number; periode: number; vast: Vast; doel: Doel; doelen: Doel[];
  kies: (id: string) => void; /** `stil`: ik ga zelf ergens anders heen, dus de focus blijft waar zij is. */ sluit: (stil?: boolean) => void;
  /** Open alle vastgelegde cijfers bij deze kaart. */ toonAlles: (kaart?: string) => void;
};

/** Een vermelding die AIMM niet kon controleren: de tekst uit het antwoord, de reden en het gegeven waar de specialist naar wees, als dat in
    het pakket staat. */
export type Afwijzing = { nummer: number; periode: number; vast?: Vast; tekst: string; reden: string; cijfer?: Cijfer; sluit: (stil?: boolean) => void };

const status = (cijfer: Cijfer) => cijfer.tekst.split(" · ").slice(1).join(" · ");

/** De bedragen achter één cijfer: eerst wat ik nodig heb om het te toetsen, uitgeklapt de bronposten. */
export function Onderbouwing({ controle: { nummer, periode, vast, doel: { cijfer, gegeven }, sluit }, kaart, scherm }: { controle: Controle;
  /** De vastgelegde kaart, als die niet al ernaast staat. */ kaart?: ReactNode; /** Het scherm achter het gesprek, om een verschil te noemen. */ scherm: Scherm }) {
  const invoer = gegeven?.uit ?? [];
  const eigen = (gegeven?.cijfer ?? cijfer).toelichting;
  const geschat = isGeschat(cijfer);
  // Bij een schatting horen berekening, afronding en voorbehoud meteen in beeld.
  const direct = geschat || !gegeven ? eigen : invoer.length ? [] : eigen.slice(0, 1);
  const later = eigen.slice(direct.length);
  const zelfde = invoer.every(({ cijfer: c }) => c.begrip === invoer[0]!.cijfer.begrip && c.jaar);
  const reeks = useMemo(() => gegeven && vast.gegevens && jaarreeks(vast.gegevens, gegeven), [gegeven, vast]);
  const datum = vast.basis && gegeven && peildatum(vast.basis.inhoud, periode, gegeven.kaart);
  return <section className={styles.onderbouwing} data-onderbouwing="" data-toevoeging="" aria-label={`Gebruikte cijfers bij vraag ${nummer}`}>
    <div className={styles.onderbouwingskop}><strong>Gebruikte cijfers · Vraag {nummer}</strong>
      <button type="button" onClick={() => sluit()}>Sluiten</button></div>
    <p><strong>{cijfernaam(cijfer)}</strong>{geschat && <span className={styles.schatting}>Schatting</span>}
      {vast.basis && <span className="muted"> · {vast.basis.inhoud.aandeel.naam}{datum && ` · ${datum}`}</span>}</p>
    {invoer.length > 0 ? <dl className={styles.stappen}>
      {invoer.map(({ cijfer: c }) => <div key={c.id}><dt>{zelfde ? `${c.begrip} ${c.jaar}` : cijfernaam(c)}</dt><dd><strong>{waardetekst(c)}</strong><small>{status(c)}</small></dd></div>)}
      <div><dt>{/^Groei/.test(cijfer.begrip) ? "Verandering" : "Uitkomst"}</dt><dd><strong>{waardetekst(cijfer)}</strong>{geschat && <small>{status(cijfer)}</small>}</dd></div>
    </dl> : <p><strong>{waardetekst(cijfer)}</strong>{status(cijfer) && ` · ${status(cijfer)}`}</p>}
    {reeks && <Jaarreeks reeks={reeks} gekozen={cijfer.jaar}/>}
    {direct.length > 0 && <ul>{direct.map(regel => <li key={regel}>{regel}</li>)}</ul>}
    {gegeven ? <details>
      <summary>Herkomst en voorbehoud</summary>
      {later.map(regel => <p key={regel}>{regel}</p>)}
      {[...invoer, gegeven].map(g => <Bronposten key={g.cijfer.id} gegeven={g}/>)}
    </details> : <p role="status">De kaart van toen is niet te tonen: {vast.fout ?? "deze versie van AIMM toont dit gegeven niet meer."} Dit zijn de bedragen zoals
      zij bij het versturen zijn vastgelegd.</p>}
    <Verschil nummer={nummer} periode={periode} vast={vast} gegeven={gegeven} scherm={scherm}/>
    {kaart}
  </section>;
}

/** Of het scherm bij dit gegeven iets anders toont dan bij de beurt is vastgelegd. */
function Verschil({ nummer, periode, vast, gegeven, scherm }: { nummer: number; periode: number; vast?: Vast; gegeven?: Gegeven; scherm: Scherm }) {
  const basis = vast?.basis;
  if (!basis || !gegeven || scherm.klaar && !afwijking({ id: gegeven.kaart, naam: "" }, basis, periode, scherm)) return null;
  return <p>Vastgelegd bij vraag {nummer}: {Object.values(bestek(basis.inhoud, periode)).join(" · ")}<br/>
    <span className="muted">Op het scherm: {opScherm(basis, periode, scherm)}</span></p>;
}

/** Waarom AIMM een vermelding niet bevestigt, met het gegeven erbij zodat ik zelf kan vergelijken. */
export function Reden({ afwijzing: { nummer, periode, vast, tekst, reden, cijfer, sluit }, scherm }: { afwijzing: Afwijzing; scherm: Scherm }) {
  return <section className={styles.onderbouwing} data-onderbouwing="" data-toevoeging="" aria-label={`Niet te controleren bij vraag ${nummer}`}>
    <div className={styles.onderbouwingskop}><strong>Niet te controleren · Vraag {nummer}</strong>
      <button type="button" onClick={() => sluit()}>Sluiten</button></div>
    <p>AIMM bevestigt deze vermelding niet: “{tekst}”.</p>
    <p><strong>Reden:</strong> {reden}.</p>
    {cijfer && <p><strong>De verwijzing wees naar:</strong> {cijfernaam(cijfer)} · {cijfer.tekst}</p>}
    <Verschil nummer={nummer} periode={periode} vast={vast} gegeven={cijfer && vast?.gegevens?.get(cijfer.id)} scherm={scherm}/>
  </section>;
}

/** De herkomst zoals de vastgelegde kaart haar bij dit cijfer uitklapt. */
function Bronposten({ gegeven: { cijfer, element } }: { gegeven: Gegeven }) {
  const inhoud = useMemo(() => [...element.querySelectorAll("details")].filter(d => !element.contains(d.parentElement!.closest("details"))).map(d => {
    const kopie = d.cloneNode(true) as HTMLElement;
    kopie.querySelector("summary")!.remove();
    kopie.querySelectorAll("[id]").forEach(e => e.removeAttribute("id"));
    return kopie.innerHTML;
  }).join(""), [element]);
  // Eigen weergave van opgeslagen uitkomsten: React heeft de tekst daarin al onschadelijk gemaakt.
  return inhoud && <div><p><strong>{cijfernaam(cijfer)}</strong> · {cijfer.tekst}</p><div dangerouslySetInnerHTML={{ __html: inhoud }}/></div>;
}

/** De kaart zoals zij bij de beurt is vastgelegd, met het gekozen cijfer gemarkeerd. Met `scherm` staat zij tijdelijk op de plaats van de
    analyse. */
export function VasteKaart({ controle, scherm }: { controle: Controle; scherm?: Scherm }) {
  const { nummer, periode, vast: { basis }, doel: { cijfer, gegeven }, toonAlles } = controle;
  const wortel = useRef<HTMLDivElement>(null);
  const kaart = gegeven?.kaart;
  const inhoud = useMemo(() => kaart && basis && vasteKaarten(basis.inhoud, periode, a =>
    <Koersbewijs key={cijfer.jaar} a={a} begin={koersperiode(a.verloop, cijfer.jaar)}/>).find(([id]) => id === kaart)?.[1],
  [basis, periode, kaart, kaart === "koers" && cijfer.jaar]);
  const toen = basis && Object.values(bestek(basis.inhoud, periode)).join(" · ");

  /** Een sprong naar een andere kaart opent die uit dezelfde vastgelegde cijfers. */
  function spring(event: MouseEvent) {
    const doel = (event.target as Element).closest('a[href^="#"]')?.getAttribute("href");
    if (!doel) return;
    event.preventDefault();
    toonAlles(doel.slice(1));
  }
  return <div ref={wortel} className={`${paginastijl.pagina} ${styles.vasteKaart}`} data-vaste-analyse={scherm && ""} onClickCapture={spring}>
    <div className={scherm && styles.vastekop} data-vastekop="">
      <h2>Cijfers bij vraag {nummer}</h2>
      {toen && <p>Vastgelegd: {toen}{scherm && <><br/><span className="muted">Op het scherm: {opScherm(basis!, periode, scherm)}</span></>}</p>}
    </div>
    <Vangnet>{inhoud && <div data-bewijs={kaart}>{inhoud}</div>}</Vangnet>
    {inhoud && <Markering wortel={wortel} controle={controle} brengt={!!scherm}/>}
  </div>;
}

/** De koersgrafiek begint op de periode die ik besprak. */
export function Koersbewijs({ a, begin }: { a: Prijsuitkomst; begin?: string | null }) {
  return <Koersverloop a={a} periode={useState(begin ?? KOERSBEGIN)}/>;
}

/** Cijfers die dit scherm niet meer kan lezen, geven een reden in plaats van een leeg venster. */
export class Vangnet extends Component<{ children: ReactNode }, { stuk: boolean }> {
  state = { stuk: false };
  static getDerivedStateFromError() { return { stuk: true }; }
  render() {
    return this.state.stuk ? <Melding soort="fout" kop="De gebruikte cijfers zijn niet te tonen.">Deze versie van AIMM kan de
      vastgelegde vorm niet lezen. De modelinvoer onder Gebruikte cijfers bevat dezelfde cijfers als tekst.</Melding> : this.props.children;
  }
}

/** Wijst het gekozen cijfer aan op de kaart binnen `wortel`; de onderbouwing staat in het gesprek. Ook de andere cijfers uit het
    antwoord zijn hier te kiezen. De kaart zelf weet hier niets van. */
export function Markering({ wortel, controle, brengt }: { wortel: RefObject<HTMLElement | null>; controle: Controle; /** De kaart staat op de pagina naast het gesprek en schuift naar het cijfer. */ brengt: boolean }) {
  const laatste = useRef(controle);
  laatste.current = controle;
  const [plaats, zetPlaats] = useState<Plaats>();
  /** Koos ik op de kaart, dan gaat de focus mee naar het nieuwe cijfer; de knop waarop ik drukte, is dan vervangen. */
  const opKaart = useRef(false);
  const { doel, doelen, nummer } = controle;
  const sleutel = JSON.stringify([nummer, doel.cijfer.id, doelen.map(d => d.cijfer.id)]);
  useLayoutEffect(() => {
    let timer: ReturnType<typeof setTimeout>, weg = () => {};
    // Na een ander tabblad staat de kaart er pas als haar cijfers zijn gelezen.
    const zoek = (poging: number) => {
      const gevonden = wortel.current && wijsAan(wortel.current, { ...laatste.current, kies: id => {
        opKaart.current = true;
        laatste.current.kies(id);
      } });
      if (!gevonden) return poging < 100 ? void (timer = setTimeout(() => zoek(poging + 1), 100)) : undefined;
      weg = gevonden.weg;
      zetPlaats(gevonden);
    };
    zoek(0);
    return () => {
      clearTimeout(timer);
      weg();
      zetPlaats(undefined);
    };
  }, [wortel, sleutel]);
  useLayoutEffect(() => {
    if (!plaats) return;
    if (brengt) breng(plaats.element);
    if (opKaart.current) wortel.current!.querySelector<HTMLElement>('[data-toevoeging][aria-pressed="true"]')?.focus({ preventScroll: true });
    opKaart.current = false;
  }, [plaats, wortel, brengt]);
  return null;
}

type Plaats = { element: Element; weg: () => void };

function wijsAan(wortel: HTMLElement, { nummer, doel, doelen, kies }: Controle): Plaats | undefined {
  const kaart = doel.gegeven?.kaart;
  const delen = [...wortel.querySelectorAll(`[data-bewijs="${kaart}"]`)];
  if (!kaart || !delen.length) return undefined;
  const opDeKaart = new Map(vindCijfers(delen, kaart).map(c => [c.id, c]));
  const zoek = ({ cijfer }: Doel): Element | undefined => {
    const gevonden = opDeKaart.get(cijfer.id);
    if (!gevonden || gevonden.waarde !== waardetekst(cijfer)) return undefined;
    const naam = CSS.escape(`${cijfer.begrip}|${cijfer.jaar}`);
    return delen.map(d => d.querySelector(`[data-beeld="${naam}"]`)).find(Boolean) ?? gevonden.element;
  };
  const element = zoek(doel);
  if (!element) return undefined;

  const opruimen: (() => void)[] = [];
  for (let e = element.parentElement; e && e !== wortel; e = e.parentElement) if (e instanceof HTMLDetailsElement && !e.open) {
    const deel = e;
    deel.open = true;
    opruimen.push(() => { deel.open = false; });
  }
  for (const ander of doelen) {
    const gekozen = ander.cijfer.id === doel.cijfer.id;
    const plek = gekozen ? element : zoek(ander);
    if (plek) opruimen.push(koppel(plek, nummer, ander.cijfer, gekozen, () => kies(ander.cijfer.id)));
  }
  return { element, weg: () => opruimen.reverse().forEach(doe => doe()) };
}

/** Maak één waarde op de kaart herkenbaar en te kiezen: een knop in haar rij, of een kader om haar tekst in een grafiek. */
function koppel(element: Element, nummer: number, cijfer: Cijfer, gekozen: boolean, kies: () => void) {
  const knop = document.createElement("button");
  knop.type = "button";
  knop.dataset.toevoeging = "";
  knop.setAttribute("aria-pressed", String(gekozen));
  knop.setAttribute("aria-label", `${gekozen ? "Gekozen bij" : "Toon bij"} vraag ${nummer}: ${cijfernaam(cijfer)}, ${waardetekst(cijfer)}`);
  if (!gekozen) knop.addEventListener("click", kies);
  if (element instanceof SVGElement) {
    const houder = element.ownerSVGElement!.parentElement!;
    knop.className = styles.beeldknop!;
    const leg = () => {
      const [om, vak] = [houder.getBoundingClientRect(), element.getBoundingClientRect()];
      Object.assign(knop.style, { left: `${vak.left - om.left - 5}px`, top: `${vak.top - om.top - 2}px`, width: `${vak.width + 10}px`, height: `${vak.height + 4}px` });
    };
    houder.style.position = "relative";
    houder.append(knop);
    const waarnemer = new ResizeObserver(leg);
    waarnemer.observe(houder);
    leg();
    return () => {
      waarnemer.disconnect();
      knop.remove();
      houder.style.position = "";
    };
  }
  knop.className = styles.rijknop!;
  knop.textContent = gekozen ? `☞ Gekozen bij vraag ${nummer}` : `Vraag ${nummer}`;
  const kop = element.querySelector(":scope > th, :scope > div:first-child") ?? element;
  const naam = kop.querySelector(":scope > strong");
  if (naam) naam.after(knop); else kop.append(knop);
  element.classList.add(styles.gekoppeld!);
  element.toggleAttribute("data-gekozen", gekozen);
  const klik = (event: Event) => {
    const bediening = (event.target as Element).closest("button, a, summary");
    if (!bediening || !element.contains(bediening)) kies();
  };
  if (!gekozen) element.addEventListener("click", klik);
  return () => {
    element.removeEventListener("click", klik);
    element.classList.remove(styles.gekoppeld!);
    element.removeAttribute("data-gekozen");
    knop.remove();
  };
}

/** Zet de aangewezen waarde in beeld, met zo mogelijk de kop van de kaart erbij. */
function breng(element: Element) {
  const rand = 8, tabel = element.closest(".table-box");
  if (tabel) tabel.scrollLeft += Math.max(0, element.getBoundingClientRect().right - tabel.getBoundingClientRect().right);
  const boven = (element.closest("[data-vaste-analyse]")?.querySelector<HTMLElement>("[data-vastekop]")?.offsetHeight ?? 0) + rand;
  const plek = element.getBoundingClientRect(), kop = (element.closest(".card") ?? element).getBoundingClientRect().top - boven;
  scrollBy({ top: plek.bottom - kop <= innerHeight - rand ? kop : plek.top - boven, behavior: "instant" });
}
