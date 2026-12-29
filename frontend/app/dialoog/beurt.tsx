import { useEffect, useMemo, useRef, useState } from "react";
import { Kopiemelding, useKopie } from "../kopieren";
import { Melding } from "../melding";
import { Antwoord, duid, leesAntwoord, Teken, Zin, type Betekenis, type Omgeving } from "./antwoord";
import { cijfernaam, noemtWaarde, waardetekst, type Cijferverwijzing } from "./cijfers";
import { Bericht, berichtregel } from "./editor";
import type { Beurt as Gegevens } from "./gegevens";
import { antwoordkopie } from "./kopie";
import { uitvoering } from "./modelkeuze";
import { loopt, useVast, type Scherm, type Vast } from "./gegevens";
import { Onderbouwing, Reden, VasteKaart, type Afwijzing, type Controle, type Doel } from "./onderbouwing";
import { Bronnen, isLeeg, type Geopend } from "./raadpleging";
import { afwijkendeWeergave, sleutelVan, type Vindplaats } from "./uitspraak";
import { metVerslagtekst, passageplek, VERSLAGPLEK } from "./verslagtekst";
import { Verwijzingsbron } from "./verwijzingen";
import styles from "./dialoog.module.css";

const STAND = { wacht: "In de wachtrij", bezig: "Bezig", klaar: "", gestopt: "Gestopt", mislukt: "Mislukt", onderbroken: "Onderbroken" } as const;

/** Welk gegeven een verwijzing aanwijst, of waarom dat niet vaststaat. Zij telt pas als de link bij deze beurt hoort, de vastgelegde
    uitkomst het cijfer bevestigt en de tekst eromheen dat cijfer niet tegenspreekt. */
function controleer(vindplaats: Vindplaats, vindplaatsen: Vindplaats[], { verwijzingen }: Gegevens, { gegevens }: Vast): { doel: Doel; reden?: undefined } | { doel?: undefined; reden: string } {
  const cijfer = verwijzingen[vindplaats.sleutel];
  if (!cijfer) return { reden: "geen gegeven uit het pakket van deze vraag" };
  const gegeven = gegevens?.get(cijfer.id);
  if (gegeven && !noemtWaarde(cijfer, waardetekst(gegeven.cijfer))) return { reden: "de vastgelegde uitkomst bevestigt dit gegeven niet" };
  const basis = [...gegevens?.values().map(g => g.cijfer) ?? []];
  const reden = afwijkendeWeergave(vindplaats, cijfer, { vindplaatsen, cijferVan: sleutel => verwijzingen[sleutel],
    begrippen: [...basis, ...Object.values(verwijzingen)].map(c => c.begrip), basis });
  return reden ? { reden } : { doel: { cijfer, gegeven } };
}

/** Het getal of teken dat ik in één antwoord opende. `kies` krijgt de knop waarmee ik dat vroeg; zonder knop koos ik op de kaart. */
export type Keuze = {
  plek?: number; /** De analyse staat naast het gesprek. */ naast: boolean; scherm: Scherm;
  kies: (plek: number, knop?: HTMLElement, uitTekst?: boolean) => void; sluit: (stil?: boolean) => void; meld: (getoond?: Controle | Afwijzing) => void;
};

/** Eén vraag met het antwoord dat erbij hoort, onder een rij die de beurt samenvat. Ingeklapt blijft alles staan, zodat ik eruit kan citeren. */
export function Beurt({ gesprek, beurt: b, keuze, dienst, vorige, geopend, tegenvraag, open, uitgeklapt, klap, kies, toonCijfers, toonBeurt, opnieuw, stop, verbonden }: {
  gesprek: string; beurt: Gegevens; keuze: Keuze; dienst: string; vorige?: Gegevens;
  /** De pagina's die in dit gesprek tot en met deze beurt zijn geopend. */ geopend: Geopend;
  /** De vraag van de specialist waarop dit bericht antwoordt. */ tegenvraag?: string;
  /** Of de tegenvraag van dit antwoord nog openstaat. */ open: boolean;
  uitgeklapt: boolean; /** Ontbreekt zolang de beurt open moet blijven. */ klap?: () => void;
  kies: (optie: string) => void; toonCijfers: (kaart?: string, cijfer?: Cijferverwijzing) => void; toonBeurt: (beurt: string) => void;
  /** Alleen waar een nieuwe poging kan, met het model en de denktijd die zij krijgt. */ opnieuw?: { met: string; doe: () => void; /** Zet de vraag in mijn volgende bericht. */ neemOver: () => void };
  stop: () => void; verbonden: boolean;
}) {
  const actief = loopt(b.status);
  /** De ingang Kwaliteitsoordeel toont zelf geen cijfers. */
  const kaarten = b.kaarten.filter(k => k.id !== "kwaliteit");
  const bron = { toonCijfer: (cijfer: Cijferverwijzing) => toonCijfers(undefined, cijfer), toonBeurt, past: () => true };
  /** Welke lijst onder het antwoord openstaat. */
  const [overzicht, zetOverzicht] = useState<"cijfers" | "twijfels">();
  const overzichtknop = useRef<HTMLButtonElement>(null), twijfelknop = useRef<HTMLButtonElement>(null);
  const { inhoud, vindplaatsen, links, begin, alsMarkdown } = useMemo(() => leesAntwoord(b.antwoord), [b.antwoord]);
  const verwijst = vindplaatsen.length > 0, beantwoord = !actief && !!(b.antwoord || b.tegenvraag);
  const { vast, fout, opnieuw: laadOpnieuw } = useVast(gesprek, b, beantwoord);
  const uitslagen = useMemo(() => new Map(vast && !actief ? vindplaatsen.map(v => [v.plek, controleer(v, vindplaatsen, b, vast)]) : []), [vast, actief, vindplaatsen, b.verwijzingen]);
  /** Elk gegeven eenmaal, in leesvolgorde, met zijn eerste plek. */
  const doelen = useMemo(() => [...new Map([...uitslagen].flatMap(([plek, { doel }]) => doel ? [{ doel, plek }] : []).reverse()
    .map(d => [d.doel.cijfer.id, d])).values()].sort((x, y) => x.plek - y.plek), [uitslagen]);
  const { plek: gekozen, naast, scherm, meld } = keuze;
  const doel = gekozen === undefined ? undefined : uitslagen.get(gekozen)?.doel;
  const controle: Controle | undefined = doel && vast && { nummer: b.nummer, periode: b.periode, vast, doel, doelen: doelen.map(d => d.doel),
    kies: id => keuze.kies(doelen.find(d => d.doel.cijfer.id === id)!.plek), sluit: keuze.sluit, toonAlles: toonCijfers };
  const onvolledig = (b.status === "gestopt" || b.status === "onderbroken" || b.status === "mislukt") && !!b.antwoord;
  const betekenis: Betekenis = { kaarten, geopend, passages: actief ? undefined : b.passages,
    cijfer: plek => { const u = uitslagen.get(plek); return u && (u.doel ? { naam: `${cijfernaam(u.doel.cijfer)}: ${waardetekst(u.doel.cijfer)}` } : { reden: u.reden }); } };
  /** Elke mislukte verwijzing in leesvolgorde. Alleen deze krijgen het teken; zij staan pas vast als de controle niet meer loopt. */
  const twijfels = useMemo(() => beantwoord && (vast || fout || !verwijst) ? links.flatMap(link => {
    const { reden } = duid(link, betekenis);
    return reden ? [{ plek: link.plek!, tekst: link.tekst.trim() || "verwijzing zonder tekst", reden, cijfer: b.verwijzingen[sleutelVan(link.href) ?? ""] }] : [];
  }) : [], [beantwoord, vast, fout, verwijst, links, uitslagen, b]);
  const twijfel = twijfels.find(t => t.plek === gekozen);
  const afwijzing: Afwijzing | undefined = twijfel && { ...twijfel, nummer: b.nummer, periode: b.periode, vast, sluit: keuze.sluit };
  // De analyse hoort bij de pagina; die krijgt alleen een nieuwe keuze, niet elke weergave.
  useEffect(() => { if (gekozen !== undefined) meld(naast ? controle ?? afwijzing : undefined); }, [gekozen, naast, doel, doelen, twijfel, meld]);
  const kopie = useMemo(() => beantwoord ? antwoordkopie({ beurt: b, dienst, tegenvraag, antwoord: alsMarkdown(betekenis), stand: onvolledig ? STAND[b.status] : undefined,
    vast, fout, verwijst, cijfers: doelen.map(d => d.doel.cijfer) }) : undefined, [beantwoord, b, dienst, tegenvraag, alsMarkdown, vast, fout, doelen]);
  const omgeving: Omgeving = {
    ...betekenis, openKaart: toonCijfers, openPassage: nummer => toonCijfers(passageplek(nummer)), gekozen, kies: (plek, knop) => keuze.kies(plek, knop, true),
    twijfel: plek => twijfels.some(t => t.plek === plek),
    blok: naast ? undefined : afwijzing ? <Reden key={gekozen} afwijzing={afwijzing} scherm={scherm}/> : controle && <Onderbouwing key={controle.doel.cijfer.id} controle={controle} scherm={scherm} kaart={controle.doel.gegeven && <Kaartdeel controle={controle}/>}/>,
  };
  const stand = b.stoppen && actief ? "Stopt…" : STAND[b.status];
  const aantal = !beantwoord ? "" : fout || vast?.fout ? "cijfers niet te lezen" : verwijst && !vast ? "getallen controleren…"
    : doelen.length ? `${doelen.length} ${doelen.length === 1 ? "gebruikt cijfer" : "gebruikte cijfers"}` : "geen bevestigde cijfers";
  const rijstand = actief ? "Bezig" : STAND[b.status] || open && "Wacht op jou";
  return <article className={styles.beurt} data-beurt={b.id} tabIndex={-1} aria-label={`Vraag ${b.nummer}`}>
    {vorige && (vorige.basis !== b.basis || vorige.periode !== b.periode) &&
      <p className={styles.overstap}>Vanaf hier geldt een andere basis: {b.periode} jaar{vorige.basis !== b.basis && ", met andere cijfers of waarschuwingen"}. Eerdere cijfers zijn historie.</p>}
    <button type="button" className={styles.rij} aria-expanded={uitgeklapt} aria-disabled={!klap}
      title={klap ? undefined : "Blijft open zolang deze beurt loopt of op jou wacht"} onClick={klap}>
      <span className={styles.rijvraag}>{b.nummer}. {berichtregel(b.inhoud)}</span>
      {!actief && begin.length > 0 && <span className={styles.rijzin}><Zin delen={begin} omgeving={omgeving}/></span>}
      <span className="muted">{b.rol}{aantal && ` · ${aantal}`}{twijfels.length > 0 && ` · ${twijfels.length} niet te controleren`}{rijstand && <> · <b>{rijstand}</b></>}</span>
    </button>
    <div className={styles.inhoud} hidden={!uitgeklapt}>
    {b.poging_van ? <p className="muted">Nieuwe poging op dezelfde vraag</p> : <div className={styles.vraag}>
      <p className={styles.van}><strong>Jij</strong>{tegenvraag && <> · antwoord op “{tegenvraag}”</>}</p>
      <Verwijzingsbron value={bron}><Bericht inhoud={b.inhoud}/></Verwijzingsbron>
      {b.kaarten.length > 0 && <p className="muted">Kaarten: {b.kaarten.map(k => k.naam).join(", ")}</p>}
    </div>}
    <div>
      <p className={styles.van}><strong>{b.rol}</strong> · AI-rol via {dienst} · {uitvoering(b, dienst)}</p>
      {b.antwoord && <Antwoord inhoud={inhoud} omgeving={omgeving} citeerbaar={actief ? undefined : b.id}/>}
      <p className={styles.stand} role="status">{stand && <strong>{stand}</strong>}
        {actief && !verbonden ? " · Geen verbinding. We proberen het opnieuw." : b.status === "bezig" && !b.antwoord && !b.stoppen && (isLeeg(b.raadpleging) ? " · De specialist leest de cijfers…" : " · De specialist zoekt en leest op het web…")}
        {onvolledig && " · Dit antwoord is niet volledig."}</p>
      {b.fout && <Melding soort="fout" kop={b.status === "onderbroken" ? "Het antwoord werd onderbroken." : "Er kwam geen volledig antwoord."}>{b.fout}</Melding>}
      {b.tegenvraag && <div className={styles.tegenvraag}>
        <p><strong>{open ? "De specialist wacht op jou" : "Tegenvraag"}</strong><br/>{b.tegenvraag.vraag}</p>
        {open ? <>
          {b.tegenvraag.opties.length > 0 && <div className={styles.opties}>{b.tegenvraag.opties.map(o =>
            <button key={o} type="button" onClick={() => kies(o)}>{o}</button>)}</div>}
          <p className="muted">{b.tegenvraag.opties.length > 0 ? "Een keuze komt in je bericht. " : ""}Schrijf hieronder je antwoord en verstuur het zelf.</p>
        </> : b.tegenvraag.opties.length > 0 && <p className="muted">Mogelijke antwoorden: {b.tegenvraag.opties.join(" · ")}</p>}
      </div>}
      {b.raadpleging && <Bronnen raadpleging={b.raadpleging} actief={actief}/>}
      <div className={styles.acties}>
        {actief && <button type="button" disabled={b.stoppen} onClick={stop}>Stop</button>}
        {!actief && (doelen.length > 0 ? <button ref={overzichtknop} type="button" aria-expanded={overzicht === "cijfers"} onClick={() => zetOverzicht(overzicht === "cijfers" ? undefined : "cijfers")}>Gebruikte cijfers · {doelen.length}</button>
          : <button type="button" onClick={() => toonCijfers()}>Gebruikte cijfers</button>)}
        {twijfels.length > 0 && <button ref={twijfelknop} type="button" aria-expanded={overzicht === "twijfels"}
          onClick={() => zetOverzicht(overzicht === "twijfels" ? undefined : "twijfels")}>Niet te controleren · {twijfels.length}</button>}
        {kopie && <Kopieerknop tekst={kopie}/>}
        {!actief && metVerslagtekst(b.kaarten) && <button type="button" onClick={() => toonCijfers(VERSLAGPLEK)}>Verslagtekst</button>}
        {opnieuw && <><button type="button" onClick={opnieuw.doe}>Opnieuw proberen</button>
          <button type="button" onClick={opnieuw.neemOver}>Vraag overnemen</button>
          <small className="muted">Opnieuw proberen gaat met {opnieuw.met}. Voor een ander model of een andere denktijd neem je de vraag over.</small></>}
        {b.antwoord && <small className="muted">Een AI-antwoord kan fouten bevatten.{!actief && <> Een onderstreept getal klopt met de cijfers. Een vermelding
          met <Teken/> kon AIMM niet controleren. Getallen zonder streep of teken heeft AIMM niet gecontroleerd, ook niet in een link naar een webpagina (↗) of naar een passage of kaart (›). De uitleg keurt AIMM niet.</>}{!actief && !doelen.length && ` Alleen ${b.kaarten.length ? "de besproken kaarten en het hele pakket zijn" : "het hele pakket is"} te openen, via Gebruikte cijfers.`}</small>}
      </div>
      {beantwoord && !vast && (verwijst || fout) && <p className={styles.klein} role="status">{fout
        ? <>{verwijst ? "De getallen zijn nog niet te controleren." : "De herkomst van dit antwoord is nog niet te lezen."} {fout} <button type="button" className={styles.verwijzing} onClick={laadOpnieuw}>Opnieuw</button></> : "Getallen controleren…"}</p>}
      {overzicht === "twijfels" && twijfels.length > 0 && <div className={styles.overzicht}>
        <ol aria-label={`Niet te controleren bij vraag ${b.nummer}`}>{twijfels.map(({ plek, tekst, reden }) => <li key={plek}>
          <button type="button" className={`${styles.verwijzing} ${styles.onbevestigd}`} title="Toon de reden" aria-pressed={plek === gekozen}
            onClick={() => keuze.kies(plek, twijfelknop.current!)}><span className={styles.twijfel}>{tekst}</span><Teken/></button>: {reden}</li>)}</ol>
      </div>}
      {overzicht === "cijfers" && doelen.length > 0 && <div className={styles.overzicht}>
        <ol aria-label={`Gebruikte cijfers bij vraag ${b.nummer}`}>{doelen.map(({ doel: { cijfer }, plek }) => <li key={cijfer.id}>
          <button type="button" className={styles.verwijzing} aria-pressed={doel?.cijfer.id === cijfer.id}
            onClick={() => keuze.kies(plek, overzichtknop.current!)}>
            {cijfernaam(cijfer)}: {waardetekst(cijfer)}</button></li>)}</ol>
        <p>{kaarten.map(k => <button key={k.id} type="button" className={styles.verwijzing} onClick={() => toonCijfers(k.id)}>Kaart {k.naam}</button>)}
          <button type="button" className={styles.verwijzing} onClick={() => toonCijfers()}>Alle vastgelegde cijfers en modelinvoer</button></p>
      </div>}
    </div>
    </div>
  </article>;
}

/** De uitslag blijft staan tot ik opnieuw kopieer, ook als intussen de herkomst binnenkomt: ik moet de tekst zelf kunnen overnemen. */
function Kopieerknop({ tekst }: { tekst: string }) {
  const { veld, kopieer, uitslag } = useKopie(tekst);
  return <><button type="button" onClick={kopieer}>Kopieer antwoord</button><Kopiemelding uitslag={uitslag}/>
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
