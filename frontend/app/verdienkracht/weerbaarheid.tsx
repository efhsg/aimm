import { Fragment, type ReactNode } from "react";
import type { Balanspost, Jaar, Rentedekking, Uitkomst, Verplichting, Weerbaarheid, Weerbaarjaar } from "./model";
import { dag, groot, jarenreeks, klein, miljoen, ongeveer, percentage, perTekst, punt } from "./notatie";
import { Herkomst } from "./herkomst";
import { useBreedte } from "./grafieken";
import { Grenzen } from "./bronverantwoording";
import { ontbreekt, Tegel } from "./kerncijfers";
import { Dekkingstaven } from "./minigrafiek";
import { Winstbron, miljoenbedrag } from "../prijstabel";
import { Bespreek } from "../dialoog/kaarten";
import { AlleenScherm, useTekstvorm } from "../tekstvorm";
import { beeld, cijfer, voorbehoudregels, jaargrens, type Jaargrenzen } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";
import eigen from "../weerbaarheid.module.css";

const TEKEN = { minstens: "≥ ", hoogstens: "≤ ", ongeveer: "" } as const;
const WOORD = { minstens: "minstens ", hoogstens: "hoogstens ", ongeveer: "" } as const;
const VERVALT = "wat binnen een jaar vervalt";

/** Hoeveel keer iets gedekt is. Rond 1 komen er decimalen bij tot de afgeronde waarde aan de goede kant van 1 staat. */
function keer(waarde: string, decimalen: number) {
  const w = Number(waarde);
  let d = w >= 100 ? 0 : w >= 10 ? 1 : decimalen;
  while (d < 6 && w !== 1 && Number(w.toFixed(d)) === 1) d++;
  return percentage(w, d);
}

const verhouding = (d: Rentedekking) => keer(d.waarde!, 1);
/** De rentedekking in woorden; niets als zij open is. */
export const dekkingtekst = (d: Rentedekking, onderdeel?: boolean) => d.verlies ? `verlies${onderdeel ? " na rente in de bedrijfslasten" : ""}`
  : d.waarde == null ? undefined : `${ongeveer(d)}${d.grens ? WOORD[d.grens] : ""}${verhouding(d)} keer`;

type Kasdekking = Weerbaarjaar["kasdekking"];
/** Beide grenzen van de kasdekking, zonder oordeel. */
const kasgrenzen = ({ laag, hoog }: Kasdekking) => laag && laag === hoog ? `${keer(laag, 2)} keer`
  : laag && hoog ? `${keer(laag, 2)} tot ${keer(hoog, 2)} keer` : laag ? `minstens ${keer(laag, 2)} keer` : `hoogstens ${keer(hoog!, 2)} keer`;
export const kasdekkingtekst = (k: Kasdekking) => k.oordeel === "niets" ? "er vervalt niets binnen een jaar" : k.oordeel && `${kasgrenzen(k)}, ${k.oordeel}`;

const vast = (v: Verplichting) => v.reden === undefined && v.laag != null && v.laag === v.hoog;
export const verplichtingtekst = (v: Verplichting, bedrag: (w: string) => string) => v.reden !== undefined ? undefined
  : vast(v) ? bedrag(v.laag!) : v.laag && v.hoog ? `${bedrag(v.laag)} tot ${bedrag(v.hoog)}`
  : v.laag ? `minstens ${bedrag(v.laag)}` : v.hoog ? `hoogstens ${bedrag(v.hoog)}` : undefined;

const RENTE = { bruto: "", financieringslasten: "hoogstens ", betaald: "" } as const;
const RENTETEKEN = { bruto: "", financieringslasten: "≤ ", betaald: "" } as const;
type Rente = Partial<Weerbaarjaar["rente"]>;
export const rentegrens = (r: Rente) => r.onbewezen ? "minstens " : ongeveer(r) + (r.soort ? RENTE[r.soort] : "");
const renteteken = (r: Rente) => r.onbewezen ? "≥ " : ongeveer(r) + (r.soort ? RENTETEKEN[r.soort] : "");
const MERK = { vast: "krapste jaar", ondergrens: "laagste ondergrens", bovengrens: "laagste bovengrens", schatting: "laagste schatting", verlies: "verliesjaar" } as const;
const opdragen = (jaren: number[]) => `${jarenreeks(jaren)} ${jaren.length > 1 ? "zijn" : "is"} open`;

/** Hoeveel keer het resultaat de rente dekt en de kas wat binnen een jaar vervalt, over alle beschikbare jaren. */
export function Weerbaarheidskaart({ w, grenzen, grondslag, resultaatnaam }: { grenzen?: Jaargrenzen[]; resultaatnaam: string; w: Weerbaarheid; grondslag?: string | null }) {
  const { jaren } = w;
  const nu = jaren.at(-1)!;
  const alsTekst = useTekstvorm();
  return <div className="card" id="weerbaarheid">
    <div className="card-h"><h2>Kan het bedrijf een klap aan?</h2><Bespreek kaart="weerbaarheid"/></div>
    <div className="card-b">
      <div className="muted">{jarenreeks(jaren.map(j => j.jaar))}, alle beschikbare jaren tot tien; de keuze voor 5 of 10 jaar geldt hier niet
        {nu.valuta && ` · miljoenen ${nu.valuta}`}</div>
      <p className={eigen.antwoord}>{openingszinnen(w)}</p>
      {alsTekst ? <ul>{jaren.map(j => <li key={j.jaar}>{jaarzin(j, w)}</li>)}</ul> : <>
        <Legenda w={w}/>
        <Beeld w={w} resultaatnaam={resultaatnaam}/>
      </>}
      <Grenzen regels={voorbehoudregels({ grenzen }, jaren.map(j => j.jaar), ["resultaat", ...Object.keys(NAAM)])}/>
      <p><strong>Stel.</strong> {groot(steltekst(w, resultaatnaam))}</p>
      <Toelichting w={w} grondslag={grondslag} resultaatnaam={resultaatnaam}/>
    </div>
    <Bedragen w={w} grenzen={grenzen} resultaatnaam={resultaatnaam}/>
  </div>;
}

const openingszinnen = (w: Weerbaarheid) => `${rentezin(w)} ${kaszin(w.jaren.at(-1)!)}`;

/** Waarom de rente een grens of benadering is, en daarmee de dekking. */
const GRENSREDEN = {
  financieringslasten: "het verslag meldt alleen de totale financieringslasten",
  betaald: "op betaalde rente, want het verslag meldt geen brutorente",
  onbewezen: "naast de rente staat in het verslag een eigen last van het bedrijf die ook rente kan zijn",
  onderdeel: "de schuld is per bedrijfsonderdeel gemeld. Een deel van de rente kan daardoor al in de bedrijfslasten zitten",
} as const;
const grensreden = ({ dekking, rente }: Weerbaarjaar) => !dekking.grens ? undefined : rente.onbewezen ? GRENSREDEN.onbewezen
  : rente.soort === "betaald" ? `${ongeveer(rente)}${GRENSREDEN.betaald}` : rente.soort === "financieringslasten" ? GRENSREDEN.financieringslasten : GRENSREDEN.onderdeel;

/** De bovenste rij van deze kaart in één tegel, met beide openingszinnen. Net als de kaart volgt zij de keuze voor 5 of 10 jaar niet. */
export function Rentetegel({ w, resultaatnaam }: { w: Weerbaarheid; resultaatnaam: string }) {
  const nu = w.jaren.at(-1)!;
  const { dekking: d } = nu;
  const verloop = w.jaren.filter(j => j.dekking.verlies || j.dekking.waarde != null).length > 1;
  return <Tegel naam="Resultaat tegenover rente" periode={nu.jaar} link={["#weerbaarheid", "Rente en kas per jaar"]}
    getal={d.verlies ? <span className={styles.ontbreekt}>Verlies</span> : d.waarde == null ? ontbreekt
      : <strong>{ongeveer(d)}{d.grens && WOORD[d.grens] && <small>{WOORD[d.grens]}</small>}{verhouding(d)}×</strong>}
    beeld={verloop && <Dekkingstaven jaren={w.jaren.map(({ jaar, dekking: { waarde, grens, verlies } }) => ({ jaar, waarde: waarde == null ? undefined : Number(waarde),
      verlies, grens: grens === "minstens" || grens === "hoogstens" }))}
      label={`Resultaat gedeeld door rente per jaar. ${w.jaren.map(j => `${j.jaar}: ${dekkingtekst(j.dekking, j.per_onderdeel) ?? "open"}${
        j.dekking.geschat ? ", geschat" : ""}`).join(". ")}.`}/>}
    vergelijking={<>{d.reden && <>{groot(d.reden)}<br/></>}{openingszinnen(w)}</>}
    status={[(d.verlies || d.waarde != null) && nu.resultaat.opbouw && `${resultaatnaam} ${nu.resultaat.opbouw}`, grensreden(nu),
      verloop && `${jarenreeks(w.jaren.map(j => j.jaar))}, alle beschikbare jaren`]}/>;
}

/** Het krapste jaar en nu, met de jaren die in de vergelijking ontbreken. */
function rentezin({ jaren, krapste, zonder }: Weerbaarheid) {
  const nu = jaren.at(-1)!;
  const bekend = zonder.dekking.filter(j => j !== nu.jaar);
  const mits = bekend.length ? `Van de bekende jaren (${opdragen(bekend)})` : "";
  const heden = nu.dekking.waarde != null ? `nu is het resultaat ${dekkingtekst(nu.dekking)} de rente` : "hoeveel keer het resultaat de rente nu dekt, is open";
  if (!krapste) return `${groot(heden)}${nu.dekking.waarde != null ? "; een ander bekend jaar is er niet" : ""}.`;
  if (krapste.soort === "verlies") {
    const eerder = krapste.jaren.filter(j => j !== nu.jaar);
    const deel = jaren.some(j => krapste.jaren.includes(j.jaar) && j.per_onderdeel) ? " na rente in de bedrijfslasten" : "";
    if (nu.dekking.verlies) return `${mits ? `${mits} was er` : "Er was"} in ${jarenreeks(krapste.jaren)} verlies${deel}.`;
    return `${mits ? `${mits} was er` : "Er was"} in ${jarenreeks(eerder)} verlies${deel}; ${heden}.`;
  }
  const jaar = krapste.jaren[0]!;
  const d = jaren.find(j => j.jaar === jaar)!.dekking;
  const merk = krapste.soort === "vast" ? "krapste jaar" : MERK[krapste.soort];
  if (jaar === nu.jaar) return `${mits ? `${mits} is` : "Het resultaat is"} ${mits ? "het resultaat " : ""}nu ${dekkingtekst(d)} de rente: ${krapste.soort === "vast" ? "het" : "de"} ${merk}.`;
  if (krapste.soort === "vast") return `${mits ? `${mits} was het resultaat` : "Het resultaat was"} in het krapste jaar, ${jaar}, ${dekkingtekst(d)} de rente; ${
    nu.dekking.waarde != null ? `nu is dat ${dekkingtekst(nu.dekking)}` : heden}.`;
  return `${mits ? `${mits} heeft ${jaar} de ${merk}` : `De ${merk} is die van ${jaar}`}: het resultaat was ${dekkingtekst(d)} de rente; ${
    nu.dekking.waarde != null ? `nu is dat ${dekkingtekst(nu.dekking)}` : heden}.`;
}

function kaszin({ kasdekking: k, kas }: Weerbaarjaar) {
  if (k.reden != null) return `Of de kas${kas.waarde != null ? ` van ${miljoen(kas.waarde)}` : ""} nu volstaat voor ${VERVALT}, is open.`;
  if (k.oordeel === "niets") return "Nu vervalt er niets binnen een jaar.";
  if (k.oordeel === "onzeker") return `Of de kas nu volstaat voor ${VERVALT}, is onzeker: ${kasgrenzen(k)}.`;
  // Genoeg is precies genoeg of meer. Alleen als beide grenzen gelijk zijn, staat vast dat er niets overblijft.
  const genoeg = k.laag === k.hoog ? "precies genoeg voor" : "minstens genoeg voor";
  return `De kas is nu ${k.oordeel === "tekort" ? "kleiner dan" : k.oordeel === "genoeg" ? genoeg : "groter dan"} ${VERVALT}: ${kasgrenzen(k)}.`;
}

/** Wat de kolom "stel" zegt, of waarom zij ontbreekt. */
export function steltekst({ stel: s, jaren, zonder }: Weerbaarheid, resultaatnaam: string) {
  const nu = jaren.at(-1)!;
  const naam = klein(resultaatnaam);
  const gaten = zonder.resultaat.filter(j => j !== nu.jaar);
  const buiten = gaten.length && zonder.resultaat.length < jaren.length ? ` Het ${naam} over ${jarenreeks(gaten)} is open; dit geldt alleen voor de bekende jaren.` : "";
  if (s.soort === "verlies") return `verlies, zoals in ${jarenreeks(s.jaren)}; een verlies is niet om te rekenen naar nu, dus staat er geen bedrag.${buiten}`;
  if (s.soort === "daling") return `daalt het resultaat van ${nu.jaar} met ${punt(s.percentage)}%, zoals van ${s.van} naar ${s.tot}, dan blijft ${
    miljoen(s.resultaat.waarde)} over, ${dekkingtekst(s.dekking)} de rente van nu; dit is een rekensom en geen verwachting.${buiten}`;
  if (s.soort === "geen_daling") return `het ${naam} daalde in geen van deze jaren; zij laten dus niet zien hoe het bedrijf een tegenvaller opvangt.${buiten}`;
  if (s.soort === "te_kort") return `er is maar één bekend ${naam}; een daling is dan niet te zien.${buiten}`;
  return `geen berekening, want ${s.soort === "nu_verlies" ? `${nu.jaar} is zelf een verliesjaar` : `de rentedekking van ${nu.jaar} is open`}.${buiten}`;
}

/** Eén boekjaar in woorden: beide dekkingen met hun bedragen. */
function jaarzin(j: Weerbaarjaar, w: Weerbaarheid) {
  const bedrag = (v?: string) => v == null ? "open" : miljoen(v);
  const merk = w.krapste?.jaren.includes(j.jaar) && w.krapste.soort !== "verlies" ? ` (${MERK[w.krapste.soort]})` : "";
  const valuta = j.valuta && j.valuta !== w.jaren.at(-1)!.valuta ? `in ${j.valuta}: ` : "";
  return `${j.jaar}${merk}: ${valuta}resultaat / rente ${dekkingtekst(j.dekking, j.per_onderdeel) ?? "open"} (resultaat ${bedrag(j.resultaat.waarde)}, ${
    j.rente.soort === "betaald" ? "betaalde rente" : "rente"} ${rentegrens(j.rente)}${bedrag(j.rente.waarde)}); kas / ${VERVALT} ${
    kasdekkingtekst(j.kasdekking) ?? "open"} (kas ${bedrag(j.kas.waarde)}, binnen een jaar ${verplichtingtekst(j.kort, miljoen) ?? "open"}, totaal ook later ${
    verplichtingtekst(j.totaal, miljoen) ?? "open"})`;
}

type Vak = { soort: "nodig" | "over" | "tekort"; van: number; tot: number; grens?: boolean };
type Kolom = {
  sleutel: string; j?: Weerbaarjaar; kop: string; merk: string; stel?: boolean;
  rente: Balk; kas?: Balk;
};
/** Een staaf vanaf nul, de regels erboven, en de streep voor de kas binnen een onzeker vak. */
type Balk = { vakken?: Vak[]; boven: string[]; streep?: number; onder: string[][] };

/** Resultaat tegenover rente. Alleen een tekort dat vaststaat is gearceerd. */
function rentebalk(d: Rentedekking, resultaat?: string, rente?: Rente): Balk {
  const onder = [[resultaat == null ? "open" : miljoen(resultaat)], [rente?.waarde == null ? "open"
    : `${renteteken(rente)}${miljoen(rente.waarde)}`]];
  const r = Number(resultaat), i = Number(rente?.waarde);
  if (d.verlies) return { vakken: [{ soort: "tekort", van: 0, tot: r }], boven: ["verlies"], onder };
  if (d.waarde == null) return { boven: [], onder };
  const lasten = rente?.soort === "financieringslasten";
  return { boven: [`${ongeveer(d)}${d.grens ? TEKEN[d.grens] : ""}${verhouding(d)}×`], onder, vakken: r >= i
    ? [{ soort: "nodig", van: 0, tot: i, grens: lasten }, { soort: "over", van: i, tot: r, grens: d.grens === "hoogstens" }]
    : [{ soort: "nodig", van: 0, tot: r }, lasten ? { soort: "nodig", van: r, tot: i, grens: true } : { soort: "tekort", van: r, tot: i }] };
}

const grensregels = (v: Verplichting) => v.reden !== undefined || !v.laag && !v.hoog ? ["open"] : vast(v) ? [miljoen(v.laag!)]
  : [...v.laag ? [`≥ ${miljoen(v.laag)}`] : [], ...v.hoog ? [`≤ ${miljoen(v.hoog)}`] : []];

/** Kas tegenover wat binnen een jaar vervalt: vast tot de laagste verplichting, een licht vak tot de hoogste. */
function kasbalk({ kas, kort, totaal, kasdekking: d }: Weerbaarjaar): Balk {
  const onder = [[kas.waarde == null ? "open" : miljoen(kas.waarde)], grensregels(kort), grensregels(totaal)];
  if (d.reden != null || kort.reden !== undefined) return { boven: [], onder };
  const k = Number(kas.waarde), laag = Number(kort.laag ?? 0), hoog = kort.hoog == null ? undefined : Number(kort.hoog);
  const boven = d.oordeel === "niets" ? ["niets vervalt"] : [...d.laag && d.laag === d.hoog ? [`${keer(d.laag, 2)}×`]
    : [d.laag && `≥ ${keer(d.laag, 2)}×`, d.hoog && `≤ ${keer(d.hoog, 2)}×`].filter(t => typeof t === "string"), d.oordeel!];
  const vakken: Vak[] = [
    { soort: "nodig", van: 0, tot: Math.min(k, laag) },
    { soort: "tekort", van: k, tot: laag },
    { soort: "nodig", van: laag, tot: hoog ?? k, grens: true },
    { soort: "over", van: hoog ?? k, tot: k },
  ];
  return { boven, onder, vakken: vakken.filter(v => v.tot > v.van), streep: hoog != null && k > laag && k < hoog ? k : undefined };
}

function kolommen({ jaren, krapste, stel }: Weerbaarheid): Kolom[] {
  const nu = jaren.at(-1)!;
  const uit: Kolom[] = jaren.map(j => {
    const past = j.valuta === nu.valuta || j.valuta == null;
    // Een andere valuta komt niet op dezelfde schaal; de bedragen staan er dan in tekst.
    const buiten = (b: Balk): Balk => past ? b : { ...b, vakken: undefined, streep: undefined, onder: b.onder.map(r => r.map((t, i) => i || t === "open" ? t : `${t} ${j.valuta}`)) };
    return { sleutel: String(j.jaar), j, kop: String(j.jaar),
      merk: [j === nu && "nu", krapste?.jaren.includes(j.jaar) && MERK[krapste.soort]].filter(Boolean).join(" · "),
      rente: buiten(rentebalk(j.dekking, j.resultaat.waarde, j.rente)), kas: buiten(kasbalk(j)) };
  });
  const kort = (jaar: number) => `’${String(jaar).slice(2)}`;
  if (stel.soort === "daling") uit.push({ sleutel: "stel", stel: true, kop: "stel: als", merk: `${kort(stel.van)} → ${kort(stel.tot)}`,
    rente: rentebalk(stel.dekking, stel.resultaat.waarde, nu.rente) });
  if (stel.soort === "verlies") uit.push({ sleutel: "stel", stel: true, kop: "stel: als", merk: stel.jaren.length > 2 ? `${stel.jaren.length} jaren` : stel.jaren.map(kort).join(" en "),
    rente: { boven: ["verlies"], onder: [["geen"], ["bedrag"]] } });
  return uit;
}

const schaal = (balken: Balk[]) => {
  const waarden = balken.flatMap(b => b.vakken?.flatMap(v => [v.van, v.tot]) ?? []);
  return [Math.min(0, ...waarden), Math.max(0, ...waarden)] as const;
};
const klasse = (v: Vak) => [v.soort === "over" ? styles.kas_vrij : v.soort === "tekort" ? eigen.tekort : eigen.nodig,
  v.grens && (v.soort === "over" ? styles.kas_grens : eigen.grens)].filter(Boolean).join(" ");
/** Verdeelt een merk over twee regels, zodat het in een smalle kolom past. */
const tweeregels = (tekst: string) => {
  if (tekst.includes(" · ")) return tekst.split(" · ");
  const knip = tekst.lastIndexOf(" ");
  return tekst.length > 10 && knip > 0 ? [tekst.slice(0, knip), tekst.slice(knip + 1)] : [tekst];
};
const RIJNAMEN = [["Resultaat", ["tegenover rente"], ["resultaat", "rente"]],
  ["Kas", ["tegenover wat", "binnen een jaar", "vervalt"], ["kas", "binnen een jaar", "totaal, ook later"]]] as const;
const [LINKS, REGEL, PLOT, LAAG] = [112, 16, 140, 30];

/** Twee rijen op dezelfde jaarkolommen, elk met een eigen schaal. Is een kolom te smal voor haar bedragen, dan ligt het raster een kwartslag. */
function Beeld({ w, resultaatnaam }: { w: Weerbaarheid; resultaatnaam: string }) {
  const [svg, breed] = useBreedte(760, 300);
  const alle = kolommen(w);
  const kolom = (breed - LINKS) / alle.length;
  const label = `Resultaat tegenover rente en kas tegenover ${VERVALT}, per boekjaar in miljoenen ${w.jaren.at(-1)!.valuta ?? ""}. ${
    w.jaren.map(j => jaarzin(j, w)).join(". ")}. Stel: ${steltekst(w, resultaatnaam)}`;
  return kolom < 56 ? <Liggend svg={svg} breed={breed} alle={alle} label={label}/> : <Staand svg={svg} breed={breed} kolom={kolom} alle={alle} label={label}/>;
}

type Tekening = { svg: ReturnType<typeof useBreedte<SVGSVGElement>>[0]; breed: number; alle: Kolom[]; label: string };

const Arcering = () => <defs><pattern id="weerbaarheid-tekort" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <rect width="6" height="6" className={eigen.grond}/><rect width="2.5" height="6" className={eigen.streep}/></pattern></defs>;

function Staand({ svg, breed, alle, label, kolom }: Tekening & { kolom: number }) {
  const midden = (i: number) => LINKS + (i + 0.5) * kolom;
  const dik = Math.min(56, kolom * 0.56);
  const nieuwste = alle.findLastIndex(k => !k.stel);
  let y = 58;
  const rijen = (["rente", "kas"] as const).map((veld, n) => {
    const balken = alle.map(k => k[veld]);
    const met = balken.flatMap(b => b ?? []);
    const leeg = !met.some(b => b.vakken);
    const boven = leeg ? 8 : Math.max(...met.map(b => b.boven.length)) * REGEL + 6;
    const plot = leeg ? LAAG : PLOT;
    const [laag, hoog] = schaal(met);
    const top = y + boven;
    const op = (waarde: number) => top + (hoog - waarde) / (hoog - laag || 1) * plot;
    const regels = RIJNAMEN[n]![2].map((_, r) => Math.max(...met.map(b => b.onder[r]?.length ?? 0)));
    const begin = regels.map((_, r) => top + plot + 20 + regels.slice(0, r).reduce((s, a) => s + a, 0) * REGEL);
    // De namen links hebben zelf ook ruimte nodig als de rij laag blijft.
    const onder = top + plot + 8 + regels.reduce((s, a) => s + a, 0) * REGEL;
    const rij = { veld, n, balken, leeg, top, plot, op, begin, y, onder };
    y = onder + 26;
    return rij;
  });
  const hoogte = y - 14;
  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img" aria-label={label}>
    <Arcering/>
    <rect x={LINKS + nieuwste * kolom} y={0} width={kolom} height={hoogte} rx={8} className={styles.nieuwstejaar}/>
    {alle[nieuwste + 1] && <line x1={LINKS + (nieuwste + 1) * kolom + 2} x2={LINKS + (nieuwste + 1) * kolom + 2} y1={4} y2={rijen[0]!.onder} className={eigen.stel}/>}
    {alle.map((k, i) => <g key={k.sleutel}>
      <text x={midden(i)} y={16} textAnchor="middle" className={i === nieuwste ? styles.vet : styles.naam}>{k.kop}</text>
      {tweeregels(k.merk).map((t, r) => <text key={r} x={midden(i)} y={31 + r * 14} textAnchor="middle">{t}</text>)}
    </g>)}
    {rijen.map(({ veld, n, balken, leeg, top, plot, op, begin, y: van }) => {
      const [naam, erbij, onderaan] = RIJNAMEN[n]!;
      return <g key={veld}>
        <text x={0} y={van + 14} className={styles.vet}>{naam}</text>
        {erbij.map((t, r) => (!leeg || erbij.length === 1) && <text key={t} x={0} y={van + 30 + r * 15}>{t}</text>)}
        {onderaan.map((t, r) => <text key={t} x={0} y={begin[r]}>{t}</text>)}
        {balken.map((b, i) => b && <g key={alle[i]!.sleutel} {...alle[i]!.j ? beeld(BEELD[veld], alle[i]!.j.jaar) : {}} className={alle[i]!.stel ? eigen.spook : undefined}>
          {b.vakken?.map(v => <rect key={`${v.soort}${v.van}`} x={midden(i) - dik / 2} width={dik} y={Math.min(op(v.van), op(v.tot))}
            height={Math.max(1, Math.abs(op(v.van) - op(v.tot)))} className={klasse(v)}/>)}
          {b.streep != null && <line x1={midden(i) - dik / 2 - 4} x2={midden(i) + dik / 2 + 4} y1={op(b.streep)} y2={op(b.streep)} className={eigen.kasstreep}/>}
          {b.boven.length ? b.boven.map((t, r) => {
            const eind = b.vakken ? op(Math.max(0, ...b.vakken.flatMap(v => [v.van, v.tot]))) : top + plot / 2 + 4;
            return <text key={r} x={midden(i)} y={eind - 7 - (b.boven.length - 1 - r) * REGEL} textAnchor="middle" className={t.endsWith("×") || t === "verlies" ? styles.vet : undefined}>{t}</text>;
          }) : <><rect x={midden(i) - kolom * 0.4} y={leeg ? top : op(0) - LAAG} width={kolom * 0.8} height={LAAG} className={styles.ontbreekvlak}/>
            <text x={midden(i)} y={(leeg ? top + LAAG : op(0)) - 11} textAnchor="middle" className={styles.ontbreektekst}>open</text></>}
          {b.onder.map((regels, r) => regels.map((t, s) => <text key={`${r}${s}`} x={midden(i)} y={begin[r]! + s * REGEL} textAnchor="middle" className={i === nieuwste ? styles.naam : undefined}>{t}</text>))}
        </g>)}
        {!leeg && <line x1={LINKS} x2={veld === "kas" ? LINKS + (nieuwste + 1) * kolom : breed} y1={op(0)} y2={op(0)} className={styles.nullijn}/>}
      </g>;
    })}
  </svg>;
}

/** Eén regel per jaar, resultaat links en kas rechts. Het totaal staat onder Bekijk bedragen. */
function Liggend({ svg, breed, alle, label }: Tekening) {
  const [JAAR, TUSSEN, KOP] = [40, 12, 40];
  // De kas heeft de langste bedragen en krijgt daarom de meeste ruimte.
  const vakken = [0.4, 0.6].map(deel => (breed - JAAR - TUSSEN) * deel) as [number, number];
  const nieuwste = alle.findLastIndex(k => !k.stel);
  const velden = (["rente", "kas"] as const).map((veld, n) => {
    const met = alle.flatMap(k => k[veld] ?? []);
    const [laag, hoog] = schaal(met);
    const links = JAAR + n * (vakken[0] + TUSSEN), vak = vakken[n]!;
    return { veld, links, vak, op: (w: number) => links + 2 + (w - laag) / (hoog - laag || 1) * (vak - 4) };
  });
  // Elke regel: jaar met merk, de verhouding, de staaf en de bedragen.
  const hoogten = alle.map(k => k.stel && !k.rente.vakken ? 50 : k.merk && !k.stel ? 104 : 90);
  const begin = hoogten.map((_, i) => KOP + hoogten.slice(0, i).reduce((s, h) => s + h, 0));
  const hoogte = KOP + hoogten.reduce((s, h) => s + h, 0);
  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img" aria-label={label}>
    <Arcering/>
    <text x={velden[0]!.links} y={13} className={styles.vet}>Resultaat</text><text x={velden[0]!.links} y={29}>tegenover rente</text>
    <text x={velden[1]!.links} y={13} className={styles.vet}>Kas</text><text x={velden[1]!.links} y={29}>vervalt binnen 1 jaar</text>
    {alle.map((k, i) => {
      const y = begin[i]!;
      const top = y + (k.merk && !k.stel ? 18 : 4);
      return <g key={k.sleutel}>
        {i === nieuwste && <rect x={0} y={y} width={breed} height={hoogten[i]} rx={8} className={styles.nieuwstejaar}/>}
        {k.stel && <line x1={0} x2={breed} y1={y + 1} y2={y + 1} className={eigen.stel}/>}
        <text x={2} y={y + 16} className={i === nieuwste ? styles.vet : styles.naam}>{k.stel ? "stel" : k.kop}</text>
        {k.stel ? <text x={velden[1]!.links} y={y + 18}>als {k.merk}</text> : k.merk && <text x={JAAR} y={y + 16}>{k.merk}</text>}
        {velden.map(({ veld, links, vak, op }) => {
          const b = k[veld];
          if (!b) return null;
          const [verhoudingen, oordeel] = [b.boven.filter(t => t.endsWith("×")), b.boven.filter(t => !t.endsWith("×"))];
          const dik = 20;
          return <g key={veld} className={k.stel ? eigen.spook : undefined} {...k.j ? beeld(BEELD[veld], k.j.jaar) : {}}>
            <text x={links} y={top + 14} className={styles.vet}>{verhoudingen.length ? verhoudingen.join(" ") : oordeel[0]}</text>
            {b.vakken?.map(v => <rect key={`${v.soort}${v.van}`} x={Math.min(op(v.van), op(v.tot))} width={Math.max(1, Math.abs(op(v.tot) - op(v.van)))} y={top + 20} height={dik} className={klasse(v)}/>)}
            {b.streep != null && <line x1={op(b.streep)} x2={op(b.streep)} y1={top + 17} y2={top + 23 + dik} className={eigen.kasstreep}/>}
            {b.vakken && <line x1={op(0)} x2={op(0)} y1={top + 17} y2={top + 23 + dik} className={styles.nullijn}/>}
            {!b.boven.length && <><rect x={links} y={top + 20} width={vak} height={dik} className={styles.ontbreekvlak}/>
              <text x={links + vak / 2} y={top + 34} textAnchor="middle" className={styles.ontbreektekst}>open</text></>}
            {k.stel && !b.vakken ? <text x={links} y={top + 30}>geen bedrag</text> : <>
              <text x={links} y={top + 56}>{b.onder[0]!.join(" ")}{verhoudingen.length > 0 && oordeel.length > 0 && ` · ${oordeel[0]}`}</text>
              <text x={links} y={top + 71}>{veld === "rente" ? "rente " : "1 jr "}{b.onder[1]!.join(" ")}</text></>}
          </g>;
        })}
      </g>;
    })}
  </svg>;
}

function Legenda({ w }: { w: Weerbaarheid }) {
  const alle = kolommen(w).flatMap(k => [k.rente, ...k.kas ? [k.kas] : []]);
  const vakken = alle.flatMap(b => b.vakken ?? []);
  const tekst = alle.flatMap(b => [...b.boven, ...b.onder.flat()]).join(" ");
  return <p className={styles.legenda}>
    {vakken.some(v => v.soort === "over" && !v.grens) && <span><i className={styles.vrijekas}/>Blijft over</span>}
    {vakken.some(v => v.soort === "nodig" && !v.grens) && <span><i className={eigen.legenda_nodig}/>Nodig en gedekt</span>}
    {vakken.some(v => v.soort === "tekort") && <span><i className={eigen.legenda_tekort}/>Tekort of verlies</span>}
    {vakken.some(v => v.grens && v.soort === "nodig") && <span><i className={eigen.legenda_grens}/>Grens: kan nodig zijn</span>}
    {vakken.some(v => v.grens && v.soort === "over") && <span><i className={styles.kasgrens}/>Grens: blijft hoogstens over</span>}
    {alle.some(b => b.streep != null) && <span><i className={eigen.legenda_kas}/>Stand van de kas</span>}
    {/[≥≤]/.test(tekst) && <span>≥ minstens, ≤ hoogstens</span>}
    {tekst.includes("≈") && <span>≈ op betaalde rente</span>}
  </p>;
}

/** Waarom een bedrag open of een grens is, en wat de kaart niet bewijst. */
function Toelichting({ w: { jaren }, grondslag, resultaatnaam }: { resultaatnaam: string; w: Weerbaarheid; grondslag?: string | null }) {
  const nu = jaren.at(-1)!;
  const zonderpunt = (t: string) => klein(t).replace(/\.$/, "");
  const open = perTekst(jaren.flatMap(j => {
    // Mist het hele verslag, dan volstaat één regel.
    const redenen: [string, string | undefined][] = [["resultaat / rente", j.dekking.reden], ["kas", j.kas.reden],
      ["binnen een jaar", j.kort.reden], ["totaal", j.totaal.reden]];
    const perReden = new Map<string, string[]>();
    for (const [naam, reden] of redenen) if (reden) perReden.set(reden, [...perReden.get(reden) ?? [], naam]);
    return [...perReden].map(([reden, namen]): [string, string] => [String(j.jaar), `${namen.join(", ")} open: ${zonderpunt(reden)}`]);
  }));
  const metSoort = (soort: string) => jaren.filter(j => j.rente.soort === soort && j.dekking.waarde != null).map(j => j.jaar);
  const [lasten, betaald] = [metSoort("financieringslasten"), metSoort("betaald")];
  const onbewezen = jaren.filter(j => j.rente.onbewezen).map(j => j.jaar);
  const onderdeel = jaren.filter(j => j.per_onderdeel);
  const afgeleid = perTekst(jaren.flatMap(j => j.resultaat.opbouw ? [[String(j.jaar), j.resultaat.opbouw] as [string, string]] : []));
  const leases = perTekst(jaren.flatMap(j => {
    const status = [j.kort, j.totaal].flatMap(v => v.reden === undefined && v.leases_in_leningen || [])[0];
    return status ? [[String(j.jaar), status] as [string, string]] : [];
  }));
  const verdeeld = nu.kort.reden === undefined ? nu.kort.zeker.find(p => p.bewerking === "onderdelen") : undefined;
  const regels: ReactNode[] = [
    lasten.length > 0 && `${jarenreeks(lasten)}: ${GRENSREDEN.financieringslasten}. De rente is hoogstens zo hoog, de dekking dus minstens wat er staat.`,
    betaald.length > 0 && `${jarenreeks(betaald)}: ${GRENSREDEN.betaald}.`,
    onbewezen.length > 0 && `${jarenreeks(onbewezen)}: ${GRENSREDEN.onbewezen}. De rente is daarom minstens wat er staat, de dekking hoogstens.`,
    onderdeel.length > 0 && `${jarenreeks(onderdeel.map(j => j.jaar))}: ${GRENSREDEN.onderdeel}. Boven 1 is de dekking dus hoogstens wat er staat, onder 1 minstens. Bij een verlies staat niet vast of er vóór die rente ook verlies was.`,
    verdeeld && `Van de ${miljoen(verdeeld.waarde)} aan kortlopende leningen in ${nu.jaar} hoort ${verdeeld.feiten.map(f => `${miljoen(f.waarde)} bij ${f.onderdeel}`).join(" en ")}. Tegenover de schuld van een financieringsbedrijf staan leningen aan klanten.`,
    jaren.some(j => j.kort.reden === undefined && !vast(j.kort)) && `Binnen een jaar en totaal: minstens is wat zeker aan geldgevers, verhuurders en andere financiers betaald moet worden. Hoogstens telt ook posten mee die financiering kunnen bevatten. Handelsschulden en derivaten met een eigen post tellen niet mee.`,
    ...afgeleid.map(([welke, opbouw]) => `${resultaatnaam} over ${welke}: ${opbouw}.`),
    ...leases.map(([welke, status]) => `Leases over ${welke}: zitten in de leningen, ${status}.`),
    grondslag === "US GAAP" && "Onder US GAAP zit de rente in operationele leases in de bedrijfslasten en niet in de rente hier. Onder IFRS telt zij wel mee.",
  ].filter(Boolean);
  return <>
    {open.map(([welke, tekst]) => <p key={tekst} className="muted"><strong>{welke}</strong> · {tekst}.</p>)}
    <p className="muted">{regels.map((r, i) => <Fragment key={i}>{i > 0 && <br/>}{r}</Fragment>)}</p>
    <p className="muted"><strong>Let op.</strong> Kas en verplichtingen zijn standen aan het eind van het boekjaar. Minder kas dan er vervalt is geen bewijs van nood:
      kredietruimte en nieuwe kasstroom staan er niet bij. Meer kas is geen garantie: ook leveranciers moeten betaald worden.</p>
  </>;
}

/** Het bedrijfsresultaat krijgt zijn naam uit de uitkomst; voor deze bedragen levert zij die niet. */
const NAAM = { rente: "Rente", dekking: "Resultaat gedeeld door rente", kas: "Kas", kort: "Vervalt binnen een jaar",
  totaal: "Financiële verplichtingen, ook later", kasdekking: "Kas gedeeld door wat binnen een jaar vervalt" } as const;
const BEELD = { rente: NAAM.dekking, kas: NAAM.kasdekking } as const;

/** Per boekjaar elk bedrag met zijn posten. */
function Bedragen({ w, grenzen, resultaatnaam }: { w: Weerbaarheid; grenzen?: Jaargrenzen[]; resultaatnaam: string }) {
  return <AlleenScherm><details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van rente, kas en verplichtingen per jaar</span></summary>
    <div className="card-b">{w.jaren.toReversed().map(j => <Boekjaar key={j.jaar} j={j} grenzen={grenzen} resultaatnaam={resultaatnaam}/>)}</div>
  </details></AlleenScherm>;
}

function Boekjaar({ j, grenzen, resultaatnaam }: { j: Weerbaarjaar; grenzen?: Jaargrenzen[]; resultaatnaam: string }) {
  const namen = { ...NAAM, resultaat: resultaatnaam };
  const bedrag = (v: string) => `${miljoenbedrag(v)} ${j.valuta ?? ""}`.trim();
  const { resultaat, rente, kas, dekking, kasdekking } = j;
  const balans = <>Volgens {j.verslag}{j.vergelijkend && `, als vergelijkend cijfer per ${dag(j.eind!)}. Een ander verslag kan voor deze datum een ander bedrag melden`}.</>;
  const Regel = ({ veld, tekst, reden, status, geschat, uit, children }: { veld: keyof typeof namen; tekst?: string; reden?: string; status?: string; geschat?: boolean; uit?: (keyof typeof namen)[]; children?: ReactNode }) =>
    <li {...cijfer(namen[veld], j.jaar, { status: tekst ? status : "open", geschat, voorbehoud: jaargrens({ grenzen }, veld, j.jaar), uit: uit?.map(v => ["weerbaarheid", namen[v], j.jaar] as const) })}>
      <span data-naam="">{namen[veld]} · </span>{tekst ?? `open${reden ? ` · ${reden}` : ""}`}{children}</li>;
  const verplichting = (veld: "kort" | "totaal") => {
    const v = j[veld];
    return <Regel veld={veld} tekst={verplichtingtekst(v, bedrag)} reden={v.reden ?? "geen bruikbare grens"} status={v.reden === undefined ? v.status : undefined}>
      {v.reden === undefined && <Bron naam={`${NAAM[veld]} ${j.jaar}`}>
        <p>{balans}</p>
        {v.uitleg && <p>{v.uitleg}</p>}
        <Posten kop="Zeker financiering" posten={v.zeker}/>
        <Posten kop="Kan financiering bevatten, telt alleen in hoogstens" posten={v.mogelijk}/>
        <Posten kop="Telt niet mee" posten={v.niet_geteld}/>
        <Posten kop="Gaat van een post af. Minstens rekent alsof alles van de zekere financiering in die post afgaat" posten={v.aftrek}/>
        <Posten kop="Verschil tussen het gemelde totaal en zijn onderdelen, maakt de grenzen ruimer" posten={v.verschil}/>
        {veld === "totaal" && j.verkoopgroep && <p>Verplichtingen bij activa die voor verkoop worden aangehouden tellen niet mee: {bedrag(j.verkoopgroep)}.</p>}
      </Bron>}
    </Regel>;
  };
  return <section className={styles.kasbron}>
    <h3>{j.jaar}{j.eind && ` · boekjaar tot en met ${dag(j.eind)}`}</h3>
    <ul>
      <Regel veld="resultaat" tekst={resultaat.waarde && bedrag(resultaat.waarde) + (resultaat.opbouw ? ` · ${resultaat.opbouw}` : "")} reden={resultaat.reden}
        status={resultaat.status}>
        <Herkomst rij={{ jaar: j.jaar } as Jaar} bron={resultaat.herkomst} naam={`${klein(resultaatnaam)} ${j.jaar}`} uitkomst={resultaat.waarde}/></Regel>
      <Regel veld="rente" tekst={rente.waarde && `${rentegrens(rente)}${bedrag(rente.waarde)}${rente.soort === "betaald" ? " · betaalde rente" : rente.soort === "financieringslasten" ? " · totale financieringslasten" : ""}`}
        reden={rente.reden} status={rente.status} geschat={rente.geschat}>
        {rente.posten && <Bron naam={`rente ${j.jaar}`}><p>Volgens {rente.verslag}.</p>{rente.uitleg && <p>{rente.uitleg}</p>}<Posten posten={rente.posten}/>
          <Posten kop="Kan rente zijn, telt niet mee" posten={rente.onbewezen}/></Bron>}</Regel>
      <Regel veld="dekking" tekst={dekkingtekst(dekking, j.per_onderdeel)} reden={dekking.reden} status={dekking.status} geschat={dekking.geschat} uit={["resultaat", "rente"]}/>
      <Regel veld="kas" tekst={kas.waarde && bedrag(kas.waarde)} reden={kas.reden} status={kas.status}>
        {!!(kas.posten?.length || kas.niet_geteld?.length) && <Bron naam={`kas ${j.jaar}`}>
          <p>{balans}</p><Posten posten={kas.posten}/>
          <Posten kop="Zit al in dit bedrag" posten={kas.bevat}/>
          <Posten kop="Kan ook iets anders bevatten, telt niet mee" posten={kas.niet_geteld}/></Bron>}</Regel>
      {verplichting("kort")}
      <Regel veld="kasdekking" tekst={kasdekkingtekst(kasdekking)} reden={kasdekking.reden} status={kasdekking.status} uit={["kas", "kort"]}/>
      {verplichting("totaal")}
    </ul>
  </section>;
}

const BEWERKING = {
  teken: "het verslag meldt deze last als negatief bedrag; AIMM rekent met hetzelfde bedrag zonder minteken",
  erbij: "het verslag meldt deze balanspost als negatief bedrag en trekt haar af; aftrekken van een negatief bedrag verhoogt de verplichtingen, dus AIMM telt het bedrag op",
  eraf: "het verslag telt deze balanspost als negatief bedrag mee; dat verlaagt de verplichtingen, dus AIMM trekt het bedrag af",
  verschil: "zoveel wijkt het gemelde totaal hieronder af van de som van zijn onderdelen; het verslag bewijst niet welk van beide klopt",
  som: "het verslag meldt alleen de delen hieronder",
  rest: "wat van de post overblijft na aftrek van de afzonderlijk gemelde delen",
  onderdelen: "het verslag meldt dit bedrag alleen per bedrijfsonderdeel; AIMM telt de onderdelen op",
} as const;

const aangehaald = (namen: string[]) => namen.map(n => `“${n}”`).join(" en ");

/** Per post eerst wat AIMM met het bedrag deed, daarna de feiten zoals het verslag ze meldt. */
function Posten({ kop, posten }: { kop?: string; posten?: Balanspost[] }) {
  if (!posten?.length) return null;
  return <>{kop && <p><strong>{kop}</strong></p>}
    {posten.map((p, i) => <div key={`${p.begrip}${i}`}>
      {p.bewerking && <p>{p.naam} · <strong>{miljoenbedrag(p.waarde)} {p.eenheid}</strong> · {p.status && `${p.status}: `}{BEWERKING[p.bewerking]}.</p>}
      {(p.in_post || p.in_mogelijk) && <p>{[p.in_post && `Zit in de balanspost “${p.in_post}”`, p.in_mogelijk && !p.in_post && "Kan in meer dan één balanspost zitten",
        p.in_mogelijk && "Zit ook in een post die alleen in hoogstens telt en verhoogt die grens dus niet"].filter(Boolean).join(". ")}.</p>}
      {p.ankers && <p>Dit is een eigen begrip van het bedrijf. Het verslag koppelt het aan {aangehaald(p.ankers)}{p.bevat && ` en noemt ${aangehaald(p.bevat)} als onderdeel`}. Dat bewijst niet dat het hele bedrag financiering is.</p>}
      {p.feiten.map((f, n) => <Fragment key={n}>
        {(f.onderdeel || f.teken < 0) && <p><strong>{[f.onderdeel && `Onderdeel ${f.onderdeel}`, f.teken < 0 && (Number(f.waarde) < 0 ? "Negatief gemeld en afgetrokken: verhoogt de verplichtingen" : "Afgetrokken")].filter(Boolean).join(" · ")}</strong></p>}
        <Winstbron feit={f}/></Fragment>)}</div>)}</>;
}

function Bron({ naam, children }: { naam: string; children: ReactNode }) {
  return <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <div className={styles.herkomstblok}>{children}</div></details>;
}
