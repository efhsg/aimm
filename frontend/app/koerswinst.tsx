import { Fragment, useMemo, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from "react";
import type { Punt, Venster, Verloop } from "./koersgrafiek";
import { oud, splitsstappen, type Splitsing } from "./prijshistorie";
import { Rij, Winstbron, type Feit } from "./prijstabel";
import { AlleenScherm } from "./tekstvorm";
import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { dag, gemeld, jarenreeks, miljoenen, opsomming, perAandeel, percentage, perTekst, verschil } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Een jaarwinst per aandeel vanaf de dag dat haar verslag bekend was. Zonder `waarde` telt zij niet, om de `reden`; `gemeld` blijft dan zichtbaar. */
type Vak = {
  jaar: number; eind: string; vanaf: string; leeftijd: number;
  /** `bekend`: niet vastgelegd of het de publicatie of de registratie was. `onbekend`: ook de dag niet; `vanaf` is dan het boekjaareinde. */
  bekend_soort: "publicatie" | "register" | "indiening" | "bekend" | "onbekend";
  /** Ontbreekt zonder bedrag. */
  soort?: "winst" | "verlies" | "geen winst";
  /** Hoe `gemeld` is vastgesteld. */ status?: string;
  gemeld?: string; valuta?: string; voortgezet?: boolean; verslag?: number; feit?: Feit;
  /** Op de aandelenbasis van de koerslijn. */
  waarde?: string; splitsingen?: Splitsing[]; reden?: string;
  /** Een ander bedrag over dit jaar in het volgende jaarverslag. `gemeld` blijft tellen. */
  herzien?: { verslag: number; waarde: string; na_splitsing?: boolean };
};
type Strook = { jaareinden: { jaar: number; eind: string; zelf?: string; ervoor?: string; status?: string }[]; laagste?: string; hoogste?: string; reden?: string };
export type Winstverloop = { vakken: Vak[]; verhoudingen: [datum: string, waarde: string][];
  /** De dagen met verlies of geen winst; elke andere dag zonder verhouding is open. */
  niet_zinvol: string[]; strook: Strook; reden?: string };
type Zijde = {
  /** Per bedrag hoe het is vastgesteld. */ status?: Partial<Record<"waarde" | "in_koersvaluta" | "koers_winst", string>>;
  datum: string; jaar?: number; gemeld?: string; waarde?: string; valuta?: string; reden?: string;
  /** De winst is omgerekend voor deze splitsingen en dus niet het gemelde bedrag. */
  berekend?: boolean; splitsingen?: Splitsing[];
  /** `geen_wisselkoers`: waarom de winst niet in de koersvaluta staat. `zonder`: waarom koers / winst ontbreekt. */
  wisselkoers?: string; geen_wisselkoers?: string; niet_zinvol?: boolean; in_koersvaluta?: string; koers_winst?: string; zonder?: string;
};
type Open = { reden: string };
/** Van begin naar einde van een periode: beide winsten, de drie veranderingen en waar de koersverandering vandaan kwam. */
export type Winstvenster = {
  begin: Zijde; eind: Zijde; positie: "hoger" | "lager" | "ertussen" | null;
  winst: { status?: string } & ({ waarde: string; woorden?: undefined; reden?: undefined } | { woorden: string; waarde?: undefined; reden?: undefined } | Open);
  /** Alleen als de winst in een andere valuta staat dan de koers. */
  winst_in_koersvaluta?: { waarde: string; status: string };
  koers_winst: { status?: string } & ({ waarde: string; reden?: undefined } | Open);
  leeszin: { tekst: string; reden?: undefined } | Open;
  /** Einde gedeeld door begin, met de winst in koersvaluta. Alleen als koers / winst aan beide kanten vaststaat. */
  factoren?: { status: string; koers: string; winst: string; koers_winst: string };
  zonder_wisselkoers?: { aantal: number; eerste: string; laatste: string; van: string; naar: string[] };
};

export const SAMEN = "waar de koersverandering vandaan kwam";
export const geenOordeel = "Deze kaart geeft geen oordeel over de hoogte van de prijs.";
const keer = (w?: string) => w == null ? "open" : percentage(Number(w));
const verhoudingOp = (z: Zijde) => z.niet_zinvol ? "niet zinvol" : keer(z.koers_winst);
/** Twee decimalen, of meer als een klein bedrag anders als nul in beeld staat, zoals een oude winst na splitsingen. */
const winstbedrag = (w: string, valuta: string) => {
  const grootte = Math.abs(Number(w));
  return perAandeel(w, valuta, grootte > 0 && grootte < 0.005 ? Math.ceil(-Math.log10(grootte)) : 2);
};
const kaal = (w: string) => winstbedrag(w, "").trim();
const AANTAL = ["geen", "één", "twee", "drie", "vier", "vijf"];
const jaareinden = (s: Strook) => `${AANTAL[s.jaareinden.length] ?? s.jaareinden.length} jaareinden`;
const inPeriode = (vakken: Vak[], { begin, eind }: Venster) =>
  vakken.filter((v, i) => v.vanaf <= eind[0] && (vakken[i + 1]?.vanaf ?? "9") > begin[0]);

/** Waar koers / winst nu ligt tegenover de grijze strook. */
export const positietekst = ({ positie }: Winstvenster, s: Strook) => positie && (positie === "ertussen"
  ? `tussen de laagste en de hoogste van de ${jaareinden(s)}` : `${positie} dan aan elk van de ${jaareinden(s)}`);

export const koerswinstTekst = {
  /** De verandering in procenten of in woorden, met beide bedragen. */
  winst: (w: Winstvenster) => w.winst.reden === undefined ? `${w.winst.woorden ?? verschil(w.winst.waarde!)}, ${koerswinstTekst.bedragen(w)}${koerswinstTekst.omrekening(w)}` : undefined,
  bedragen({ begin, eind }: Winstvenster) {
    const [van, tot] = [begin, eind].map(z => z.waarde ?? z.gemeld);
    if (van == null && tot == null) return undefined;
    const een = begin.valuta === eind.valuta;
    return `${van == null ? "open" : een ? kaal(van) : winstbedrag(van, begin.valuta!)} → ${tot == null ? "open" : winstbedrag(tot, eind.valuta!)}`;
  },
  omrekening: ({ begin, eind }: Winstvenster) => begin.berekend || eind.berekend ? ", omgerekend voor een splitsing" : "",
  omgerekend: (w: Winstvenster, valuta: string) => w.winst_in_koersvaluta && `${verschil(w.winst_in_koersvaluta.waarde)} in ${valuta}`,
  verhouding: ({ begin, eind }: Winstvenster) => `${verhoudingOp(begin)} → ${verhoudingOp(eind)}`,
  /** Hoe oud de laatste jaarwinst is op de dag van de laatste koers. */
  leeftijd({ vakken }: Winstverloop, { koers: { datum } }: { koers: { datum?: string } }) {
    const v = vakken.at(-1);
    return v && datum && `Winst ${v.jaar} is ${oud(v.leeftijd)}, gerekend van het einde van het boekjaar tot ${dag(datum)}.`;
  },
};

const bedragtekst = (v: Vak, metValuta = true) => {
  const bedrag = v.waarde ?? v.gemeld;
  return bedrag == null ? "open" : metValuta ? winstbedrag(bedrag, v.valuta!) : kaal(bedrag);
};
const winstnaam = (v: Vak) => v.soort === "verlies" ? "verlies" : "winst";
const BEKEND = { publicatie: "gepubliceerd", register: "in het register sinds die dag; de publicatiedag is onzeker", indiening: "ingediend bij de SEC",
  bekend: "die dag aantoonbaar bekend", onbekend: "het boekjaareinde; de dag van het verslag is niet vastgelegd" };

/** Hoe een bedrag uit ESEF bekend werd. */
const ESEF: Partial<Record<Vak["bekend_soort"], string>> = { register: "de registratie in ESEF op", publicatie: "de publicatie in ESEF op" };

export function Leeszin({ venster: { winst: w } }: { venster: Venster }) {
  return w && <p className={styles.leeszin}>{w.leeszin.reden === undefined ? <strong>{w.leeszin.tekst}</strong>
    : <><strong>Waar de koersverandering vandaan kwam, is open.</strong> {w.leeszin.reden}</>}</p>;
}

/** De richting van het getoonde getal, ook zonder kleur: een dichte driehoek omhoog of een open driehoek omlaag. */
function Richting({ tekst }: { tekst: string }) {
  return /[1-9]/.test(tekst) && <svg className={styles.richting} width={14} height={12} aria-hidden="true">
    {tekst.startsWith("+") ? <path d="M7 1l6 10H1z"/> : <path d="M7 11l5.2-9H1.8z" className={styles.omlaag}/>}</svg>;
}
const Getal = ({ w, groot }: { w?: string | null; groot?: boolean }) => <p className={groot ? styles.hoofdgetal : styles.deelgetal}>
  {w == null ? "Open" : <><Richting tekst={verschil(w)}/>{verschil(w)}</>}</p>;

const [BOVEN, KOERS, WINST, VERHOUDING, ONDER, RUIM] = [24, 150, 34, 130, 24, 14];
const LETTER = 7.2;
/** Zoveel ruimte houdt een label bij een stippellijn tot de volgende lijn of het vorige label, zodat het bij één lijn hoort. */
const AFSTAND = 16;
/** De drie grafieken op één tijdas, elk met links haar getallen. `open`: waarom de koersverandering ontbreekt. */
export function Drieluik({ verloop, venster, punten, valuta, dividend, open, twaalf }: {
  verloop: Verloop; venster: Venster; punten: Punt[]; valuta: string; dividend?: string | false; open?: string; twaalf: boolean;
}) {
  const [svg, breed] = useBreedte(720, 240);
  const [actief, wijs] = useState<{ i: number; deel: "koers" | "winst" | "verhouding" }>();
  const { winst: w } = venster;
  const verhoudingen = useMemo(() => new Map(verloop.winst?.verhoudingen), [verloop]);
  const reeks = useMemo(() => {
    const kw = punten.map(p => verhoudingen.has(p[0]) ? Number(verhoudingen.get(p[0])) : undefined);
    return { tijden: punten.map(p => Date.parse(p[0])), koers: punten.map(p => Number(p[1])), kw };
  }, [punten, verhoudingen]);
  const strook = verloop.winst?.strook;
  const band = strook?.laagste != null ? [Number(strook.laagste), Number(strook.hoogste)] as const : undefined;
  const koersas = useMemo(() => schaal(reeks.koers), [reeks]);
  const kwas = useMemo(() => {
    const bekend = reeks.kw.filter(k => k !== undefined);
    return bekend.length > 0 ? schaal([...bekend, ...band ?? []]) : undefined;
  }, [reeks, strook]);
  const smal = breed < 480;
  const links = Math.max(...[valuta, ...koersas.labels, ...kwas?.labels ?? []].map(l => l.length)) * 8 + 10;
  // Op een smal scherm staat de laatste waarde boven het lijneinde in plaats van ernaast.
  const rechts = smal ? 10 : 88;
  const [eerste, laatste] = [reeks.tijden[0]!, reeks.tijden.at(-1)!];
  const x = (t: number) => links + (t - eerste) / (laatste - eerste) * (breed - links - rechts);
  const vakken = w ? inPeriode(verloop.winst!.vakken, venster) : [];
  /** Waar een nieuwe jaarwinst begon te tellen. */
  const nieuw = vakken.filter(v => v.vanaf > venster.begin[0]).map(v => ({ v, x: x(Date.parse(v.vanaf)) }));
  // Op een smal scherm staat de laatste koers boven het lijneinde; daar blijft het label weg. Op een breed scherm mag het de rechtermarge in.
  const lijnteksten = lijnlabels(nieuw, links, smal ? breed - rechts - breedte(perAandeel(venster.eind[1], valuta)) : breed);

  const kiesbaar = punten.length > 1;
  function zoek({ clientX, currentTarget }: PointerEvent, deel: "koers" | "winst" | "verhouding") {
    const { tijden } = reeks;
    const t = eerste + (clientX - currentTarget.getBoundingClientRect().left - links) / (breed - links - rechts) * (laatste - eerste);
    let [a, b] = [0, tijden.length - 1];
    while (b - a > 1) {
      const m = (a + b) >> 1;
      if (tijden[m]! < t) a = m; else b = m;
    }
    wijs({ i: t - tijden[a]! < tijden[b]! - t ? a : b, deel });
  }
  const aanwijzen = (deel: "koers" | "winst" | "verhouding") => ({
    onPointerMove: (e: PointerEvent) => zoek(e, deel), onPointerDown: (e: PointerEvent) => zoek(e, deel),
    onPointerLeave: (e: PointerEvent) => e.pointerType === "mouse" && wijs(undefined) });
  function toets(e: KeyboardEvent) {
    const sprong = { ArrowLeft: -1, ArrowRight: 1, PageDown: -20, PageUp: 20, Home: -Infinity, End: Infinity }[e.key];
    if (!sprong) return;
    e.preventDefault();
    wijs({ i: Math.min(Math.max((actief?.i ?? punten.length - 1) + sprong, 0), punten.length - 1), deel: "koers" });
  }

  const i = actief?.i ?? punten.length - 1;
  const midden = kiesbaar ? x(reeks.tijden[i]!) : 0;
  const kwOpDag = () => reeks.kw[i] !== undefined ? percentage(reeks.kw[i])
    : verloop.winst!.niet_zinvol.includes(punten[i]![0]) ? "niet zinvol" : "open";
  const regels = [`${dag(punten[i]![0])} · ${perAandeel(punten[i]![1], valuta)}`, ...w ? [`koers / winst ${kwOpDag()}`] : []];
  /** Naast de aangewezen dag, aan de kant met de meeste ruimte. Past de tekst daar niet, dan schuift zij tot de rand van de grafiek; 100% is
   * in `translateX` haar eigen breedte. */
  const wijzer = (deel: string) => actief?.deel === deel && <span className={styles.aanwijzer}
    style={{ transform: `translateX(clamp(0px, ${midden > breed / 2 ? `${midden - 8}px - 100%` : `${midden + 8}px`}, ${breed}px - 100%))` }}>{regels.map(r => <span key={r}>{r}</span>)}</span>;
  /** Wat door elk deel loopt: de dag van een nieuwe jaarwinst en de aangewezen dag. Buiten de svg, zodat de lijn ook een hogere rij vult. */
  const lijnen = (metAs = false) => <>
    {nieuw.map(({ x }) => <i key={x} className={styles.nieuwewinst} style={{ left: x, bottom: metAs ? ONDER : 0 }}/>)}
    {actief && <i className={styles.wijslijn} style={{ left: midden, bottom: metAs ? ONDER : 0 }}/>}</>;
  const as = (hoogte: number) => tijdmerken(eerste, laatste, breed - links - rechts).map(({ t, tekst, anker }) =>
    <text key={t} x={x(t)} y={hoogte - 6} textAnchor={anker} className="price-axis">{tekst}</text>);
  /** Een lijn per dag met een open punt aan het begin en haar laatste of aangewezen waarde. */
  const lijn = (waarden: (number | undefined)[], y: (w: number) => number, label: (w: number) => string) => {
    const [begin, eind] = [waarden.findIndex(v => v !== undefined), waarden.findLastIndex(v => v !== undefined)];
    const eindig = eind === waarden.length - 1;
    const nu = actief ? waarden[i] : eindig ? waarden[eind] : undefined;
    return <>
      <path d={pad(reeks.tijden, waarden, x, y)} className="price-path" strokeLinecap="round"/>
      <circle cx={x(reeks.tijden[begin]!)} cy={y(waarden[begin]!)} r={4} className={styles.beginpunt}/>
      {nu !== undefined && <circle cx={midden} cy={y(nu)} r={4} className="price-dot"/>}
      {eindig && <text x={x(laatste) + (smal ? 6 : 10)} y={y(waarden[eind]!) + (smal ? -10 : 5)} textAnchor={smal ? "end" : "start"} className={styles.eindwaarde}>{label(waarden[eind]!)}</text>}
    </>;
  };
  const raster = ({ labels, onder, stap }: Schaal, y: (w: number) => number) => labels.map((label, n) => <g key={label}>
    <line x1={links} x2={breed - rechts} y1={y(onder + n * stap)} y2={y(onder + n * stap)} className="price-grid"/>
    <text x={links - 8} y={y(onder + n * stap) + 4} textAnchor="end" className="price-axis">{label}</text></g>);
  const yKoers = (v: number) => BOVEN + (koersas.boven - v) / (koersas.boven - koersas.onder || 1) * KOERS;
  const yKw = (v: number) => BOVEN + (kwas!.boven - v) / (kwas!.boven - kwas!.onder || 1) * VERHOUDING;

  const grens = (v: Vak) => v.vanaf > venster.begin[0] ? x(Date.parse(v.vanaf)) : links;
  const kaders = vakken.map((v, n) => {
    const [van, tot, laatste] = [grens(v), vakken[n + 1] ? grens(vakken[n + 1]!) : breed - rechts, n === vakken.length - 1];
    return { v, van, tot, laatste, vorm: vakvorm(v, tot - van, laatste, twaalf && laatste) };
  });
  // Staat een tekst rechtop, dan is de strook zo hoog als die tekst.
  const strookhoogte = Math.max(WINST, ...kaders.map(k => k.vorm?.rechtop ? breedte(k.vorm.regels[0]!) : 0));
  const koershoogte = BOVEN + KOERS + (smal || !w ? ONDER : RUIM);
  const winsthoogte = strookhoogte + 2 * RUIM;
  const kwhoogte = BOVEN + VERHOUDING + ONDER;

  const cel = (inhoud: ReactNode, reden?: string) => <>{inhoud}{reden && w?.leeszin.reden !== reden && <p>{reden}</p>}</>;
  return <div className={styles.drieluik}>
    <div className={styles.getallen}>
      <h3>Koers</h3>
      <Getal w={venster.verandering} groot/>
      <p>{kaal(venster.begin[1])} → {perAandeel(venster.eind[1], valuta)}, zonder dividend</p>
      {dividend && <p>{dividend}</p>}
      <p>{dag(venster.begin[0])} tot {dag(venster.eind[0])}</p>
      {open && <p>{open}</p>}
    </div>
    {kiesbaar ? <div className={`price-chart ${styles.deelgrafiek}`} role="slider" tabIndex={0} aria-label={`Slotkoers${w ? " en koers / winst" : ""} per dag; pijltjes kiezen een dag`}
      aria-valuemin={0} aria-valuemax={punten.length - 1} aria-valuenow={i} aria-valuetext={regels.join(" · ")} {...aanwijzen("koers")} onKeyDown={toets}>
      <svg ref={svg} viewBox={`0 0 ${breed} ${koershoogte}`} height={koershoogte} width="100%" aria-hidden="true">
        {raster(koersas, yKoers)}
        <text x={links - 8} y={12} textAnchor="end" className="price-axis">{valuta}</text>
        {lijnteksten.map(l => <text key={l.x} x={l.x} y={12} textAnchor={l.anker} className="price-axis">{l.tekst}</text>)}
        {lijn(reeks.koers, yKoers, v => perAandeel(v, valuta))}
        {(smal || !w) && as(koershoogte)}
      </svg>{lijnen(smal || !w)}{wijzer("koers")}
    </div> : <div/>}
    {w && <>
      <div className={styles.getallen}>
        <h3>Winst per aandeel</h3>
        {cel(<>{w.winst.reden === undefined && w.winst.woorden !== undefined ? <p className={styles.deelgetal}>{w.winst.woorden}</p>
          : <Getal w={w.winst.reden === undefined ? w.winst.waarde : null}/>}
          {koerswinstTekst.bedragen(w) && <p>{koerswinstTekst.bedragen(w)}, uit het jaarverslag{koerswinstTekst.omrekening(w)}</p>}
          {w.winst_in_koersvaluta && <p>{koerswinstTekst.omgerekend(w, valuta)}</p>}</>, w.winst.reden)}
      </div>
      {vakken.length > 0 ? <div className={`price-chart ${styles.deelgrafiek}`} {...aanwijzen("winst")}>
        <svg viewBox={`0 0 ${breed} ${winsthoogte}`} height={winsthoogte} width="100%" role="img" aria-label={`Jaarwinst per aandeel in de grafiek: ${vakken.map(vakzin).join("; ")}`}>
          {kaders.map(({ v, van, tot, laatste, vorm }, n) => <g key={v.vanaf}>
            <rect x={van} y={RUIM} width={Math.max(tot - van, 0)} height={strookhoogte} className={`${styles.winstvak}${v.waarde == null ? ` ${styles.openvak}` : ""}`}
              data-even={(vakken.length - n) % 2 === 0 || undefined}/>
            {vorm && <Vaktekst vorm={vorm} vet={laatste} x={(van + tot) / 2} y={RUIM + strookhoogte / 2}/>}
          </g>)}
        </svg>{lijnen()}{wijzer("winst")}
      </div> : <p className={styles.leeg}>Geen jaarwinst in deze periode. {verloop.winst!.reden}</p>}
      <div className={styles.getallen}>
        <h3>Koers / winst</h3>
        {cel(<><Getal w={w.koers_winst.reden === undefined ? w.koers_winst.waarde : null}/>
          {(w.begin.koers_winst ?? w.eind.koers_winst) != null && <p>{koerswinstTekst.verhouding(w)}</p>}
          {w.positie && <p>{positietekst(w, strook!)}</p>}</>, w.koers_winst.reden)}
        {band ? <p><span className={styles.strookkleur}/>{jaareinden(strook!)}: {keer(strook!.laagste)} tot {keer(strook!.hoogste)}</p>
          : <p>Geen grijze strook. {strook!.reden}</p>}
      </div>
      {kwas ? <div className={`price-chart ${styles.deelgrafiek}`} {...aanwijzen("verhouding")}>
        <svg viewBox={`0 0 ${breed} ${kwhoogte}`} height={kwhoogte} width="100%" aria-hidden="true">
          {band && <rect x={links} width={breed - rechts - links} y={yKw(band[1])} height={yKw(band[0]) - yKw(band[1])} className={styles.jaarband}/>}
          {raster(kwas, yKw)}
          {lijn(reeks.kw, yKw, v => percentage(v))}
          {as(kwhoogte)}
        </svg>{lijnen(true)}{wijzer("verhouding")}
      </div> : <p className={styles.leeg}>Koers / winst is op geen dag in deze periode te berekenen.</p>}
    </>}
  </div>;
}

type Schaal = { onder: number; boven: number; stap: number; labels: string[] };
/** Ronde waarden rond laagste en hoogste. De as mag hoger dan nul beginnen; de beginwaarde staat bij de schaal. */
function schaal(waarden: number[]): Schaal {
  const [laag, hoog] = waarden.reduce(([l, h], w) => [Math.min(l, w), Math.max(h, w)], [Infinity, -Infinity]);
  const stap = rondeStap((hoog - laag || hoog) / 4);
  const [onder, boven] = [Math.floor(laag / stap) * stap, Math.ceil(hoog / stap) * stap || stap];
  const decimalen = Math.max(0, -Math.floor(Math.log10(stap)));
  return { onder, boven, stap, labels: Array.from({ length: Math.round((boven - onder) / stap) + 1 }, (_, i) => (onder + i * stap)
    .toLocaleString("nl-NL", { minimumFractionDigits: decimalen, maximumFractionDigits: decimalen })) };
}

/** De lijn door elke bekende waarde; een dag zonder waarde onderbreekt haar. Een losse dag blijft als stip zichtbaar. */
const pad = (tijden: number[], waarden: (number | undefined)[], x: (t: number) => number, y: (w: number) => number) =>
  waarden.map((w, i) => w === undefined ? "" : `${waarden[i - 1] === undefined ? "M" : "L"}${x(tijden[i]!).toFixed(1)} ${y(w).toFixed(1)}${
    waarden[i - 1] === undefined ? "h0" : ""}`).join("");

const maandjaar = new Intl.DateTimeFormat("nl-NL", { month: "short", year: "numeric", timeZone: "UTC" });

/** Bij een korte periode het begin van elk kwartaal, anders van elk jaar, zover de tekst past. */
function tijdmerken(eerste: number, laatste: number, breed: number): { t: number; tekst: string; anker: "start" | "middle" | "end" }[] {
  const [van, tot] = [new Date(eerste), new Date(laatste)];
  const kort = laatste - eerste < 550 * 864e5;
  const ruimte = kort ? 72 : 44;
  const merken: number[] = [];
  for (let jaar = van.getUTCFullYear(); jaar <= tot.getUTCFullYear() + 1; jaar++)
    for (const maand of kort ? [0, 3, 6, 9] : [0]) merken.push(Date.UTC(jaar, maand, 1));
  const plek = (t: number) => (t - eerste) / (laatste - eerste) * breed;
  const binnen = merken.filter(t => plek(t) >= 16 && plek(t) <= breed - 16);
  if (binnen.length < 2) return [{ t: eerste, tekst: maandjaar.format(eerste), anker: "start" }, { t: laatste, tekst: maandjaar.format(laatste), anker: "end" }];
  const sla = [1, 2, 4, 5, 10, 20].find(n => plek(binnen[n] ?? Infinity) - plek(binnen[0]!) >= ruimte) ?? 1;
  return binnen.filter((_, i) => i % sla === 0).map(t => ({ t, tekst: kort ? maandjaar.format(t) : String(new Date(t).getUTCFullYear()), anker: "middle" }));
}

const kortedag = new Intl.DateTimeFormat("nl-NL", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });

/** Bij elke stippellijn de dag: rechts van de lijn, en alleen als daar geen plek is links. Past zij niet bij elke lijn, dan staat er niets.
    Het boekjaar staat in het winstvak onder de lijn. */
function lijnlabels(lijnen: { v: Vak; x: number }[], links: number, rechts: number) {
  let bezet = links;
  // Twee lijnen vlak bij elkaar over hetzelfde boekjaar delen de dag waarop de winst ging tellen.
  const genoemd = lijnen.filter(({ v, x }, n) => !(lijnen[n + 1]?.v.jaar === v.jaar && lijnen[n + 1]!.x - x < AFSTAND));
  const labels = genoemd.flatMap(({ v, x }, n) => {
    const tekst = kortedag.format(Date.parse(v.vanaf));
    const lang = tekst.length * LETTER;
    const rechtsvan = x + 5 + lang <= (genoemd[n + 1]?.x ?? rechts) - AFSTAND;
    if (!rechtsvan && (x - 5 > rechts || x - 5 - lang < bezet + AFSTAND)) return [];
    bezet = rechtsvan ? x + 5 + lang : x;
    return [{ tekst, x: x + (rechtsvan ? 5 : -5), anker: rechtsvan ? "start" as const : "end" as const }];
  });
  return labels.length === genoemd.length ? labels : [];
}

const vakzin = (v: Vak) => `${winstnaam(v)} ${v.jaar} ${bedragtekst(v)}${v.waarde == null && v.gemeld != null ? " gemeld, telt niet" : ""} vanaf ${dag(v.vanaf)}`;

type Vakvorm = { regels: string[]; rechtop?: boolean };
const breedte = (tekst: string) => tekst.length * LETTER + 10;

/** De langste tekst die in een vak van `breed` past: op één regel, anders op twee, anders rechtop. In een vak smaller dan een regel hoog past niets.
    `ster` verwijst naar de regel over de tegel koers / winst. */
function vakvorm(v: Vak, breed: number, laatste: boolean, ster: boolean): Vakvorm | undefined {
  const jaar = `${v.jaar}${ster ? "*" : ""}`;
  const bedrag = bedragtekst(v, false);
  const lang = `${winstnaam(v)} ${jaar} · ${bedragtekst(v)}`;
  const vormen = [...laatste ? [[`${lang} · ${oud(v.leeftijd)}`]] : [], [lang], [`${jaar} · ${bedragtekst(v)}`], [jaar, bedrag]];
  const regels = vormen.find(r => r.every(t => breedte(t) <= breed));
  return regels ? { regels } : breed >= 14 ? { regels: [`${jaar} · ${bedrag}`], rechtop: true } : undefined;
}

function Vaktekst({ vorm: { regels, rechtop }, vet, x, y }: { vorm: Vakvorm; vet: boolean; x: number; y: number }) {
  return <text textAnchor="middle" className={`${styles.vaktekst}${vet ? ` ${styles.laatstevak}` : ""}`} transform={rechtop ? `rotate(-90 ${x} ${y})` : undefined}>
    {regels.map((r, n) => <tspan key={r} x={x} y={y + 5 + (n - (regels.length - 1) / 2) * 15}>{r}</tspan>)}</text>;
}

/** Wat onder de grafieken staat: hoe oud de winst is, wat niet meetelt en wat de kaart niet zegt. */
export function Toelichting({ verloop: { winst }, venster, valuta, datum, twaalf, vereist }: {
  verloop: Verloop; venster: Venster; valuta: string; datum: string; twaalf: boolean; vereist: boolean;
}) {
  const slot = <p>{geenOordeel}{vereist && <> <a href="#vereistegroei">Welke groei vraagt de koers?</a></>}</p>;
  if (!winst || !venster.winst) return <div className={styles.toelichting}>{slot}</div>;
  const vakken = inPeriode(winst.vakken, venster);
  const laatste = winst.vakken.at(-1);
  const register = vakken.filter(v => v.bekend_soort === "register");
  const voortgezet = vakken.filter(v => v.voortgezet && v.gemeld != null);
  // Het verslag was al bekend, het bedrag dat telt pas in het volgende vak over hetzelfde boekjaar.
  const opvolger = (v: Vak) => winst.vakken.find(w => w.jaar === v.jaar && w.vanaf > v.vanaf);
  const wachtend = vakken.filter(v => v.reden && opvolger(v));
  const sec = winst.vakken.some(v => ESEF[v.bekend_soort]) ? vakken.filter(v => v.bekend_soort === "indiening" && v.gemeld != null) : [];
  const { zonder_wisselkoers: zonder } = venster.winst;
  return <div className={styles.toelichting}>
    {laatste && <p>{twaalf && <AlleenScherm>* </AlleenScherm>}{koerswinstTekst.leeftijd(winst, { koers: { datum } })}{twaalf && <> De tegel <a href="#prijsmaatstaven">Koers / winst</a> toont ook de winst over de laatste twaalf maanden.</>}</p>}
    {perTekst(vakken.flatMap(v => v.reden && !opvolger(v) ? [[String(v.jaar), v.reden] as [string, string]] : [])).map(([jaren, reden]) =>
      <p key={reden}><strong>Winst {jaren} open.</strong> {reden}</p>)}
    {wachtend.length > 0 && <p><strong>Winst tijdelijk open.</strong> Het jaarverslag was al bekend, het bedrag dat telt nog niet aantoonbaar: {
      wachtend.map(v => `${v.jaar} van ${dag(v.vanaf)} tot ${ESEF[opvolger(v)!.bekend_soort] ?? "de indiening op"} ${dag(opvolger(v)!.vanaf)}`).join(", ")}.</p>}
    {sec.length > 0 && <p>Uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag: {
      sec.map(v => `winst ${v.jaar}, ingediend op ${dag(v.vanaf)}`).join("; ")}. Latere winst komt uit ESEF.</p>}
    {voortgezet.length > 0 && <p>Winst {jarenreeks(voortgezet.map(v => v.jaar))}: alleen uit voortgezette activiteiten.</p>}
    {zonder && <p>{zonder.aantal === 1 ? `Op ${dag(zonder.eerste)}` : `Op ${zonder.aantal} dagen van ${dag(zonder.eerste)} tot en met ${dag(zonder.laatste)}`} ontbreekt
      {" "}de wisselkoers van {zonder.van} naar {opsomming.format(zonder.naar)}. Koers / winst is daar onderbroken.</p>}
    {register.length > 0 && <p className="muted">In het register sinds: {register.map(v => `verslag ${v.verslag ?? v.jaar} op ${dag(v.vanaf)}`).join(", ")}. De publicatiedag is onzeker.</p>}
    {slot}
  </div>;
}

/** De veranderingen van één periode als tekst. */
export function Koerswinsttekst({ verloop, venster: { winst: w }, valuta }: { verloop: Verloop; venster: Venster; valuta: string }) {
  if (!w) return null;
  const { strook } = verloop.winst!;
  const dezelfde = (reden: string) => reden === w.leeszin.reden ? "" : ` (${reden.replace(/\.$/, "")})`;
  return <>
    <div>Winst per aandeel: {w.winst.reden === undefined ? koerswinstTekst.winst(w) : `open${dezelfde(w.winst.reden)}`}
      {w.winst_in_koersvaluta && `, ${koerswinstTekst.omgerekend(w, valuta)}`}</div>
    <div>Koers / winst: {w.koers_winst.reden === undefined ? `${verschil(w.koers_winst.waarde)}, ${koerswinstTekst.verhouding(w)}` : `open${dezelfde(w.koers_winst.reden)}`}
      {w.positie && `; nu ${keer(w.eind.koers_winst)}, ${positietekst(w, strook)} (${keer(strook.laagste)} tot ${keer(strook.hoogste)})`}</div>
    <div>{w.leeszin.reden === undefined ? w.leeszin.tekst : `Waar de koersverandering vandaan kwam, is open. ${w.leeszin.reden}`}</div>
  </>;
}

/** De bedragen achter jaarwinst en koers / winst, met hun omrekening en herkomst. */
export function Koerswinstrijen({ verloop, venster, valuta, tijdvak }: { verloop: Verloop; venster: Venster; valuta: string; tijdvak: string }) {
  const { winst: w } = venster;
  if (!w) return null;
  const { vakken, strook } = verloop.winst!;
  const maal = (v: string) => Number(v).toLocaleString("nl-NL", { minimumFractionDigits: 4, maximumFractionDigits: 4 });
  const zijden = [["begin", w.begin, venster.begin], ["einde", w.eind, venster.eind]] as const;
  return <>
    {inPeriode(vakken, venster).map(v => <Rij key={v.vanaf} tijdvak={tijdvak} status={v.status} naam={`Verwaterde winst per aandeel ${v.jaar}`}
      bij={<>telt vanaf {dag(v.vanaf)}: {BEKEND[v.bekend_soort]}{v.voortgezet && <><br/>voortgezette activiteiten</>}
        {v.herzien && <><br/>het jaarverslag over {v.herzien.verslag} noemt {gemeld(v.herzien.waarde, v.valuta!)}{v.herzien.na_splitsing && ", na een splitsing"}; {gemeld(v.gemeld!, v.valuta!)} telt</>}</>}
      bedrag={v.gemeld != null && gemeld(v.gemeld, v.valuta!)} reden={v.reden}
      stappen={v.splitsingen?.length ? [...splitsstappen(v.splitsingen), `= ${perAandeel(v.waarde!, v.valuta!, 8)} op de aandelenbasis van de koers`] : []}>
      {v.feit && <>{v.verslag !== v.jaar && <p>Vergelijkend cijfer uit het jaarverslag over {v.verslag}.</p>}<Winstbron feit={v.feit}/></>}</Rij>)}
    {zijden.map(([naam, z]) => <Fragment key={naam}>
      <Rij tijdvak={tijdvak} naam={`Winst per aandeel aan het ${naam}`} bij={z.jaar && `winst ${z.jaar} op ${dag(z.datum)}`} status={z.status?.waarde}
        bedrag={z.waarde != null && perAandeel(z.waarde, z.valuta!, 4)} reden={z.waarde == null ? z.zonder : undefined}
        stappen={z.berekend ? [`${gemeld(z.gemeld!, z.valuta!)} volgens het jaarverslag`, ...splitsstappen(z.splitsingen)] : []}/>
      {(z.wisselkoers ?? z.geen_wisselkoers) != null && <Rij tijdvak={tijdvak} naam={`Winst per aandeel aan het ${naam} in ${valuta}`} status={z.status?.in_koersvaluta}
        bedrag={z.in_koersvaluta != null && perAandeel(z.in_koersvaluta, valuta, 4)}
        reden={z.geen_wisselkoers}
        stappen={[z.wisselkoers && `÷ wisselkoers ${miljoenen.format(Number(z.wisselkoers))} ${z.valuta} per ${valuta} op ${dag(z.datum)}`]}/>}
    </Fragment>)}
    <Rij tijdvak={tijdvak} naam="Verandering winst per aandeel" bij="(einde ÷ begin − 1) × 100%" status={w.winst.status}
      bedrag={w.winst.reden === undefined && (w.winst.woorden ?? verschil(w.winst.waarde!, 2))} reden={w.winst.reden}/>
    {w.winst_in_koersvaluta && <Rij tijdvak={tijdvak} naam={`Verandering winst per aandeel in ${valuta}`} status={w.winst_in_koersvaluta.status} bedrag={verschil(w.winst_in_koersvaluta.waarde, 2)}/>}
    {zijden.map(([naam, z, koers]) => <Rij key={naam} tijdvak={tijdvak} naam={`Koers / winst aan het ${naam}`} bij={dag(z.datum)} status={z.status?.koers_winst}
      bedrag={z.koers_winst != null && percentage(Number(z.koers_winst), 2)}
      stappen={[z.koers_winst != null && `${perAandeel(koers[1], valuta, 8)} ÷ ${perAandeel(z.in_koersvaluta!, valuta, 4)}`]}
      reden={z.zonder}/>)}
    <Rij tijdvak={tijdvak} naam="Verandering koers / winst" bij="(einde ÷ begin − 1) × 100%" status={w.koers_winst.status}
      bedrag={w.koers_winst.reden === undefined && verschil(w.koers_winst.waarde, 2)} reden={w.koers_winst.reden}/>
    {w.factoren && <Rij tijdvak={tijdvak} naam="Samen de koersfactor" bij={`winstfactor${w.winst_in_koersvaluta ? ` in ${valuta}` : ""} × factor koers / winst; elke factor is einde ÷ begin`} status={w.factoren.status}
      bedrag={maal(w.factoren.koers)} stappen={[`${maal(w.factoren.winst)} × ${maal(w.factoren.koers_winst)}`]}/>}
    {strook.jaareinden.toReversed().map(j => <Rij key={j.eind} tijdvak={tijdvak} naam={`Koers / winst eind boekjaar ${j.jaar}`} bij={dag(j.eind)} status={j.status}
      bedrag={[j.ervoor != null && `${percentage(Number(j.ervoor), 2)} op winst ${j.jaar - 1}`, j.zelf != null && `${percentage(Number(j.zelf), 2)} op winst ${j.jaar}`].filter(Boolean).join(" · ")}/>)}
  </>;
}
