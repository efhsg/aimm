import { Fragment, type ReactNode } from "react";
import type { Jaar, Weerbaarheid, Weerbaarjaar, Weerbaarveld } from "./model";
import { dag, groot, jarenreeks, klein, miljoen, ongeveer, percentage, opmaker } from "./notatie";
import { Herkomst, herkomstVan, toelichting } from "./herkomst";
import { useBreedte } from "./grafieken";
import { Grenzen } from "./bronverantwoording";
import { ontbreekt, Tegel } from "./kerncijfers";
import { Dekkingstaven } from "./minigrafiek";
import { Winstbron, feitregel, miljoenbedrag } from "../prijstabel";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { AlleenScherm, useTekstvorm } from "../tekstvorm";
import { grenswoord, isOpen, metStatus, type Uitkomstcijfer } from "../cijfer";
import { beeld, jaargrens, plaats, voorbehoudregels, type Jaargrenzen } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";
import eigen from "../weerbaarheid.module.css";

const VERVALT = "wat binnen een jaar vervalt";
const GRENSTEKEN: Record<string, string> = { minstens: "≥ ", hoogstens: "≤ " };
/** Een grens of schatting als teken, voor in de grafiek. */
const teken = (c: Uitkomstcijfer) => c.grens ? GRENSTEKEN[c.grens] ?? "" : ongeveer(c);

/** Hoeveel keer iets gedekt is. Rond 1 komen er decimalen bij tot de afgeronde waarde aan de goede kant van 1 staat. */
export function keer(waarde: string, decimalen: number) {
  const w = Number(waarde);
  let d = w >= 100 ? 0 : w >= 10 ? 1 : decimalen;
  while (d < 6 && w !== 1 && Number(opmaker(0, d, "en-US").format(w)) === 1) d++;
  return percentage(w, d);
}

/** Op de kaart heeft de rentedekking één decimaal en de kasdekking twee. */
const DECIMALEN: Partial<Record<Weerbaarveld, number>> = { dekking: 1, kasdekking: 2 };
/** De waarde van een cijfer in woorden, met beide grenzen van een bereik; niets als het open is. */
function tekst(veld: Weerbaarveld, c: Uitkomstcijfer, bedrag = (w: string) => `${miljoenbedrag(w)} ${c.eenheid}`) {
  if (isOpen(c)) return undefined;
  if (c.woorden) return [c.woorden, c.basis].filter(Boolean).join(" ");
  const decimalen = DECIMALEN[veld];
  const getal = decimalen ? (w: string) => keer(w, decimalen) : bedrag;
  return `${c.bereik ? c.bereik.map(getal).join(" tot ") : `${grenswoord(c)}${c.grens ? "" : ongeveer(c)}${getal(c.waarde!)}`}${decimalen ? ` ${c.eenheid}` : ""}`;
}
/** Hetzelfde met het oordeel over de kas erbij, en bij een bedrag waarover het gaat. */
const metOordeel = (veld: Weerbaarveld, c: Uitkomstcijfer) => {
  const waarde = tekst(veld, c);
  return waarde && (veld === "kasdekking" && c.toets ? `${waarde}, ${c.toets.woorden}` : waarde);
};
/** Beide verhoudingen van een jaar, voor elke plek buiten deze kaart. */
export const dekkingtekst = (j: Weerbaarjaar) => metOordeel("dekking", j.cijfers.dekking);
export const kasdekkingtekst = (j: Weerbaarjaar) => metOordeel("kasdekking", j.cijfers.kasdekking);

const plek = (id: string | number, veld: string) => `weerbaarheid|${veld}|${id}`;

/** De cijfers van de kaart in woorden, voor het cijferpakket en het gesprek: rechtstreeks uit de uitkomst. */
export function weerbaarheidscijfers({ jaren, cijfers }: Weerbaarheid, grenzen?: Jaargrenzen[]): Lijstcijfer[] {
  const kaart = KAARTEN.weerbaarheid[1];
  const reeks = Object.entries(cijfers).map(([veld, c]): Lijstcijfer => ({ id: plek("reeks", veld), kaart, begrip: c.begrip, geschat: !!c.geschat,
    jaar: c.periode.jaren ? jarenreeks(c.periode.jaren) : c.periode.van ? `${c.periode.van.jaar}–${c.periode.tot!.jaar}` : String(c.periode.jaar),
    tekst: metStatus(reekstekst(veld, c), c), vooraan: isOpen(c) && c.reden ? [c.reden] : undefined,
    toelichting: [c.betekenis, !isOpen(c) && c.reden && groot(c.reden)].filter(t => !!t) as string[] }));
  return [...reeks, ...jaren.toReversed().flatMap(({ jaar, cijfers }) => VOLGORDE.map((veld): Lijstcijfer => {
    const c = cijfers[veld], open = isOpen(c), h = c.herkomst && herkomstVan(c);
    return { id: plek(jaar, veld), kaart, begrip: c.begrip, jaar: String(jaar), geschat: !!c.geschat,
      tekst: open ? "open" : metStatus([metOordeel(veld, c), !c.woorden && c.basis].filter(Boolean).join(" · "), c),
      vooraan: open && c.reden ? [c.reden] : undefined, uit: UIT[veld]?.map(v => ["weerbaarheid", v, jaar] as const),
      toelichting: [...!open && c.reden ? [groot(c.reden)] : [], ...veld === "resultaat" && h && !open ? toelichting({ jaar } as Jaar, h, c.begrip) : [],
        ...c.herkomst?.regels ?? [], ...c.herkomst?.groepen?.flatMap(g => [...new Set(g.posten.flatMap(p => p.zinnen)), `${g.kop ?? "Bronposten"}: ${
          g.posten.flatMap(p => p.feiten.map(f => [f.rol, feitregel(f)].filter(Boolean).join(" · "))).join("; ")}`]) ?? [],
        ...jaargrens({ grenzen }, veld, jaar)?.split("\n").filter(Boolean).map(zin => `Voorbehoud · ${zin}`) ?? []] };
  }))];
}
/** Het krapste jaar en de stel-berekening: de waarde met wat ernaast vaststaat. */
const reekstekst = (veld: string, c: Uitkomstcijfer) =>
  isOpen(c) ? "open" : veld === "krapste" ? tekst("dekking", c)! : [tekst("resultaat", c), c.toets?.woorden].filter(Boolean).join(" · ");
const VOLGORDE = ["resultaat", "rente", "dekking", "kas", "kort", "kasdekking", "totaal"] as const;
const UIT: Partial<Record<Weerbaarveld, Weerbaarveld[]>> = { dekking: ["resultaat", "rente"], kasdekking: ["kas", "kort"] };

/** Hoeveel keer het resultaat de rente dekt en de kas wat binnen een jaar vervalt, over alle beschikbare jaren. */
export function Weerbaarheidskaart({ w, grenzen }: { grenzen?: Jaargrenzen[]; w: Weerbaarheid }) {
  const { jaren, zinnen, cijfers } = w;
  const nu = jaren.at(-1)!;
  const alsTekst = useTekstvorm();
  const op = (veld: "krapste" | "stel") => cijfers[veld] ? plaats(plek("reeks", veld), reekstekst(veld, cijfers[veld]).split(" · ")[0]!) : {};
  return <div className="card" id="weerbaarheid">
    <div className="card-h"><h2>Kan het bedrijf een klap aan?</h2><Bespreek kaart="weerbaarheid"/></div>
    <div className="card-b">
      <div className="muted">{jarenreeks(jaren.map(j => j.jaar))}, alle beschikbare jaren tot tien; de keuze voor 5 of 10 jaar geldt hier niet
        {nu.valuta && ` · miljoenen ${nu.valuta}`}</div>
      <p className={eigen.antwoord}><span {...op("krapste")}>{zinnen.opening[0]}</span> {zinnen.opening.slice(1).join(" ")}</p>
      {alsTekst ? <ul>{jaren.map(j => <li key={j.jaar}>{j.zin}</li>)}</ul> : <>
        <Legenda w={w}/>
        <Beeld w={w}/>
      </>}
      <Grenzen regels={voorbehoudregels({ grenzen }, jaren.map(j => j.jaar), [...VOLGORDE])}/>
      <p {...op("stel")}><strong>Stel.</strong> {groot(zinnen.stel)}</p>
      <Toelichting w={w}/>
    </div>
    <Bedragen w={w}/>
  </div>;
}

/** De bovenste rij van deze kaart in één tegel, met beide openingszinnen. Net als de kaart volgt zij de keuze voor 5 of 10 jaar niet. */
export function Rentetegel({ w }: { w: Weerbaarheid }) {
  const nu = w.jaren.at(-1)!;
  const { dekking: d, resultaat } = nu.cijfers;
  const verloop = w.jaren.filter(j => !isOpen(j.cijfers.dekking)).length > 1;
  return <Tegel naam="Resultaat tegenover rente" periode={nu.jaar} link={["#weerbaarheid", "Rente en kas per jaar"]}
    getal={d.woorden ? <span className={styles.ontbreekt}>{groot(d.woorden)}</span> : d.waarde == null ? ontbreekt
      : <strong>{ongeveer(d)}{d.grens && <small>{grenswoord(d)}</small>}{keer(d.waarde, 1)}×</strong>}
    beeld={verloop && <Dekkingstaven jaren={w.jaren.map(({ jaar, cijfers: { dekking: { waarde, grens, woorden } } }) => ({ jaar, waarde: waarde == null ? undefined : Number(waarde),
      verlies: woorden ? true : undefined, grens: !!grens }))}
      label={`Resultaat gedeeld door rente per jaar. ${w.jaren.map(j => `${j.jaar}: ${dekkingtekst(j) ?? "open"}${
        j.cijfers.dekking.geschat ? `, ${j.cijfers.dekking.geschat}` : ""}`).join(". ")}.`}/>}
    vergelijking={<>{isOpen(d) && d.reden && <>{groot(d.reden)}<br/></>}{w.zinnen.opening.join(" ")}</>}
    status={[!isOpen(d) && nu.resultaat.opbouw && `${resultaat.begrip} ${nu.resultaat.opbouw}`, !isOpen(d) && d.reden && `${ongeveer(d)}${d.reden}`,
      verloop && `${jarenreeks(w.jaren.map(j => j.jaar))}, alle beschikbare jaren`]}/>;
}

type Vak = { soort: "nodig" | "over" | "tekort"; van: number; tot: number; grens?: boolean };
type Kolom = {
  sleutel: string; j?: Weerbaarjaar; kop: string; merk: string; stel?: boolean;
  rente: Balk; kas?: Balk;
};
/** Een staaf vanaf nul, de regels erboven, en de streep voor de kas binnen een onzeker vak. */
type Balk = { vakken?: Vak[]; /** Of de kas alleen hoogstens zo groot is. */ maximum?: boolean; boven: string[]; /** Of `boven` een woord is dat even zwaar telt als een verhouding. */ vet?: boolean; streep?: number; onder: string[][] };

/** Resultaat tegenover rente. Alleen een tekort dat volgens de uitkomst vaststaat is gearceerd. */
function rentebalk({ dekking: d, resultaat, rente }: Pick<Weerbaarjaar["cijfers"], "resultaat" | "rente" | "dekking">): Balk {
  const onder = [resultaat, rente].map(c => [c.waarde == null ? "open" : `${teken(c)}${miljoen(c.waarde)}`]);
  if (isOpen(d)) return { boven: [], onder };
  const r = Number(resultaat.waarde), i = Number(rente.waarde), tekort = !!d.toets;
  if (d.woorden) return { vakken: [{ soort: "tekort", van: 0, tot: r }], boven: [d.woorden], vet: true, onder };
  return { boven: [`${teken(d)}${keer(d.waarde!, 1)}×`], onder, vakken: tekort
    ? r < i ? [{ soort: "nodig", van: 0, tot: r }, { soort: "tekort", van: r, tot: i }] : [{ soort: "tekort", van: 0, tot: r }]
    : r >= i ? [{ soort: "nodig", van: 0, tot: i, grens: rente.grens === "hoogstens" }, { soort: "over", van: i, tot: r, grens: d.grens === "hoogstens" }]
      : [{ soort: "nodig", van: 0, tot: r }, { soort: "nodig", van: r, tot: i, grens: true }] };
}

/** De laagste en hoogste waarde die een cijfer openlaat; een kant zonder grens ontbreekt. */
const kanten = ({ waarde, bereik, grens }: Uitkomstcijfer): [laag?: string, hoog?: string] =>
  bereik ?? [grens === "hoogstens" ? undefined : waarde, grens === "minstens" ? undefined : waarde];
/** Elke bekende grens met haar teken op een eigen regel; een vaste waarde zonder teken. */
const grensregels = (c: Uitkomstcijfer, getal: (w: string) => string) => c.bereik ? [`≥ ${getal(c.bereik[0])}`, `≤ ${getal(c.bereik[1])}`]
  : c.waarde == null ? [] : [`${teken(c)}${getal(c.waarde)}`];

/** Kas tegenover wat binnen een jaar vervalt: vast tot de laagste verplichting, een licht vak tot de hoogste. */
function kasbalk({ kas, kort, totaal, kasdekking: d }: Weerbaarjaar["cijfers"]): Balk {
  const bedragen = (c: Uitkomstcijfer) => isOpen(c) ? ["open"] : grensregels(c, miljoen);
  // Een kasmaximum heet voluit hoogstens, net als de dekking die eruit volgt.
  const maximum = !!kas.grens;
  const onder = [maximum ? [`${grenswoord(kas)}${miljoen(kas.waarde!)}`] : bedragen(kas), bedragen(kort), bedragen(totaal)];
  if (isOpen(d) || isOpen(kort)) return { boven: [], onder };
  const [min, max] = kanten(kort), k = Number(kas.waarde), laag = Number(min ?? 0), hoog = max == null ? undefined : Number(max), tekort = d.toets?.woorden === "tekort";
  const boven = d.woorden ? [d.toets?.woorden ?? d.woorden] : [...maximum ? [`${grenswoord(d)}${keer(d.waarde!, 2)}×`] : grensregels(d, w => `${keer(w, 2)}×`), ...d.toets ? [d.toets.woorden] : []];
  const vakken: Vak[] = tekort && k >= laag ? [{ soort: "tekort", van: 0, tot: k }] : [
    { soort: "nodig", van: 0, tot: Math.min(k, laag), grens: maximum },
    { soort: tekort ? "tekort" : "nodig", van: k, tot: laag, grens: !tekort },
    { soort: "nodig", van: laag, tot: hoog ?? k, grens: true },
    { soort: "over", van: hoog ?? k, tot: k, grens: maximum },
  ];
  return { boven, onder, maximum, vakken: vakken.filter(v => v.tot > v.van), streep: hoog != null && k > laag && k < hoog ? k : undefined };
}

function kolommen({ jaren, stel, cijfers }: Weerbaarheid): Kolom[] {
  const nu = jaren.at(-1)!;
  const uit: Kolom[] = jaren.map(j => {
    const past = j.valuta === nu.valuta || j.valuta == null;
    // Een andere valuta komt niet op dezelfde schaal; de bedragen staan er dan in tekst.
    const buiten = (b: Balk): Balk => past ? b : { ...b, vakken: undefined, streep: undefined, onder: b.onder.map(r => r.map((t, i) => i || t === "open" ? t : `${t} ${j.valuta}`)) };
    return { sleutel: String(j.jaar), j, kop: String(j.jaar), merk: [j === nu && "nu", j.merk].filter(Boolean).join(" · "),
      rente: buiten(rentebalk(j.cijfers)), kas: buiten(kasbalk(j.cijfers)) };
  });
  const kort = (jaar: number) => `’${String(jaar).slice(2)}`;
  if (stel.soort === "daling") uit.push({ sleutel: "stel", stel: true, kop: "stel: als", merk: `${kort(stel.van)} → ${kort(stel.tot)}`, rente: rentebalk(stel.cijfers) });
  if (stel.soort === "verlies") uit.push({ sleutel: "stel", stel: true, kop: "stel: als", merk: stel.jaren.length > 2 ? `${stel.jaren.length} jaren` : stel.jaren.map(kort).join(" en "),
    rente: { boven: cijfers.stel.woorden ? [cijfers.stel.woorden] : [], vet: true, onder: [["geen"], ["bedrag"]] } });
  return uit;
}

/** In een smalle kolom staat een woord vóór een getal op een eigen regel. */
const opRegels = (tekst: string) => tekst.startsWith("hoogstens ") ? tekst.split(" ") : [tekst];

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
function Beeld({ w }: { w: Weerbaarheid }) {
  const [svg, breed] = useBreedte(760, 300);
  const alle = kolommen(w);
  const kolom = (breed - LINKS) / alle.length;
  const label = `Resultaat tegenover rente en kas tegenover ${VERVALT}, per boekjaar in miljoenen ${w.jaren.at(-1)!.valuta ?? ""}. ${
    w.jaren.map(j => j.zin).join(". ")}. Stel: ${w.zinnen.stel}`;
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
    const balken = alle.map(k => k[veld] && { ...k[veld], boven: k[veld].boven.flatMap(opRegels), onder: k[veld].onder.map(r => r.flatMap(opRegels)) });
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
        {balken.map((b, i) => b && <g key={alle[i]!.sleutel} {...alle[i]!.j ? beeldplek(alle[i]!.j, veld) : {}} className={alle[i]!.stel ? eigen.spook : undefined}>
          {b.vakken?.map(v => <rect key={`${v.soort}${v.van}`} x={midden(i) - dik / 2} width={dik} y={Math.min(op(v.van), op(v.tot))}
            height={Math.max(1, Math.abs(op(v.van) - op(v.tot)))} className={klasse(v)}/>)}
          {b.streep != null && <line x1={midden(i) - dik / 2 - 4} x2={midden(i) + dik / 2 + 4} y1={op(b.streep)} y2={op(b.streep)} className={eigen.kasstreep}/>}
          {b.boven.length ? b.boven.map((t, r) => {
            const eind = b.vakken ? op(Math.max(0, ...b.vakken.flatMap(v => [v.van, v.tot]))) : top + plot / 2 + 4;
            return <text key={r} x={midden(i)} y={eind - 7 - (b.boven.length - 1 - r) * REGEL} textAnchor="middle" className={t.endsWith("×") || b.vet ? styles.vet : undefined}>{t}</text>;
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
  // Bij een kasmaximum past het oordeel niet achter het bedrag en krijgt het een eigen regel.
  const hoogten = alle.map(k => (k.stel && !k.rente.vakken ? 50 : k.merk && !k.stel ? 104 : 90) + (k.kas?.maximum ? 15 : 0));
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
          return <g key={veld} className={k.stel ? eigen.spook : undefined} {...k.j ? beeldplek(k.j, veld) : {}}>
            <text x={links} y={top + 14} className={styles.vet}>{verhoudingen.length ? verhoudingen.join(" ") : oordeel[0]}</text>
            {b.vakken?.map(v => <rect key={`${v.soort}${v.van}`} x={Math.min(op(v.van), op(v.tot))} width={Math.max(1, Math.abs(op(v.tot) - op(v.van)))} y={top + 20} height={dik} className={klasse(v)}/>)}
            {b.streep != null && <line x1={op(b.streep)} x2={op(b.streep)} y1={top + 17} y2={top + 23 + dik} className={eigen.kasstreep}/>}
            {b.vakken && <line x1={op(0)} x2={op(0)} y1={top + 17} y2={top + 23 + dik} className={styles.nullijn}/>}
            {!b.boven.length && <><rect x={links} y={top + 20} width={vak} height={dik} className={styles.ontbreekvlak}/>
              <text x={links + vak / 2} y={top + 34} textAnchor="middle" className={styles.ontbreektekst}>open</text></>}
            {k.stel && !b.vakken ? <text x={links} y={top + 30}>geen bedrag</text> : <>
              <text x={links} y={top + 56}>{b.onder[0]!.join(" ")}{!b.maximum && verhoudingen.length > 0 && oordeel.length > 0 && ` · ${oordeel[0]}`}</text>
              {b.maximum && verhoudingen.length > 0 && <text x={links} y={top + 86}>{oordeel[0]}</text>}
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
  const tekst = alle.flatMap(b => [...b.boven, ...b.onder.flat()]).join(" "), geschat = w.jaren.find(j => j.cijfers.rente.geschat)?.cijfers.rente.basis;
  return <p className={styles.legenda}>
    {vakken.some(v => v.soort === "over" && !v.grens) && <span><i className={styles.vrijekas}/>Blijft over</span>}
    {vakken.some(v => v.soort === "nodig" && !v.grens) && <span><i className={eigen.legenda_nodig}/>Nodig en gedekt</span>}
    {vakken.some(v => v.soort === "tekort") && <span><i className={eigen.legenda_tekort}/>Tekort of verlies</span>}
    {vakken.some(v => v.grens && v.soort === "nodig") && <span><i className={eigen.legenda_grens}/>Grens: kan nodig{alle.some(b => b.maximum && b.vakken) && " of gedekt"} zijn</span>}
    {vakken.some(v => v.grens && v.soort === "over") && <span><i className={styles.kasgrens}/>Grens: blijft hoogstens over</span>}
    {alle.some(b => b.streep != null) && <span><i className={eigen.legenda_kas}/>Stand van de kas{alle.some(b => b.streep != null && b.maximum) && ", soms hoogstens"}</span>}
    {/[≥≤]/.test(tekst) && <span>≥ minstens, ≤ hoogstens</span>}
    {geschat && <span>≈ op {geschat}</span>}
  </p>;
}

/** Waarom een bedrag open of een grens is, en wat de kaart niet bewijst. */
function Toelichting({ w: { zinnen: { open, regels } } }: { w: Weerbaarheid }) {
  return <>
    {open.map(([welke, tekst]) => <p key={tekst} className="muted"><strong>{welke}</strong> · {tekst}.</p>)}
    <p className="muted">{regels.map((r, i) => <Fragment key={i}>{i > 0 && <br/>}{r}</Fragment>)}</p>
    <p className="muted"><strong>Let op.</strong> Kas en verplichtingen zijn standen aan het eind van het boekjaar. Minder kas dan er vervalt is geen bewijs van nood:
      kredietruimte en nieuwe kasstroom staan er niet bij. Meer kas is geen garantie: ook leveranciers moeten betaald worden.</p>
  </>;
}

/** Per rij van de grafiek het cijfer dat zij toont. */
const BEELD = { rente: "dekking", kas: "kasdekking" } as const;
const beeldplek = (j: Weerbaarjaar, veld: "rente" | "kas") => beeld(j.cijfers[BEELD[veld]].begrip, j.jaar);

/** Per boekjaar elk bedrag met zijn posten. */
function Bedragen({ w }: { w: Weerbaarheid }) {
  return <AlleenScherm><details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van rente, kas en verplichtingen per jaar</span></summary>
    <div className="card-b">{w.jaren.toReversed().map(j => <Boekjaar key={j.jaar} j={j}/>)}</div>
  </details></AlleenScherm>;
}

function Boekjaar({ j: { jaar, eind, cijfers } }: { j: Weerbaarjaar }) {
  return <section className={styles.kasbron}>
    <h3>{jaar}{eind && ` · boekjaar tot en met ${dag(eind)}`}</h3>
    <ul>{VOLGORDE.map(veld => {
      const c = cijfers[veld], waarde = metOordeel(veld, c), h = c.herkomst;
      const bij = !waarde ? c.reden : c.woorden ? undefined : c.basis ?? (typeof c.opbouw === "string" && veld === "resultaat" ? c.status : undefined);
      return <li key={veld} {...plaats(plek(jaar, veld), waarde ?? "open")}>
        <span data-naam="">{c.begrip} · </span>{waarde ?? "open"}{bij && ` · ${bij}`}
        {veld === "resultaat" ? <Herkomst rij={{ jaar } as Jaar} bron={h && herkomstVan(c)} naam={`${klein(c.begrip)} ${jaar}`} uitkomst={c.waarde}/>
          : h?.groepen && <Bron naam={`${klein(c.begrip)} ${jaar}`}>
            {h.regels?.map(regel => <p key={regel}>{regel}</p>)}
            {h.groepen.map((g, i) => <Fragment key={i}>{g.kop && <p><strong>{g.kop}</strong></p>}
              {g.posten.map((p, n) => <div key={n}>{p.zinnen.map(zin => <p key={zin}>{zin}</p>)}
                {p.feiten.map((f, m) => <Fragment key={m}>{f.rol && <p><strong>{f.rol}</strong></p>}<Winstbron feit={f}/></Fragment>)}</div>)}</Fragment>)}
          </Bron>}</li>;
    })}</ul>
  </section>;
}

function Bron({ naam, children }: { naam: string; children: ReactNode }) {
  return <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <div className={styles.herkomstblok}>{children}</div></details>;
}
