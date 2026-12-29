import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore, type ReactNode, type RefObject } from "react";
import { flushSync } from "react-dom";
import type { Editor } from "@tiptap/react";
import { useDuiding } from "../duiding";
import { Melding } from "../melding";
import { opsomming } from "../verdienkracht/notatie";
import { afwijking, bestek, noteringstekst, wijktAf } from "./basis";
import { Beurt } from "./beurt";
import { Bewijs } from "./bewijs";
import { cijfernaam, type Cijferverwijzing, type Gesprekspakket } from "./cijfers";
import { Bericht, Schrijfvlak } from "./editor";
import { loopt, reden, useGesprek, usePaneel, useRust, vraag, Weigering, type Basis, type Concept, type Gesprek, type Meegestuurd, type Scherm } from "./gegevens";
import { gelijk, type Gekozen } from "./kaarten";
import { kaartvraag } from "./kaartcijfers";
import { conceptnaam, Lijst } from "./lijst";
import type { Afwijzing, Controle } from "./onderbouwing";
import { Modelkeuze, Modelmelding, modelnaam, useModelkeuze } from "./modelkeuze";
import { useVerrijking } from "./verrijking";
import { meegaand, metVerslagtekst, VERSLAGPLEK } from "./verslagtekst";
import { geopendePaginas } from "./raadpleging";
import { haalCitaatWeg, verwijzingen, Verwijzingsbron, voegBlokkenIn, voegVraagIn, type Citaat } from "./verwijzingen";
import { OORDEELROL } from "../vasterollen";
import styles from "./dialoog.module.css";

/** Vanaf deze breedte blijven kaart en gesprek naast elkaar leesbaar. Gelijk aan dialoog.module.css. */
const BREED = "(min-width: 1200px)";
const volg = (meld: () => void) => {
  const breedte = matchMedia(BREED);
  breedte.addEventListener("change", meld);
  return () => breedte.removeEventListener("change", meld);
};

/** Tekst verandert niet mee met een overstap, en AIMM herkent er geen cijfers in. */
const NAGAAN = "Kijk je tekst na: getallen die er al stonden, kunnen bij de eerdere cijfers horen.";

/** Wat de pagina vraagt: de gesprekken openen, deze kaarten bespreken of ze uit het gesprek halen, of een kwaliteitsoordeel op de kaarten
    in `oordeel`. `loopt`: het open gesprek geeft dat oordeel al bij dit scherm. */
export type Oproep = { kaarten?: Gekozen[]; weg?: boolean; oordeel?: Gekozen[]; loopt?: boolean };
type Wens = { kaarten: Gekozen[]; weg?: boolean };

type Toon = (kaart: Gekozen | undefined, periode: number) => void;

/** De dialoog bij één notering. Een gesprek begint met precies de cijfers van het `scherm`. `toon` brengt een kaart in beeld,
    `herlees` ververst het scherm vanuit de opslag. `meldKaarten` noemt de kaarten op het scherm die bij de volgende vraag horen.
    `meldControle` geeft wat ik in een antwoord controleer: een cijfer, dat de analyse ernaast aanwijst, of een vermelding die AIMM niet bevestigt. */
export function Dialoog({ aandeel, scherm, oproep, toon, herlees, meldOpen, meldKaarten, meldControle }: {
  aandeel: { id: number; code: string; naam: string }; scherm: Scherm; oproep?: Oproep;
  toon: Toon; herlees: () => void; meldOpen: (open: boolean) => void; meldKaarten: (kaarten: Gekozen[]) => void; meldControle: (getoond?: Controle | Afwijzing) => void;
}) {
  const schermperiode = scherm.periode;
  const query = `?${new URLSearchParams({ code: aandeel.code })}`;
  const paneel = usePaneel(`${aandeel.id}:${aandeel.code}`);
  const { open, lijst, weg, wijzig, ga } = paneel;
  const { kaartvraag: { oordeel: oordeelvraag } } = useDuiding();
  const breed = useSyncExternalStore(volg, () => matchMedia(BREED).matches);
  const [vergroot, zetVergroot] = useState(false);
  const [wens, zetWens] = useState<Wens>();
  const [verschil, meldVerschil] = useState("");
  const [onderwerp, meldOnderwerp] = useState("");
  const venster = useRef<HTMLDialogElement>(null);
  /** Sluit eerst de onderbouwing van een cijfer, als die openstaat. */
  const terugstap = useRef<() => void>(undefined);
  const groot = vergroot || !breed;
  const zichtbaar = open && (breed || !weg);

  useEffect(() => meldOpen(open), [open, meldOpen]);

  const begin = useCallback((met: Partial<Concept> = {}) => ga(crypto.randomUUID(), true, { periode: schermperiode, ...met }), [ga, schermperiode]);
  /** Het laatst geopende gesprek is een kwaliteitsoordeel over deze periode dat nog niet is verstuurd. */
  const concept = paneel.nieuw ? paneel.concepten[paneel.gesprek] : undefined;
  const oordeelKlaar = concept?.periode === schermperiode && !!concept.inhoud && !!concept.kaarten?.some(k => k.id === "kwaliteit");
  const verwerkt = useRef<Oproep>(undefined);
  const herkomst = useRef<Element>(null);
  useEffect(() => {
    if (!oproep || verwerkt.current === oproep) return;
    verwerkt.current = oproep;
    // Weghalen kan vanaf de kaart zelf; dan blijf ik daar.
    if (oproep.kaarten && oproep.weg) return zetWens({ kaarten: oproep.kaarten, weg: true });
    herkomst.current = document.activeElement;
    if (oproep.oordeel) {
      // Een oordeel is een eigen gesprek; wat er al klaarstaat of loopt, komt alleen weer in beeld.
      if (oproep.loopt || oordeelKlaar) wijzig({ open: true, lijst: false, weg: false });
      else begin({ kaarten: oproep.oordeel, rol: OORDEELROL, inhoud: { type: "doc", content: [{ type: "paragraph", content: [{ type: "text", text: oordeelvraag }] }] } });
    } else if (!oproep.kaarten) wijzig({ open: true, lijst: true, weg: false });
    else if (!open || lijst) begin({ kaarten: oproep.kaarten });
    else {
      wijzig({ weg: false });
      zetWens({ kaarten: oproep.kaarten });
    }
  }, [oproep, open, lijst, wijzig, begin, oordeelKlaar, oordeelvraag]);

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
        if (terugstap.current) terugstap.current();
        else if (vergroot && breed) zetVergroot(false);
        else sluit();
      }}>
      <header className={styles.paneelkop}>
        <h2 id="dialoogtitel">{lijst ? `Gesprekken over ${aandeel.naam}` : <><span className="visually-hidden">Dialoog over </span>{onderwerp}{!onderwerp.includes(aandeel.naam) && <span className={styles.bedrijf}>{onderwerp && " · "}{aandeel.naam}</span>}</>}</h2>
        {!lijst && <button type="button" onClick={() => wijzig({ lijst: true })}>Gesprekken</button>}
        {breed && <button type="button" onClick={() => zetVergroot(!vergroot)}>{vergroot ? "Naast de cijfers" : "Vergroten"}</button>}
        <button type="button" onClick={sluit}>Sluiten</button>
      </header>
      {lijst ? <Lijst pad={`/api/v1/aandelen/${aandeel.id}/gesprekken${query}`} concepten={paneel.concepten} kies={ga} nieuw={() => begin()}/>
        : <Gespreksvlak key={paneel.gesprek} aandeel={aandeel} query={query} paneel={paneel} scherm={scherm} herlees={herlees} meldVerschil={meldVerschil} meldOnderwerp={meldOnderwerp} meldKaarten={meldKaarten}
            naast={!groot} meldControle={meldControle} terugstap={terugstap}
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

function Gespreksvlak({ aandeel, query, paneel, scherm, herlees, meldVerschil, meldOnderwerp, meldKaarten, naast, meldControle, terugstap, wens, vervuld, opnieuwBeginnen, toon }: {
  aandeel: { id: number }; query: string; paneel: ReturnType<typeof usePaneel>; scherm: Scherm; herlees: () => void;
  meldVerschil: (tekst: string) => void; meldOnderwerp: (tekst: string) => void; meldKaarten: (kaarten: Gekozen[]) => void; wens?: Wens; vervuld: () => void; opnieuwBeginnen: () => void; toon: Toon;
  /** De analyse staat naast het gesprek. */ naast: boolean; meldControle: (getoond?: Controle | Afwijzing) => void; terugstap: RefObject<(() => void) | undefined>;
}) {
  const schermperiode = scherm.periode;
  const { gesprek: id, nieuw, concepten, schrijf, wijzig, ga } = paneel;
  const duiding = useDuiding();
  const { gesprek, fout, verbonden, laad, neemOver } = useGesprek(id, !nieuw);
  /** De cijfers die voor dit concept zijn vastgelegd. */
  const [vastgelegd, zetVastgelegd] = useState<Basis>();
  /** Waarom de server deze stand van het scherm niet vastlegde. */
  const [weigering, zetWeigering] = useState<{ stand: string; reden: string; verouderd: boolean }>();
  const [vaste, zetVaste] = useState<Meegestuurd & { nummer: number }>();
  const [laadfout, meldLaadfout] = useState("");
  const [melding, meld] = useState("");
  const [geweigerd, weiger] = useState<{ kaarten: Gekozen[]; reden: string }>();
  const [verstuurt, zetVerstuurt] = useState(false);
  const [bewijs, toonBewijs] = useState<{ beurt?: string; kaart?: string; cijfer?: Cijferverwijzing }>();
  const [toonInvoer, zetToonInvoer] = useState(false);
  const [toonRol, zetToonRol] = useState(false);
  const [poging, probeer] = useState(0);
  const editor = useRef<Editor | null>(null);
  const rolkeuze = useRef<HTMLSelectElement>(null);
  const zetEditor = useCallback((e: Editor | null) => { editor.current = e; }, []);
  const bron = `/api/v1/aandelen/${aandeel.id}`;

  const concept = concepten[id]!;
  const modelkeuze = useModelkeuze(concept.dienst ?? gesprek?.dienst);
  const { dienst, model, denktijd } = modelkeuze;
  /** Ik koos een andere dienst dan die van dit gesprek. Die kent dit gesprek niet, dus daarmee begint een nieuw. */
  const andereDienst = !!gesprek && dienst !== gesprek.dienst;
  const laatste = gesprek?.beurten.at(-1);
  const actief = loopt(laatste?.status);

  const wachtend = gesprek?.open_tegenvraag;
  // Bij het openen staat alleen de laatste beurt open. Wat er daarna bij komt, begint open; verder geldt mijn eigen keuze. Een lopende
  // beurt en een beurt met een open tegenvraag blijven open zolang dat duurt.
  const eerder = useRef<string[]>(undefined);
  eerder.current ??= gesprek?.beurten.slice(0, -1).map(b => b.id).filter(b => b !== wachtend);
  const [geklapt, zetGeklapt] = useState<Record<string, boolean>>({});
  const blijftOpen = (b: Gesprek["beurten"][number]) => loopt(b.status) || b.id === wachtend;
  const isOpen = (b: Gesprek["beurten"][number]) => blijftOpen(b) || (geklapt[b.id] ?? !eerder.current?.includes(b.id));
  const klap = (beurt: string, open: boolean) => {
    leesplek.current = undefined;
    if (!open && controle?.beurt === beurt) sluitControle(true);
    zetGeklapt(g => ({ ...g, [beurt]: open }));
  };

  const verloop = useRef<HTMLDivElement>(null);
  /** Op een laag scherm schuift het paneel als geheel. */
  const schuifvak = () => getComputedStyle(verloop.current!).overflowY === "visible" ? verloop.current!.closest("dialog")! : verloop.current!;
  /** Waar het gesprek blijft staan terwijl de ruimte verandert: na openen bij het begin van de laatste vraag, na versturen bij het einde, en
      zodra ik zelf schuif waar ik ben, of bij het einde als ik daar lees. */
  const leesplek = useRef<"begin" | "einde" | undefined>("begin");
  const geplaatst = useRef(0);
  const naarBegin = () => {
    const schuif = schuifvak(), beurt = verloop.current!.querySelector(`[data-beurt="${laatste!.id}"]`)!;
    const onderkant = beurt.querySelector("[aria-expanded]")!.getBoundingClientRect().bottom - schuif.getBoundingClientRect().top + schuif.scrollTop;
    // De eerdere rijen blijven erbij zolang de laatste rij, met het begin van mijn vraag, ook past.
    if (onderkant <= schuif.clientHeight) schuif.scrollTop = 0;
    else beurt.scrollIntoView({ block: "start" });
    geplaatst.current = schuif.scrollTop;
  };
  useLayoutEffect(() => {
    const vak = verloop.current!;
    if (leesplek.current === "einde") vak.scrollTop = vak.scrollHeight;
    else if (leesplek.current && laatste && schuifvak() === vak) naarBegin();
  });
  useLayoutEffect(() => { if (laatste && schuifvak() !== verloop.current) naarBegin(); }, [laatste?.id]);

  // Het getal of teken dat ik in een antwoord opende. Mijn concept, kaarten en selectie staan daar los van.
  const [controle, zetControle] = useState<{ beurt: string; plek: number }>();
  /** De knop waarmee ik keek, met haar plaats op het scherm. */
  const kijkpunt = useRef<{ knop: HTMLElement; top: number }>(undefined);
  const beweging = useRef<"blijf" | "volg" | "terug" | "weg">(undefined);
  const controleer = (beurt: string, plek: number, knop?: HTMLElement, uitTekst?: boolean) => {
    leesplek.current = undefined;
    if (knop) kijkpunt.current = { knop, top: knop.getBoundingClientRect().top };
    beweging.current = uitTekst ? "blijf" : "volg";
    zetControle({ beurt, plek });
  };
  const sluitControle = useCallback((stil?: boolean) => {
    beweging.current = stil ? "weg" : "terug";
    zetControle(undefined);
  }, []);
  useLayoutEffect(() => {
    const [soort, punt] = [beweging.current, kijkpunt.current];
    beweging.current = undefined;
    if (!soort || !punt) return;
    const vak = verloop.current!, schuif = schuifvak();
    const zelfdePlek = () => { if (punt.knop.isConnected) schuif.scrollTop += punt.knop.getBoundingClientRect().top - punt.top; };
    if (controle) {
      const getal = vak.querySelector<HTMLElement>(`[data-beurt="${controle.beurt}"] [data-plek="${controle.plek}"]`);
      if (soort === "blijf") zelfdePlek();
      else getal?.scrollIntoView({ block: "nearest", behavior: "instant" });
      // Staat de onderbouwing eronder, dan komt zij in beeld zolang het getal zelf zichtbaar blijft.
      const blok = vak.querySelector("[data-onderbouwing]")?.getBoundingClientRect(), rand = schuif.getBoundingClientRect();
      if (blok && getal) schuif.scrollTop += Math.max(0, Math.min(blok.bottom - rand.bottom, getal.getBoundingClientRect().top - Math.max(rand.top, 0) - 48));
    } else if (soort === "terug") {
      zelfdePlek();
      punt.knop.focus({ preventScroll: true });
    }
    if (!controle) kijkpunt.current = undefined;
  }, [controle]);
  useEffect(() => {
    if (!controle) return;
    terugstap.current = () => sluitControle();
    // Naast de cijfers is het gesprek geen venster en sluit Escape uit zichzelf niets.
    const toets = (event: KeyboardEvent) => {
      if (event.key !== "Escape" || event.defaultPrevented || [...document.querySelectorAll("dialog:modal")].some(d => !d.contains(verloop.current))) return;
      event.preventDefault();
      sluitControle();
    };
    document.addEventListener("keydown", toets);
    return () => {
      terugstap.current = undefined;
      document.removeEventListener("keydown", toets);
      meldControle(undefined);
    };
  }, [!controle, sluitControle, terugstap, meldControle]);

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
  const { verdienkracht: _v, prijs: _p, prijs_past: _pp, aandeel: _a, ...meldingen } = scherm.inhoud;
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
  const nagaan = concept.nagaan && !!concept.inhoud;
  const volgtVast = !!laatste && !overgestapt;
  const basis = concept.basis ? ontbreekt ? undefined : vastgelegd : eigen?.basis ?? undefined;
  const periode = (volgtVast ? laatste.periode : concept.periode) ?? schermperiode;
  const rol = concept.rol ?? laatste?.rol;
  const kaarten = useMemo(() => concept.kaarten ?? laatste?.kaarten ?? [], [concept.kaarten, laatste?.kaarten]);
  const verslag = basis?.inhoud.verslagtekst;
  const rolgegevens = duiding.rollen.find(r => r.naam === rol);

  const pas = useCallback((deel: Partial<typeof concept>) => {
    meld("");
    schrijf(id, c => ({ ...c, ...deel }));
  }, [schrijf, id]);

  const gelezen = useMemo(() => {
    try { return basis && bestek(basis.inhoud, periode); } catch { return undefined; }
  }, [basis, periode]);
  // Het pakket en de betekenis van zijn cijfers komen van de server; dezelfde gaan bij het versturen mee.
  const kenmerk = basis?.kenmerk, pakketsleutel = `${kenmerk}:${periode}`;
  const [opgesteld, zetOpgesteld] = useState<{ sleutel: string; fout: string } & Partial<Gesprekspakket>>();
  const klaarvoor = opgesteld?.sleutel === pakketsleutel ? opgesteld : undefined;
  const { pakket, cijfers, fout: pakketfout = "" } = klaarvoor ?? {};
  useEffect(() => {
    if (!kenmerk) return;
    const controller = new AbortController();
    vraag<Gesprekspakket>(`${bron}/gesprekspakket${query}&kenmerk=${kenmerk}&periode=${periode}`, undefined, controller.signal)
      .then(nieuw => zetOpgesteld({ sleutel: pakketsleutel, fout: "", ...nieuw }), f => {
        if (controller.signal.aborted) return;
        if (f instanceof Weigering && f.status === 422) zetOpgesteld({ sleutel: pakketsleutel, fout: f.message });
        else meldLaadfout(reden(f));
      });
    return () => controller.abort();
  }, [bron, query, kenmerk, periode, pakketsleutel, poging]);

  const verschil = basis && scherm.klaar && { periode: periode !== schermperiode, versie: wijktAf(basis, scherm) };
  const verschiltekst = verschil ? [verschil.periode && `Het gesprek gaat over ${periode} jaar, de kaart over ${schermperiode} jaar.`,
    verschil.versie && "Het scherm toont andere cijfers of waarschuwingen dan het gesprek."].filter(Boolean).join(" ") : "";
  useEffect(() => meldVerschil(verschiltekst), [meldVerschil, verschiltekst]);
  const onderwerp = nieuw ? conceptnaam(concept) : gesprek?.onderwerp ?? "";
  useLayoutEffect(() => {
    meldOnderwerp(onderwerp);
    return () => meldOnderwerp("");
  }, [meldOnderwerp, onderwerp]);
  // Een kaart draagt alleen een vink als zij op het scherm precies zo bij de volgende vraag hoort.
  const opScherm = JSON.stringify(basis && !gesprek?.sessie_verloren ? kaarten.filter(k => !afwijking(k, basis, periode, scherm)) : []);
  useEffect(() => meldKaarten(JSON.parse(opScherm)), [meldKaarten, opScherm]);
  useEffect(() => () => meldKaarten([]), [meldKaarten]);
  // Dezelfde kaart met een andere grafiekperiode vervangt de vorige.
  const met = (extra: Gekozen[]) => extra.reduce((alle, kaart) => alle.some(k => k.id === kaart.id) ? alle.map(k => k.id === kaart.id ? kaart : k) : [...alle, kaart], kaarten);
  async function stapOver(extra?: Gekozen[]) {
    meld("");
    if (!scherm.klaar) return meld("De cijfers op het scherm laden nog. Stap daarna over.");
    const nieuwe = await legVast();
    if (!nieuwe) return;
    pas({ basis: nieuwe, periode: schermperiode, nagaan: !!concept.inhoud, kaarten: extra ? met(extra) : concept.kaarten });
    weiger(undefined);
  }

  function kiesDienst(gekozen: string) {
    pas({ dienst: gekozen === gesprek?.dienst ? undefined : gekozen });
    if (nieuw) modelkeuze.onthoudDienst(gekozen);
  }
  /** Alleen dit gesprek kent de antwoorden waaruit ik citeer. */
  const citaten = andereDienst ? [...new Map(verwijzingen<Citaat>(concept.inhoud, "citaat").map(c => [`${c.beurt} ${c.passage}`, c])).values()] : [];
  /** Mijn volgende bericht verhuist met de cijfers en periode die ervoor zijn vastgelegd naar een nieuw gesprek. */
  function beginBijDienst() {
    if (!basis) return;
    modelkeuze.onthoudDienst(dienst!);
    schrijf(id, () => ({ id: crypto.randomUUID() }));
    ga(crypto.randomUUID(), true, { dienst, inhoud: concept.inhoud, nagaan: concept.nagaan, rol, kaarten, periode, basis: basis.kenmerk });
  }

  // Wat ik koos komt erbij zodra bekend is op welke cijfers het gesprek rust.
  useEffect(() => {
    if (wens?.weg) {
      vervuld();
      return pas({ kaarten: kaarten.filter(k => !wens.kaarten.some(w => gelijk(k, w))) });
    }
    const onleesbaar = volgtVast && eigen?.fout;
    if (!wens || !scherm.klaar || !basis && !onleesbaar) return;
    vervuld();
    const reden = onleesbaar ? "De cijfers van dit gesprek zijn niet te lezen." : wens.kaarten.map(k => afwijking(k, basis!, periode, scherm)).find(Boolean);
    if (reden) return weiger({ kaarten: wens.kaarten, reden });
    weiger(undefined);
    pas({ kaarten: met(wens.kaarten) });
    editor.current?.commands.focus();
  });

  /** Zonder kaart de vaste vraag; bij een kaart hoort een rol, en de eerste kaart is leidend. */
  const [leidend] = kaarten;
  const opening = !leidend ? { tekst: "Openingsvraag invoegen", doe: () => voegVraagIn(editor.current!, duiding.openingsvraag) }
    : !rolgegevens ? { tekst: "Openingsvraag: kies eerst een rol", doe: () => rolkeuze.current?.focus() }
      : { tekst: "Openingsvraag invoegen", doe: pakket ? () => voegVraagIn(editor.current!, kaartvraag(duiding, rolgegevens, leidend, basis!.inhoud, periode)) : undefined };
  const verrijking = useVerrijking({ editor, inhoud: concept.inhoud, basis, periode, cijfers, beurten: gesprek?.beurten ?? [], duiding, opening,
    kiesRol: naam => pas({ rol: naam }), verloop });
  const { vervallen } = verrijking;
  const toonBeurt = (beurt: string) => {
    flushSync(() => klap(beurt, true));
    const element = verloop.current!.querySelector<HTMLElement>(`[data-beurt="${beurt}"]`);
    element?.scrollIntoView({ block: "start" });
    element?.focus({ preventScroll: true });
  };

  const body = useMemo(() => basis && pakket && rol && concept.inhoud && !vervallen && dienst && !andereDienst && !modelkeuze.weg ? {
    id: concept.id, nummer: (gesprek?.beurten.length ?? 0) + 1, rol, inhoud: concept.inhoud,
    kaarten, basis: basis.kenmerk, periode, dienst, model, denktijd,
  } : undefined, [dienst, andereDienst, vervallen, basis, pakket, rol, concept.id, concept.inhoud, gesprek?.beurten.length, kaarten, periode, model, denktijd, modelkeuze.weg]);
  const wachtOp = gesprek?.sessie_verloren || andereDienst ? "" : weigering && !basis || pakketfout || eigen?.fout && volgtVast ? "" : !pakket ? "Cijfers laden…" : actief ? "Je kunt alvast schrijven. Versturen kan na dit antwoord."
    : !concept.inhoud ? "Schrijf een vraag om te versturen." : !rol ? "Kies een specialist om te versturen." : vervallen ? "Herstel eerst het vervallen cijfer."
      : !dienst ? "Diensten laden…" : modelkeuze.weg ? "Kies een ander model om te versturen." : "";
  const mag = !!body && !actief && !verstuurt && !gesprek?.sessie_verloren && (nieuw || !!gesprek);

  /** Het bericht `verzonden` staat vast. Wat ik sindsdien schreef, blijft als nieuw concept staan. */
  function rondAf(nieuwe: Gesprek, verzonden?: typeof concept) {
    leesplek.current = "einde";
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
    modelkeuze.leg();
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

  // Veel kaarten staan open tot de eerste verzending; daarna houdt het antwoord de ruimte.
  const kaartenlijst = <ul className={styles.kaarten} aria-label="Gekozen kaarten">{kaarten.map(k => <li key={k.id}>
    <button type="button" className={styles.verwijzing} title="Toon cijfers" onClick={() => toon(k, periode)}>{k.naam}</button>
    <button type="button" className={styles.weg} aria-label={`${k.naam} weghalen`} onClick={() => pas({ kaarten: kaarten.filter(a => a.id !== k.id) })}>×</button>
  </li>)}</ul>;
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
      onScroll={event => { const e = event.currentTarget;
        if (leesplek.current === "begin" && Math.abs(e.scrollTop - geplaatst.current) < 1) return;
        leesplek.current = e.scrollHeight - e.scrollTop - e.clientHeight < 60 ? "einde" : undefined; }}>
      {(fout || laadfout) && <Melding soort="fout" kop="Laden mislukt." knop={<button type="button" onClick={() => { laad(); meldLaadfout(""); probeer(n => n + 1); }}>Opnieuw laden</button>}>{fout || laadfout}</Melding>}
      {gesprek?.beurten.map((b, i, alle) => <Beurt key={b.id} gesprek={id} beurt={b}
        keuze={{ plek: controle?.beurt === b.id ? controle.plek : undefined, naast, scherm, kies: (...keuze) => controleer(b.id, ...keuze), sluit: sluitControle, meld: meldControle }} vorige={alle[i - 1]} geopend={geopendePaginas(alle.slice(0, i + 1))} dienst={gesprek.dienst} verbonden={verbonden}
        tegenvraag={b.antwoord_op ? teksten.get(b.antwoord_op) : undefined} open={wachtend === b.id}
        uitgeklapt={isOpen(b)} klap={blijftOpen(b) ? undefined : () => klap(b.id, !isOpen(b))}
        kies={optie => editor.current && voegVraagIn(editor.current, optie)} toonBeurt={toonBeurt}
        toonCijfers={(kaart, cijfer) => toonBewijs({ beurt: b.id, kaart, cijfer })}
        opnieuw={b === laatste && ["gestopt", "mislukt", "onderbroken"].includes(b.status) && !gesprek.sessie_verloren
          ? {
            met: `${modelnaam(b.gevraagd_model, gesprek.dienst)}, denktijd ${b.gevraagde_denktijd ?? duiding.denktijd}`,
            doe: () => {
              leesplek.current = "einde";
              doe(`${b.id}/opnieuw?nieuw=${crypto.randomUUID()}`);
            },
            neemOver: () => editor.current && voegBlokkenIn(editor.current, b.inhoud.content!),
          } : undefined}
        stop={() => doe(`${b.id}/stop`)}/>)}
      {nieuw && <p className="muted">Stel je eerste vraag. AIMM stuurt pas iets naar de specialist als je op Verstuur drukt.</p>}
    </div>
    {verrijking.lijst}
    <div className={styles.schrijfdeel}>
      {gesprek?.sessie_verloren && <Melding soort="fout" kop="Dit gesprek kan niet verder." knop={<button type="button" onClick={() => opnieuwBeginnen()}>Nieuw gesprek</button>}>
        De sessie bij {gesprek.dienst} bestaat niet meer. Je kunt alles nog teruglezen.</Melding>}
      {weigering?.stand === stand && <Melding soort="fout" kop={basis ? "Overstappen kan nog niet." : "Versturen kan nog niet."}
        knop={weigering.verouderd && <button type="button" onClick={herlees}>Scherm bijwerken</button>}>{weigering.reden}</Melding>}
      {(pakketfout || volgtVast && eigen?.fout) && <Melding soort="fout" kop="De cijfers van dit gesprek zijn niet te lezen."
        knop={<button type="button" onClick={() => stapOver()}>Overstappen</button>}>{pakketfout || eigen?.fout}</Melding>}
      {geweigerd ? <Melding soort="info" kop={`${opsomming.format(geweigerd.kaarten.map(k => k.naam))} ${geweigerd.kaarten.length > 1 ? "zijn" : "is"} niet toegevoegd.`} knop={<span className={styles.acties}>
        <button type="button" onClick={() => weiger(undefined)}>Blijf bij deze cijfers</button>
        <button type="button" onClick={() => stapOver(geweigerd.kaarten)}>Overstappen en toevoegen</button></span>}>{geweigerd.reden}</Melding>
        : verschil && (verschil.versie || verschil.periode) && <Regel knop="Overstappen" doe={() => stapOver()}>
          {verschil.periode && <>Scherm <strong>{schermperiode} jaar</strong>, gesprek <strong>{periode} jaar</strong>. </>}
          {verschil.versie && `Het scherm toont andere cijfers of waarschuwingen.${verschil.periode ? "" : " De peildata staan bovenaan."}`}</Regel>}
      {overgestapt && <Regel knop="Toch de eerdere cijfers" doe={() => pas({ basis: undefined, periode: undefined, nagaan: false })}>
        Je stapt over op de cijfers van het scherm. Eerdere cijfers zijn dan historie.{nagaan && ` ${NAGAAN}`}</Regel>}
      {nagaan && !overgestapt && <Regel knop="Nagekeken" doe={() => pas({ nagaan: false })}>Je bent overgestapt. {NAGAAN}</Regel>}
      {melding && <Melding soort="fout" kop="Niet gelukt.">{melding}</Melding>}
      {vervallen && <div className={styles.regel} role="alert">
        <p><strong>{cijfernaam(vervallen)}</strong> hoort niet bij de cijfers en periode van je volgende bericht. Kies het opnieuw of verwijder het.</p>
        <button type="button" onClick={() => verrijking.kiesOpnieuw(vervallen)}>Kies opnieuw</button>
        <button type="button" onClick={() => verrijking.verwijder(vervallen)}>Verwijder</button></div>}
      {!gesprek?.sessie_verloren && <>
        {verrijking.selectie}
        {kaarten.length > 3 ? <details key={String(nieuw)} open={nieuw} className={styles.kaartenvak}>
          <summary>{leidend!.naam} en {kaarten.length - 1} andere kaarten</summary>{kaartenlijst}</details> : kaarten.length > 0 && kaartenlijst}
        {basis && metVerslagtekst(kaarten) && <Regel knop="Bekijk" doe={() => toonBewijs({ kaart: VERSLAGPLEK })}>
          <strong>Verslagtekst die meegaat:</strong> {verslag?.passages.length ? `${meegaand(verslag)}.` : "geen. Bekijk waarom."}</Regel>}
        <Verwijzingsbron value={{ toonCijfer: cijfer => toonBewijs({ cijfer }), toonBeurt, past: verrijking.past }}>
          <Schrijfvlak key={concept.id} begin={concept.inhoud} klaar={zetEditor} typ={verrijking.typ} toets={verrijking.toets} knoppen={verrijking.knoppen}
            label={gesprek?.open_tegenvraag ? "Je antwoord op de tegenvraag" : "Je vraag"} wijzig={inhoud => pas({ inhoud })} verstuur={verstuur}/>
        </Verwijzingsbron>
        {andereDienst && <div className={styles.dienstwissel} role="status">
          <p><strong>Met {dienst} begint een nieuw gesprek.</strong> Je bericht, rol en kaarten gaan mee, met de vastgelegde cijfers over {periode} jaar.
            Eerdere vragen en antwoorden niet; dit gesprek met {gesprek.dienst} blijft staan.</p>
          {citaten.length > 0 && <>
            <p>Een citaat kan niet mee. Verwijder eerst:</p>
            <ul>{citaten.map(c => <li key={`${c.beurt} ${c.passage}`}><span>Vraag {c.nummer}: “{c.passage}”</span>
              <button type="button" onClick={() => haalCitaatWeg(editor.current!, c)}>Verwijder citaat</button></li>)}</ul></>}
          {!basis && <p><strong>Wisselen kan nog niet.</strong> {eigen?.fout ? "De cijfers van dit gesprek zijn niet te lezen. Stap eerst over op de cijfers van het scherm."
            : laadfout ? "De cijfers van dit gesprek zijn niet geladen. Kies Opnieuw laden." : "De cijfers van dit gesprek laden nog."}</p>}
          <div className={styles.acties}>
            <button type="button" className="btn-primary" disabled={!basis || citaten.length > 0} onClick={beginBijDienst}>Nieuw gesprek met {dienst}</button>
            <button type="button" onClick={() => kiesDienst(gesprek.dienst)}>Blijf bij {gesprek.dienst}</button></div>
        </div>}
        <div className={styles.verstuurrij}>
          <label className={styles.rolkeuze}><span>AI-rol</span>
            <select ref={rolkeuze} value={rol ?? ""} onChange={event => pas({ rol: event.target.value })}>
              <option value="" disabled>Kies een specialist</option>
              {duiding.rollen.map(r => <option key={r.naam}>{r.naam}</option>)}
            </select></label>
          {rolgegevens && <button type="button" aria-label="Uitleg van de rol" title="Uitleg van de rol" aria-expanded={toonRol}
            onClick={() => zetToonRol(!toonRol)}>?</button>}
          <Modelkeuze keuze={modelkeuze} kiesDienst={kiesDienst}/>
          <button type="button" className="btn-primary" disabled={!mag} title="Ctrl/⌘ + Enter" onClick={verstuur}>Verstuur</button>
        </div>
        <Modelmelding keuze={modelkeuze}/>
        {toonRol && rolgegevens && <p className={styles.klein}>{rolgegevens.naam} kijkt naar: {rolgegevens.focus.join(" · ")}</p>}
        <div className={styles.meerij}>
          <button type="button" className={styles.verwijzing} aria-expanded={toonInvoer} onClick={() => zetToonInvoer(!toonInvoer)}>Wat stuur ik mee?</button>
          <span className={styles.klein} role="status">{verstuurt ? "Versturen…" : wachtOp}</span>
        </div>
        {toonInvoer && <Voorvertoning url={`${bron}/gesprekken/${id}/opdracht${query}`} body={body} pakket={pakket}
          vraag={concept.inhoud ? <Bericht inhoud={concept.inhoud}/> : "nog leeg"} feiten={[["Rol", rol ?? "nog niet gekozen"],
            ["Kaarten", kaarten.map(k => k.naam).join(", ") || "geen"],
            ["Cijfers", !pakket ? "nog niet beschikbaar" : `het hele cijferpakket van ${basis!.inhoud.aandeel.naam}${kaarten.length ? ", ook buiten de gekozen kaarten" : ", ook zonder gekozen kaart"}`],
            ...(basis && metVerslagtekst(kaarten) ? [["Verslagtekst", meegaand(verslag)] as [string, ReactNode]] : []),
            ["Periode", gelezen?.periode ?? "nog niet vastgelegd"], ["Peildata", gelezen?.peildata ?? "nog niet vastgelegd"],
            ["Dienst", dienst ? `${dienst}, via je eigen abonnement` : "nog niet geladen"],
            ["Model", modelnaam(model, dienst)],
            ["Denktijd", `${denktijd}; de dienst bevestigt model en denktijd niet, dus bij het antwoord staan zij als aangevraagd`],
            ["Web", "de specialist zoekt en leest zelf; een zoekopdracht kan delen van je vraag bevatten"],
            ["Eerder", `${nieuw || andereDienst ? "niets, dit wordt een nieuwe sessie" : `${gesprek?.dienst ?? "de dienst"} kent ook de eerdere beurten van dit gesprek`}${
              overgestapt ? "; eerdere cijfers gelden alleen als historie" : ""}`]]}/>}
      </>}
    </div>
    {bewijs && (bewijsbeurt || basis) && <Bewijs gesprek={id} beurt={bewijsbeurt} concept={bewijsbeurt || !basis ? undefined
      : !bewijs.cijfer || bewijs.cijfer.basis === basis.kenmerk && bewijs.cijfer.periode === periode ? { basis, periode, kaarten }
        : { eerder: `${bron}/gespreksbasis${query}&kenmerk=${bewijs.cijfer.basis}`, periode: bewijs.cijfer.periode, kaarten: [] }}
      kaart={bewijs.kaart} cijfer={bewijs.cijfer} sluit={() => toonBewijs(undefined)}/>}
  </>;
}

/** Een korte melding met één keuze, die het gesprek zijn ruimte laat. */
function Regel({ children, knop, doe }: { children: ReactNode; knop: string; doe: () => void }) {
  return <div className={styles.regel} role="status"><p>{children}</p><button type="button" onClick={doe}>{knop}</button></div>;
}

/** Eerst wat meegaat in het kort; daaronder precies de tekst die de server bij versturen vastlegt. */
function Voorvertoning({ url, body, pakket, vraag: geschreven, feiten }: {
  url: string; body: unknown; pakket?: string; feiten: [string, ReactNode][];
  /** De vraag zoals ik haar schreef, zolang de server haar nog niet heeft omgezet. */ vraag: ReactNode;
}) {
  const [opdracht, zet] = useState<{ body: unknown; tekst: string; vraag: string }>();
  const [fout, meld] = useState("");
  const rustig = useRust(body, 400);
  useEffect(() => {
    if (!rustig) return;
    const controller = new AbortController();
    vraag<{ tekst: string; vraag: string }>(url, rustig, controller.signal).then(nieuw => {
      zet({ body: rustig, ...nieuw });
      meld("");
    }, f => { if (!controller.signal.aborted) meld(reden(f)); });
    return () => controller.abort();
  }, [url, rustig]);
  return <div className={styles.voorvertoning}>
    <dl><div><dt>Vraag</dt><dd className={opdracht?.body === body && body ? styles.letterlijk : undefined}>{opdracht?.body === body && body ? opdracht!.vraag : geschreven}</dd></div>
      {feiten.map(([naam, tekst]) => <div key={naam}><dt>{naam}</dt><dd>{tekst}</dd></div>)}</dl>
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
