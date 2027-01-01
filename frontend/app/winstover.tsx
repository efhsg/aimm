import { useState } from "react";
import { GRENSTEKEN, grenswoord, type Uitkomstcijfer } from "./cijfer";
import { lijstcijfer, plek, voorbehoudregel, type Cijferregel } from "./cijferregel";
import type { Uit } from "./cijferkenmerk";
import { Bespreek } from "./dialoog/kaarten";
import type { Zin } from "./koerscijfers";
import { Rij, miljoenbedrag } from "./prijstabel";
import { useTekstvorm } from "./tekstvorm";
import { Jaarrij, type Jaarregel } from "./uitkering";
import { useBreedte } from "./verdienkracht/grafieken";
import { Tegel } from "./verdienkracht/kerncijfers";
import { groot, jarenreeks, klein, ongeveer, punt } from "./verdienkracht/notatie";
import { Sluiting } from "./verdienkracht/optelsom";
import styles from "./verdienkracht.module.css";

/** Eén rendementseis op één kasbedrag. Zonder `verschil` blijft open wat de groei vraagt. */
type Scenario = {
  eis?: number; kas?: "jaar" | "gemiddeld"; kasnaam?: string; naam: string; groei: Uitkomstcijfer; vraagt: Uitkomstcijfer; zinnen: Zin[];
} & ({ verschil?: undefined } | {
  /** Per boekjaar in de volgorde van `jaren`. */ oordelen: Uitkomstcijfer[]; oordeel: Uitkomstcijfer; verschil: Uitkomstcijfer; telling: Uitkomstcijfer;
  /** Het verschil met zijn teken en de bedragen waaruit het volgt, als het niet openblijft. */ optelling?: { totaal: string; delen: string[] };
});
type Beoordeeld = Extract<Scenario, { oordelen: unknown }>;
const BETAALD = ["dividend", "inkoop"] as const;
type Jaar = { jaar: number } & Record<"moederwinst" | typeof BETAALD[number] | "over" | "per_omzet", Uitkomstcijfer>;
/** De uitkomst van de kaart; `backend/aimm/analyse/winstoverkaart.py` vult haar. */
export type WinstOver = { reden: string } | {
  reden?: undefined; jaren: Jaar[]; gemiddeld: Uitkomstcijfer; kapitaal: Uitkomstcijfer; scenarios: Scenario[];
  /** Welk scenario de kaart eerst toont. */ standaard: { eis: number; kas: string };
  /** Wat de staven betekenen. */ legenda: { soort: "tekort" | "grens"; tekst: string }[];
  /** Wat bij elk scenario geldt. */ zinnen: Zin[];
};
type Bekend = Extract<WinstOver, { jaren: unknown }>;

// ---------------------------------------------------------------- notatie

/** Een bedrag in miljoenen zoals de tegels en de grafiek het tonen. */
type Notatie = (waarde: string) => string;
const inMiljoen: Notatie = w => miljoenbedrag(w).replace(/ miljoen$/, "");
/** De tegels staan naast elkaar als een som: is een ervan klein, dan krijgen alle een decimaal. */
const tegeldecimalen = (cijfers: (Uitkomstcijfer | undefined)[]) =>
  cijfers.some(c => c && [c.waarde, ...c.bereik ?? []].some(w => w != null && Number(w) !== 0 && Math.abs(Number(w)) < 1e8)) ? 1 : 0;
const rond = (w: string | number, decimalen: number) => Number((Number(w) / 1e6).toLocaleString("en-US", { maximumFractionDigits: decimalen, useGrouping: false }));
const metMin = (w: number) => w.toLocaleString("nl-NL").replace(/^-0$/, "0").replace(/^-/, "\u2212");

/** Het bedrag met zijn grens en schatting, of niets als het open is. `teken`: de grens als ≥ of ≤. */
function bedrag(c: Uitkomstcijfer, notatie: Notatie = inMiljoen, teken = false) {
  if (c.bereik) return teken ? `≥ ${notatie(c.bereik[0])} ≤ ${notatie(c.bereik[1])}` : `${notatie(c.bereik[0])} tot ${notatie(c.bereik[1])}`;
  return c.waarde == null ? undefined : `${teken && c.grens ? GRENSTEKEN[c.grens] : grenswoord(c)}${ongeveer(c)}${notatie(c.waarde)}`;
}
const voluit = (c: Uitkomstcijfer) => bedrag(c) && `${bedrag(c)} miljoen ${c.eenheid}${c.betekenis ? ` ${c.betekenis}` : ""}`;
const groeitekst = ({ groei: g }: Scenario) => g.waarde == null ? undefined : `${grenswoord(g)}${ongeveer(g)}${punt(g.waarde, 2)}%`;
const zinregel = ({ kop, tekst }: Zin) => `${kop}. ${tekst}`;
const jarenVan = (c: Uitkomstcijfer) => jarenreeks(c.periode?.jaren ?? []);

// ---------------------------------------------------------------- elk cijfer als regel

/** Een cijfer is te herkennen aan zijn veld en zijn jaar of scenario, hoe het ook heet. */
const sleutel = (veld: string, bij: string | number = "") => `winstover|${veld}|${bij}`;
const scenariosleutel = ({ kas, eis }: Scenario) => [kas, eis].filter(Boolean).join(" ");
const redenen = (c: Uitkomstcijfer) => [c.reden, ...c.vergelijking ?? [], ...c.herkomst?.stappen ?? [], c.herkomst?.uitleg].filter(r => !!r) as string[];

function jaarregels(j: Jaar): Jaarregel[] {
  const regel = (veld: Exclude<keyof Jaar, "jaar">, naam: string, deel: Partial<Cijferregel> = {}): Jaarregel => ({
    id: sleutel(veld, j.jaar), naam: `${naam} ${j.jaar}`, cijfer: j[veld], bron: j[veld], bedrag: voluit(j[veld]), regels: redenen(j[veld]),
    uitleg: voorbehoudregel(j[veld].voorbehoud), ...deel });
  return [
    regel("moederwinst", j.moederwinst.begrip),
    regel("dividend", "Betaald dividend", { bij: j.dividend.basis, uit: [["uitkering", "dividend", j.jaar]] }),
    regel("inkoop", "Betaalde inkoop van eigen aandelen", { bij: j.inkoop.basis, uit: [["uitkering", "inkoop", j.jaar]] }),
    regel("over", j.over.begrip, { bij: j.over.herkomst?.formule, uit: (["moederwinst", ...BETAALD] as const).map(veld => ["winstover", veld, j.jaar] as const) }),
  ];
}
const gemiddelderegel = ({ gemiddeld: g }: Bekend): Cijferregel => ({ id: sleutel("gemiddeld"), naam: g.begrip, jaar: jarenVan(g), cijfer: g, bedrag: voluit(g), regels: redenen(g),
  uit: g.periode.jaren?.map(jaar => ["winstover", "over", jaar] as const) });
const kapitaalregel = ({ kapitaal: k }: Bekend): Cijferregel => ({ id: sleutel("kapitaal"), naam: `${k.begrip} aan het einde van het laatste boekjaar`, cijfer: k, bedrag: voluit(k), regels: redenen(k) });
const vraagtregel = (s: Scenario): Cijferregel => ({ id: sleutel("vraagt", scenariosleutel(s)), naam: [s.vraagt.begrip, s.naam].filter(Boolean).join(", "), cijfer: s.vraagt, bedrag: voluit(s.vraagt),
  regels: [...groeitekst(s) ? [`Vereiste groei: ${groeitekst(s)}`] : [], ...redenen(s.vraagt)], uitleg: s.zinnen.map(zinregel),
  uit: [["winstover", "kapitaal"], ...s.kas ? [["vereistegroei", s.kas, s.eis ?? "open"] as const] : []] satisfies Uit });
const uitScenario = (s: Scenario): Uit => [["winstover", "gemiddeld"], ["winstover", "vraagt", scenariosleutel(s)]];
const verschilregel = (s: Beoordeeld): Cijferregel => ({ id: sleutel("verschil", scenariosleutel(s)), naam: `${s.verschil.begrip}, ${s.naam}`, jaar: jarenVan(s.verschil), cijfer: s.verschil,
  bedrag: voluit(s.verschil), regels: redenen(s.verschil), uit: uitScenario(s) });
const tellingregel = (s: Beoordeeld): Cijferregel => ({ id: sleutel("telling", scenariosleutel(s)), naam: `${s.telling.begrip}, ${s.naam}`, jaar: jarenVan(s.telling), cijfer: s.telling,
  bedrag: `${ongeveer(s.telling)}${s.telling.woorden}`, regels: [`${ongeveer(s.telling)}${s.telling.betekenis}`], uit: uitScenario(s) });
const omzetregel = ({ jaar, per_omzet: c }: Jaar): Cijferregel => ({ id: sleutel("per_omzet", jaar), naam: c.begrip, jaar: String(jaar), cijfer: c,
  bedrag: c.waarde == null ? undefined : `${grenswoord(c)}${punt(c.waarde)}`, regels: redenen(c) });

/** De cijfers van de kaart in woorden, voor het gesprek: elk scenario, zonder voorkeur. */
export function winstovercijfers(v: WinstOver) {
  if (v.reden !== undefined) return [];
  const algemeen = v.zinnen.map(zinregel);
  return [{ ...gemiddelderegel(v), uitleg: algemeen }, ...v.scenarios.flatMap(s => [...s.verschil ? [verschilregel(s), tellingregel(s)] : [], vraagtregel(s)]), kapitaalregel(v),
    ...v.jaren.toReversed().flatMap(j => [...jaarregels(j), omzetregel(j)])].map(r => lijstcijfer("winstover", r));
}

/** De uitkomst in woorden bij een kaart in een gesprek: wat overbleef en elk scenario, zonder voorkeur. */
export function winstoverkort(v?: WinstOver): [naam: string, tekst?: string][] {
  if (!v || v.reden !== undefined) return [["winst over voor de groei"]];
  return [[`${klein(v.gemiddeld.begrip)} ${jarenVan(v.gemiddeld)}`, voluit(v.gemiddeld)],
    ...v.scenarios.map((s): [string, string?] => [[klein(s.vraagt.begrip), s.naam].filter(Boolean).join(", "),
      voluit(s.vraagt) && [voluit(s.vraagt), ...s.verschil ? [`verschil ${voluit(s.verschil) ?? "open"}`, `${ongeveer(s.telling)}${s.telling.woorden}`] : []].join(", ")])];
}

// ---------------------------------------------------------------- de kaart

/** Wat na dividend en inkoop van de winst overbleef, tegenover wat de groei bij het gekozen rendement en kasbedrag vraagt. */
export function Winstoverkaart({ v }: { v: WinstOver }) {
  const alsTekst = useTekstvorm();
  return <div className="card" id="winstover">
    <div className="card-h"><h2>Bleef er winst over voor die groei?</h2>
      {v.reden === undefined && <span className="muted">{v.jaren[0]!.over.herkomst?.formule} · miljoenen {v.gemiddeld.eenheid}</span>}<Bespreek kaart="winstover"/></div>
    {v.reden !== undefined ? <div className="card-b"><p><strong>Open.</strong> {v.reden}</p></div> : alsTekst ? <Tekst v={v}/> : <Inhoud v={v}/>}
  </div>;
}

/** Elk scenario onder elkaar; een zin die niet overal geldt, noemt waar wel. */
function Tekst({ v }: { v: Bekend }) {
  const zinnen = perScenario(v.scenarios);
  return <div>
    <ul>
      {v.jaren.map(j => <li key={j.jaar}>{j.jaar}: {voluit(j.over) ?? `open (${j.over.reden?.replace(/\.$/, "")})`}{j.over.vergelijking?.map(t => <div key={t}>{t}</div>)}</li>)}
      <li>{v.gemiddeld.begrip} {jarenVan(v.gemiddeld)}: {voluit(v.gemiddeld) ?? `open. ${v.gemiddeld.reden}`}</li>
    </ul>
    <p>{v.scenarios[0]!.vraagt.begrip}:</p>
    <ul>{v.scenarios.map(s => <li key={scenariosleutel(s)}>{s.naam && `${s.naam}: `}{voluit(s.vraagt) ?? `open. ${s.vraagt.reden}`}{groeitekst(s) && ` bij een vereiste groei van ${groeitekst(s)}`}
      {s.verschil && <><div>{s.verschil.begrip}: {voluit(s.verschil) ?? `open. ${s.verschil.reden}`}</div>
        <div>{ongeveer(s.telling)}{s.telling.woorden}: {s.telling.betekenis}</div></>}</li>)}</ul>
    {[...zinnen, ...v.zinnen].map(z => <p key={zinregel(z)}><strong>{z.kop}.</strong> {z.tekst}</p>)}
  </div>;
}
const perScenario = (scenarios: Scenario[]) => [...Map.groupBy(scenarios.flatMap(s => s.zinnen.map(z => ({ ...z, naam: s.naam }))), zinregel).values()]
  .map((gelijk): Zin => ({ kop: gelijk.length === scenarios.length ? gelijk[0]!.kop : `${gelijk[0]!.kop} (${gelijk.map(z => z.naam).join("; ")})`, tekst: gelijk[0]!.tekst }));

function Inhoud({ v }: { v: Bekend }) {
  const [keuze, kies] = useState(v.standaard);
  const [vak, breed] = useBreedte<HTMLDivElement>(640);
  const { scenarios, gemiddeld: g } = v;
  const eisen = [...new Set(scenarios.flatMap(s => s.eis ?? []))];
  const kassen = [...new Map(scenarios.flatMap(s => s.kas ? [[s.kas, s.kasnaam!] as const] : []))];
  // Is de groei op een kasbedrag open, dan geldt dat ene scenario voor elke eis.
  const s = scenarios.find(({ kas, eis }) => kas === keuze.kas && (eis === keuze.eis || eis == null)) ?? scenarios[0]!;
  const smal = breed < 600;
  const decimalen = tegeldecimalen([g, s.vraagt, s.verschil]);
  const notatie: Notatie = w => metMin(rond(w, decimalen));
  const getal = (c: Uitkomstcijfer) => bedrag(c, notatie, smal);
  const tegel = (c: Uitkomstcijfer, r: Cijferregel, bij?: string) => getal(c)
    ? <strong {...plek(r)}>{getal(c)} <small>{bij ?? `miljoen ${c.eenheid}`}</small></strong> : <strong {...plek(r)}>Open</strong>;
  return <>
    <div className="card-b">
      {kassen.length > 0 && <div className={styles.overkeuzes}>
        {s.eis != null && <div className={styles.periode} role="group" aria-label="Rendement"><span className="muted">Rendement</span>{eisen.map(eis => <button key={eis} type="button" aria-pressed={eis === s.eis}
          className={eis === s.eis ? "btn-primary" : undefined} onClick={() => kies({ ...keuze, eis })}>{eis}%</button>)}</div>}
        <div className={styles.periode} role="group" aria-label="Kasbedrag">{kassen.map(([kas, naam]) => <button key={kas} type="button" aria-pressed={kas === s.kas}
          className={kas === s.kas ? "btn-primary" : undefined} onClick={() => kies({ ...keuze, kas })}>{groot(naam)}</button>)}</div>
      </div>}
      <div ref={vak}>
        <ul className={`${styles.kerncijfers} ${styles.overtegels}`} aria-label="Wat overbleef tegenover wat de groei vraagt">
          <Tegel naam={g.begrip} periode={jarenVan(g)} getal={tegel(g, gemiddelderegel(v))} vergelijking={g.reden} status={[]}/>
          <Tegel naam={s.vraagt.begrip} getal={tegel(s.vraagt, vraagtregel(s))} status={[]}
            vergelijking={s.vraagt.waarde == null && !s.vraagt.bereik ? s.vraagt.reden : groeitekst(s) && `bij een vereiste groei van ${groeitekst(s)}`}/>
          {s.verschil && <Tegel naam={s.verschil.begrip} getal={tegel(s.verschil, verschilregel(s), s.verschil.waarde == null ? undefined : `miljoen ${s.verschil.eenheid} ${s.verschil.betekenis}`)}
            vergelijking={<>{s.verschil.reden && <>{s.verschil.reden} </>}<span {...plek(tellingregel(s))}>{groot(`${ongeveer(s.telling)}${s.telling.woorden}`)}</span></>}
            status={[`Alleen bij ${s.naam}`]}/>}
        </ul>
        <Staven v={v} s={s} breed={breed} smal={smal} decimalen={decimalen}/>
      </div>
      {s.verschil && s.optelling && <Sluiting sommen={[{ ...s.optelling, eenheid: `miljoen ${s.verschil.eenheid}`, per: 1e6, rond: w => rond(w, decimalen), tekst: metMin }]}/>}
      {[...s.zinnen, ...v.zinnen].map(z => <p key={zinregel(z)}><strong>{z.kop}.</strong> {z.tekst}</p>)}
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van wat overbleef en wat de groei vraagt</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>Wat per boekjaar overbleef, en per rendement en kasbedrag wat de groei vraagt</caption>
        <tbody>
          {v.jaren.toReversed().flatMap(jaarregels).map(r => <Jaarrij key={r.id} r={r}/>)}
          {[gemiddelderegel(v), kapitaalregel(v), ...scenarios.map(vraagtregel)].map(r => <Rij key={r.id} plek={plek(r)} naam={r.naam} bij={r.jaar} bedrag={r.bedrag} stappen={r.regels}/>)}
        </tbody>
      </table></div>
    </details>
  </>;
}

// ---------------------------------------------------------------- de grafiek

const [BOVEN, PLOT] = [30, 150];
const SCHALEN = [["miljoenen", 1], ["miljarden", 1e3], ["biljoenen", 1e6]] as const;
type Vlak = { van: number; tot: number; stijl: string };

/** Dicht of gearceerd tot waar het bedrag vaststaat, met een licht vak tussen de grenzen. Zonder ondergrens is de hele staaf een grens. */
function vlakken(c: Uitkomstcijfer): Vlak[] {
  // Analyse houdt dit bedrag buiten de vergelijking, bijvoorbeeld door een andere valuta.
  if (c.vergelijking) return [];
  const vast = (tot: number, grens = false): Vlak => ({ van: 0, tot, stijl: [tot < 0 ? styles.overtekort : styles.kas_vrij, grens && (tot < 0 ? styles.gestreept : styles.kas_grens)].filter(Boolean).join(" ") });
  if (!c.bereik) return c.waarde == null ? [] : [vast(Number(c.waarde), !!c.grens)];
  const [laag, hoog] = c.bereik.map(Number) as [number, number];
  const zeker = laag > 0 ? laag : hoog < 0 ? hoog : 0;
  return [...zeker ? [vast(zeker)] : [], { van: laag, tot: hoog, stijl: `${styles.kas_vrij} ${styles.kas_grens}` }];
}

/** Een staaf per boekjaar en een voor het gemiddelde, met een streeplijn voor wat de groei vraagt. Het bedrag en het oordeel staan onder de staaf. */
function Staven({ v, s, breed, smal, decimalen }: { v: Bekend; s: Scenario; breed: number; smal: boolean; decimalen: number }) {
  const kolommen = [...v.jaren.map((j, i) => ({ naam: String(j.jaar), c: j.over, oordeel: s.verschil && s.oordelen[i] })),
    { naam: smal ? "gem." : "gemiddeld", c: v.gemiddeld, oordeel: s.verschil && s.oordeel }];
  const kolom = breed / kolommen.length, lijn = [s.vraagt.waarde, s.vraagt.bereik?.[0]].find(w => w != null);
  const schrijf = (deel: number) => (c: Uitkomstcijfer) => {
    const notatie: Notatie = w => metMin(rond(Number(w) / deel, Math.abs(Number(w) / deel) < 1e8 ? 1 : decimalen));
    return [...!c.bereik ? [bedrag(c, notatie, true) ?? "open"] : smal ? [`≥ ${notatie(c.bereik[0])}`, `≤ ${notatie(c.bereik[1])}`] : [`${notatie(c.bereik[0])} tot ${notatie(c.bereik[1])}`],
      ...c.vergelijking ? [c.eenheid!] : []];
  };
  // Past een bedrag niet onder zijn staaf, dan staat de hele grafiek in een grotere eenheid.
  const [schaal, deel] = SCHALEN.find(([, deel]) => kolommen.every(({ c }) => schrijf(deel)(c).every(t => t.length * 6.9 <= kolom))) ?? SCHALEN.at(-1)!;
  const tekst = schrijf(deel);
  const waarden = [0, ...kolommen.flatMap(({ c }) => vlakken(c).flatMap(({ van, tot }) => [van, tot])), ...lijn == null ? [] : [Number(lijn)]];
  const [laag, hoog] = [Math.min(...waarden), Math.max(...waarden)];
  const y = (w: number) => BOVEN + (hoog - w) / (hoog - laag || 1) * PLOT;
  const regels = Math.max(...kolommen.map(({ c }) => tekst(c).length)), onder = BOVEN + PLOT + 20;
  const hoogte = onder + regels * 16 + (s.verschil ? 38 : 20), dik = Math.min(72, kolom * 0.6);
  const lijntekst = lijn != null && `De groei vraagt ${tekst(s.vraagt)[0]!.replace("≥ ", smal ? "≥ " : "minstens ")}`;
  const woord = (o: Uitkomstcijfer) => `${ongeveer(o)}${smal ? o.kort![0] : o.woorden ?? "open"}`;
  return <>
    <svg viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
      aria-label={`Wat per boekjaar en gemiddeld overbleef in miljoenen ${v.gemiddeld.eenheid}. ${kolommen.map(({ naam, c, oordeel }) =>
        `${naam}: ${c.vergelijking ? `${voluit(c)}, niet op deze schaal` : bedrag(c) ?? "open"}${oordeel ? `, ${ongeveer(oordeel)}${oordeel.woorden ?? "open"}` : ""}`).join(". ")}.${lijn == null ? "" : ` De groei vraagt ${bedrag(s.vraagt)}.`}`}>
      <defs><pattern id="winstover-tekort" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
      </pattern></defs>
      <rect x={breed - kolom} y={0} width={kolom} height={hoogte} rx={8} className={styles.nieuwstejaar}/>
      {kolommen.map(({ naam, c, oordeel }, i) => {
        const midden = (i + 0.5) * kolom, staven = vlakken(c), gemiddelde = i === kolommen.length - 1;
        return <g key={naam}>
          {staven.length ? staven.map(({ van, tot, stijl }) => <rect key={stijl} x={midden - dik / 2} width={dik} y={Math.min(y(van), y(tot))} height={Math.max(2, Math.abs(y(van) - y(tot)))} className={stijl}/>)
            : <rect x={midden - dik / 2} width={dik} y={BOVEN} height={PLOT} className={styles.ontbreekvlak}/>}
          <text x={midden} y={onder} textAnchor="middle" className={gemiddelde ? styles.vet : styles.naam}>{naam}</text>
          {tekst(c).map((regel, n) => <text key={regel} x={midden} y={onder + 16 * (n + 1)} textAnchor="middle" className={styles.vet}>{regel}</text>)}
          {oordeel && <text x={midden} y={onder + 16 * regels + 18} textAnchor="middle" className={styles.naam}>{woord(oordeel)}</text>}
        </g>;
      })}
      <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
      {lijn != null && <>
        <line x1={0} x2={breed} y1={y(Number(lijn))} y2={y(Number(lijn))} className={styles.overlijn}/>
        {/* Het bedrag staat boven de staven, met een streepje naar de lijn in de vrije rand. */}
        <line x1={2} x2={2} y1={18} y2={y(Number(lijn))} className={styles.overwijzer}/>
        <text x={0} y={12} className={styles.vet}>{lijntekst}</text></>}
    </svg>
    <p className={styles.legenda}>
      {v.legenda.map(({ soort, tekst: betekenis }) => <span key={soort}><i className={soort === "tekort" ? styles.investering : styles.kasgrens}/>{betekenis}</span>)}
      {smal && s.verschil && <span>Onderste regel: genoeg voor de groei? ja, nee of open</span>}
      {deel > 1 && <span>Grafiek in {schaal}{v.jaren.some(j => j.over.vergelijking) ? "" : ` ${v.gemiddeld.eenheid}`}</span>}
    </p>
  </>;
}
