import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { pakkettekst, uitBasis, type Basisinhoud } from "../cijferpakket";
import { koerscijfers } from "../koerscijfers";
import { Koersverloop, Prijsberekening, prijscijfers, prijskaarten, type Prijsuitkomst } from "../prijs";
import { historiecijfers } from "../prijshistorie";
import { Slotkoersbron } from "../prijstabel";
import { uitkeringscijfers } from "../uitkering";
import { vereistegroeicijfers } from "../vereistegroei";
import { winstovercijfers } from "../winstover";
import { overPeriode, verdienkrachtkaarten } from "../verdienkracht";
import { groeicijfers } from "../verdienkracht/groei";
import { herinvesteringscijfers } from "../verdienkracht/herinvestering";
import { jaarcijferlijst } from "../verdienkracht/jaarkaart";
import { kerncijferlijst } from "../verdienkracht/kerncijfers";
import { KLANTKAART } from "../verdienkracht/klant";
import { margekaart } from "../verdienkracht/rapport";
import { rendementcijfers } from "../verdienkracht/rendement";
import { aandeelcijferlijst } from "../verdienkracht/kapitaalallocatie";
import { weerbaarheidscijfers } from "../verdienkracht/weerbaarheid";
import { winstbruglijst } from "../verdienkracht/winstbrug";
import { brugcijfers } from "../verdienkracht/kasbrug";
import type { Uitkomst } from "../verdienkracht/model";
import { kascijfers } from "../verdienkracht/winstkwaliteit";
import { leesHtml } from "../tekstvorm";
import { achterstand } from "../verslagmelding";
import type { Uit } from "../cijferkenmerk";
import { KAARTEN, type Kaart } from "./kaarten";

/** Eén cijfer zoals zijn kaart het toont: waarde, eenheid en status in de woorden van de kaart. `toelichting` zegt hoe het volgens de
    vastgelegde herkomst tot stand kwam en welk voorbehoud geldt. */
export type Cijfer = { id: string; kaart: string; begrip: string; jaar: string; tekst: string; toelichting: string[];
  /** Volgens de uitkomst. Ontbreekt bij een cijfer uit een beurt van vóór dit veld; dan zegt alleen de tekst het. */ geschat?: boolean;
  /** Elk bedrag als er meer onder deze naam staan, zoals op twee jaarwinsten. Zonder dit veld begint de tekst met de enige waarde. */ waarden?: string[] };
/** Een cijfer dat zijn kaart uit de uitkomst leest. `uit`: de cijfers waaruit het volgt. `vooraan`: waarom het openblijft, vóór die cijfers. */
export type Lijstcijfer = Cijfer & { uit?: Uit; vooraan?: string[] };
/** Wat een bericht van een cijfer bewaart: wat ik koos en bij welke vastgelegde cijfers en periode het hoort. */
export type Cijferverwijzing = Omit<Cijfer, "toelichting" | "geschat" | "waarden"> & { basis: string; periode: number };

/** De kaarten bij vastgelegde cijfers. De grafiek van de koers vraagt om een eigen periode. */
export function vasteKaarten(inhoud: Basisinhoud, gespreksperiode: number, koers: (a: Prijsuitkomst) => ReactNode): [Kaart, ReactNode][] {
  const { aandeel, cijfers, prijs, periode } = uitBasis(inhoud, gespreksperiode);
  const a = prijs.passend?.analyse;
  return [
    ...(cijfers.volledig ? verdienkrachtkaarten({ analyse: overPeriode(cijfers.volledig, periode), periode }) : []),
    ...(a ? [["koers", <><Slotkoersbron a={a}/>{koers(a)}</>] as [Kaart, ReactNode],
      ...prijskaarten({ a, naam: aandeel.naam, achterstand: achterstand(cijfers.volledig?.jaarverslag), verdienkracht: "" })
        .map(([kaart, deel]): [Kaart, ReactNode] => [kaart, kaart === "prijsmaatstaven" ? <>{deel}<Prijsberekening a={a} verdienkracht=""/></> : deel])] : []),
  ];
}

/** Het hele pakket van een gesprek: de tekst en de betekenis van elk cijfer daarin, uit dezelfde vastgelegde uitkomsten. */
export type Gesprekspakket = { pakket: string; cijfers: Cijfer[] };
export function gesprekspakket(inhoud: Basisinhoud, periode: number): Gesprekspakket {
  const gegevens = vasteGegevens(inhoud, periode);
  const metInvoer = ({ cijfer, uit, vooraan = [] }: Gegeven): Cijfer => {
    const delen = uit.map(metInvoer);
    // Wat voor elk gebruikt cijfer geldt, staat er eenmaal.
    const samen = delen.length > 1 ? delen[0]!.toelichting.filter(regel => delen.every(c => c.toelichting.includes(regel))) : [];
    return { ...cijfer, toelichting: [...new Set([...vooraan, ...delen.flatMap(c => [`Uit ${cijfernaam(c)}: ${c.tekst}`,
      ...c.toelichting.filter(regel => !samen.includes(regel)).map(regel => `${cijfernaam(c)} · ${regel}`)]), ...samen, ...cijfer.toelichting])] };
  };
  return { pakket: pakkettekst(uitBasis(inhoud, periode)), cijfers: [...gegevens.values()].map(metInvoer) };
}

/** Een vastgelegd cijfer op zijn kaart: het element waar het met zijn herkomst staat en de gegevens waaruit het volgt. Een cijfer uit de uitkomst
    geldt ook als de kaart er geen plek voor heeft. */
export type Gegeven = { cijfer: Cijfer; kaart: Kaart; element?: HTMLElement; uit: Gegeven[]; vooraan?: string[] };

/** De kaarten waarvan elke lezer de cijfers uit de uitkomst haalt. De andere worden nog uit hun weergave gelezen. */
const UIT_UITKOMST: Partial<Record<Kaart, (bron: { analyse?: Uitkomst["analyse"]; a?: Prijsuitkomst | null; periode: number }) => Lijstcijfer[]>> = {
  kerncijfers: ({ analyse, periode }) => analyse?.kerncijfers?.perioden[periode] ? kerncijferlijst(analyse.kerncijfers.perioden[periode]) : [],
  groei: ({ analyse, periode }) => analyse ? groeicijfers(analyse, periode) : [],
  herinvestering: ({ analyse, periode }) => analyse ? herinvesteringscijfers(analyse, periode) : [],
  marge: ({ analyse }) => analyse ? jaarcijferlijst(analyse, margekaart(analyse)) : [],
  rendement: ({ analyse }) => analyse?.kapitaal ? rendementcijfers(analyse, analyse.kapitaal) : [],
  klant: ({ analyse }) => analyse ? jaarcijferlijst(analyse, KLANTKAART) : [],
  weerbaarheid: ({ analyse }) => analyse?.weerbaarheid ? weerbaarheidscijfers(analyse.weerbaarheid, analyse.grenzen) : [],
  winstbrug: ({ analyse, periode }) => analyse ? winstbruglijst(analyse, periode) : [],
  aandeelhouder: ({ analyse, periode }) => analyse ? aandeelcijferlijst(analyse, periode) : [],
  kas: ({ analyse, periode }) => analyse ? kascijfers(analyse, periode) : [],
  kasbrug: ({ analyse, periode }) => analyse ? brugcijfers(analyse, periode) : [],
  koers: ({ a }) => a ? koerscijfers(a.verloop) : [],
  prijsmaatstaven: ({ a }) => a ? prijscijfers(a) : [],
  uitkering: ({ a }) => a && "uitkering" in a ? uitkeringscijfers(a.uitkering) : [],
  vereistegroei: ({ a }) => a && "vereiste_groei" in a && a.vereiste_groei ? vereistegroeicijfers(a.vereiste_groei) : [],
  winstover: ({ a }) => a && "winst_over" in a && a.winst_over ? winstovercijfers(a.winst_over) : [],
  prijshistorie: ({ a }) => a && "historie" in a ? historiecijfers(a.historie) : [],
};

/** Alle cijfers bij vastgelegde uitkomsten, per id, over alle perioden van de koersgrafiek. */
export function vasteGegevens(inhoud: Basisinhoud, periode: number) {
  const alleKoersen = (a: Prijsuitkomst) => Object.keys(a.verloop.perioden).map(k => <Koersverloop key={k} a={a} periode={[k, () => {}]}/>);
  const { cijfers: { volledig }, prijs, periode: jaren } = uitBasis(inhoud, periode);
  const bron = { analyse: volledig && overPeriode(volledig, jaren), a: prijs.passend?.analyse, periode: jaren };
  const volgtUit = new Map<string, Uit>();
  const gegevens = new Map(vasteKaarten(inhoud, periode, alleKoersen).flatMap(([kaart, deel]) => {
    const delen = [leesHtml(renderToStaticMarkup(deel))];
    const lees = UIT_UITKOMST[kaart];
    if (!lees) return leesCijfers(delen, kaart).map(([cijfer, element]): [string, Gegeven] => [cijfer.id, { cijfer, kaart, element, uit: [] }]);
    // Twee perioden met dezelfde dagen tonen hetzelfde cijfer; de eerste plek telt.
    const plekken = new Map(vindCijfers(delen, kaart).toReversed().map(p => [p.id, p.element]));
    return lees(bron).map(({ uit, vooraan, ...cijfer }): [string, Gegeven] => {
      if (uit) volgtUit.set(cijfer.id, uit);
      return [cijfer.id, { cijfer, kaart, element: plekken.get(cijfer.id), uit: [], vooraan }];
    });
  }));
  for (const gegeven of gegevens.values()) gegeven.uit = (volgtUit.get(gegeven.cijfer.id) ?? JSON.parse(gegeven.element?.dataset.uit ?? "[]") as Uit)
    .flatMap(([kaart, begrip, jaar = ""]) => gegevens.get(sleutel(kaart, begrip, jaar)) ?? []);
  return gegevens;
}

/** Waar elk cijfer op een getoonde kaart staat, met zijn waarde daar. */
export const vindCijfers = (delen: Iterable<Element>, kaart: Kaart) => [
  ...[...delen].flatMap(deel => [...deel.querySelectorAll<HTMLElement>("[data-cijfer-id]")]).map(element => ({ id: element.dataset.cijferId!, waarde: element.dataset.waarde!, element })),
  ...leesCijfers(delen, kaart).map(([c, element]) => ({ id: c.id, waarde: waardetekst(c), element }))];

/** De cijfers binnen één getoonde kaart, elk met het element waar het staat. Een kaart kan uit meer delen bestaan. */
function leesCijfers(delen: Iterable<Element>, kaart: Kaart) {
  const gezien = new Map<string, string[]>();
  return [...delen].flatMap(deel => [...deel.querySelectorAll<HTMLElement>("[data-cijfer]")]).flatMap((element): [Cijfer, HTMLElement][] => {
    const cijfer = lees(element, KAARTEN[kaart][1]);
    const id = sleutel(kaart, cijfer.begrip, cijfer.jaar);
    const eerder = gezien.get(id) ?? [];
    if (eerder.includes(cijfer.tekst)) return [];
    gezien.set(id, [...eerder, cijfer.tekst]);
    // Twee bedragen onder één naam blijven twee cijfers.
    return [[{ ...cijfer, id: eerder.length ? `${id}|${eerder.length + 1}` : id }, element]];
  });
}

const sleutel = (kaart: Kaart, begrip: string, jaar: number | string) => `${kaart}|${begrip}|${jaar}`;

function lees(element: HTMLElement, kaart: string): Omit<Cijfer, "id"> {
  const { cijfer: begrip = "", jaar = "", tekst: eigen, status, uitleg: berekening, voorbehoud } = element.dataset;
  const herkomst = [...element.querySelectorAll<HTMLElement>("[data-status], [data-eenheid]")][0]?.dataset;
  const kopie = element.cloneNode(true) as HTMLElement;
  // Bij een rij hoort de tweede regel van haar kop, zoals een datum, bij het cijfer.
  const bij = [...kopie.querySelectorAll("th small")].map(s => plat(s)[0]);
  kopie.querySelectorAll("th, details, svg, a, [data-naam], [data-bewijspost]").forEach(deel => deel.remove());
  const [regel = "", ...rest] = eigen ? [eigen] : plat(kopie);
  const [waarde = "", ...delen] = (regel.startsWith(`${begrip} · `) ? regel.slice(begrip.length + 3) : regel).split(" · ");
  const open = /^(—|Ontbreekt|open)?$/.test(waarde);
  // Waarom een cijfer openblijft, staat bij de toelichting.
  const zin = [...open ? ["open"] : [metEenheid(waarde, herkomst?.eenheid), ...delen], ...bij].filter(Boolean).join(" · ");
  const vastgesteld = status ?? herkomst?.status;
  const metStatus = vastgesteld && !(status ? zin.includes(status) : /gerapporteerd|afgeleid|geschat|berekend|open/.test(zin)) ? `${zin} · ${vastgesteld}` : zin;
  // Alleen wat binnen dit cijfer staat telt: het cijfer zelf kan in een lijst of een uitklapdeel van de kaart staan.
  const uitleg = [...element.querySelectorAll("details p")].flatMap(p => {
    // Alleen wat binnen dit cijfer staat telt: het cijfer zelf kan in een lijst of een uitklapdeel van de kaart staan.
    const boven: HTMLElement[] = [];
    for (let e = p as HTMLElement; e !== element; e = e.parentElement!) boven.push(e);
    const [eigen, ...hoger] = boven.filter(e => e.nodeName === "DETAILS");
    if (!eigen || boven.slice(0, boven.indexOf(eigen)).some(e => e.nodeName === "LI") || boven.some(e => e.dataset.bewijspost !== undefined)) return [];
    const blok = boven.find(e => e.dataset.status || e.dataset.eenheid)?.dataset;
    const regel = uitlegregel(p);
    if (blok?.eenheid && regel === `${p.querySelector("strong")?.textContent} · ${blok.eenheid}`) return [];
    if (!hoger.length) return [regel];
    // Van een gebruikt bedrag telt hoe AIMM het vaststelde; een rechtstreeks gemeld bedrag spreekt voor zich.
    return !blok?.status || blok.rechtstreeks !== undefined ? [] : [`${plat(eigen.querySelector("summary")!)[0]} · ${regel}`];
  });
  const geschat = element.dataset.geschat !== undefined;
  return { kaart, begrip, jaar, geschat, tekst: geschat && !metStatus.includes("geschat") ? `${metStatus} · geschat` : metStatus,
    toelichting: [...new Set([...open ? delen : [], ...rest, ...uitleg, berekening ?? "", ...voorbehoud ? voorbehoud.split("\n").map(v => `Voorbehoud · ${v}`) : []])].filter(Boolean) };
}

/** Een regel uit de herkomst; een kop krijgt de posten mee waar hij bij hoort. */
function uitlegregel(p: Element) {
  const regel = plat(p).join("; "), volgende = p.nextElementSibling;
  if (!volgende || p.querySelector("strong")?.textContent !== p.textContent) return regel;
  const posten = volgende.nodeName === "UL" ? [...volgende.children].map(li => li.querySelector("p") ?? li) : [volgende];
  return `${regel}: ${posten.map(post => plat(post).slice(0, 2).join(" · ")).join("; ")}`;
}

/** De tabellen noemen hun eenheid in de kop; een los cijfer draagt haar zelf. */
function metEenheid(waarde: string, eenheid?: string) {
  if (!eenheid || !/\d/.test(waarde) || waarde.includes("%") || waarde.includes("miljoen")) return waarde;
  const [, valuta] = /^miljoenen ?(.*)$/.exec(eenheid) ?? [];
  if (valuta === undefined) return `${waarde} ${eenheid}`;
  return `${waarde.replace(/ [A-Z]{3}$/, "")} miljoen ${/ ([A-Z]{3})$/.exec(waarde)?.[1] ?? valuta}`.trim();
}

/** De tekst van een element. Kleine regels volgen na een punt; wat binnen zo'n regel op een nieuwe regel staat, komt apart. */
function plat(element: Element): string[] {
  const lees = (knoop: Node, klein: boolean): string => {
    if (knoop.nodeType === Node.TEXT_NODE) return knoop.textContent!.replace(/\s+/g, " ");
    // Een grensteken staat klein boven zijn bedrag en hoort daarbij.
    if (knoop.nodeName === "BR") return klein ? "\n" : knoop.previousSibling?.nodeName === "SMALL" ? " " : " · ";
    const nieuw = knoop.nodeName === "SMALL" || knoop.nodeName === "DIV" || knoop.nodeName === "P";
    return [...knoop.childNodes].reduce((tekst, kind) => {
      const deel = lees(kind, klein || nieuw);
      const los = ["SMALL", "DIV", "SPAN"].includes(kind.nodeName) && knoop.nodeName !== "P" && tekst.trim() && deel.trim();
      return tekst + (los ? " · " : "") + deel;
    }, "");
  };
  return lees(element, element.nodeName === "P" || element.nodeName === "SMALL").split("\n")
    .map(r => r.replace(/\s+/g, " ").replace(/( ·)+(?= ·)/g, "").trim()).filter(Boolean);
}

/** Elke waarde zelf, met teken, schaal en eenheid; wat er in de tekst na volgt, is hun status. */
export const waardenVan = ({ tekst, waarden }: Pick<Cijfer, "tekst" | "waarden">) => waarden ?? [tekst.split(" · ")[0]!];
export const waardetekst = (cijfer: Pick<Cijfer, "tekst" | "waarden">) => waardenVan(cijfer).join(" · ");
/** Of een bewaard cijfer deze waarde in haar geheel noemt. Een bericht bewaart alleen de tekst; die begint met de hele waarde. Een uitkomst in
    woorden, zoals “niet zinvol”, heette in een eerder bericht “open”. */
export const noemtWaarde = ({ tekst }: Pick<Cijfer, "tekst">, waarde: string) =>
  [waarde, ...ZONDER_GETAL.has(waarde) ? ["open"] : []].some(w => tekst === w || tekst.startsWith(`${w} · `));
/** Ook de woorden die Prijs door de jaren bij verlies eerder vastlegde. */
const ZONDER_GETAL = new Set(["niet zinvol", "verlies", "geen winst"]);
export const isGeschat = ({ geschat, tekst }: Pick<Cijfer, "geschat" | "tekst">) => geschat ?? /≈|geschat/.test(tekst);

export const cijfernaam = ({ begrip, jaar }: Pick<Cijfer, "begrip" | "jaar">) => [begrip, jaar].filter(Boolean).join(" ");
