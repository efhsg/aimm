import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";
import type { Editor } from "@tiptap/react";
import { pakkettekst, uitBasis } from "../cijferpakket";
import { useDuiding } from "../duiding";
import { Melding } from "../melding";
import { afwijking, noteringstekst, peiling } from "./basis";
import { Beurt } from "./beurt";
import { Bewijs } from "./bewijs";
import { Schrijfvlak, voegIn } from "./editor";
import { loopt, reden, useGesprek, usePaneel, useRust, vraag, Weigering, type Basis, type Gesprek, type Meegestuurd } from "./gegevens";
import { KAARTEN, type Kaart } from "./kaarten";
import { Lijst } from "./lijst";
import styles from "./dialoog.module.css";

/** Vanaf deze breedte blijven kaart en gesprek naast elkaar leesbaar. Gelijk aan dialoog.module.css. */
const BREED = "(min-width: 1200px)";
const volg = (meld: () => void) => {
  const breedte = matchMedia(BREED);
  breedte.addEventListener("change", meld);
  return () => breedte.removeEventListener("change", meld);
};

/** Wat de pagina vraagt: de gesprekken openen, of deze kaart bespreken. */
export type Oproep = { kaart?: Kaart };

/** De dialoog bij één notering. `stand` verandert als het scherm andere cijfers toont. `toon` brengt een kaart in beeld. */
export function Dialoog({ aandeel, periode: schermperiode, stand, oproep, toon }: {
  aandeel: { id: number; code: string; naam: string }; periode: number; stand: string; oproep?: Oproep;
  toon: (kaart: Kaart | undefined, periode: number) => void;
}) {
  const query = `?${new URLSearchParams({ code: aandeel.code })}`;
  const paneel = usePaneel(`${aandeel.id}:${aandeel.code}`);
  const { open, lijst, weg, wijzig, ga } = paneel;
  const breed = useSyncExternalStore(volg, () => matchMedia(BREED).matches);
  const [vergroot, zetVergroot] = useState(false);
  const [wens, zetWens] = useState<Kaart>();
  const venster = useRef<HTMLDialogElement>(null);
  const groot = vergroot || !breed;
  const zichtbaar = open && (breed || !weg);

  const begin = useCallback((kaart?: Kaart) => ga(crypto.randomUUID(), true, { periode: schermperiode, kaarten: kaart && [kaart] }), [ga, schermperiode]);
  const verwerkt = useRef<Oproep>(undefined);
  const herkomst = useRef<Element>(null);
  useEffect(() => {
    if (!oproep || verwerkt.current === oproep) return;
    verwerkt.current = oproep;
    herkomst.current = document.activeElement;
    if (!oproep.kaart) wijzig({ open: true, lijst: true, weg: false });
    else if (!open || lijst) begin(oproep.kaart);
    else {
      wijzig({ weg: false });
      zetWens(oproep.kaart);
    }
  }, [oproep, open, lijst, wijzig, begin]);

  // Naast de cijfers een gewoon deel van de pagina, groot een venster waar de rest achter blijft. De inhoud blijft staan.
  useLayoutEffect(() => {
    if (!zichtbaar) return;
    const element = venster.current!;
    if (groot) element.showModal();
    else element.show();
    return () => element.close();
  }, [zichtbaar, groot]);

  function sluit() {
    zetVergroot(false);
    zetWens(undefined);
    wijzig({ open: false, lijst: true, weg: false });
    // Terug naar de knop waarmee ik begon; de browser onthoudt na vergroten een knop in het paneel zelf.
    requestAnimationFrame(() => (herkomst.current as HTMLElement | null)?.focus());
  }

  if (!open) return null;
  return <>
    <dialog ref={venster} className={`${styles.paneel}${groot ? ` ${styles.groot}` : ""}`} aria-labelledby="dialoogtitel"
      onCancel={event => {
        event.preventDefault();
        if (vergroot && breed) zetVergroot(false);
        else sluit();
      }}>
      <header className={styles.paneelkop}>
        <h2 id="dialoogtitel">{lijst ? `Gesprekken over ${aandeel.naam}` : "Dialoog"}</h2>
        {!lijst && <button type="button" onClick={() => wijzig({ lijst: true })}>Gesprekken</button>}
        {breed && <button type="button" onClick={() => zetVergroot(!vergroot)}>{vergroot ? "Naast de cijfers" : "Vergroten"}</button>}
        <button type="button" onClick={sluit}>Sluiten</button>
      </header>
      {lijst ? <Lijst pad={`/api/v1/aandelen/${aandeel.id}/gesprekken${query}`} concepten={paneel.concepten} kies={ga} nieuw={() => begin()}/>
        : <Gespreksvlak key={paneel.gesprek} aandeel={aandeel} query={query} paneel={paneel} schermperiode={schermperiode} stand={stand}
            wens={wens} vervuld={() => zetWens(undefined)} opnieuwBeginnen={begin}
            toon={(kaart, periode) => {
              zetVergroot(false);
              wijzig({ weg: true });
              toon(kaart, periode);
            }}/>}
    </dialog>
    {weg && !breed && <Terug periode={paneel.concepten[paneel.gesprek]?.periode} schermperiode={schermperiode} terug={() => wijzig({ weg: false })}/>}
  </>;
}

/** Terwijl het gesprek op een smal scherm even weg is. */
function Terug({ periode, schermperiode, terug }: { periode?: number; schermperiode: number; terug: () => void }) {
  return <div className={styles.terug}>
    {periode && periode !== schermperiode && <span role="status">Het gesprek gaat over {periode} jaar, de kaart over {schermperiode} jaar.</span>}
    <button type="button" className="btn-primary" onClick={terug}>Terug naar gesprek</button>
  </div>;
}

function Gespreksvlak({ aandeel, query, paneel, schermperiode, stand, wens, vervuld, opnieuwBeginnen, toon }: {
  aandeel: { id: number }; query: string; paneel: ReturnType<typeof usePaneel>; schermperiode: number; stand: string;
  wens?: Kaart; vervuld: () => void; opnieuwBeginnen: () => void; toon: (kaart: Kaart | undefined, periode: number) => void;
}) {
  const { gesprek: id, nieuw, concepten, schrijf, wijzig } = paneel;
  const duiding = useDuiding();
  const { gesprek, fout, verbonden, laad, neemOver } = useGesprek(id, !nieuw);
  const [huidig, zetHuidig] = useState<Basis>();
  const [vaste, zetVaste] = useState<Meegestuurd & { nummer: number }>();
  const [laadfout, meldLaadfout] = useState("");
  const [melding, meld] = useState("");
  const [geweigerd, weiger] = useState<{ kaart: Kaart; reden: string }>();
  const [verstuurt, zetVerstuurt] = useState(false);
  const [bewijs, toonBewijs] = useState<{ beurt: string; kaart?: string }>();
  const [toonInvoer, zetToonInvoer] = useState(false);
  const [poging, probeer] = useState(0);
  const editor = useRef<Editor | null>(null);
  const zetEditor = useCallback((e: Editor | null) => { editor.current = e; }, []);
  const bron = `/api/v1/aandelen/${aandeel.id}`;

  const concept = concepten[id]!;
  const laatste = gesprek?.beurten.at(-1);
  const actief = loopt(laatste?.status);

  // Blijf bij het einde zolang ik daar lees, ook als het schrijfdeel groeit.
  const verloop = useRef<HTMLDivElement>(null);
  const bijEinde = useRef(true);
  useLayoutEffect(() => {
    if (bijEinde.current) verloop.current!.scrollTop = verloop.current!.scrollHeight;
  });
  // Op een klein scherm schuift het paneel als geheel. Begin daar bovenaan de laatste vraag.
  useLayoutEffect(() => {
    if (laatste && getComputedStyle(verloop.current!).overflowY === "visible") verloop.current!.lastElementChild!.scrollIntoView({ block: "start" });
  }, [laatste?.id]);

  // De opgeslagen cijfers van nu, opnieuw zodra het scherm andere toont. Dit haalt niets op bij een bron.
  useEffect(() => {
    const controller = new AbortController();
    vraag<Basis>(`${bron}/gespreksbasis${query}`, undefined, controller.signal).then(b => {
      zetHuidig(b);
      meldLaadfout("");
    }, f => { if (!controller.signal.aborted) meldLaadfout(reden(f)); });
    return () => controller.abort();
  }, [bron, query, stand, poging]);

  // De cijfers waarop de laatste beurt rust.
  const beurtId = laatste?.id, basisnummer = laatste?.basis;
  useEffect(() => {
    if (!beurtId || basisnummer === undefined || vaste?.nummer === basisnummer) return;
    const controller = new AbortController();
    vraag<Meegestuurd>(`/api/v1/gesprekken/${id}/beurten/${beurtId}`, undefined, controller.signal)
      .then(m => zetVaste({ ...m, nummer: basisnummer }), f => { if (!controller.signal.aborted) meldLaadfout(reden(f)); });
    return () => controller.abort();
  }, [id, beurtId, basisnummer, vaste, poging]);

  const eigen = vaste && vaste.nummer === basisnummer ? vaste : undefined;
  const volgtVast = !!laatste && !concept.overgestapt;
  const basis = nieuw || concept.overgestapt ? huidig : volgtVast ? eigen?.basis ?? undefined : undefined;
  const periode = (volgtVast ? laatste.periode : concept.periode) ?? schermperiode;
  const rol = concept.rol ?? laatste?.rol;
  const kaarten = useMemo(() => concept.kaarten ?? laatste?.kaarten.map(k => k.id) ?? [], [concept.kaarten, laatste?.kaarten]);
  const rolgegevens = duiding.rollen.find(r => r.naam === rol);

  const pas = useCallback((deel: Partial<typeof concept>) => {
    meld("");
    schrijf(id, c => ({ ...c, ...deel }));
  }, [schrijf, id]);

  // De smalle weergave noemt de periode ook als het gesprek zelf niet in beeld is.
  useEffect(() => {
    if (laatste && !concept.overgestapt && concept.periode !== laatste.periode) schrijf(id, c => ({ ...c, periode: laatste.periode }));
  }, [laatste, concept.overgestapt, concept.periode, schrijf, id]);

  const [pakket, pakketfout] = useMemo(() => {
    if (!basis || basis.reden) return [undefined, ""];
    try {
      return [pakkettekst(uitBasis(basis.inhoud, periode)), ""];
    } catch {
      return [undefined, "Deze versie van AIMM kan de vastgelegde cijfers niet meer lezen. Stap over op de cijfers van nu of begin een nieuw gesprek."];
    }
  }, [basis, periode]);

  const verschil = basis && huidig && !huidig.reden && {
    periode: periode !== schermperiode,
    versie: basis.versie.verdienkracht !== huidig.versie.verdienkracht || basis.versie.prijs !== huidig.versie.prijs,
  };
  const stapOver = (kaart?: Kaart) => {
    pas({ overgestapt: true, periode: schermperiode, kaarten: kaart ? [...new Set([...kaarten, kaart])] : concept.kaarten });
    weiger(undefined);
  };

  // Een gekozen kaart komt erbij zodra bekend is op welke cijfers het gesprek rust.
  useEffect(() => {
    if (!wens || !basis || !huidig) return;
    vervuld();
    const reden = afwijking(wens, basis, periode, huidig, schermperiode);
    if (reden) return weiger({ kaart: wens, reden });
    weiger(undefined);
    if (!kaarten.includes(wens)) pas({ kaarten: [...kaarten, wens] });
    editor.current?.commands.focus();
  }, [wens, vervuld, basis, periode, huidig, schermperiode, kaarten, pas]);

  const body = useMemo(() => basis && pakket && rol && concept.inhoud ? {
    id: concept.id, nummer: (gesprek?.beurten.length ?? 0) + 1, rol, inhoud: concept.inhoud,
    kaarten: kaarten.map(k => ({ id: k, naam: KAARTEN[k][1] })), basis: basis.kenmerk, periode, pakket,
  } : undefined, [basis, pakket, rol, concept.id, concept.inhoud, gesprek?.beurten.length, kaarten, periode]);
  const wachtOp = gesprek?.sessie_verloren ? "" : basis?.reden || pakketfout ? "" : !pakket ? "Cijfers laden…" : actief ? "Je kunt alvast schrijven. Versturen kan na dit antwoord."
    : !concept.inhoud ? "Schrijf een vraag om te versturen." : !rol ? "Kies een specialist om te versturen." : "";
  const mag = !!body && !actief && !verstuurt && !gesprek?.sessie_verloren && (nieuw || !!gesprek);

  /** Het bericht `verzonden` staat vast. Wat ik sindsdien schreef, blijft als nieuw concept staan. */
  function rondAf(nieuwe: Gesprek, verzonden?: typeof concept) {
    bijEinde.current = true;
    zetToonInvoer(false);
    neemOver(nieuwe);
    wijzig({ nieuw: false });
    schrijf(id, c => ({ id: crypto.randomUUID(), rol: c.rol, inhoud: verzonden && c.inhoud === verzonden.inhoud ? undefined : c.inhoud }));
  }

  async function verstuur() {
    if (!mag) return;
    const verzonden = concept;
    zetVerstuurt(true);
    meld("");
    try {
      rondAf(await vraag<Gesprek>(`${bron}/gesprekken/${id}/beurten${query}`, body), verzonden);
    } catch (f) {
      meld(`${reden(f)}${f instanceof Weigering ? "" : " Je vraag staat er nog."}`);
      // Het verzoek kan zijn aangekomen terwijl het antwoord wegviel, of een ander venster was eerder.
      const nu = await laad();
      if (nu?.beurten.some(b => b.id === verzonden.id)) {
        rondAf(nu, f instanceof Weigering ? undefined : verzonden);
        if (!(f instanceof Weigering)) meld("");
      }
      probeer(n => n + 1);
    }
    zetVerstuurt(false);
  }

  async function doe(pad: string) {
    meld("");
    try {
      neemOver(await vraag<Gesprek>(`/api/v1/gesprekken/${id}/beurten/${pad}`, {}));
    } catch (f) {
      meld(reden(f));
      laad();
    }
  }

  const teksten = new Map(gesprek?.beurten.map(b => [b.id, b.tegenvraag?.vraag]));
  const bewijsbeurt = gesprek?.beurten.find(b => b.id === bewijs?.beurt);
  return <>
    <div className={styles.basis}>
      {basis ? <>
        <p><strong>{basis.inhoud.aandeel.naam}</strong> · {noteringstekst(basis.inhoud.aandeel)}<br/>
          {concept.overgestapt && "Vanaf je volgende bericht: "}{peiling(basis.inhoud, periode)}</p>
        <button type="button" onClick={() => toon(kaarten.at(-1), periode)}>Toon cijfers</button>
      </> : !laadfout && !fout && !eigen?.fout && <p role="status" className="muted">Cijfers laden…</p>}
    </div>
    <div className={styles.verloop} ref={verloop} tabIndex={0} role="region" aria-label="Verloop van het gesprek"
      onScroll={event => { const e = event.currentTarget; bijEinde.current = e.scrollHeight - e.scrollTop - e.clientHeight < 60; }}>
      {(fout || laadfout) && <Melding soort="fout" kop="Laden mislukt." knop={<button type="button" onClick={() => { laad(); probeer(n => n + 1); }}>Opnieuw laden</button>}>{fout || laadfout}</Melding>}
      {gesprek?.beurten.map((b, i, alle) => <Beurt key={b.id} beurt={b} vorige={alle[i - 1]} dienst={gesprek.dienst} verbonden={verbonden}
        tegenvraag={b.antwoord_op ? teksten.get(b.antwoord_op) : undefined} open={gesprek.open_tegenvraag === b.id}
        kies={optie => editor.current && voegIn(editor.current, optie)} toonCijfers={kaart => toonBewijs({ beurt: b.id, kaart })}
        opnieuw={b === laatste && ["gestopt", "mislukt", "onderbroken"].includes(b.status) && !gesprek.sessie_verloren
          ? () => doe(`${b.id}/opnieuw?nieuw=${crypto.randomUUID()}`) : undefined}
        stop={() => doe(`${b.id}/stop`)}/>)}
      {nieuw && <p className="muted">Stel je eerste vraag. AIMM stuurt pas iets naar de specialist als je op Verstuur drukt.</p>}
    </div>
    <div className={styles.schrijfdeel}>
      {gesprek?.sessie_verloren && <Melding soort="fout" kop="Dit gesprek kan niet verder." knop={<button type="button" onClick={() => opnieuwBeginnen()}>Nieuw gesprek</button>}>
        De sessie bij {gesprek.dienst} bestaat niet meer. Je kunt alles nog teruglezen.</Melding>}
      {basis?.reden && <Melding soort="fout" kop="Versturen kan nog niet.">{basis.reden}</Melding>}
      {(pakketfout || volgtVast && eigen?.fout) && <Melding soort="fout" kop="De cijfers van dit gesprek zijn niet te lezen."
        knop={huidig && !huidig.reden && <button type="button" onClick={() => stapOver()}>Overstappen</button>}>{pakketfout || eigen?.fout}</Melding>}
      {geweigerd ? <Melding soort="info" kop={`${KAARTEN[geweigerd.kaart][1]} is niet toegevoegd.`} knop={<span className={styles.acties}>
        <button type="button" onClick={() => weiger(undefined)}>Blijf bij deze cijfers</button>
        <button type="button" onClick={() => stapOver(geweigerd.kaart)}>Overstappen en toevoegen</button></span>}>{geweigerd.reden}</Melding>
        : verschil && (verschil.versie || verschil.periode) && <Melding soort="info"
          kop={verschil.versie ? "Er zijn andere cijfers beschikbaar." : `Het scherm toont ${schermperiode} jaar.`}
          knop={<button type="button" onClick={() => stapOver()}>Overstappen</button>}>
          Dit gesprek blijft bij {periode} jaar{verschil.versie && ` en de cijfers hierboven. Nu beschikbaar: ${peiling(huidig!.inhoud, schermperiode)}`}.</Melding>}
      {laatste && concept.overgestapt && <Melding soort="info" kop="Je stapt over op de cijfers van nu."
        knop={<button type="button" onClick={() => pas({ overgestapt: false, periode: laatste.periode })}>Toch de eerdere cijfers</button>}>
        De specialist krijgt de instructie eerdere cijfers alleen als historie te behandelen.</Melding>}
      {melding && <Melding soort="fout" kop="Niet gelukt.">{melding}</Melding>}
      {!gesprek?.sessie_verloren && <>
        {kaarten.length > 0 && <ul className={styles.kaarten} aria-label="Gekozen kaarten">{kaarten.map(k => <li key={k}>
          <button type="button" className={styles.verwijzing} title="Toon cijfers" onClick={() => toon(k, periode)}>{KAARTEN[k][1]}</button>
          <button type="button" className={styles.weg} aria-label={`${KAARTEN[k][1]} weghalen`} onClick={() => pas({ kaarten: kaarten.filter(a => a !== k) })}>×</button>
        </li>)}</ul>}
        <label className={styles.rolkeuze}><span>Specialist (AI-rol)</span>
          <select value={rol ?? ""} onChange={event => pas({ rol: event.target.value })}>
            <option value="" disabled>Kies een specialist</option>
            {duiding.rollen.map(r => <option key={r.naam}>{r.naam}</option>)}
          </select></label>
        {rolgegevens && <p className={styles.klein}>Kijkt naar: {rolgegevens.focus.join(" · ")}</p>}
        <Schrijfvlak key={concept.id} begin={concept.inhoud} klaar={zetEditor} openingsvraag={duiding.openingsvraag}
          label={gesprek?.open_tegenvraag ? "Je antwoord op de tegenvraag" : "Je vraag"} wijzig={inhoud => pas({ inhoud })} verstuur={verstuur}/>
        <div className={styles.verstuurrij}>
          <button type="button" aria-expanded={toonInvoer} onClick={() => zetToonInvoer(!toonInvoer)}>Wat stuur ik mee?</button>
          <span className={styles.klein} role="status">{verstuurt ? "Versturen…" : wachtOp}</span>
          <button type="button" className="btn-primary" disabled={!mag} title="Ctrl/⌘ + Enter" onClick={verstuur}>Verstuur</button>
        </div>
        {toonInvoer && <Voorvertoning url={`${bron}/gesprekken/${id}/opdracht${query}`} body={body} pakket={pakket}
          feiten={[["Rol", rol ?? "nog niet gekozen"], ["Kaarten", kaarten.map(k => KAARTEN[k][1]).join(", ") || "geen"],
            ["Cijfers", basis ? peiling(basis.inhoud, periode) : "laden…"],
            ["Dienst", `Codex, via je eigen abonnement. ${nieuw ? "Dit wordt een nieuwe sessie." : "Codex kent ook de eerdere beurten van dit gesprek."}`]]}/>}
      </>}
      <p className={styles.klein}>Een AI-antwoord kan fouten bevatten. Controleer het via Gebruikte cijfers.</p>
    </div>
    {bewijsbeurt && <Bewijs gesprek={id} beurt={bewijsbeurt} kaart={bewijs!.kaart} sluit={() => toonBewijs(undefined)}/>}
  </>;
}

/** Precies de tekst die de server bij versturen vastlegt. */
function Voorvertoning({ url, body, pakket, feiten }: { url: string; body: unknown; pakket?: string; feiten: [string, string][] }) {
  const [opdracht, zet] = useState<{ body: unknown; tekst: string }>();
  const [fout, meld] = useState("");
  const rustig = useRust(body, 400);
  useEffect(() => {
    if (!rustig) return;
    const controller = new AbortController();
    vraag<{ tekst: string }>(url, rustig, controller.signal).then(({ tekst }) => {
      zet({ body: rustig, tekst });
      meld("");
    }, f => { if (!controller.signal.aborted) meld(reden(f)); });
    return () => controller.abort();
  }, [url, rustig]);
  return <div className={styles.voorvertoning}>
    <dl>{feiten.map(([naam, tekst]) => <div key={naam}><dt>{naam}</dt><dd>{tekst}</dd></div>)}</dl>
    {fout ? <Melding soort="fout" kop="De opdracht is niet op te stellen.">{fout}</Melding>
      : body ? opdracht?.body === body ? <textarea readOnly value={opdracht.tekst} aria-label="Volledige opdracht"/> : <p role="status" className="muted">Opdracht opstellen…</p>
      : <><p className="muted">Met een vraag en een specialist zie je hier de volledige opdracht. Dit cijferpakket gaat mee:</p>
        <textarea readOnly value={pakket ?? ""} aria-label="Cijferpakket dat meegaat"/></>}
  </div>;
}
