import { useMemo, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from "react";
import { bijzin, kaal, keer, metWinst, vakkenIn, winstbedrag, type Dagpunt, type Venster, type Verloop, type Winstvak } from "./koerscijfers";
import { oud } from "./prijshistorie";
import { AlleenScherm } from "./tekstvorm";
import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { dag, groot, klein, perAandeel, percentage, verschil } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

export const geenOordeel = "Deze kaart geeft geen oordeel over de hoogte van de prijs.";

const vakbedrag = ({ telt, gemeld }: Winstvak) => telt.waarde ?? gemeld?.waarde;
const bedragtekst = (v: Winstvak, metValuta = true) => {
  const bedrag = vakbedrag(v);
  return bedrag == null ? "open" : metValuta ? winstbedrag(bedrag, v.telt.eenheid!) : kaal(bedrag);
};
const vakjaar = ({ telt }: Winstvak) => telt.periode!.jaar!;

export function Leeszin({ venster }: { venster: Venster }) {
  const c = venster.cijfers.leeszin;
  return c && <p className={styles.leeszin}>{c.woorden ? <strong>{c.woorden}</strong> : <><strong>{c.begrip}, is open.</strong> {c.reden}</>}</p>;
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
/** De drie grafieken op één tijdas, elk met links haar getallen. */
export function Drieluik({ verloop, venster, punten, twaalf }: { verloop: Verloop; venster: Venster; punten: Dagpunt[]; twaalf: boolean }) {
  const [svg, breed] = useBreedte(720, 240);
  const [actief, wijs] = useState<{ i: number; deel: "koers" | "winst" | "verhouding" }>();
  const { slotkoers_begin: van, slotkoers_eind: tot, koersverandering } = venster.cijfers;
  const [w, valuta, start] = [metWinst(venster), verloop.koers.eenheid!, venster.periode.start];
  const verhoudingen = useMemo(() => new Map(verloop.koers_winst.punten), [verloop]);
  const reeks = useMemo(() => {
    const kw = punten.map(p => verhoudingen.has(p[0]) ? Number(verhoudingen.get(p[0])) : undefined);
    return { tijden: punten.map(p => Date.parse(p[0])), koers: punten.map(p => Number(p[1])), kw };
  }, [punten, verhoudingen]);
  const strook = verloop.jaareinden;
  const band = strook.laagste ? [Number(strook.laagste.waarde), Number(strook.hoogste!.waarde)] as const : undefined;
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
  const vakken = w ? vakkenIn(verloop, venster) : [];
  /** Waar een nieuwe jaarwinst begon te tellen. */
  const nieuw = vakken.filter(v => v.vanaf > start).map(v => ({ v, x: x(Date.parse(v.vanaf)) }));
  // Op een smal scherm staat de laatste koers boven het lijneinde; daar blijft het label weg. Op een breed scherm mag het de rechtermarge in.
  const lijnteksten = lijnlabels(nieuw, links, smal ? breed - rechts - breedte(perAandeel(tot.waarde!, valuta)) : breed);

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
    : verloop.koers_winst.zonder.find(z => z.dagen.includes(punten[i]![0]))?.woorden ?? "open";
  const regels = [`${dag(punten[i]![0])} · ${perAandeel(punten[i]![1], valuta)}`, ...w ? [`${klein(verloop.koers_winst.begrip)} ${kwOpDag()}`] : []];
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

  const grens = (v: Winstvak) => v.vanaf > start ? x(Date.parse(v.vanaf)) : links;
  const kaders = vakken.map((v, n) => {
    const [van, tot, laatste] = [grens(v), vakken[n + 1] ? grens(vakken[n + 1]!) : breed - rechts, n === vakken.length - 1];
    return { v, van, tot, laatste, vorm: vakvorm(v, tot - van, laatste, twaalf && laatste) };
  });
  // Staat een tekst rechtop, dan is de strook zo hoog als die tekst.
  const strookhoogte = Math.max(WINST, ...kaders.map(k => k.vorm?.rechtop ? breedte(k.vorm.regels[0]!) : 0));
  const koershoogte = BOVEN + KOERS + (smal || !w ? ONDER : RUIM);
  const winsthoogte = strookhoogte + 2 * RUIM;
  const kwhoogte = BOVEN + VERHOUDING + ONDER;

  const cel = (inhoud: ReactNode, reden?: string) => <>{inhoud}{reden && w!.leeszin.reden !== reden && <p>{reden}</p>}</>;
  return <div className={styles.drieluik}>
    <div className={styles.getallen}>
      <h3>{verloop.koers.begrip}</h3>
      <Getal w={koersverandering.waarde} groot/>
      <p>{kaal(van.waarde!)} → {perAandeel(tot.waarde!, valuta)}, {koersverandering.basis}</p>
      {bijzin.dividend(venster) && <p>{bijzin.dividend(venster)}</p>}
      <p>{dag(van.peildatum!)} tot {dag(tot.peildatum!)}</p>
      {koersverandering.reden && <p>{koersverandering.reden}</p>}
    </div>
    {kiesbaar ? <div className={`price-chart ${styles.deelgrafiek}`} role="slider" tabIndex={0} aria-label={`${groot(verloop.koers.voluit!)}${w ? ` en ${klein(verloop.koers_winst.begrip)}` : ""} per dag; pijltjes kiezen een dag`}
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
        <h3>{verloop.winst.begrip}</h3>
        {cel(<>{w.winst.woorden ? <p className={styles.deelgetal}>{w.winst.woorden}</p> : <Getal w={w.winst.waarde}/>}
          {bijzin.bedragen(w) && <p>{bijzin.bedragen(w)}, uit het {verloop.winst.herkomst!.bronnen![0]!.naam}{bijzin.omrekening(w)}</p>}
          {w.winst_in_koersvaluta && <p>{bijzin.in_koersvaluta(w)}</p>}</>, w.winst.reden)}
      </div>
      {vakken.length > 0 ? <div className={`price-chart ${styles.deelgrafiek}`} {...aanwijzen("winst")}>
        <svg viewBox={`0 0 ${breed} ${winsthoogte}`} height={winsthoogte} width="100%" role="img" aria-label={`Jaarwinst per aandeel in de grafiek: ${vakken.map(vakzin).join("; ")}`}>
          {kaders.map(({ v, van, tot, laatste, vorm }, n) => <g key={v.vanaf}>
            <rect x={van} y={RUIM} width={Math.max(tot - van, 0)} height={strookhoogte} className={`${styles.winstvak}${v.telt.waarde == null ? ` ${styles.openvak}` : ""}`}
              data-even={(vakken.length - n) % 2 === 0 || undefined}/>
            {vorm && <Vaktekst vorm={vorm} vet={laatste} x={(van + tot) / 2} y={RUIM + strookhoogte / 2}/>}
          </g>)}
        </svg>{lijnen()}{wijzer("winst")}
      </div> : <p className={styles.leeg}>{verloop.winst.reden}</p>}
      <div className={styles.getallen}>
        <h3>{verloop.koers_winst.begrip}</h3>
        {cel(<>{w.koers_winst.woorden ? <p className={styles.deelgetal}>{w.koers_winst.woorden}</p> : <Getal w={w.koers_winst.waarde}/>}
          {bijzin.verhouding(w) && <p>{bijzin.verhouding(w)}</p>}
          {w.koers_winst_eind.betekenis && <p>{w.koers_winst_eind.betekenis}</p>}</>, w.koers_winst.reden)}
        {band ? <p><span className={styles.strookkleur}/>{strook.begrip}: {keer(strook.laagste)} tot {keer(strook.hoogste)}</p>
          : <p>{zonderStrook(verloop)}</p>}
      </div>
      {kwas ? <div className={`price-chart ${styles.deelgrafiek}`} {...aanwijzen("verhouding")}>
        <svg viewBox={`0 0 ${breed} ${kwhoogte}`} height={kwhoogte} width="100%" aria-hidden="true">
          {band && <rect x={links} width={breed - rechts - links} y={yKw(band[1])} height={yKw(band[0]) - yKw(band[1])} className={styles.jaarband}/>}
          {raster(kwas, yKw)}
          {lijn(reeks.kw, yKw, v => percentage(v))}
          {as(kwhoogte)}
        </svg>{lijnen(true)}{wijzer("verhouding")}
      </div> : <p className={styles.leeg}>{venster.zonder_koers_winst}</p>}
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
function lijnlabels(lijnen: { v: Winstvak; x: number }[], links: number, rechts: number) {
  let bezet = links;
  // Twee lijnen vlak bij elkaar over hetzelfde boekjaar delen de dag waarop de winst ging tellen.
  const genoemd = lijnen.filter(({ v, x }, n) => !(lijnen[n + 1] && vakjaar(lijnen[n + 1]!.v) === vakjaar(v) && lijnen[n + 1]!.x - x < AFSTAND));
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

const vakzin = (v: Winstvak) => `${v.telt.begrip} ${vakjaar(v)} ${bedragtekst(v)}${v.telt.waarde == null && v.gemeld ? " gemeld, telt niet" : ""} vanaf ${dag(v.vanaf)}`;

type Vakvorm = { regels: string[]; rechtop?: boolean };
const breedte = (tekst: string) => tekst.length * LETTER + 10;

/** De langste tekst die in een vak van `breed` past: op één regel, anders op twee, anders rechtop. In een vak smaller dan een regel hoog past niets.
    `ster` verwijst naar de regel over de tegel koers / winst. */
function vakvorm(v: Winstvak, breed: number, laatste: boolean, ster: boolean): Vakvorm | undefined {
  const jaar = `${vakjaar(v)}${ster ? "*" : ""}`;
  const bedrag = bedragtekst(v, false);
  const lang = `${v.telt.begrip} ${jaar} · ${bedragtekst(v)}`;
  const vormen = [...laatste ? [[`${lang} · ${oud(v.leeftijd)}`]] : [], [lang], [`${jaar} · ${bedragtekst(v)}`], [jaar, bedrag]];
  const regels = vormen.find(r => r.every(t => breedte(t) <= breed));
  return regels ? { regels } : breed >= 14 ? { regels: [`${jaar} · ${bedrag}`], rechtop: true } : undefined;
}

function Vaktekst({ vorm: { regels, rechtop }, vet, x, y }: { vorm: Vakvorm; vet: boolean; x: number; y: number }) {
  return <text textAnchor="middle" className={`${styles.vaktekst}${vet ? ` ${styles.laatstevak}` : ""}`} transform={rechtop ? `rotate(-90 ${x} ${y})` : undefined}>
    {regels.map((r, n) => <tspan key={r} x={x} y={y + 5 + (n - (regels.length - 1) / 2) * 15}>{r}</tspan>)}</text>;
}

const zonderStrook = ({ jaareinden: { reden } }: Verloop) => reden && `Geen grijze strook. ${reden}`;

/** Wat onder de grafieken staat: hoe oud de winst is, wat niet meetelt en wat de kaart niet zegt. */
export function Toelichting({ venster: { leeftijd, winsttoelichting }, twaalf, vereist }: { venster: Venster; twaalf: boolean; vereist: boolean }) {
  return <div className={styles.toelichting}>
    {leeftijd && <p>{twaalf && <AlleenScherm>* </AlleenScherm>}{leeftijd}{twaalf && <> De tegel <a href="#prijsmaatstaven">Koers / winst</a> toont ook de winst over de laatste twaalf maanden.</>}</p>}
    {winsttoelichting?.map(({ kop, tekst, terzijde }) => <p key={tekst} className={terzijde && "muted"}>{kop && <><strong>{kop}</strong> </>}{tekst}</p>)}
    <p>{geenOordeel}{vereist && <> <a href="#vereistegroei">Welke groei vraagt de koers?</a></>}</p>
  </div>;
}

/** De veranderingen van één periode als tekst, met wat de kaart bij haar bedragen voorbehoudt. */
export function Koerswinsttekst({ verloop, venster }: { verloop: Verloop; venster: Venster }) {
  const w = metWinst(venster);
  if (!w) return null;
  const { jaareinden: strook, winst, koers_winst } = verloop;
  const dezelfde = (reden?: string) => !reden || reden === w.leeszin.reden ? "" : ` (${reden.replace(/\.$/, "")})`;
  const { betekenis } = w.koers_winst_eind;
  const zinloos = [w.koers_winst_begin, w.koers_winst_eind].some(c => c.woorden) ? `${bijzin.verhouding(w)}, verandering ` : "";
  return <>
    <div>{winst.begrip}: {bijzin.winst(w) ?? `open${dezelfde(w.winst.reden)}`}{w.winst_in_koersvaluta && `, ${bijzin.in_koersvaluta(w)}`}</div>
    <div>{koers_winst.begrip}: {w.koers_winst.waarde == null ? `${zinloos}${w.koers_winst.woorden ?? "open"}${dezelfde(w.koers_winst.reden)}` : `${verschil(w.koers_winst.waarde)}, ${bijzin.verhouding(w)}`}
      {betekenis && `; nu ${keer(w.koers_winst_eind)}, ${betekenis} (${keer(strook.laagste)} tot ${keer(strook.hoogste)})`}</div>
    <div>{w.leeszin.woorden ?? `${w.leeszin.begrip}, is open. ${w.leeszin.reden}`}</div>
  </>;
}
