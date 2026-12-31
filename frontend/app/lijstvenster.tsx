import { useEffect, useId, useRef, useState, type ReactNode } from "react";
import styles from "./aandelen.module.css";
import { Melding } from "./melding";
import { aandelen, type Aandeel, type Indelingen, type Lijst } from "./overzicht";
import { haal } from "./toegang";
import { vensterOvergenomen, voorHerladen } from "./versie";

type Stap = { soort: "beheren" } | { soort: "indelen"; aandeel: Aandeel } | { soort: "nieuw"; terug: Stap } | { soort: "hernoemen" | "verwijderen"; lijst: Lijst };
/** Waar het venster begint: een stap, en na een nieuwe versie van AIMM ook wat er al was ingevuld. */
export type Lijstconcept = { stap: Stap; naam?: string; /** Per lijst of het aandeel erop moet staan, alleen wat is aangeraakt. */ vinkjes?: Record<number, boolean> };

type Opdracht = {
  /** De kop als het niet lukt. */ mislukt: string; method: "POST" | "PUT" | "DELETE"; pad: string; invoer?: object;
  /** Of de lijsten van `nu` de wijziging bevatten. Ontbreekt bij een naam: alleen Opslag bepaalt hoe die wordt bewaard. */ bewaard?: (nu: Lijst[]) => boolean;
  /** De volgende stap; zonder stap sluit het venster. */ daarna?: Stap;
};

const BEHEREN: Stap = { soort: "beheren" };

/** Lijsten maken, hernoemen en verwijderen, en één aandeel op lijsten zetten. De server bewaart, keurt de naam en geeft daarna alle lijsten terug. */
export function Lijstvenster({ begin, lijsten, klaar, sluit }: {
  begin: Lijstconcept; /** Ontbreekt als de lijsten niet zijn gelezen. */ lijsten?: Lijst[]; /** Verwerkt het antwoord op een wijziging; zonder antwoord leest het de lijsten opnieuw. */ klaar: (nieuw?: Indelingen) => void; sluit: () => void;
}) {
  const id = useId();
  const dialoog = useRef<HTMLDialogElement>(null);
  const [stap, zetStap] = useState(begin.stap);
  const [naam, zetNaam] = useState(begin.naam ?? "");
  const [vinkjes, zetVinkjes] = useState(begin.vinkjes ?? {});
  const [bezig, zetBezig] = useState(false);
  const [fout, zetFout] = useState<[kop: string, tekst: string]>();
  /** De wijziging waarop geen antwoord kwam. */
  const [onbevestigd, zetOnbevestigd] = useState<Opdracht>();

  useEffect(() => {
    const venster = dialoog.current!;
    venster.showModal();
    return () => venster.close();
  }, []);
  // De knop van de vorige stap is weg. In het naamveld staat de naam klaar om te vervangen.
  useEffect(() => {
    const veld = dialoog.current!.querySelector<HTMLElement>("input, button");
    veld?.focus();
    if (veld instanceof HTMLInputElement && veld.type === "text") veld.select();
  }, [stap]);
  useEffect(() => {
    const bewaar = (event: Event) => { (event as CustomEvent).detail.venster = { stap, naam, vinkjes } satisfies Lijstconcept; };
    window.addEventListener(voorHerladen, bewaar);
    vensterOvergenomen();
    return () => window.removeEventListener(voorHerladen, bewaar);
  }, [stap, naam, vinkjes]);

  function ga(naar: Stap) {
    zetFout(undefined);
    zetOnbevestigd(undefined);
    zetNaam(naar.soort === "hernoemen" ? naar.lijst.naam : "");
    zetStap(naar);
  }
  function dicht() {
    // Zelf sluiten vóór het venster verdwijnt: anders krijgt de knop die het opende de focus niet terug.
    dialoog.current?.close();
    sluit();
  }

  function rondAf(daarna?: Stap) {
    if (daarna) ga(daarna);
    else dicht();
  }

  /** Bewaart één wijziging. Een weigering van de server staat vast. Zonder bruikbaar antwoord kan de wijziging wel zijn bewaard: dan vervallen de
      lijsten van nu en worden zij opnieuw gelezen. */
  async function bewaar(opdracht: Opdracht) {
    const { mislukt, method, pad, invoer, daarna } = opdracht;
    zetBezig(true);
    zetFout(undefined);
    zetOnbevestigd(undefined);
    let weigering: string | undefined;
    try {
      const antwoord = await haal(`/api/v1/${pad}`, { method, ...invoer && { headers: { "Content-Type": "application/json" }, body: JSON.stringify(invoer) } });
      if (antwoord.status >= 400 && antwoord.status < 500) {
        weigering = "Probeer het opnieuw.";
        const { detail } = await antwoord.json();
        if (typeof detail === "string") weigering = detail;
      }
      if (!antwoord.ok) throw new Error();
      klaar(await antwoord.json());
      rondAf(daarna);
    } catch {
      if (weigering) zetFout([mislukt, weigering]);
      // Ook na een weigering kan een eerdere poging zijn bewaard, zoals bij een naam die daardoor al bestaat.
      if (!weigering || onbevestigd) zetOnbevestigd(opdracht);
      klaar();
    }
    zetBezig(false);
  }
  // De herlezen lijsten beslissen waar een nummer dat kan. Een naam blijft onbevestigd; daar staan de lijsten in de melding.
  useEffect(() => {
    if (!onbevestigd?.bewaard || !lijsten) return;
    zetOnbevestigd(undefined);
    if (onbevestigd.bewaard(lijsten)) rondAf(onbevestigd.daarna);
    else zetFout(eerder => eerder ?? [onbevestigd.mislukt, "De wijziging staat niet in de opnieuw gelezen lijsten. Probeer het opnieuw."]);
  }, [lijsten]);

  const terug = stap.soort === "nieuw" ? stap.terug : stap.soort === "hernoemen" || stap.soort === "verwijderen" ? BEHEREN : undefined;
  let titel: string, inhoud: ReactNode, knop: [tekst: string, doe?: () => void] | undefined;

  if (stap.soort === "nieuw" || stap.soort === "hernoemen") {
    const nieuw = stap.soort === "nieuw";
    titel = nieuw ? "Nieuwe lijst" : "Lijst hernoemen";
    knop = [nieuw ? "Aanmaken" : "Opslaan"];
    inhoud = <form id={id} onSubmit={event => {
      event.preventDefault();
      if (bezig) return;
      if (stap.soort === "nieuw") bewaar({ mislukt: "Lijst niet gemaakt.", method: "POST", pad: "lijsten", invoer: { naam }, daarna: stap.terug });
      else bewaar({ mislukt: "Lijst niet hernoemd.", method: "PUT", pad: `lijsten/${stap.lijst.id}`, invoer: { naam }, daarna: BEHEREN });
    }}>
      <label htmlFor={`${id}-naam`}>Naam van de lijst</label>
      <input id={`${id}-naam`} type="text" value={naam} onChange={event => zetNaam(event.target.value)} autoComplete="off"/>
    </form>;
  } else if (stap.soort === "verwijderen") {
    titel = `Lijst “${stap.lijst.naam}” verwijderen?`;
    inhoud = <p>Alle aandelen blijven in Mijn aandelen. De indeling op andere lijsten blijft behouden.</p>;
    knop = ["Lijst verwijderen", () => bewaar({ mislukt: "Lijst niet verwijderd.", method: "DELETE", pad: `lijsten/${stap.lijst.id}`,
      bewaard: nu => !nu.some(l => l.id === stap.lijst.id) })];
  } else {
    const aandeel = stap.soort === "indelen" ? stap.aandeel : undefined;
    titel = aandeel ? "Lijsten" : "Lijsten beheren";
    const nieuw = <button type="button" className="btn-primary" onClick={() => ga({ soort: "nieuw", terug: stap })}>+ Nieuwe lijst</button>;
    if (!lijsten) inhoud = <Melding soort="fout" kop="Je lijsten zijn niet geladen." knop={<button type="button" onClick={() => klaar()}>Opnieuw proberen</button>}>{aandeel && "Je keuzes in dit venster blijven staan."}</Melding>;
    else if (!aandeel) inhoud = <>
      <p className="muted">Kies bij een aandeel <strong>⋮ → Lijsten</strong> om het in te delen.</p>
      {lijsten.length ? <ul className={styles.lijstjes}>{lijsten.map(lijst => <li key={lijst.id}>
        <span><strong>{lijst.naam}</strong><small>{aandelen(lijst.aandelen.length)}</small></span>
        <button type="button" onClick={() => ga({ soort: "hernoemen", lijst })}>Hernoemen<span className="visually-hidden"> van {lijst.naam}</span></button>
        <button type="button" onClick={() => ga({ soort: "verwijderen", lijst })}>Verwijderen<span className="visually-hidden"> van {lijst.naam}</span></button>
      </li>)}</ul> : <p>Je hebt nog geen lijsten.</p>}
      <div>{nieuw}</div>
    </>;
    else {
      inhoud = <>
        <p className="muted">{aandeel.naam} · {aandeel.ticker}</p>
        {lijsten.length ? <>
          <p>Kies een of meer lijsten. Ook zonder lijst blijft dit aandeel in Mijn aandelen.</p>
          <ul className={styles.lijstjes}>{lijsten.map(lijst => <li key={lijst.id}><label>
            <input type="checkbox" disabled={bezig} checked={vinkjes[lijst.id] ?? lijst.aandelen.includes(aandeel.id)}
              onChange={event => zetVinkjes({ ...vinkjes, [lijst.id]: event.target.checked })}/>
            <span>{lijst.naam}</span><small>{aandelen(lijst.aandelen.length)}</small>
          </label></li>)}</ul>
        </> : <><p>Maak eerst een lijst om dit aandeel in te delen.</p><div>{nieuw}</div></>}
      </>;
      // Alleen wat hier is gewijzigd en nog bestaat, zodat een keuze uit een ander venster blijft staan.
      const met = (aan: boolean) => lijsten.filter(l => vinkjes[l.id] === aan).map(l => l.id);
      const op = met(true), af = met(false);
      if (lijsten.length) knop = ["Opslaan", () => bewaar({ mislukt: "Indeling niet opgeslagen.", method: "PUT", pad: `aandelen/${aandeel.id}/lijsten`, invoer: { op, af },
        bewaard: nu => {
          const staatOp = nu.filter(l => l.aandelen.includes(aandeel.id)).map(l => l.id);
          return op.every(l => staatOp.includes(l)) && !af.some(l => staatOp.includes(l));
        } })];
    }
  }

  return <dialog ref={dialoog} className={styles.venster} aria-labelledby={`${id}-titel`} onCancel={event => {
    event.preventDefault();
    if (!bezig) dicht();
  }}>
    <h2 id={`${id}-titel`}>{titel}</h2>
    {inhoud}
    {fout && <Melding soort="fout" kop={fout[0]}>{fout[1]}</Melding>}
    {onbevestigd && <Melding soort="info" kop="Nog niet bevestigd." knop={!lijsten && terug && <button type="button" onClick={() => klaar()}>Opnieuw lezen</button>}>
      AIMM gaf geen antwoord op je wijziging. {!lijsten ? "De opnieuw gelezen lijsten tonen of zij is bewaard."
        : `Dit zijn je lijsten nu: ${lijsten.map(l => `“${l.naam}”`).join(", ") || "geen"}. Staat je wijziging erbij, dan is zij bewaard. Anders kun je het opnieuw proberen.`}</Melding>}
    <div className={styles.acties}>
      <button type="button" disabled={bezig} onClick={() => terug ? ga(terug) : dicht()}>{knop ? "Annuleren" : "Sluiten"}</button>
      {knop && <button type={knop[1] ? "button" : "submit"} form={knop[1] ? undefined : id} disabled={bezig} onClick={knop[1]}
        className={stap.soort === "verwijderen" ? "btn-danger" : "btn-primary"}>{knop[0]}</button>}
    </div>
  </dialog>;
}
