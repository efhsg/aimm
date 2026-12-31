import { Fragment, useEffect, useMemo, useRef, useState, type RefCallback } from "react";
import { createPortal } from "react-dom";
import { Kopiemelding, useKopie } from "../kopieren";
import { Melding } from "../melding";
import { Antwoord, duid, leesAntwoord, Post, Teken, Zin, type Betekenis, type Omgeving } from "./antwoord";
import { boekjaren } from "./basis";
import { cijfernaam, noemtWaarde, waardetekst, type Cijferverwijzing } from "./cijfers";
import { Bericht, berichtregel } from "./editor";
import type { Beurt as Gegevens } from "./gegevens";
import { Jaarreeks, jaarreeks, type Reeks } from "./jaarreeks";
import { antwoordkopie } from "./kopie";
import { uitvoering } from "./modelkeuze";
import { Pijl } from "./statusbalk";
import { loopt, useVast, type Scherm, type Vast } from "./gegevens";
import { Onderbouwing, Reden, VasteKaart, type Afwijzing, type Controle, type Doel } from "./onderbouwing";
import { Bronnen, isLeeg, type Geopend } from "./raadpleging";
import { afwijkendeWeergave, sleutelVan, type Vindplaats } from "./uitspraak";
import { metVerslagtekst, passageplek, VERSLAGPLEK } from "./verslagtekst";
import { Verwijzingsbron } from "./verwijzingen";
import styles from "./dialoog.module.css";

const STAND = { wacht: "In de wachtrij", bezig: "Bezig", klaar: "", gestopt: "Gestopt", mislukt: "Mislukt", onderbroken: "Onderbroken" } as const;

/** Welk gegeven een verwijzing aanwijst, of waarom dat niet vaststaat. Zij telt pas als de link bij deze beurt hoort, de vastgelegde
    uitkomst het cijfer bevestigt en de tekst eromheen getal, eenheid, status en jaar niet tegenspreekt. */
function controleer(vindplaats: Vindplaats, vindplaatsen: Vindplaats[], { verwijzingen }: Gegevens, { gegevens }: Vast): { doel: Doel; reden?: undefined } | { doel?: undefined; reden: string } {
  const cijfer = verwijzingen[vindplaats.sleutel];
  if (!cijfer) return { reden: "geen gegeven uit het pakket van deze vraag" };
  const gegeven = gegevens?.get(cijfer.id);
  if (gegeven && !noemtWaarde(cijfer, waardetekst(gegeven.cijfer))) return { reden: "de vastgelegde uitkomst bevestigt dit gegeven niet" };
  const basis = [...gegevens?.values().map(g => g.cijfer) ?? []];
  const reden = afwijkendeWeergave(vindplaats, cijfer, { vindplaatsen, cijferVan: sleutel => verwijzingen[sleutel], basis });
  return reden ? { reden } : { doel: { cijfer, gegeven } };
}

/** Het getal of teken dat ik in één antwoord opende. `kies` krijgt de knop waarmee ik dat vroeg; zonder knop koos ik op de kaart. */
export type Keuze = {
  plek?: number; /** De analyse staat naast het gesprek. */ naast: boolean; scherm: Scherm;
  kies: (plek: number, knop?: HTMLElement, uitTekst?: boolean) => void; sluit: (stil?: boolean) => void; meld: (getoond?: Controle) => void;
};

/** Het moment van een ronde, zo kort als het kan: vandaag alleen de tijd. */
function kortMoment(moment: string) {
  const dag = (d: Date) => d.toLocaleDateString("nl-NL", { day: "numeric", month: "short", year: d.getFullYear() === new Date().getFullYear() ? undefined : "numeric" });
  const [toen, nu] = [new Date(moment), new Date()];
  return dag(toen) === dag(nu) ? toen.toLocaleTimeString("nl-NL", { hour: "2-digit", minute: "2-digit" }) : dag(toen);
}

const duurtekst = (ms: number) => { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
/** De tijd sinds mijn klik, en na de eindstatus hoelang de beurt duurde. Zonder bekend begin of eind blijft zij weg. */
function Klok({ begin, eind, loopt }: { begin?: number; eind?: number; loopt: boolean }) {
  const [nu, zet] = useState(Date.now);
  useEffect(() => {
    if (!loopt) return;
    const timer = setInterval(() => zet(Date.now()), 250);
    return () => clearInterval(timer);
  }, [loopt]);
  const tot = loopt ? nu : eind;
  return begin === undefined || tot === undefined ? null : <span className={styles.klok} role="timer" title={loopt ? "Tijd sinds versturen" : "Duur van deze beurt"}>{duurtekst(tot - begin)}</span>;
}

/** Of de vraag meer is dan de regel die er boven staat: met opmaak, een citaat of te lang voor een regel die in beeld blijft. */
const isRijk = ({ inhoud }: Gegevens) => inhoud.content?.length !== 1 || inhoud.content[0]!.type !== "paragraph"
  || !!inhoud.content[0]!.content?.some(deel => deel.type !== "text" || deel.marks?.length) || berichtregel(inhoud).length > 90;

/** Eén ronde: mijn vraag met het antwoord dat erbij hoort, onder een rij die haar samenvat en bij een lang antwoord in beeld blijft. Ingeklapt
    blijft alles staan, zodat ik eruit kan citeren. De nieuwste ronde krijgt met `boven` het actieve vlak: daar staan haar voortgang en daarna haar
    antwoord, tot ik haar rij openklap. Het antwoord staat zo altijd op één plek. */
export function Beurt({ gesprek, beurt: b, begin: begonnen, ontvangst, boven, meet, keuze, dienst, ruim, geopend, tegenvraag, pogingVan, open, uitgeklapt, klap, kies, toonCijfers, toonBeurt, opnieuw, stop, verbonden }: {
  gesprek: string; beurt: Gegevens; /** Vanaf wanneer haar klok loopt. */ begin?: number; /** Zolang AIMM deze verzending nog niet aannam. */ ontvangst?: "wacht" | "onbekend";
  boven?: HTMLElement | null; /** Volgt de hoogte van het actieve vlak. */ meet?: RefCallback<HTMLElement>; keuze: Keuze; dienst: string; /** Vergroot is er plaats voor kolommen en voor de jaarreeksen naast het antwoord. */ ruim: boolean;
  /** De pagina's die in dit gesprek tot en met deze beurt zijn geopend. */ geopend: Geopend;
  /** De vraag van de specialist waarop dit bericht antwoordt. */ tegenvraag?: string; /** Het nummer van de eerdere poging. */ pogingVan?: number;
  /** Of de tegenvraag van dit antwoord nog openstaat. */ open: boolean;
  uitgeklapt: boolean; klap: (vanBoven?: boolean) => void;
  kies: (optie: string) => void; toonCijfers: (kaart?: string, cijfer?: Cijferverwijzing) => void; toonBeurt: (beurt: string) => void;
  /** Alleen waar een nieuwe poging kan, met het model en de denktijd die zij krijgt. */ opnieuw?: { met: string; doe: () => void; /** Zet de vraag in mijn volgende bericht. */ neemOver: () => void };
  stop: () => void; verbonden: boolean;
}) {
  const actief = loopt(b.status);
  /** Het bewijs hoort bij het gelezen einde. Tot dan controleer ik niets en keur ik ook niets af. */
  const voorlopig = actief || !!b.onvolledigGelezen;
  /** De ingang Kwaliteitsoordeel toont zelf geen cijfers. */
  const kaarten = b.kaarten.filter(k => k.id !== "kwaliteit");
  const bron = { toonCijfer: (cijfer: Cijferverwijzing) => toonCijfers(undefined, cijfer), toonBeurt, past: () => true };
  const [onderzoek, toonOnderzoek] = useState(false);
  /** Welk deel onder het antwoord openstaat. */
  const [overzicht, zetOverzicht] = useState<"bronnen" | "twijfels">();
  const bronknop = useRef<HTMLButtonElement>(null), twijfelknop = useRef<HTMLButtonElement>(null);
  const wissel = (deel: "bronnen" | "twijfels") => zetOverzicht(overzicht === deel ? undefined : deel);
  const { inhoud, vindplaatsen, links, begin, alsMarkdown } = useMemo(() => leesAntwoord(b.antwoord), [b.antwoord]);
  const verwijst = vindplaatsen.length > 0, beantwoord = !voorlopig && !!(b.antwoord || b.tegenvraag);
  const { vast, fout, opnieuw: laadOpnieuw } = useVast(gesprek, b, beantwoord);
  const uitslagen = useMemo(() => new Map(vast && !voorlopig ? vindplaatsen.map(v => [v.plek, controleer(v, vindplaatsen, b, vast)]) : []), [vast, voorlopig, vindplaatsen, b.verwijzingen]);
  /** Elk gegeven eenmaal, in leesvolgorde, met zijn eerste plek. */
  const doelen = useMemo(() => [...new Map([...uitslagen].flatMap(([plek, { doel }]) => doel ? [{ doel, plek }] : []).reverse()
    .map(d => [d.doel.cijfer.id, d])).values()].sort((x, y) => x.plek - y.plek), [uitslagen]);
  const { plek: gekozen, naast, scherm, meld } = keuze;
  const doel = gekozen === undefined ? undefined : uitslagen.get(gekozen)?.doel;
  const controle: Controle | undefined = doel && vast && { nummer: b.nummer, periode: b.periode, vast, doel, doelen: doelen.map(d => d.doel),
    kies: id => keuze.kies(doelen.find(d => d.doel.cijfer.id === id)!.plek), sluit: keuze.sluit, toonAlles: toonCijfers };
  const onvolledig = (b.status === "gestopt" || b.status === "onderbroken" || b.status === "mislukt") && !!b.antwoord;
  const betekenis: Betekenis = { kaarten, geopend, passages: voorlopig ? undefined : b.passages,
    cijfer: plek => { const u = uitslagen.get(plek); return u && (u.doel ? { naam: cijfernaam(u.doel.cijfer), waarde: waardetekst(u.doel.cijfer) } : { reden: u.reden }); } };
  /** Elke mislukte verwijzing in leesvolgorde. Alleen deze krijgen het teken; zij staan pas vast als de controle niet meer loopt. */
  const twijfels = useMemo(() => beantwoord && (vast || fout || !verwijst) ? links.flatMap(link => {
    const { reden } = duid(link, betekenis);
    return reden ? [{ plek: link.plek!, tekst: link.tekst.trim() || "verwijzing zonder tekst", reden, cijfer: b.verwijzingen[sleutelVan(link.href) ?? ""] }] : [];
  }) : [], [beantwoord, vast, fout, verwijst, links, uitslagen, b]);
  const twijfel = twijfels.find(t => t.plek === gekozen);
  const afwijzing: Afwijzing | undefined = twijfel && { ...twijfel, nummer: b.nummer, periode: b.periode, vast, sluit: keuze.sluit };
  // De analyse hoort bij de pagina; die krijgt alleen een nieuwe keuze, niet elke weergave.
  useEffect(() => { if (gekozen !== undefined) meld(naast ? controle : undefined); }, [gekozen, naast, doel, doelen, twijfel, meld]);
  const kopie = useMemo(() => beantwoord ? antwoordkopie({ beurt: b, dienst, tegenvraag, antwoord: alsMarkdown(betekenis), stand: onvolledig ? STAND[b.status] : undefined,
    vast, fout, verwijst, cijfers: doelen.map(d => d.doel.cijfer) }) : undefined, [beantwoord, b, dienst, tegenvraag, alsMarkdown, vast, fout, doelen]);
  /** De reeksen van dit antwoord, elk eenmaal, met de plaats van hun cijfers. */
  const reeksen = useMemo(() => new Map(doelen.flatMap(({ doel: { gegeven } }): [string, Reeks][] => {
    const reeks = gegeven && vast?.gegevens && jaarreeks(vast.gegevens, gegeven);
    return reeks ? [[reeks.sleutel, reeks]] : [];
  })), [doelen, vast]);
  const reeksVan = (d?: Doel) => d?.gegeven && reeksen.get(`${d.gegeven.kaart}|${d.gegeven.cijfer.begrip}`);
  const omgeving: Omgeving = {
    ...betekenis, openKaart: toonCijfers, openPassage: nummer => toonCijfers(passageplek(nummer)), gekozen, kies: (plek, knop) => keuze.kies(plek, knop, true),
    twijfel: plek => twijfels.some(t => t.plek === plek),
    blok: afwijzing ? <Reden key={gekozen} afwijzing={afwijzing} scherm={scherm}/> : controle && <Onderbouwing key={controle.doel.cijfer.id} controle={controle} scherm={scherm}
      kaart={controle.doel.gegeven && !naast && <Kaartdeel controle={controle}/>}/>,
    reeks: plekken => {
      const bevestigd = plekken.flatMap(plek => uitslagen.get(plek)?.doel ?? []), reeks = reeksVan(bevestigd[0]);
      return reeks && bevestigd.every(d => reeksVan(d) === reeks) ? { reeks, jaren: bevestigd.map(d => d.cijfer.jaar) } : undefined;
    },
  };
  const rijk = isRijk(b);
  const aantal = !beantwoord ? "" : fout || vast?.fout ? "cijfers niet te lezen" : verwijst && !vast ? "getallen controleren…"
    : doelen.length ? `${doelen.length} ${doelen.length === 1 ? "gebruikt cijfer" : "gebruikte cijfers"}` : "geen bevestigde cijfers";
  const rijstand = ontvangst === "onbekend" ? "Ontvangst onbekend" : actief ? "Bezig" : STAND[b.status] || open && "Wacht op jou";
  const ongelezen = b.raadpleging?.ongelezen?.length ?? 0;
  const zoekt = voorlopig && !isLeeg(b.raadpleging), mededeling = actief && !b.antwoord ? b.mededeling : null;
  const verbinding = actief && !ontvangst && !verbonden && "Geen verbinding. We proberen het opnieuw.";
  /** Wat de specialist doet en daarna haar antwoord. */
  const vlak = <div className={styles.inhoud}>
    <div className={styles.tekstkolom}>
      {/* Blijft staan zolang de beurt loopt, zodat een schermlezer elke nieuwe mededeling hoort. */}
      {actief && <p className={styles.mededeling} aria-live="polite">{mededeling}</p>}
      {verbinding && <p className={styles.stand} role="status"><strong>{verbinding}</strong></p>}
      {!actief && STAND[b.status] && <p className={styles.stand}><strong>{STAND[b.status]}</strong>{onvolledig && " · Dit antwoord is niet volledig."}</p>}
      {zoekt && <div className={styles.onderzoek}><button type="button" className={styles.uitklap} aria-expanded={onderzoek} onClick={() => toonOnderzoek(!onderzoek)}>Onderzoek<Pijl/></button>
        {onderzoek && <Bronnen raadpleging={b.raadpleging!} actief={actief}/>}</div>}
      {b.antwoord && <Antwoord inhoud={inhoud} omgeving={omgeving} citeerbaar={voorlopig ? undefined : b.id}/>}
      {b.fout && <Melding soort="fout" kop={b.status === "onderbroken" ? "Het antwoord werd onderbroken." : "Er kwam geen volledig antwoord."}>{b.fout}</Melding>}
      {b.tegenvraag && <div className={styles.tegenvraag}>
        <p><strong>{open ? "De specialist wacht op jou" : "Tegenvraag"}</strong><br/>{b.tegenvraag.vraag}</p>
        {open ? <>
          {b.tegenvraag.opties.length > 0 && <div className={styles.opties}>{b.tegenvraag.opties.map(o =>
            <button key={o} type="button" onClick={() => kies(o)}>{o}</button>)}</div>}
          <p className="muted">{b.tegenvraag.opties.length > 0 ? "Een keuze komt in je bericht. " : ""}Verstuur je antwoord zelf.</p>
        </> : b.tegenvraag.opties.length > 0 && <p className="muted">Mogelijke antwoorden: {b.tegenvraag.opties.join(" · ")}</p>}
      </div>}
      {opnieuw && <div className={styles.acties}><button type="button" onClick={opnieuw.doe}>Opnieuw proberen</button>
        <button type="button" onClick={opnieuw.neemOver}>Vraag overnemen</button>
        <small className="muted">Opnieuw proberen gaat met {opnieuw.met}. Voor een ander model of een andere denktijd neem je de vraag over.</small></div>}
      {!actief && voorlopig && <p className={styles.klein} role="status">De controle van dit antwoord wordt nog geladen.</p>}
      {!voorlopig && b.antwoord && <p className={styles.uitleg}>Een AI-antwoord kan fouten bevatten. Een getal met een <span className={styles.voorbeeldgetal}>stippellijn</span> klopt met de cijfers;
        AIMM zet erachter welke post en periode het is, zoals<Post>Omzet 2025</Post>. Of de zin die post goed omschrijft, beoordeel je zelf. Een vermelding met <Teken/> kon AIMM niet
        controleren. Getallen zonder streep of teken heeft AIMM niet gecontroleerd, ook niet in een link naar een webpagina (↗) of naar een passage of kaart (›). De uitleg keurt AIMM niet.</p>}
      {beantwoord && !vast && (verwijst || fout) && <p className={styles.klein} role="status">{fout
        ? <>{verwijst ? "De getallen zijn nog niet te controleren." : "De herkomst van dit antwoord is nog niet te lezen."} {fout} <button type="button" className={styles.verwijzing} onClick={laadOpnieuw}>Opnieuw</button></> : "Getallen controleren…"}</p>}
      {!voorlopig && <div className={styles.bronregel}>
        <button ref={bronknop} type="button" aria-expanded={overzicht === "bronnen"} onClick={() => wissel("bronnen")}>Cijfers en bronnen<Pijl/></button>
        {twijfels.length > 0 && <button ref={twijfelknop} type="button" aria-expanded={overzicht === "twijfels"} onClick={() => wissel("twijfels")}><b>{twijfels.length} niet te controleren</b><Pijl/></button>}
        {ongelezen > 0 && <span>{ongelezen} {ongelezen === 1 ? "pagina" : "pagina's"} niet gelezen</span>}
        {kopie && <Kopieerknop tekst={kopie}/>}
      </div>}
      {overzicht === "twijfels" && twijfels.length > 0 && <div className={styles.overzicht}>
        <ol aria-label={`Niet te controleren bij vraag ${b.nummer}`}>{twijfels.map(({ plek, tekst, reden }) => <li key={plek}>
          <button type="button" className={`${styles.verwijzing} ${styles.onbevestigd}`} title="Toon de reden" aria-pressed={plek === gekozen}
            onClick={() => keuze.kies(plek, twijfelknop.current!)}><span className={styles.twijfel}>{tekst}</span><Teken/></button>: {reden}</li>)}</ol>
      </div>}
      {!voorlopig && overzicht === "bronnen" && <div className={styles.overzicht}>
        <p>{uitvoering(b, dienst)}</p>
        {doelen.length > 0 ? <><h4>Gebruikte cijfers · {doelen.length}</h4><ol aria-label={`Gebruikte cijfers bij vraag ${b.nummer}`}>{doelen.map(({ doel: { cijfer }, plek }) => <li key={cijfer.id}>
          <button type="button" className={styles.verwijzing} aria-pressed={doel?.cijfer.id === cijfer.id}
            onClick={() => keuze.kies(plek, bronknop.current!)}>
            {cijfernaam(cijfer)}: {waardetekst(cijfer)}</button></li>)}</ol></> : <p>Geen bevestigde cijfers in dit antwoord.</p>}
        <p>{kaarten.map(k => <button key={k.id} type="button" className={styles.verwijzing} onClick={() => toonCijfers(k.id)}>Kaart {k.naam}</button>)}
          {metVerslagtekst(b.kaarten) && <button type="button" className={styles.verwijzing} onClick={() => toonCijfers(VERSLAGPLEK)}>Verslagtekst</button>}
          <button type="button" className={styles.verwijzing} onClick={() => toonCijfers()}>Alle vastgelegde cijfers en modelinvoer</button></p>
        {b.raadpleging && <Bronnen raadpleging={b.raadpleging} actief={false}/>}
      </div>}
    </div>
    {ruim && reeksen.size > 0 && <aside className={styles.reekskolom} aria-label={`Cijfers bij ronde ${b.nummer}`}>
      <h3>Cijfers bij ronde {b.nummer}</h3>
      {[...reeksen.values()].map(reeks => <div key={reeks.sleutel} className={styles.reekskaart} data-gekozen={reeksVan(doel) === reeks ? "" : undefined}>
        <Jaarreeks reeks={reeks} gekozen={reeksVan(doel) === reeks ? doel!.cijfer.jaar : undefined}/></div>)}
    </aside>}
  </div>;
  const bovenaan = !!boven && (actief || !uitgeklapt);
  const poging = pogingVan !== undefined && `Nieuwe poging bij vraag ${pogingVan}`;
  return <>
    <article className={styles.beurt} data-beurt={b.id} tabIndex={-1} aria-label={ontvangst ? "Je nieuwe vraag" : `Vraag ${b.nummer}`}>
      {/* De tweede klik van een dubbelklik op Verstuur kan hier terechtkomen. */}
      <button type="button" className={styles.rij} aria-expanded={uitgeklapt} onClick={event => { if (event.detail < 2) klap(); }}>
        <span className={styles.rijnummer}>{ontvangst ? "…" : <>{b.nummer}<span className="visually-hidden">.</span></>}</span>
        <span className={styles.rijtekst}>
          {/* Een vraag met opmaak staat geopend voluit hieronder; dan herhaalt de rij haar niet. */}
          <span className={styles.rijvraag} data-heel={uitgeklapt ? "" : undefined}>{uitgeklapt && rijk ? ontvangst ? "Je nieuwe vraag" : `Vraag ${b.nummer}` : berichtregel(b.inhoud)}</span>
          {!uitgeklapt && !actief && begin.length > 0 && <span className={styles.rijzin}><Zin delen={begin} omgeving={omgeving}/></span>}
          <span className={styles.rijbij}>{[!ruim && b.rol, poging, !uitgeklapt && aantal, twijfels.length > 0 && `${twijfels.length} niet te controleren`, rijstand && <b>{rijstand}</b>]
            .filter(Boolean).map((deel, i) => <Fragment key={i}>{i > 0 && " · "}{deel}</Fragment>)}</span>
        </span>
        {ruim && <><span className={styles.rijrol}>{b.rol}</span><span className={styles.rijmodel}>{b.model ?? b.gevraagd_model ?? dienst}</span></>}
        <span className={styles.rijtijd}>{kortMoment(b.gewijzigd_op)}</span>
        <Pijl/>
      </button>
      <div className={styles.paar} hidden={!uitgeklapt}>
        {rijk && <div className={styles.vraag}><Verwijzingsbron value={bron}><Bericht inhoud={b.inhoud}/></Verwijzingsbron></div>}
        <p className={styles.klein}>{[`AI-rol via ${dienst}`, vast?.basis && boekjaren(vast.basis.inhoud, b.periode) || `${b.periode} jaar`, b.kaarten.length > 0 && `kaarten: ${b.kaarten.map(k => k.naam).join(", ")}`,
          tegenvraag && `antwoord op “${tegenvraag}”`].filter(Boolean).join(" · ")}</p>
        {bovenaan ? actief && <p className={styles.klein}>{ontvangst ? "AIMM heeft je vraag nog niet bevestigd." : "De voortgang staat bovenaan."}</p> : vlak}
      </div>
    </article>
    {boven && createPortal(<>
      <div className={styles.actiefkop} data-loopt={actief ? "" : undefined}>
        <strong>{b.rol}{!ontvangst && ` · ${b.nummer}`}</strong>
        {actief && ontvangst !== "onbekend" && <span className={styles.stippen} aria-hidden="true"><i/><i/><i/></span>}
        {ontvangst !== "onbekend" && <Klok begin={begonnen} eind={b.eind} loopt={actief}/>}
        {actief ? <button type="button" className={styles.stop} disabled={!!ontvangst || b.stoppen} onClick={stop}>{b.stoppen ? "Stopt…" : "Stop"}</button>
          : <button type="button" className={styles.uitklap} aria-expanded={!uitgeklapt} onClick={() => klap(true)}>{uitgeklapt ? "Antwoord hier lezen" : `Bekijk vraag ${b.nummer}`}</button>}
      </div>
      {bovenaan && <div ref={meet} className={styles.actiefvlak} aria-busy={actief} data-leeg={actief && !mededeling && !verbinding && !zoekt && !b.antwoord ? "" : undefined}>{vlak}</div>}
    </>, boven)}
  </>;
}

/** De uitslag blijft staan tot ik opnieuw kopieer, ook als intussen de herkomst binnenkomt: ik moet de tekst zelf kunnen overnemen. */
function Kopieerknop({ tekst }: { tekst: string }) {
  const { veld, kopieer, uitslag } = useKopie(tekst);
  return <><button type="button" onClick={kopieer}>Kopiëren</button><Kopiemelding uitslag={uitslag}/>
    {uitslag && !uitslag.gelukt && <textarea ref={veld} className={styles.modelinvoer} readOnly value={uitslag.tekst} aria-label="Antwoord als tekst"/>}</>;
}

/** Zonder ruimte ernaast opent de kaart van toen op verzoek onder de onderbouwing. */
function Kaartdeel({ controle }: { controle: Controle }) {
  const [open, zetOpen] = useState(false);
  return <details open={open} onToggle={event => { if (event.target === event.currentTarget) zetOpen(event.currentTarget.open); }}>
    <summary>Kaart bij vraag {controle.nummer}</summary>
    {open && <VasteKaart controle={controle}/>}
  </details>;
}
