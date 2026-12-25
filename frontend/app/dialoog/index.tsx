import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore, type ReactNode } from "react";
import type { Editor } from "@tiptap/react";
import { pakkettekst, uitBasis } from "../cijferpakket";
import { useDuiding } from "../duiding";
import { Melding } from "../melding";
import { afwijking, bestek, noteringstekst, wijktAf } from "./basis";
import { Beurt } from "./beurt";
import { Bewijs } from "./bewijs";
import { Bericht, Schrijfvlak, voegIn } from "./editor";
import { loopt, reden, useGesprek, usePaneel, useRust, vraag, Weigering, type Basis, type Gesprek, type Meegestuurd, type Scherm } from "./gegevens";
import { gelijk, type Gekozen } from "./kaarten";
import { kaartvraag } from "./kaartcijfers";
import { Lijst } from "./lijst";
import styles from "./dialoog.module.css";

/** Vanaf deze breedte blijven kaart en gesprek naast elkaar leesbaar. Gelijk aan dialoog.module.css. */
const BREED = "(min-width: 1200px)";
const volg = (meld: () => void) => {
  const breedte = matchMedia(BREED);
  breedte.addEventListener("change", meld);
  return () => breedte.removeEventListener("change", meld);
};

/** Wat de pagina vraagt: de gesprekken openen, deze kaart bespreken of haar uit het gesprek halen. */
export type Oproep = { kaart?: Gekozen; weg?: boolean };
type Wens = { kaart: Gekozen; weg?: boolean };

type Toon = (kaart: Gekozen | undefined, periode: number) => void;

/** De dialoog bij één notering. Een gesprek begint met precies de cijfers van het `scherm`. `toon` brengt een kaart in beeld,
    `herlees` ververst het scherm vanuit de opslag. `meldKaarten` noemt de kaarten op het scherm die bij de volgende vraag horen. */
export function Dialoog({ aandeel, scherm, oproep, toon, herlees, meldOpen, meldKaarten }: {
  aandeel: { id: number; code: string; naam: string }; scherm: Scherm; oproep?: Oproep;
  toon: Toon; herlees: () => void; meldOpen: (open: boolean) => void; meldKaarten: (kaarten: Gekozen[]) => void;
}) {
  const schermperiode = scherm.periode;
  const query = `?${new URLSearchParams({ code: aandeel.code })}`;
  const paneel = usePaneel(`${aandeel.id}:${aandeel.code}`);
  const { open, lijst, weg, wijzig, ga } = paneel;
  const breed = useSyncExternalStore(volg, () => matchMedia(BREED).matches);
  const [vergroot, zetVergroot] = useState(false);
  const [wens, zetWens] = useState<Wens>();
  const [verschil, meldVerschil] = useState("");
  const venster = useRef<HTMLDialogElement>(null);
  const groot = vergroot || !breed;
  const zichtbaar = open && (breed || !weg);

  useEffect(() => meldOpen(open), [open, meldOpen]);

  const begin = useCallback((kaart?: Gekozen) => ga(crypto.randomUUID(), true, { periode: schermperiode, kaarten: kaart && [kaart] }), [ga, schermperiode]);
  const verwerkt = useRef<Oproep>(undefined);
  const herkomst = useRef<Element>(null);
  useEffect(() => {
    if (!oproep || verwerkt.current === oproep) return;
    verwerkt.current = oproep;
    // Weghalen kan vanaf de kaart zelf; dan blijf ik daar.
    if (oproep.kaart && oproep.weg) return zetWens({ kaart: oproep.kaart, weg: true });
    herkomst.current = document.activeElement;
    if (!oproep.kaart) wijzig({ open: true, lijst: true, weg: false });
    else if (!open || lijst) begin(oproep.kaart);
    else {
      wijzig({ weg: false });
      zetWens({ kaart: oproep.kaart });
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
        <h2 id="dialoogtitel">{lijst ? `Gesprekken over ${aandeel.naam}` : <><span className="visually-hidden">Dialoog over </span>{aandeel.naam}</>}</h2>
        {!lijst && <button type="button" onClick={() => wijzig({ lijst: true })}>Gesprekken</button>}
        {breed && <button type="button" onClick={() => zetVergroot(!vergroot)}>{vergroot ? "Naast de cijfers" : "Vergroten"}</button>}
        <button type="button" onClick={sluit}>Sluiten</button>
      </header>
      {lijst ? <Lijst pad={`/api/v1/aandelen/${aandeel.id}/gesprekken${query}`} concepten={paneel.concepten} kies={ga} nieuw={() => begin()}/>
        : <Gespreksvlak key={paneel.gesprek} aandeel={aandeel} query={query} paneel={paneel} scherm={scherm} herlees={herlees} meldVerschil={meldVerschil} meldKaarten={meldKaarten}
            wens={wens} vervuld={() => zetWens(undefined)} opnieuwBeginnen={begin}
            toon={(kaart, periode) => {
              zetVergroot(false);
              wijzig({ weg: true });
              toon(kaart, periode);
            }}/>}
    </dialog>
    {weg && !breed && <Terug verschil={lijst ? "" : verschil} terug={() => wijzig({ weg: false })}/>}
  </>;
}

/** Terwijl het gesprek op een smal scherm even weg is. */
function Terug({ verschil, terug }: { verschil: string; terug: () => void }) {
  return <div className={styles.terug}>
    {verschil && <span role="status">{verschil}</span>}
    <button type="button" className="btn-primary" onClick={terug}>Terug naar gesprek</button>
  </div>;
}

function Gespreksvlak({ aandeel, query, paneel, scherm, herlees, meldVerschil, meldKaarten, wens, vervuld, opnieuwBeginnen, toon }: {
  aandeel: { id: number }; query: string; paneel: ReturnType<typeof usePaneel>; scherm: Scherm; herlees: () => void;
  meldVerschil: (tekst: string) => void; meldKaarten: (kaarten: Gekozen[]) => void; wens?: Wens; vervuld: () => void; opnieuwBeginnen: () => void; toon: Toon;
}) {
  const schermperiode = scherm.periode;
  const { gesprek: id, nieuw, concepten, schrijf, wijzig } = paneel;
  const duiding = useDuiding();
  const { gesprek, fout, verbonden, laad, neemOver } = useGesprek(id, !nieuw);
  /** De cijfers die voor dit concept zijn vastgelegd. */
  const [vastgelegd, zetVastgelegd] = useState<Basis>();
  /** Waarom de server deze stand van het scherm niet vastlegde. */
  const [weigering, zetWeigering] = useState<{ stand: string; reden: string; verouderd: boolean }>();
  const [vaste, zetVaste] = useState<Meegestuurd & { nummer: number }>();
  const [laadfout, meldLaadfout] = useState("");
  const [melding, meld] = useState("");
  const [geweigerd, weiger] = useState<{ kaart: Gekozen; reden: string }>();
  const [verstuurt, zetVerstuurt] = useState(false);
  const [bewijs, toonBewijs] = useState<{ beurt: string; kaart?: string }>();
  const [toonInvoer, zetToonInvoer] = useState(false);
  const [toonRol, zetToonRol] = useState(false);
  const [poging, probeer] = useState(0);
  const editor = useRef<Editor | null>(null);
  const rolkeuze = useRef<HTMLSelectElement>(null);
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

  // De cijfers waarop de laatste beurt rust.
  const beurtId = laatste?.id, basisnummer = laatste?.basis;
  useEffect(() => {
    if (!beurtId || basisnummer === undefined || vaste?.nummer === basisnummer) return;
    const controller = new AbortController();
    vraag<Meegestuurd>(`/api/v1/gesprekken/${id}/beurten/${beurtId}`, undefined, controller.signal)
      .then(m => zetVaste({ ...m, nummer: basisnummer }), f => { if (!controller.signal.aborted) meldLaadfout(reden(f)); });
    return () => controller.abort();
  }, [id, beurtId, basisnummer, vaste, poging]);

  // Een nieuw gesprek legt de cijfers van het scherm eenmaal vast. Wat daarna op het scherm of in de opslag wijzigt, raakt
  // de voorvertoning en de verzending niet; alleen een overstap legt opnieuw vast.
  const { verdienkracht: _v, prijs: _p, aandeel: _a, ...meldingen } = scherm.inhoud;
  const stand = JSON.stringify({ ...scherm.versie, ...meldingen });
  const legVast = useCallback(async (signal?: AbortSignal) => {
    try {
      const nieuwe = await vraag<Basis>(`${bron}/gespreksbasis${query}`, JSON.parse(stand), signal);
      if (signal?.aborted) return;
      zetVastgelegd(nieuwe);
      zetWeigering(undefined);
      meldLaadfout("");
      return nieuwe.kenmerk;
    } catch (f) {
      if (signal?.aborted) return;
      if (f instanceof Weigering) zetWeigering({ stand, reden: f.message, verouderd: f.status === 409 });
      else meldLaadfout(reden(f));
    }
  }, [bron, query, stand]);
  const zoekBasis = nieuw && !concept.basis && scherm.klaar && weigering?.stand !== stand;
  useEffect(() => {
    if (!zoekBasis) return;
    const controller = new AbortController();
    legVast(controller.signal).then(basis => { if (basis) schrijf(id, c => ({ ...c, basis })); });
    return () => controller.abort();
  }, [zoekBasis, legVast, schrijf, id, poging]);
  // Na herladen kent het concept alleen nog het kenmerk.
  const ontbreekt = concept.basis && concept.basis !== vastgelegd?.kenmerk ? concept.basis : undefined;
  useEffect(() => {
    if (!ontbreekt) return;
    const controller = new AbortController();
    vraag<Basis>(`${bron}/gespreksbasis${query}&kenmerk=${ontbreekt}`, undefined, controller.signal)
      .then(zetVastgelegd, f => { if (!controller.signal.aborted) meldLaadfout(reden(f)); });
    return () => controller.abort();
  }, [ontbreekt, bron, query, poging]);

  const eigen = vaste && vaste.nummer === basisnummer ? vaste : undefined;
  const overgestapt = !!laatste && !!concept.basis;
  const volgtVast = !!laatste && !overgestapt;
  const basis = concept.basis ? ontbreekt ? undefined : vastgelegd : eigen?.basis ?? undefined;
  const periode = (volgtVast ? laatste.periode : concept.periode) ?? schermperiode;
  const rol = concept.rol ?? laatste?.rol;
  const kaarten = useMemo(() => concept.kaarten ?? laatste?.kaarten ?? [], [concept.kaarten, laatste?.kaarten]);
  const rolgegevens = duiding.rollen.find(r => r.naam === rol);

  const pas = useCallback((deel: Partial<typeof concept>) => {
    meld("");
    schrijf(id, c => ({ ...c, ...deel }));
  }, [schrijf, id]);

  const [pakket, gelezen, pakketfout] = useMemo(() => {
    if (!basis) return [undefined, undefined, ""];
    try {
      return [pakkettekst(uitBasis(basis.inhoud, periode)), bestek(basis.inhoud, periode), ""];
    } catch {
      return [undefined, undefined, "Deze versie van AIMM kan de vastgelegde cijfers niet meer lezen. Stap over op de cijfers van nu of begin een nieuw gesprek."];
    }
  }, [basis, periode]);

  const verschil = basis && scherm.klaar && { periode: periode !== schermperiode, versie: wijktAf(basis, scherm) };
  const verschiltekst = verschil ? [verschil.periode && `Het gesprek gaat over ${periode} jaar, de kaart over ${schermperiode} jaar.`,
    verschil.versie && "Het scherm toont andere cijfers of waarschuwingen dan het gesprek."].filter(Boolean).join(" ") : "";
  useEffect(() => meldVerschil(verschiltekst), [meldVerschil, verschiltekst]);
  // Een kaart draagt alleen een vink als zij op het scherm precies zo bij de volgende vraag hoort.
  const opScherm = JSON.stringify(basis && !gesprek?.sessie_verloren ? kaarten.filter(k => !afwijking(k, basis, periode, scherm)) : []);
  useEffect(() => meldKaarten(JSON.parse(opScherm)), [meldKaarten, opScherm]);
  useEffect(() => () => meldKaarten([]), [meldKaarten]);
  // Dezelfde kaart met een andere grafiekperiode vervangt de vorige.
  const met = (kaart: Gekozen) => kaarten.some(k => k.id === kaart.id) ? kaarten.map(k => k.id === kaart.id ? kaart : k) : [...kaarten, kaart];
  async function stapOver(kaart?: Gekozen) {
    meld("");
    if (!scherm.klaar) return meld("De cijfers op het scherm laden nog. Stap daarna over.");
    const nieuwe = await legVast();
    if (!nieuwe) return;
    pas({ basis: nieuwe, periode: schermperiode, kaarten: kaart ? met(kaart) : concept.kaarten });
    weiger(undefined);
  }

  // Een gekozen kaart komt erbij zodra bekend is op welke cijfers het gesprek rust.
  useEffect(() => {
    if (wens?.weg) {
      vervuld();
      return pas({ kaarten: kaarten.filter(k => !gelijk(k, wens.kaart)) });
    }
    const onleesbaar = volgtVast && eigen?.fout;
    if (!wens || !scherm.klaar || !basis && !onleesbaar) return;
    vervuld();
    const { kaart } = wens;
    const reden = onleesbaar ? "De cijfers van dit gesprek zijn niet te lezen." : afwijking(kaart, basis!, periode, scherm);
    if (reden) return weiger({ kaart, reden });
    weiger(undefined);
    pas({ kaarten: met(kaart) });
    editor.current?.commands.focus();
  });

  const body = useMemo(() => basis && pakket && rol && concept.inhoud ? {
    id: concept.id, nummer: (gesprek?.beurten.length ?? 0) + 1, rol, inhoud: concept.inhoud,
    kaarten, basis: basis.kenmerk, periode, pakket,
  } : undefined, [basis, pakket, rol, concept.id, concept.inhoud, gesprek?.beurten.length, kaarten, periode]);
  const wachtOp = gesprek?.sessie_verloren ? "" : weigering && !basis || pakketfout || eigen?.fout && volgtVast ? "" : !pakket ? "Cijfers laden…" : actief ? "Je kunt alvast schrijven. Versturen kan na dit antwoord."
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

  /** Zonder kaart de vaste vraag; bij een kaart hoort een rol, en de eerste kaart is leidend. */
  const [leidend] = kaarten;
  const opening = !leidend ? { tekst: "Openingsvraag invoegen", doe: () => voegIn(editor.current!, duiding.openingsvraag) }
    : !rolgegevens ? { tekst: "Openingsvraag: kies eerst een rol", doe: () => rolkeuze.current?.focus() }
      : { tekst: "Openingsvraag invoegen", doe: pakket ? () => voegIn(editor.current!, kaartvraag(duiding, rolgegevens, leidend, basis!.inhoud, periode)) : undefined };

  const teksten = new Map(gesprek?.beurten.map(b => [b.id, b.tegenvraag?.vraag]));
  const bewijsbeurt = gesprek?.beurten.find(b => b.id === bewijs?.beurt);
  return <>
    <div className={styles.basis}>
      {basis ? <>
        <details>
          <summary>{overgestapt && "Vanaf je volgende bericht: "}{basis.inhoud.aandeel.ticker} · {basis.inhoud.aandeel.beursnaam ?? basis.inhoud.aandeel.beurs} · {
            gelezen?.periode ?? "cijfers niet te lezen"}</summary>
          <p>{noteringstekst(basis.inhoud.aandeel)}{gelezen && ` · ${gelezen.peildata}`}</p>
          {verschil && verschil.versie && <p>Op het scherm: {Object.values(bestek(scherm.inhoud, schermperiode)).join(" · ")}</p>}
        </details>
        <button type="button" onClick={() => toon(kaarten.at(-1), periode)}>Toon cijfers</button>
      </> : !laadfout && !fout && !eigen?.fout && !weigering && <p role="status" className="muted">Cijfers laden…</p>}
    </div>
    <div className={`${styles.verloop} ${toonInvoer ? styles.bijVoorvertoning : concept.inhoud ? styles.bijVraag : ""}`} ref={verloop} tabIndex={0} role="region" aria-label="Verloop van het gesprek"
      onScroll={event => { const e = event.currentTarget; bijEinde.current = e.scrollHeight - e.scrollTop - e.clientHeight < 60; }}>
      {(fout || laadfout) && <Melding soort="fout" kop="Laden mislukt." knop={<button type="button" onClick={() => { laad(); meldLaadfout(""); probeer(n => n + 1); }}>Opnieuw laden</button>}>{fout || laadfout}</Melding>}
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
      {weigering?.stand === stand && <Melding soort="fout" kop={basis ? "Overstappen kan nog niet." : "Versturen kan nog niet."}
        knop={weigering.verouderd && <button type="button" onClick={herlees}>Scherm bijwerken</button>}>{weigering.reden}</Melding>}
      {(pakketfout || volgtVast && eigen?.fout) && <Melding soort="fout" kop="De cijfers van dit gesprek zijn niet te lezen."
        knop={<button type="button" onClick={() => stapOver()}>Overstappen</button>}>{pakketfout || eigen?.fout}</Melding>}
      {geweigerd ? <Melding soort="info" kop={`${geweigerd.kaart.naam} is niet toegevoegd.`} knop={<span className={styles.acties}>
        <button type="button" onClick={() => weiger(undefined)}>Blijf bij deze cijfers</button>
        <button type="button" onClick={() => stapOver(geweigerd.kaart)}>Overstappen en toevoegen</button></span>}>{geweigerd.reden}</Melding>
        : verschil && (verschil.versie || verschil.periode) && <Regel knop="Overstappen" doe={() => stapOver()}>
          {verschil.periode && <>Scherm <strong>{schermperiode} jaar</strong>, gesprek <strong>{periode} jaar</strong>. </>}
          {verschil.versie && `Het scherm toont andere cijfers of waarschuwingen.${verschil.periode ? "" : " De peildata staan bovenaan."}`}</Regel>}
      {overgestapt && <Regel knop="Toch de eerdere cijfers" doe={() => pas({ basis: undefined, periode: undefined })}>
        Je stapt over op de cijfers van het scherm. Eerdere cijfers zijn dan historie.</Regel>}
      {melding && <Melding soort="fout" kop="Niet gelukt.">{melding}</Melding>}
      {!gesprek?.sessie_verloren && <>
        {kaarten.length > 0 && <ul className={styles.kaarten} aria-label="Gekozen kaarten">{kaarten.map(k => <li key={k.id}>
          <button type="button" className={styles.verwijzing} title="Toon cijfers" onClick={() => toon(k, periode)}>{k.naam}</button>
          <button type="button" className={styles.weg} aria-label={`${k.naam} weghalen`} onClick={() => pas({ kaarten: kaarten.filter(a => a.id !== k.id) })}>×</button>
        </li>)}</ul>}
        <Schrijfvlak key={concept.id} begin={concept.inhoud} klaar={zetEditor} opening={opening}
          label={gesprek?.open_tegenvraag ? "Je antwoord op de tegenvraag" : "Je vraag"} wijzig={inhoud => pas({ inhoud })} verstuur={verstuur}/>
        <div className={styles.verstuurrij}>
          <label className={styles.rolkeuze}><span>AI-rol</span>
            <select ref={rolkeuze} value={rol ?? ""} onChange={event => pas({ rol: event.target.value })}>
              <option value="" disabled>Kies een specialist</option>
              {duiding.rollen.map(r => <option key={r.naam}>{r.naam}</option>)}
            </select></label>
          {rolgegevens && <button type="button" aria-label="Uitleg van de rol" title="Uitleg van de rol" aria-expanded={toonRol}
            onClick={() => zetToonRol(!toonRol)}>?</button>}
          <button type="button" className="btn-primary" disabled={!mag} title="Ctrl/⌘ + Enter" onClick={verstuur}>Verstuur</button>
        </div>
        {toonRol && rolgegevens && <p className={styles.klein}>{rolgegevens.naam} kijkt naar: {rolgegevens.focus.join(" · ")}</p>}
        <div className={styles.meerij}>
          <button type="button" className={styles.verwijzing} aria-expanded={toonInvoer} onClick={() => zetToonInvoer(!toonInvoer)}>Wat stuur ik mee?</button>
          <span className={styles.klein} role="status">{verstuurt ? "Versturen…" : wachtOp}</span>
        </div>
        {toonInvoer && <Voorvertoning url={`${bron}/gesprekken/${id}/opdracht${query}`} body={body} pakket={pakket}
          feiten={[["Rol", rol ?? "nog niet gekozen"],
            ["Vraag", concept.inhoud ? <div className={styles.kort}><Bericht inhoud={concept.inhoud}/></div> : "nog leeg"],
            ["Kaarten", kaarten.map(k => k.naam).join(", ") || "geen"],
            ["Cijfers", !pakket ? "nog niet beschikbaar" : `het hele cijferpakket van ${basis!.inhoud.aandeel.naam}${kaarten.length ? ", ook buiten de gekozen kaarten" : ", ook zonder gekozen kaart"}`],
            ["Periode", gelezen?.periode ?? "nog niet vastgelegd"], ["Peildata", gelezen?.peildata ?? "nog niet vastgelegd"],
            ["Dienst", "Codex, via je eigen abonnement"],
            ["Eerder", `${nieuw ? "niets, dit wordt een nieuwe sessie" : "Codex kent ook de eerdere beurten van dit gesprek"}${
              overgestapt ? "; eerdere cijfers gelden alleen als historie" : ""}`]]}/>}
      </>}
    </div>
    {bewijsbeurt && <Bewijs gesprek={id} beurt={bewijsbeurt} kaart={bewijs!.kaart} sluit={() => toonBewijs(undefined)}/>}
  </>;
}

/** Een korte melding met één keuze, die het gesprek zijn ruimte laat. */
function Regel({ children, knop, doe }: { children: ReactNode; knop: string; doe: () => void }) {
  return <div className={styles.regel} role="status"><p>{children}</p><button type="button" onClick={doe}>{knop}</button></div>;
}

/** Eerst wat meegaat in het kort; daaronder precies de tekst die de server bij versturen vastlegt. */
function Voorvertoning({ url, body, pakket, feiten }: { url: string; body: unknown; pakket?: string; feiten: [string, ReactNode][] }) {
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
      : <details>
        <summary>{body ? "Volledige opdracht" : "Cijferpakket dat meegaat"}</summary>
        {!body ? <><p className="muted">Met een vraag en een specialist zie je hier de volledige opdracht.</p>
          <textarea readOnly value={pakket ?? ""} aria-label="Cijferpakket dat meegaat"/></>
          : opdracht?.body === body ? <textarea readOnly value={opdracht.tekst} aria-label="Volledige opdracht"/>
            : <p role="status" className="muted">Opdracht opstellen…</p>}
      </details>}
  </div>;
}
