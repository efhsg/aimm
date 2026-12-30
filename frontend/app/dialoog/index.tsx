import { Fragment, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore, type ReactNode, type RefObject } from "react";
import { flushSync } from "react-dom";
import type { Editor } from "@tiptap/react";
import { useDuiding } from "../duiding";
import { Melding } from "../melding";
import { groot, opsomming } from "../verdienkracht/notatie";
import { afwijking, bestek, boekjaren, noteringstekst, wijktAf } from "./basis";
import { Beurt } from "./beurt";
import { Bewijs } from "./bewijs";
import { cijfernaam, type Cijferverwijzing, type Gesprekspakket } from "./cijfers";
import { Bericht, berichtregel, Schrijfvlak } from "./editor";
import { loopt, reden, useGesprek, usePaneel, vraag, Weigering, type Basis, type Beurt as Ronde, type Bericht as Verzoek, type Vervolgvraag, type Concept, type Gesprek, type Meegestuurd, type Onderweg, type Scherm } from "./gegevens";
import { gelijk, type Gekozen } from "./kaarten";
import { kaartvraag } from "./kaartcijfers";
import { conceptnaam, Lijst } from "./lijst";
import type { Controle } from "./onderbouwing";
import { Modelmelding, modelnaam, useModelkeuze } from "./modelkeuze";
import { Pijl, Statusbalk, Voorvertoning } from "./statusbalk";
import { useVerrijking } from "./verrijking";
import { meegaand, metVerslagtekst, VERSLAGPLEK } from "./verslagtekst";
import { geopendePaginas } from "./raadpleging";
import { haalCitaatWeg, verwijzingen, Verwijzingsbron, voegAchteraanIn, voegBlokkenIn, voegVraagIn, type Citaat } from "./verwijzingen";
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

/** Waar het open gesprek over gaat. */
type Kop = { onderwerp: string; jaren?: string };

type Toon = (kaart: Gekozen | undefined, periode: number) => void;

/** De dialoog bij één notering. Een gesprek begint met precies de cijfers van het `scherm`. `toon` brengt een kaart in beeld,
    `herlees` ververst het scherm vanuit de opslag. `meldKaarten` noemt de kaarten op het scherm die bij de volgende vraag horen.
    `meldControle` geeft het cijfer dat ik in een antwoord controleer; de analyse ernaast wijst het aan. */
export function Dialoog({ aandeel, scherm, oproep, toon, herlees, meldOpen, meldKaarten, meldControle }: {
  aandeel: { id: number; code: string; naam: string }; scherm: Scherm; oproep?: Oproep;
  toon: Toon; herlees: () => void; meldOpen: (open: boolean) => void; meldKaarten: (kaarten: Gekozen[]) => void; meldControle: (getoond?: Controle) => void;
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
  const [kop, meldKop] = useState<Kop>();
  const venster = useRef<HTMLDialogElement>(null);
  /** Sluit eerst wat in het gesprek openstaat; onwaar als er niets open is. */
  const terugstap = useRef<() => boolean>(undefined);
  const groot = vergroot || !breed;
  const zichtbaar = open && (breed || !weg);

  useEffect(() => meldOpen(open), [open, meldOpen]);

  /** Een gesprek dat ik zelf koos of begon, krijgt de focus: in het schrijfvlak of in het verloop. */
  const eigenKeuze = useRef(false);
  const kies = useCallback((...keuze: Parameters<typeof ga>) => {
    eigenKeuze.current = true;
    ga(...keuze);
  }, [ga]);
  const begin = useCallback((met: Partial<Concept> = {}) => kies(crypto.randomUUID(), true, { periode: schermperiode, ...met }), [kies, schermperiode]);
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
        if (terugstap.current?.()) return;
        if (vergroot && breed) zetVergroot(false);
        else sluit();
      }}>
      <header className={styles.paneelkop}>
        <div className={styles.titel}>
          <h2 id="dialoogtitel">{lijst && !paneel.gesprek ? "Gesprekken" : <button type="button" aria-expanded={lijst} onClick={() => wijzig({ lijst: !lijst })}>
            {lijst ? "Gesprekken" : <><span className="visually-hidden">Gesprekken, nu: </span><span>{kop?.onderwerp || "Gesprek"}</span></>}<Pijl/></button>}</h2>
          <span>{aandeel.naam} · {scherm.inhoud.aandeel.beursnaam ?? aandeel.code}{kop?.jaren && ` · ${kop.jaren}`}</span>
        </div>
        {breed && <button type="button" onClick={() => zetVergroot(!vergroot)}>{vergroot ? "Naast de cijfers" : "Vergroten"}</button>}
        <button type="button" onClick={sluit}>Sluiten</button>
      </header>
      {lijst ? <Lijst pad={`/api/v1/aandelen/${aandeel.id}/gesprekken${query}`} concepten={paneel.concepten} huidig={paneel.gesprek} kies={kies} nieuw={() => begin()}/>
        : <Gespreksvlak key={paneel.gesprek} aandeel={aandeel} query={query} paneel={paneel} scherm={scherm} herlees={herlees} meldVerschil={meldVerschil} meldKop={meldKop} meldKaarten={meldKaarten}
            naast={!groot} ruim={vergroot && breed} meldControle={meldControle} terugstap={terugstap} kies={kies} eigenKeuze={eigenKeuze}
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

function Gespreksvlak({ aandeel, query, paneel, scherm, herlees, meldVerschil, meldKop, meldKaarten, naast, ruim, meldControle, terugstap, kies, eigenKeuze, wens, vervuld, opnieuwBeginnen, toon }: {
  aandeel: { id: number }; query: string; paneel: ReturnType<typeof usePaneel>; scherm: Scherm; herlees: () => void;
  meldVerschil: (tekst: string) => void; meldKop: (kop?: Kop) => void; meldKaarten: (kaarten: Gekozen[]) => void; wens?: Wens; vervuld: () => void; opnieuwBeginnen: () => void; toon: Toon;
  /** De analyse staat naast het gesprek. */ naast: boolean; /** Vergroot op een breed scherm. */ ruim: boolean; meldControle: (getoond?: Controle) => void; terugstap: RefObject<(() => boolean) | undefined>;
  kies: ReturnType<typeof usePaneel>["ga"]; eigenKeuze: RefObject<boolean>;
}) {
  const schermperiode = scherm.periode;
  const { gesprek: id, nieuw, concepten, schrijf, wijzig } = paneel;
  const duiding = useDuiding();
  /** Ik kreeg op mijn verzending geen antwoord en vond haar nog niet in het gesprek. Zij kan nog aankomen. */
  const [onzeker, zetOnzeker] = useState(false);
  const { gesprek, fout, verbonden, laad, neemOver } = useGesprek(id, !nieuw || onzeker);
  /** De cijfers die voor dit concept zijn vastgelegd. */
  const [vastgelegd, zetVastgelegd] = useState<Basis>();
  /** Waarom de server deze stand van het scherm niet vastlegde. */
  const [weigering, zetWeigering] = useState<{ stand: string; reden: string; verouderd: boolean }>();
  const [vaste, zetVaste] = useState<Pick<Meegestuurd, "basis" | "fout"> & { nummer: number }>();
  const [laadfout, meldLaadfout] = useState("");
  const [melding, meld] = useState("");
  const [geweigerd, weiger] = useState<{ kaarten: Gekozen[]; reden: string }>();
  const [bewijs, toonBewijs] = useState<{ beurt?: string; kaart?: string; cijfer?: Cijferverwijzing }>();
  const [toonInvoer, zetToonInvoer] = useState(false);
  const [balkOpen, zetBalkOpen] = useState(false);
  const [groot, zetGroot] = useState(false);
  const [poging, probeer] = useState(0);
  const editor = useRef<Editor | null>(null);
  const schrijfregel = useRef<HTMLButtonElement>(null);
  const zetEditor = useCallback((e: Editor | null) => {
    editor.current = e;
    if (!e || !eigenKeuze.current) return;
    eigenKeuze.current = false;
    if (schrijft) e.view.focus();
    else verloop.current!.focus({ preventScroll: true });
  }, []);
  const bron = `/api/v1/aandelen/${aandeel.id}`;

  const concept = concepten[id]!;
  /** Mijn verzending tot AIMM haar aanneemt. Tot dan ligt het concept vast. */
  const onderweg = concept.onderweg;
  /** Een nieuw gesprek begint met schrijven. Wat ik al verstuurde, lees ik, ook na herladen; tot de uitslag is mijn concept niet te wijzigen. */
  const [schrijft, zetSchrijft] = useState(nieuw && !onderweg);
  const laatste = gesprek?.beurten.at(-1);
  const modelkeuze = useModelkeuze(`${laatste?.id}:${laatste?.status}`, concept.dienst ?? gesprek?.dienst);
  const { dienst, model, denktijd } = modelkeuze;
  /** Ik koos een andere dienst dan die van dit gesprek. Die kent dit gesprek niet, dus daarmee begint een nieuw. */
  const andereDienst = !!gesprek && dienst !== gesprek.dienst;
  const actief = !!onderweg || loopt(laatste?.status);
  /** Of de specialist iets terugvraagt, weet ik pas als het einde is gelezen. */
  const nalezen = !!laatste?.onvolledigGelezen;

  const wachtend = gesprek?.open_tegenvraag;
  /** De specialist stelt ze bij zijn laatste antwoord. Tijdens een volgende vraag, na een tegenvraag of zonder volledig antwoord zijn er geen. */
  const vervolg = laatste?.status === "klaar" && !laatste.tegenvraag && !gesprek!.sessie_verloren ? laatste.vervolg ?? [] : [];

  // Elk paar begint dicht. Wat ik tijdens de uitvoering openklap, gaat na afloop dicht: het antwoord blijft waar ik de voortgang volgde.
  const [geklapt, zetGeklapt] = useState<Record<string, "open" | "lopend">>({});
  const isOpen = (b: Ronde) => geklapt[b.id] === "open" || geklapt[b.id] === "lopend" && loopt(b.status);
  const klap = (b: Ronde, open: boolean) => {
    // Het antwoord van de laatste beurt verhuist met haar geopende cijfer mee; bij een eerdere verdwijnt het.
    if (!open && b !== laatste && controle?.beurt === b.id) sluitControle(true);
    zetGeklapt(({ [b.id]: _, ...rest }) => open ? { ...rest, [b.id]: loopt(b.status) ? "lopend" : "open" } : rest);
  };
  /** Open of sluit vanuit de rij; die blijft op haar plaats, ook als het antwoord erboven verschijnt of verdwijnt. */
  const klapRij = (b: Ronde) => {
    const top = () => verloop.current!.querySelector(`[data-beurt="${b.id}"] > button`)!.getBoundingClientRect().top, vooraf = top();
    flushSync(() => klap(b, !isOpen(b)));
    schuifvak().scrollTop += top() - vooraf;
  };
  function klapAlles() {
    if (controle && controle.beurt !== laatste?.id) sluitControle(true);
    zetGeklapt({});
  }

  const verloop = useRef<HTMLDivElement>(null);
  /** Op een laag scherm schuift het paneel als geheel. */
  const schuifvak = () => getComputedStyle(verloop.current!).overflowY === "visible" ? verloop.current!.closest("dialog")! : verloop.current!;
  // Het getal of teken dat ik in een antwoord opende. Mijn concept, kaarten en selectie staan daar los van.
  const [controle, zetControle] = useState<{ beurt: string; plek: number }>();
  /** De knop waarmee ik keek, met haar plaats op het scherm. */
  const kijkpunt = useRef<{ knop: HTMLElement; top: number }>(undefined);
  const beweging = useRef<"blijf" | "volg" | "terug" | "weg">(undefined);
  const controleer = (beurt: string, plek: number, knop?: HTMLElement, uitTekst?: boolean) => {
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
      const getal = vak.querySelector<HTMLElement>(`[data-antwoord="${controle.beurt}"] [data-plek="${controle.plek}"]`);
      if (soort === "blijf") zelfdePlek();
      else getal?.scrollIntoView({ block: "nearest", behavior: "instant" });
      // Staat de onderbouwing eronder, dan komt zij in beeld zolang het getal zelf zichtbaar blijft.
      const blok = vak.querySelector("[data-onderbouwing]")?.getBoundingClientRect(), rand = schuif.getBoundingClientRect();
      const rij = getal?.closest("[data-beurt]")?.querySelector("button[aria-expanded]");
      // Zoveel ruimte houdt de blijvende rij boven het antwoord in.
      const rijhoogte = rij ? rij.getBoundingClientRect().height + (Number.parseFloat(getComputedStyle(rij).top) || 0) : 0;
      if (blok && getal) schuif.scrollTop += Math.max(0, Math.min(blok.bottom - rand.bottom, getal.getBoundingClientRect().top - Math.max(rand.top, 0) - rijhoogte));
    } else if (soort === "terug") {
      zelfdePlek();
      punt.knop.focus({ preventScroll: true });
    }
    if (!controle) kijkpunt.current = undefined;
  }, [controle]);
  useEffect(() => { if (!controle) meldControle(undefined); }, [!controle, meldControle]);
  useEffect(() => () => meldControle(undefined), [meldControle]);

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
  /** Alle beurten, met een onbevestigde verzending al op haar plaats. */
  const rondes = useMemo(() => {
    const beurten = gesprek?.beurten ?? [];
    if (!onderweg || beurten.some(b => b.id === onderweg.id)) return beurten;
    // Bij een nieuwe poging staat de vraag in het gesprek. Tot dat is gelezen, blijft haar regel weg; mijn concept is een ander bericht.
    const vraag = onderweg.van ? beurten.find(b => b.id === onderweg.van) : { ...onderweg.bericht!, gevraagd_model: onderweg.bericht!.model, vraag: "", antwoord_op: wachtend ?? null };
    if (!vraag) return beurten;
    const gemaakt_op = new Date(onderweg.op).toISOString();
    const nieuwe: Ronde = {
      ...vraag, basis: 0, basiskenmerk: "", id: onderweg.id, nummer: beurten.length + 1, poging_van: onderweg.van ?? null,
      status: "wacht", stoppen: false, model: null, gevraagde_denktijd: null, antwoord: "", lengte: 0, tegenvraag: null, vervolg: null, context: null, fout: null,
      mededeling: null, raadpleging: null, verwijzingen: {}, passages: {}, gemaakt_op, gewijzigd_op: gemaakt_op };
    return [...beurten, nieuwe];
  }, [gesprek, onderweg, wachtend]);
  const rolgegevens = duiding.rollen.find(r => r.naam === rol);

  const pas = useCallback((deel: Partial<typeof concept>) => {
    meld("");
    schrijf(id, c => c.onderweg ? c : { ...c, ...deel });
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
  const jaren = gelezen && boekjaren(basis!.inhoud, periode);
  const onderwerp = nieuw ? conceptnaam(concept) : gesprek?.onderwerp ?? "";
  useLayoutEffect(() => {
    meldKop({ onderwerp, jaren });
    return () => meldKop(undefined);
  }, [meldKop, onderwerp, jaren]);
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
    kies(crypto.randomUUID(), true, { dienst, inhoud: concept.inhoud, nagaan: concept.nagaan, rol, kaarten, periode, basis: basis.kenmerk });
  }

  // Wat ik koos komt erbij zodra bekend is op welke cijfers het gesprek rust.
  useEffect(() => {
    if (onderweg) return;
    if (wens?.weg) {
      vervuld();
      return pas({ kaarten: kaarten.filter(k => !wens.kaarten.some(w => gelijk(k, w))) });
    }
    const onleesbaar = volgtVast && eigen?.fout;
    if (!wens || !scherm.klaar || !basis && !onleesbaar) return;
    vervuld();
    const reden = onleesbaar ? "De cijfers van dit gesprek zijn niet te lezen." : wens.kaarten.map(k => afwijking(k, basis!, periode, scherm)).find(Boolean);
    if (reden) {
      zetSchrijft(true);
      return weiger({ kaarten: wens.kaarten, reden });
    }
    weiger(undefined);
    pas({ kaarten: met(wens.kaarten) });
    requestAnimationFrame(() => { if (leeft.current) opent.current(); });
  });

  /** Zonder kaart de vaste vraag; bij een kaart hoort een rol, en de eerste kaart is leidend. */
  const [leidend] = kaarten;
  const opening = !leidend ? { tekst: "Openingsvraag invoegen", doe: () => voegVraagIn(editor.current!, duiding.openingsvraag) }
    : !rolgegevens ? { tekst: "Openingsvraag: kies eerst een rol", eerstRol: true }
      : { tekst: "Openingsvraag invoegen", doe: pakket ? () => voegVraagIn(editor.current!, kaartvraag(duiding, rolgegevens, leidend, basis!.inhoud, periode)) : undefined };
  const verrijking = useVerrijking({ editor, open, inhoud: concept.inhoud, basis, periode, cijfers, beurten: gesprek?.beurten ?? [], duiding, opening, rol,
    kiesRol: naam => pas({ rol: naam }), verloop });
  const { vervallen } = verrijking;

  /** Open het schrijfvlak met de cursor erin. Meteen, zodat wat daarna wordt ingevoegd de focus kan krijgen. */
  function open(opGroot = groot) {
    if (onderweg) return;
    // Het laatste antwoord komt leesbaar onder de editor.
    flushSync(() => { if (laatste && !actief) klap(laatste, false); zetSchrijft(true); zetGroot(opGroot); });
    schrijfdeel.current!.scrollIntoView({ block: actief ? "nearest" : "start" });
    editor.current?.view.focus();
  }
  /** Voor wie later opent: dan geldt de stand van dat moment. */
  const opent = useRef(open);
  opent.current = open;
  /** Terug naar lezen; het concept blijft staan. */
  function sluitSchrijfvlak() {
    verrijking.laatVallen();
    flushSync(() => { zetSchrijft(false); zetGroot(false); });
    if (laatste && !actief) naarBoven();
    else schrijfregel.current?.focus();
  }
  /** Lees verder bij het actieve vlak. */
  function naarBoven() {
    schuifvak().scrollTop = 0;
    verloop.current!.focus({ preventScroll: true });
  }
  function kiesVraag({ vraag, rol }: Vervolgvraag) {
    voegAchteraanIn(editor.current!, vraag);
    if (rol) pas({ rol });
  }
  const balk = useRef<HTMLDivElement>(null), schrijfdeel = useRef<HTMLDivElement>(null);
  const [boven, zetBoven] = useState<HTMLElement | null>(null);
  /** Wie aan zet is, staat bovenaan: de specialist, of ik zodra ik na het antwoord schrijf. */
  const schrijfBoven = schrijft && !actief, bovenste = rondes.at(-1)?.id;
  const stond = useRef<string>(undefined);
  useLayoutEffect(() => {
    const stand = `${schrijfBoven} ${bovenste}`, wisselt = stond.current !== undefined && stond.current !== stand;
    stond.current = stand;
    if (!wisselt || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    for (const vlak of schrijfBoven ? [schrijfdeel.current!] : [...boven?.children ?? []])
      vlak.animate([{ transform: "translateY(-16px)", opacity: 0.55 }, { transform: "none", opacity: 1 }], { duration: 320, easing: "ease-out" });
  }, [schrijfBoven, bovenste, boven]);
  // Loopt een antwoord af terwijl ik schrijf, dan komt de editor erboven en blijft hij in beeld. Lees ik al verderop in dat antwoord, dan blijft die regel staan.
  // De suggesties in de editor komen pas als het einde is gelezen; ook dan telt alleen wat er boven die regel bij kwam.
  const schrijfhoogte = useRef(0);
  useLayoutEffect(() => {
    const deel = schrijfdeel.current!, vorige = schrijfhoogte.current;
    schrijfhoogte.current = schrijfBoven ? deel.offsetHeight : 0;
    if (!schrijfBoven) return;
    const schuif = schuifvak();
    if (deel.contains(document.activeElement)) deel.scrollIntoView({ block: "nearest" });
    else if (schuif.scrollTop > 0 && (boven?.lastElementChild?.getBoundingClientRect().bottom ?? 0) > schuif.getBoundingClientRect().top) schuif.scrollTop += deel.offsetHeight - vorige;
  }, [schrijfBoven, boven, nalezen]);
  /** Groeit het actieve vlak terwijl ik eronder schrijf of een eerder paar lees, dan blijft staan wat ik zie. */
  const meet = useCallback((vlak: HTMLElement | null) => {
    if (!vlak) return;
    let hoogte = vlak.offsetHeight;
    const volger = new ResizeObserver(() => {
      const erbij = vlak.offsetHeight - hoogte;
      hoogte += erbij;
      if (!erbij || vlak.parentElement!.contains(document.activeElement)) return;
      const schuif = schuifvak(), rand = schuif.getBoundingClientRect(), schrijf = schrijfdeel.current!;
      const eronder = !!(vlak.compareDocumentPosition(schrijf) & Node.DOCUMENT_POSITION_FOLLOWING);
      const leest = [...verloop.current!.querySelectorAll('[data-beurt] > button[aria-expanded="true"]')].some(rij => {
        const paar = rij.parentElement!.getBoundingClientRect();
        return paar.top - erbij < rand.bottom && paar.bottom - erbij > rand.top;
      });
      if (leest || eronder && schrijf.contains(document.activeElement) || vlak.getBoundingClientRect().bottom - erbij <= rand.top) schuif.scrollTop += erbij;
    });
    volger.observe(vlak);
    return () => volger.disconnect();
  }, []);
  /** Sluit één ding dat openstaat: dat met de focus, en anders het eerste van cijfer, statusbalk en schrijfvlak. */
  function sluitEerste() {
    const heeftFocus = (vak: Element | null | undefined) => !!vak?.contains(document.activeElement);
    const lagen = [
      controle && { focus: heeftFocus(verloop.current) && !heeftFocus(schrijfdeel.current), sluit: () => sluitControle() },
      balkOpen && { focus: heeftFocus(balk.current), sluit: () => { zetBalkOpen(false); balk.current!.querySelector("button")!.focus(); } },
      schrijft && { focus: heeftFocus(schrijfdeel.current), sluit: sluitSchrijfvlak },
    ].filter(l => !!l);
    const laag = lagen.find(l => l.focus) ?? lagen[0];
    laag?.sluit();
    return !!laag;
  }
  const toetsen = useRef<(event: KeyboardEvent) => void>(undefined);
  toetsen.current = event => {
    const dialoog = verloop.current!.closest("dialog")!;
    if (event.defaultPrevented || event.isComposing || [...document.querySelectorAll("dialog:modal")].some(d => d !== dialoog)) return;
    const sneltoets = event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey;
    if (sneltoets && (event.code === "KeyR" || event.code === "KeyF") && !gesprek?.sessie_verloren) {
      event.preventDefault();
      if (event.code === "KeyR") open();
      else open(!groot);
    // In een venster komt Escape binnen als verzoek om dat te sluiten. Naast de cijfers sluit de toets uit zichzelf niets.
    } else if (event.key === "Escape" && !dialoog.matches(":modal") && (controle || dialoog.contains(document.activeElement)) && sluitEerste()) event.preventDefault();
  };
  terugstap.current = sluitEerste;
  useEffect(() => {
    const toets = (event: KeyboardEvent) => toetsen.current!(event);
    document.addEventListener("keydown", toets);
    return () => {
      terugstap.current = undefined;
      document.removeEventListener("keydown", toets);
    };
  }, [terugstap]);
  const toonBeurt = (beurt: string) => {
    flushSync(() => klap(rondes.find(b => b.id === beurt)!, true));
    const element = verloop.current!.querySelector<HTMLElement>(`[data-beurt="${beurt}"]`);
    element?.scrollIntoView({ block: "start" });
    element?.focus({ preventScroll: true });
  };

  const body = useMemo((): Verzoek | undefined => basis && pakket && rol && concept.inhoud && !vervallen && dienst && !andereDienst && !modelkeuze.weg ? {
    id: concept.id, nummer: (gesprek?.beurten.length ?? 0) + 1, rol, inhoud: concept.inhoud,
    kaarten, basis: basis.kenmerk, periode, dienst, model, denktijd,
  } : undefined, [dienst, andereDienst, vervallen, basis, pakket, rol, concept.id, concept.inhoud, gesprek?.beurten.length, kaarten, periode, model, denktijd, modelkeuze.weg]);
  const wachtOp = gesprek?.sessie_verloren || andereDienst ? "" : weigering && !basis || pakketfout || eigen?.fout && volgtVast ? "" : !pakket ? "Cijfers laden…" : actief ? "Je kunt alvast schrijven. Versturen kan na dit antwoord."
    : !concept.inhoud ? "Schrijf een vraag om te versturen." : !rol ? "Kies een specialist om te versturen." : vervallen ? "Herstel eerst het vervallen cijfer." : nalezen ? "Het einde van het antwoord wordt nog geladen."
      : !dienst ? "Diensten laden…" : modelkeuze.weg ? "Kies een ander model om te versturen." : "";
  const mag = !!body && !actief && !nalezen && !gesprek?.sessie_verloren && (nieuw || !!gesprek);

  const leeft = useRef(true);
  useEffect(() => {
    leeft.current = true;
    // Ik verliet dit gesprek of herlaadde de pagina voordat de bevestiging er was.
    if (onderweg) controleerOntvangst(onderweg);
    return () => { leeft.current = false; };
  }, []);

  // AIMM nam een beurt aan zodra zij in het gesprek staat, hoe dat ook bekend werd: door het antwoord op mijn verzending of door een latere lezing.
  useLayoutEffect(() => {
    const beurt = gesprek?.beurten.find(b => b.id === onderweg?.id || b.id === concept.id);
    if (!beurt) return;
    zetOnzeker(false);
    wijzig({ nieuw: false });
    const begonnen = onderweg ? { id: onderweg.id, op: onderweg.op } : concept.begonnen;
    // Rust de beurt aantoonbaar op de cijfers die ik hier heb, dan hoef ik die niet opnieuw te lezen. Een ander venster kan met dezelfde beurt andere cijfers hebben verstuurd.
    if (vastgelegd?.kenmerk === beurt.basiskenmerk) zetVaste({ basis: vastgelegd, fout: null, nummer: beurt.basis });
    if (beurt.id !== concept.id) return schrijf(id, c => ({ ...c, onderweg: undefined, begonnen }));
    // Wat ik sinds een onbevestigde verzending veranderde, is nog niet verstuurd.
    const rest = concept.inhoud && vorm(concept.inhoud) !== vorm(beurt.inhoud) ? concept.inhoud : undefined;
    schrijf(id, c => ({ id: crypto.randomUUID(), rol: c.rol, inhoud: rest, begonnen }));
    if (!rest) return;
    meld("Je vorige bericht is al verstuurd. Dit gewijzigde bericht is nog niet verstuurd.");
    zetSchrijft(true);
  }, [gesprek, onderweg, vastgelegd, concept, id, schrijf, wijzig]);

  /** Laat mijn handeling meteen zien en verstuur daarna. Het verzoek draagt het kenmerk van de beurt: twee keer aankomen geeft er één. */
  async function verzend(nieuwe: Onderweg) {
    const herhaald = onzeker;
    flushSync(() => {
      zetOnzeker(false);
      schrijf(id, c => ({ ...c, onderweg: nieuwe }));
      meld("");
      sluitControle(true);
      zetToonInvoer(false);
      zetBalkOpen(false);
      zetSchrijft(false);
      zetGroot(false);
      zetGeklapt({});
    });
    naarBoven();
    try {
      neemOver(await vraag<Gesprek>(nieuwe.url, nieuwe.bericht ?? {}));
    } catch (f) {
      // Een weigering is een antwoord van AIMM zelf. Kan AIMM een herhaald verzoek nu niet opstellen, dan zegt dat niets over het eerste.
      const geweigerd = f instanceof Weigering && (f.status < 500 || f.status === 503 && !herhaald);
      if (leeft.current) await controleerOntvangst(nieuwe, geweigerd ? f.message : undefined);
    }
  }

  /** Ga na of AIMM deze verzending aannam. Staat zij niet in het gesprek, dan bewijst alleen een `weigering` dat zij niet meer komt: AIMM kan de vraag nog
      aan het vastleggen zijn. AIMM verstuurt nooit vanzelf opnieuw. */
  async function controleerOntvangst(verzonden: Onderweg, weigering?: string) {
    zetOnzeker(false);
    for (const wacht of weigering ? [0] : [0, 2000, 4000]) {
      if (wacht) await new Promise(klaar => setTimeout(klaar, wacht));
      if (!leeft.current) return;
      if ((await laad())?.beurten.some(b => b.id === verzonden.id)) return;
    }
    if (!leeft.current) return;
    if (!weigering) return zetOnzeker(true);
    schrijf(id, c => ({ ...c, onderweg: undefined }));
    // Mijn vraag staat weer klaar, met de cursor erin.
    if (!verzonden.van) requestAnimationFrame(() => { if (leeft.current) opent.current(); });
    meld(weigering);
    probeer(n => n + 1);
  }
  useEffect(() => {
    if (!onzeker) return;
    const timer = setInterval(laad, 5000);
    return () => clearInterval(timer);
  }, [onzeker, laad]);

  function verstuur() {
    if (!mag) return;
    modelkeuze.leg();
    verzend({ id: concept.id, op: Date.now(), url: `${bron}/gesprekken/${id}/beurten${query}`, bericht: body! });
  }

  async function stop(beurt: string) {
    meld("");
    verloop.current!.focus({ preventScroll: true }); // de knop verdwijnt
    try {
      neemOver(await vraag<Gesprek>(`/api/v1/gesprekken/${id}/beurten/${beurt}/stop`, {}));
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
  const teksten = new Map(rondes.map(b => [b.id, b.tegenvraag?.vraag])), nummers = new Map(rondes.map(b => [b.id, b.nummer]));
  const bewijsbeurt = gesprek?.beurten.find(b => b.id === bewijs?.beurt);
  const nummer = rondes.length;
  const suggesties = vervolg.length > 0 && !verrijking.lijst && <section className={styles.doorvragen} aria-label="Vraag door">
    <h3>Vraag door</h3>
    {vervolg.map(v => <button key={v.vraag} type="button" onClick={() => kiesVraag(v)}>
      <span><span>{v.vraag}</span>{(v.reden || v.rol && v.rol !== rol) && <small>{v.rol && v.rol !== rol && <strong>{v.rol}</strong>}{v.rol && v.rol !== rol && v.reden && " · "}{v.reden}</small>}</span>
      <span aria-hidden="true">+</span></button>)}
  </section>;
  /** Wat de regel van een dicht schrijfvlak zegt: mijn concept, of waartoe zij uitnodigt. Wat ik net verstuurde, staat al in de lijst en is geen concept
      meer; bij een nieuwe poging is wat hier staat wel een ander bericht. */
  const uitnodiging = onderweg && !onderweg.van ? "Stel een vervolgvraag" : concept.inhoud ? <><strong>Concept</strong> · {berichtregel(concept.inhoud)}</> : wachtend ? "Beantwoord de vraag van de specialist"
    : nieuw ? "Stel je eerste vraag" : vervolg.length ? `Stel een vraag, of kies uit ${vervolg.length === 1 ? "1 suggestie" : `${vervolg.length} suggesties`}` : "Stel een vraag";
  const bericht = rondes.at(-1);
  const schrijfblok = <div key="schrijf" ref={schrijfdeel} className={styles.schrijfdeel} data-groot={schrijft && groot ? "" : undefined} data-ruim={ruim ? "" : undefined}>
      {/* Wat het versturen tegenhoudt, staat er ook als het schrijfvlak dicht is. */}
      {weigering?.stand === stand && <Melding soort="fout" kop={basis ? "Overstappen kan nog niet." : "Versturen kan nog niet."}
        knop={weigering.verouderd && <button type="button" onClick={herlees}>Scherm bijwerken</button>}>{weigering.reden}</Melding>}
      {(pakketfout || volgtVast && eigen?.fout) && <Melding soort="fout" kop="De cijfers van dit gesprek zijn niet te lezen."
        knop={<button type="button" onClick={() => stapOver()}>Overstappen</button>}>{pakketfout || eigen?.fout}</Melding>}
      {vervallen && <div className={styles.regel} role="alert">
        <p><strong>{cijfernaam(vervallen)}</strong> hoort niet bij de cijfers en periode van je volgende bericht. Kies het opnieuw of verwijder het.</p>
        <button type="button" onClick={() => verrijking.kiesOpnieuw(vervallen)}>Kies opnieuw</button>
        <button type="button" onClick={() => verrijking.verwijder(vervallen)}>Verwijder</button></div>}
      {!gesprek?.sessie_verloren && <>
        {andereDienst && !onderweg && <div className={styles.dienstwissel} role="status">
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
        {(schrijft || modelkeuze.weg || modelkeuze.fout) && <Modelmelding keuze={modelkeuze}/>}
        {verrijking.selectie}
        {!schrijft && <button ref={schrijfregel} type="button" className={styles.schrijfregel} aria-keyshortcuts="Alt+R" disabled={!!onderweg} onClick={() => open()}><span>{uitnodiging}</span><kbd>Alt + R</kbd></button>}
        {/* Dicht blijft de editor bestaan, zodat mijn concept en de plek van de cursor blijven staan. */}
        <div hidden={!schrijft}>
          {geweigerd ? <Melding soort="info" kop={`${opsomming.format(geweigerd.kaarten.map(k => k.naam))} ${geweigerd.kaarten.length > 1 ? "zijn" : "is"} niet toegevoegd.`} knop={<span className={styles.acties}>
            <button type="button" onClick={() => weiger(undefined)}>Blijf bij deze cijfers</button>
            <button type="button" onClick={() => stapOver(geweigerd.kaarten)}>Overstappen en toevoegen</button></span>}>{geweigerd.reden}</Melding>
            : verschil && (verschil.versie || verschil.periode) && <Regel knop="Overstappen" doe={() => stapOver()}>
              {verschil.periode && <>Scherm <strong>{schermperiode} jaar</strong>, gesprek <strong>{periode} jaar</strong>. </>}
              {verschil.versie && `Het scherm toont andere cijfers of waarschuwingen.${verschil.periode ? "" : " De peildata staan hieronder."}`}</Regel>}
          {overgestapt && <Regel knop="Toch de eerdere cijfers" doe={() => pas({ basis: undefined, periode: undefined, nagaan: false })}>
            Je stapt over op de cijfers van het scherm. Eerdere cijfers zijn dan historie.{nagaan && ` ${NAGAAN}`}</Regel>}
          {nagaan && !overgestapt && <Regel knop="Nagekeken" doe={() => pas({ nagaan: false })}>Je bent overgestapt. {NAGAAN}</Regel>}
          <div className={styles.schrijfrij}>
            <div className={styles.schrijfkolom}>
              <Verwijzingsbron value={{ toonCijfer: cijfer => toonBewijs({ cijfer }), toonBeurt, past: verrijking.past }}>
                <Schrijfvlak key={concept.id} begin={concept.inhoud} klaar={zetEditor} typ={verrijking.typ} toets={verrijking.toets} opmaak={groot || ruim}
                  label={wachtend ? "Je antwoord op de tegenvraag" : "Je vraag"} wijzig={inhoud => pas({ inhoud })} verstuur={verstuur} terug={sluitEerste}
                  boven={<span className={styles.schrijfknoppen}>
                    <button type="button" aria-pressed={groot} aria-keyshortcuts="Alt+F" aria-label="Groot schrijfvlak (Alt+F)" title="Groot schrijfvlak (Alt+F)" onClick={() => open(!groot)}>{groot ? "⤡" : "⤢"}</button>
                    <button type="button" aria-label="Terug naar lezen (Esc)" title="Terug naar lezen (Esc)" onClick={sluitSchrijfvlak}>×</button></span>}
                  onder={<>{verrijking.knoppen}
                    <button type="button" className="btn-primary" disabled={!mag} title="Ctrl/⌘ + Enter" onClick={verstuur}>Verstuur</button></>}/>
              </Verwijzingsbron>
              <p className={styles.wachtOp} role="status">{wachtOp}</p>
              {kaarten.length > 3 ? <details key={String(nieuw)} open={nieuw} className={styles.kaartenvak}>
                <summary>{leidend!.naam} en {kaarten.length - 1} andere kaarten</summary>{kaartenlijst}</details> : kaarten.length > 0 && kaartenlijst}
              {basis && metVerslagtekst(kaarten) && <Regel knop="Bekijk" doe={() => toonBewijs({ kaart: VERSLAGPLEK })}>
                <strong>Verslagtekst die meegaat:</strong> {verslag?.passages.length ? `${meegaand(verslag)}.` : "geen. Bekijk waarom."}</Regel>}
              {basis && <div className={styles.regel}>
                <details>
                  <summary>{overgestapt && "Vanaf je volgende bericht: "}{basis.inhoud.aandeel.ticker} · {basis.inhoud.aandeel.beursnaam ?? basis.inhoud.aandeel.beurs} · {
                    gelezen?.periode ?? "cijfers niet te lezen"}</summary>
                  <p>{noteringstekst(basis.inhoud.aandeel)}{gelezen && ` · ${gelezen.peildata}`}</p>
                  {verschil && verschil.versie && <p>Op het scherm: {Object.values(bestek(scherm.inhoud, schermperiode)).join(" · ")}</p>}
                </details>
              </div>}
              <button type="button" className={styles.verwijzing} aria-expanded={toonInvoer} onClick={() => zetToonInvoer(!toonInvoer)}>Wat stuur ik mee?</button>
              {toonInvoer && <Voorvertoning url={`${bron}/gesprekken/${id}/opdracht${query}`} body={body} pakket={pakket}
                vraag={concept.inhoud ? <Bericht inhoud={concept.inhoud}/> : "nog leeg"} feiten={[["Rol", rolgegevens ? `${rolgegevens.naam}, kijkt naar ${rolgegevens.focus.join(" · ")}` : "nog niet gekozen"],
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
            </div>
            {(verrijking.lijst || suggesties) && <div className={styles.zijkolom}>{verrijking.lijst}{suggesties}</div>}
          </div>
        </div>
      </>}
  </div>;
  const actiefvlak = <div key="boven" ref={zetBoven} role="group" aria-label={actief ? "Voortgang" : "Laatste antwoord"} className={styles.boven} hidden={!nummer || schrijfBoven && groot}/>;
  return <>
    <div ref={balk} className={styles.balk}>
      <Statusbalk keuze={modelkeuze} kiesDienst={onderweg ? undefined : kiesDienst} nieuw={andereDienst || !gesprek?.beurten.some(b => !loopt(b.status))} open={balkOpen} zetOpen={zetBalkOpen}
        context={andereDienst ? undefined : gesprek?.beurten.findLast(b => !loopt(b.status) && !b.onvolledigGelezen)?.context}
        knop={basis && <button type="button" onClick={() => toon(kaarten.at(-1), periode)}>Toon cijfers</button>}/>
    </div>
    {/* Wat een schermlezer van de overgang hoort; de lopende tijd valt erbuiten. */}
    <p className="visually-hidden" role="status">{!bericht || onzeker ? "" : actief ? `${bericht.rol} werkt aan je vraag.`
      : { klaar: "Het antwoord staat er.", gestopt: "Gestopt.", mislukt: "Er kwam geen volledig antwoord.", onderbroken: "Het antwoord werd onderbroken." }[bericht.status as string]}</p>
    <div className={styles.verloop} ref={verloop} tabIndex={0} role="region" aria-label="Verloop van het gesprek" data-loopt={actief ? "" : undefined}>
      {gesprek?.sessie_verloren && <Melding soort="fout" kop="Dit gesprek kan niet verder." knop={<button type="button" onClick={() => opnieuwBeginnen()}>Nieuw gesprek</button>}>
        De sessie bij {gesprek.dienst} bestaat niet meer. Je kunt alles nog teruglezen.</Melding>}
      {melding && <Melding soort="fout" kop="Niet gelukt.">{melding}</Melding>}
      {onzeker && onderweg && <Melding soort="fout" kop="Het is nog onbekend of je vraag is aangekomen." knop={<span className={styles.acties}>
        <button type="button" onClick={() => { naarBoven(); controleerOntvangst(onderweg); }}>Opnieuw controleren</button>
        <button type="button" onClick={() => verzend(onderweg)}>Opnieuw versturen</button></span>}>
        AIMM blijft dit nagaan en verstuurt haar niet vanzelf opnieuw. Je vraag, rol en kaarten blijven bewaard. Verstuur je haar zelf opnieuw, dan komt zij hooguit één keer in het gesprek.</Melding>}
      {!onderweg && (fout || laadfout) && <Melding soort="fout" kop="Laden mislukt." knop={<button type="button" onClick={() => { laad(); meldLaadfout(""); probeer(n => n + 1); }}>Opnieuw laden</button>}>{fout || laadfout}
        {nummer > 0 && " Je leest de vorige stand."}</Melding>}
      {/* React verplaatst alleen het actieve vlak; de editor houdt bij het einde van een antwoord zijn cursor en selectie. */}
      {schrijfBoven ? [schrijfblok, actiefvlak] : [actiefvlak, schrijfblok]}
      {nummer > 0 && <section aria-label="Vraag en antwoord" hidden={schrijft && groot}>
        <div className={styles.verloopkop}><h3>Vraag en antwoord</h3>{nummer > 1 && <span>nieuwste eerst</span>}
          {rondes.some(isOpen) && <button type="button" className={styles.verwijzing} onClick={klapAlles}>Alles inklappen</button>}</div>
        {ruim && <div className={styles.kolomkop} aria-hidden="true"><span>#</span><span>Vraag</span><span>AI-rol</span><span>Model</span><span>Tijd</span></div>}
        {rondes.map((b, i, alle) => <Fragment key={b.id}>
          <Beurt gesprek={id} beurt={b} ruim={ruim} boven={i === alle.length - 1 ? boven : undefined} meet={meet} ontvangst={b.id !== onderweg?.id ? undefined : onzeker ? "onbekend" : "wacht"}
            begin={b.id === onderweg?.id ? onderweg.op : b.begin && b.id === concept.begonnen?.id ? concept.begonnen.op : b.begin}
            keuze={{ plek: controle?.beurt === b.id ? controle.plek : undefined, naast, scherm, kies: (...keuze) => controleer(b.id, ...keuze), sluit: sluitControle, meld: meldControle }} geopend={geopendePaginas(alle.slice(0, i + 1))}
            dienst={gesprek?.dienst ?? dienst ?? ""} verbonden={verbonden}
            tegenvraag={b.antwoord_op ? teksten.get(b.antwoord_op) : undefined} pogingVan={b.poging_van ? nummers.get(b.poging_van) : undefined} open={wachtend === b.id && !onderweg}
            uitgeklapt={isOpen(b)} klap={vanBoven => {
              if (!vanBoven) klapRij(b);
              else if (isOpen(b)) klap(b, false);
              else toonBeurt(b.id);
            }}
            kies={optie => { open(); voegVraagIn(editor.current!, optie); }} toonBeurt={toonBeurt}
            toonCijfers={(kaart, cijfer) => toonBewijs({ beurt: b.id, kaart, cijfer })}
            opnieuw={!onderweg && b === laatste && ["gestopt", "mislukt", "onderbroken"].includes(b.status) && !gesprek!.sessie_verloren
              ? {
                met: `${modelnaam(b.gevraagd_model, gesprek!.dienst)}, denktijd ${b.gevraagde_denktijd ?? duiding.denktijd}`,
                doe: () => { const nieuw = crypto.randomUUID(); verzend({ id: nieuw, op: Date.now(), van: b.id, url: `/api/v1/gesprekken/${id}/beurten/${b.id}/opnieuw?nieuw=${nieuw}` }); },
                neemOver: () => { open(); voegBlokkenIn(editor.current!, b.inhoud.content!); },
              } : undefined}
            stop={() => stop(b.id)}/>
          {b.id !== onderweg?.id && <Overstap alle={gesprek!.beurten} i={i}/>}
        </Fragment>).reverse()}
      </section>}
      {nieuw && !nummer && <p className="muted">AIMM stuurt pas iets naar de specialist als je op Verstuur drukt.</p>}
    </div>
    {bewijs && (bewijsbeurt || basis) && <Bewijs gesprek={id} beurt={bewijsbeurt} concept={bewijsbeurt || !basis ? undefined
      : !bewijs.cijfer || bewijs.cijfer.basis === basis.kenmerk && bewijs.cijfer.periode === periode ? { basis, periode, kaarten }
        : { eerder: `${bron}/gespreksbasis${query}&kenmerk=${bewijs.cijfer.basis}`, periode: bewijs.cijfer.periode, kaarten: [] }}
      kaart={bewijs.kaart} cijfer={bewijs.cijfer} sluit={() => toonBewijs(undefined)}/>}
  </>;
}

/** Een bericht in vaste volgorde van velden: de database zet die anders terug dan de editor haar maakte. */
const vorm = (bericht: unknown) => JSON.stringify(bericht, (_, waarde) => waarde && typeof waarde === "object" && !Array.isArray(waarde)
  ? Object.fromEntries(Object.entries(waarde).sort(([a], [b]) => a < b ? -1 : 1)) : waarde);

const zelfdeCijfers = (a?: Ronde, b?: Ronde) => !!a && !!b && a.basis === b.basis && a.periode === b.periode;
/** De grens boven en onder ronde `i` als de vorige op andere cijfers rust. Elke kant noemt precies de aaneengesloten rondes waarvoor haar periode geldt.
    Zij staat los van de rondes, zodat zij ook zichtbaar is als die dicht zijn. */
function Overstap({ alle, i }: { alle: Ronde[]; i: number }) {
  const ronde = alle[i]!, vorige = alle[i - 1];
  if (!vorige || zelfdeCijfers(ronde, vorige)) return null;
  let begin = i - 1, eind = i;
  while (zelfdeCijfers(alle[begin - 1], vorige)) begin--;
  while (zelfdeCijfers(alle[eind + 1], ronde)) eind++;
  const rondes = (van: Ronde, tot: Ronde) => van === tot ? `ronde ${van.nummer}` : `ronde ${van.nummer}–${tot.nummer}`;
  return <p className={styles.overstap}><span><span aria-hidden="true">↑ </span><strong>{eind === alle.length - 1 ? `Vanaf ronde ${ronde.nummer}` : groot(rondes(ronde, alle[eind]!))}</strong>: {ronde.periode} jaar{
    vorige.basis !== ronde.basis && ", met andere cijfers of waarschuwingen"}.</span>{" "}
    <span><span aria-hidden="true">↓ </span><strong>{groot(rondes(alle[begin]!, vorige))}</strong>: de eerdere cijfers, {vorige.periode} jaar. Die zijn historie.</span></p>;
}

/** Een korte melding met één keuze, die het gesprek zijn ruimte laat. */
function Regel({ children, knop, doe }: { children: ReactNode; knop: string; doe: () => void }) {
  return <div className={styles.regel} role="status"><p>{children}</p><button type="button" onClick={doe}>{knop}</button></div>;
}
