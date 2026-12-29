import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { getalOfDeel, dag, jarenreeks, klein, miljoenen, ongeveer, opsomming, perAandeel, percentage, perTekst } from "./verdienkracht/notatie";
import type { Band } from "./winstschaal";
import styles from "./verdienkracht.module.css";

/** `terug`: zit al in de koers en nog niet in de winst, dus de koers gaat terug naar de oude aandelenbasis. */
export type Splitsing = { datum: string; nieuw: string; oud: string; terug?: boolean };
/** De slotkoers aan het eind van een boekjaar gedeeld door een jaarwinst per aandeel, of waarom dat niet kan. */
export type Verhouding<Feit = unknown> = {
  winst?: { waarde: string | null; valuta?: string; voortgezet?: boolean; verslag?: number; feit?: Feit; reden?: string };
  /** Wat de winst begrenst waarop de verhouding rust. */ voorbehoud?: string[];
  wisselkoers?: { van: string; naar: string; waarde: string };
  /** Waarvoor de koers is omgerekend. */
  splitsingen?: Splitsing[];
  waarde?: string; status?: string; reden?: string; niet_zinvol?: boolean;
};
/** De verhouding op de winst van het jaar zelf, met in `voor` die op de winst van het jaar ervoor. */
export type Boekjaar<Feit = unknown> = Verhouding<Feit> & {
  jaar: number; eind?: string;
  koers?: { datum: string; waarde: string; valuta: string };
  voor?: Verhouding<Feit> & { jaar: number };
  /** Splitsingen die deze winst per aandeel wel bevat en die van het jaar ervoor niet. */
  overgang?: Splitsing[];
};
export type Spreiding = { laagste?: string; mediaan?: string; hoogste?: string };
export type Historie<Feit = unknown> = { reden: string } | (Spreiding & { reden?: undefined; jaren: Boekjaar<Feit>[]; voor: Spreiding });
type Bekend = Exclude<Historie, { reden: string }>;
type Laatste = { waarde: string; winst: string; valuta: string; leeftijd: number };
/** De laatste koers / winst op de jaarwinst en op de laatste twaalf maanden, met de dag van haar slotkoers: die kan ouder zijn dan vandaag. */
export type Actueel = { datum: string;
  /** `ouder`: door een ontbrekend jaarverslag ouder dan de winst in beide reeksen. */
  jaarwinst?: Laatste & { jaar: number; ouder: boolean };
  /** `geschat` geldt voor de verhouding, `winst_geschat` voor de winst per aandeel. */
  twaalf?: Laatste & { eind: string; geschat?: true; winst_geschat?: true } };

export const verhouding = (s: Splitsing) => `${getalOfDeel(s.nieuw)} voor ${getalOfDeel(s.oud)}`;
/** Hoe een splitsing een bedrag per aandeel omrekent. */
export const splitsstappen = (splitsingen: Splitsing[] = []) => splitsingen.map(s =>
  `${s.terug ? "×" : "÷"} ${miljoenen.format(Number(s.nieuw) / Number(s.oud))} voor de splitsing ${verhouding(s)} op ${dag(s.datum)}`);
export const berekend = (reeks: (Verhouding | undefined)[]) => reeks.some(v => v?.waarde != null);
const getal = (w: string | number) => percentage(Number(w));
const eps = (v?: Verhouding) => v?.winst?.waarde == null ? "\u2014" : perAandeel(v.winst.waarde, "").trim();
const stand = (v?: Verhouding) => !v?.niet_zinvol ? "open" : Number(v.winst!.waarde) < 0 ? "verlies" : "geen winst";
const OUDER = "ouder dan in beide reeksen";

/** De leeftijd van een winst in hele maanden. */
export const oud = (maanden: number, eenheid = maanden === 1 ? "maand" : "maanden") =>
  maanden ? `${maanden} ${eenheid} oud` : "minder dan een maand oud";

const [BOVEN, PLOT, REGEL, STRAAL] = [16, 190, 16, 6];

/** Koers / winst aan het eind van elk boekjaar op twee winsten, en de laatste. Liggend, met een regel per jaar, zodra
    twee waarden en hun winst niet naast elkaar in een kolom passen. */
export function Historiegrafiek({ historie: { jaren }, actueel }: { historie: Bekend; actueel?: Actueel }) {
  const [svg, breed] = useBreedte(640);
  const { jaarwinst, twaalf } = actueel ?? {};
  const rijen = [
    ...jaren.map(j => ({ kop: String(j.jaar), nu: false, geschat: false, open: j.voor?.waarde, dicht: j.waarde, leeg: stand(j), regels: [
      `${eps(j.voor)} \u2192 ${eps(j)}`,
      // Ontbreken beide punten om dezelfde reden, dan zegt het grijze vlak dat al.
      ...j.voor?.waarde == null && (j.waarde != null || stand(j.voor) !== stand(j)) ? [`jaar ervoor: ${stand(j.voor)}`] : [],
      ...j.waarde == null && j.voor?.waarde != null ? [`jaar zelf: ${stand(j)}`] : [],
      ...j.overgang?.map(s => `splitsing ${verhouding(s)}`) ?? []] })),
    ...actueel ? [{ kop: kort(actueel.datum), nu: true, geschat: !!twaalf?.geschat, open: jaarwinst?.waarde, dicht: twaalf?.waarde, leeg: "", regels: [
      ...jaarwinst ? [`${perAandeel(jaarwinst.winst, "").trim()} \u00b7 ${oud(jaarwinst.leeftijd, "mnd")}`] : [], ...jaarwinst?.ouder ? [OUDER] : [],
      ...twaalf ? [`${ongeveer({ geschat: twaalf.winst_geschat })}${perAandeel(twaalf.winst, "").trim()} \u00b7 ${oud(twaalf.leeftijd, "mnd")}`, `t/m ${kort(twaalf.eind)}`] : []] }] : [],
  ];
  const max = Math.max(...rijen.flatMap(r => [Number(r.open ?? 0), Number(r.dicht ?? 0)])) || 1;
  const ligt = breed / rijen.length < 130;
  const stap = rondeStap(max / (ligt ? 3 : 4));
  const raster = Array.from({ length: Math.floor(max / stap) + 1 }, (_, i) => i * stap);
  const rechts = ligt ? 48 : 0;
  // Liggend past de waarde links van het laagste laatste punt tussen de datum en dat punt; daarvoor schuift de nullijn zo nodig op.
  const deel = jaarwinst && twaalf ? Math.min(Number(jaarwinst.waarde), Number(twaalf.waarde)) / max : 1;
  const links = !ligt ? 36 : deel < 1 ? Math.max(96, (141 - deel * (breed - rechts)) / (1 - deel)) : 96;
  // De waarde loopt liggend naar rechts en staand omhoog.
  const op = (w: number) => ligt ? links + w / max * (breed - links - rechts) : BOVEN + (1 - w / max) * PLOT;
  const laatste = actueel ? Math.max(jaarwinst?.ouder ? 170 : twaalf ? 140 : 0, (breed - links) / rijen.length) : 0;
  const kolom = (breed - links - laatste) / jaren.length;
  const hoog = rijen.map(r => 34 + r.regels.length * REGEL);
  const begin = (i: number) => ligt ? 20 + hoog.slice(0, i).reduce((a, b) => a + b, 0) : links + i * kolom;
  const maat = (i: number) => ligt ? hoog[i]! : rijen[i]!.nu ? laatste : kolom;
  const hoogte = ligt ? begin(rijen.length) : BOVEN + PLOT + 32 + REGEL * Math.max(...rijen.map(r => r.regels.length)) + 8;
  const winst = (v?: Verhouding) => v?.winst?.waarde == null ? "" : `, verwaterde winst per aandeel ${perAandeel(v.winst.waarde, v.winst.valuta!)}`;

  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
    aria-label={`Koers / winst aan het eind van elk boekjaar. ${jaren.map(j => `${j.jaar}: op de winst van het jaar ervoor ${
      j.voor?.waarde ? getal(j.voor.waarde) : stand(j.voor)}${winst(j.voor)}; op die van het jaar zelf ${
      j.waarde ? getal(j.waarde) : stand(j)}${winst(j)}${
      j.overgang ? `; splitsing ${opsomming.format(j.overgang.map(verhouding))}` : ""}`).join(". ")}.${
      actueel ? ` ${dag(actueel.datum)}: ${[
        jaarwinst && `${getal(jaarwinst.waarde)}, verwaterde winst per aandeel ${perAandeel(jaarwinst.winst, jaarwinst.valuta)} over ${
          jaarwinst.jaar}, ${oud(jaarwinst.leeftijd)}${jaarwinst.ouder ? `, ${OUDER}` : ""}`,
        twaalf && `${twaalf.geschat ? "ongeveer " : ""}${getal(twaalf.waarde)}, ${twaalf.winst_geschat ? "geschatte " : ""}winst per aandeel ${perAandeel(twaalf.winst, twaalf.valuta)} over twaalf maanden tot en met ${
          dag(twaalf.eind)}, ${oud(twaalf.leeftijd)}`].filter(Boolean).join("; ")}.` : ""}`}>
    {rijen.map((r, i) => r.nu && <rect key={r.kop} className={styles.nieuwstejaar} rx={8}
      {...ligt ? { x: 0, y: begin(i), width: breed, height: maat(i) } : { x: begin(i), y: 0, width: maat(i), height: hoogte }}/>)}
    {raster.map(w => ligt ? <g key={w}>
      {/* Alleen ter hoogte van de punten: de regels eronder lopen over de volle breedte. */}
      {rijen.map((r, i) => <line key={r.kop} x1={op(w)} x2={op(w)} y1={begin(i) + 5} y2={begin(i) + 28} className={w ? styles.raster : styles.nullijn}/>)}
      <text x={op(w)} y={12} textAnchor="middle">{w.toLocaleString("nl-NL")}</text>
    </g> : <g key={w}>
      <line x1={links} x2={breed} y1={op(w)} y2={op(w)} className={w ? styles.raster : styles.nullijn}/>
      <text x={links - 8} y={op(w) + 4} textAnchor="end">{w.toLocaleString("nl-NL")}</text>
    </g>)}
    {rijen.map((r, i) => {
      const [open, dicht] = [r.open, r.dicht].map(w => w == null ? undefined : Number(w));
      const dwars = ligt ? begin(i) + 18 : begin(i) + maat(i) / 2;
      const plek = (w: number) => ligt ? [op(w), dwars] as const : [dwars, op(w)] as const;
      const vet = r.nu ? styles.vet : undefined;
      const tekst = ligt ? 6 : dwars;
      const kopregel = ligt ? dwars + 4 : BOVEN + PLOT + 24;
      // Staand staat het open punt links en het dichte rechts; liggend staat elke waarde aan de buitenkant van haar punt.
      const label = (w: number, naarLinks: boolean, schatting = false) => {
        const [x, y] = plek(w);
        return <text x={x + (naarLinks ? -11 : 11)} y={y + 4} textAnchor={naarLinks ? "end" : "start"} className={`${styles.waardelabel} ${vet ?? ""}`}>{ongeveer({ geschat: schatting })}{getal(w)}</text>;
      };
      return <g key={r.kop}>
        {open == null && dicht == null && <>
          <rect className={styles.ontbreekvlak} {...ligt ? { x: links, y: dwars - 12, width: breed - links, height: 24 }
            : { x: begin(i) + 4, y: BOVEN, width: maat(i) - 8, height: PLOT }}/>
          <text x={ligt ? (links + breed) / 2 : dwars} y={ligt ? dwars + 4 : BOVEN + PLOT / 2 + 4} textAnchor="middle" className={styles.ontbreektekst}>{r.leeg}</text>
        </>}
        {open != null && dicht != null && <Pijl van={plek(open)} naar={plek(dicht)} schatting={r.geschat}/>}
        {dicht != null && <circle cx={plek(dicht)[0]} cy={plek(dicht)[1]} r={STRAAL} className={r.geschat ? styles.geschatpunt : styles.dichtpunt}/>}
        {open != null && <circle cx={plek(open)[0]} cy={plek(open)[1]} r={STRAAL} className={styles.openpunt}/>}
        {open != null && label(open, (!r.nu || dicht != null) && (!ligt || dicht != null && open <= dicht))}
        {dicht != null && label(dicht, ligt && open != null && dicht < open, r.geschat)}
        <g textAnchor={ligt ? "start" : "middle"}>
          <text x={tekst} y={kopregel} className={vet ?? styles.naam}>{r.kop}</text>
          {r.regels.map((regel, n) => <text key={regel} x={tekst} y={kopregel + (n + 1) * REGEL + (ligt ? 4 : 0)}>{regel}</text>)}
        </g>
      </g>;
    })}
  </svg>;
}

/** Van de oude naar de nieuwe winst, gestreept naar een schatting; te dicht bijeen voor een pijlpunt blijft alleen de lijn. */
function Pijl({ van: [x1, y1], naar: [x2, y2], schatting }: { van: readonly [number, number]; naar: readonly [number, number]; schatting: boolean }) {
  const afstand = Math.hypot(x2 - x1, y2 - y1);
  const [rx, ry] = [(x2 - x1) / (afstand || 1), (y2 - y1) / (afstand || 1)];
  const hoek = (terug: number, opzij: number) => `${x2 - rx * terug - ry * opzij},${y2 - ry * terug + rx * opzij}`;
  return <>
    <line x1={x1} y1={y1} x2={x2} y2={y2} className={styles.verschuiving} strokeDasharray={schatting ? "4 3" : undefined}/>
    {afstand > 2 * STRAAL + 12 && <polygon points={[hoek(STRAAL, 0), hoek(STRAAL + 10, 5), hoek(STRAAL + 10, -5)].join(" ")} className={styles.dichtpunt}/>}
  </>;
}

/** 21 dec 2026, zodat de datum in één kolom past. */
const kort = (datum: string) =>
  new Intl.DateTimeFormat("nl-NL", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(new Date(`${datum}T00:00:00Z`));

/** De twee reeksen met de jaren die meetellen. */
const reeksenVan = (h: Bekend) => ([["de winst van het jaar ervoor", h.voor, h.jaren.filter(j => j.voor?.waarde)],
  ["de winst van het jaar zelf", h, h.jaren.filter(j => j.waarde)]] as const).map(([wat, spreiding, jaren]) => ({ wat, spreiding, jaren: jaren.map(j => j.jaar) }));

const teWeinig = (wat: string, jaren: string) => jaren
  ? `Op ${wat} is koers / winst alleen te berekenen voor ${jaren}, te weinig voor een laagste, middelste en hoogste waarde`
  : `Op ${wat} is koers / winst voor geen van deze boekjaren te berekenen`;

/** Beide reeksen als band voor de tegel. Heeft er maar één genoeg jaren, dan zegt `reden` waarom de andere ontbreekt. */
export function historiebanden(h: Historie): { banden: Band[]; reden?: string } {
  if (h.reden !== undefined) return { banden: [] };
  const reeksen = reeksenVan(h).toReversed();
  const banden = reeksen.flatMap(({ wat, spreiding: s, jaren }) => s.mediaan
    ? [{ naam: `Op ${wat}`, laagste: s.laagste!, mediaan: s.mediaan, hoogste: s.hoogste!, jaren }] : []);
  const mist = banden.length === 1 && reeksen.find(r => !r.spreiding.mediaan);
  return { banden, reden: mist ? teWeinig(mist.wat, jarenreeks(mist.jaren)) : undefined };
}

/** Wat de grafiek laat zien, in één zin, zonder een van beide reeksen te kiezen. */
export function historiezin(h: Bekend) {
  const reeksen = reeksenVan(h).map(({ wat, spreiding, jaren }) => ({
    wat, jaren: jarenreeks(jaren),
    tussen: spreiding.mediaan && `tussen ${getal(spreiding.laagste!)} en ${getal(spreiding.hoogste!)}, met ongeveer ${getal(spreiding.mediaan)} in het midden` }));
  const [voor, zelf] = reeksen as [typeof reeksen[0], typeof reeksen[0]];
  if (voor.tussen && zelf.tussen && voor.jaren === zelf.jaren)
    return `Aan het eind van de boekjaren ${voor.jaren} lag koers / winst op ${voor.wat} ${voor.tussen}; op ${zelf.wat} ${zelf.tussen}.`;
  const delen = reeksen.map(r => r.tussen ? `Op ${r.wat} lag koers / winst aan het eind van de boekjaren ${r.jaren} ${r.tussen}`
    : teWeinig(r.wat, r.jaren));
  return `${delen[0]}; ${klein(delen[1]!)}.`;
}

/** De jaren met een ontbrekend punt, per reden. Vervallen beide punten om dezelfde reden, dan staat die er één keer. */
export function zonderPunt(jaren: Boekjaar[]) {
  const regel = (v: Verhouding | undefined, wat: string) => v?.reden
    ? [`op de winst van ${wat}${v.winst?.waarde != null ? ` (${perAandeel(v.winst.waarde, v.winst.valuta!)})` : ""}: ${klein(v.reden)}`] : [];
  return perTekst(jaren.flatMap(j => (!j.voor || !j.niet_zinvol && j.voor.reden === j.reden ? j.reden ? [j.reden] : []
    : [...regel(j.voor, "het jaar ervoor"), ...regel(j, "het jaar zelf")]).map((tekst): [string, string] => [String(j.jaar), tekst])));
}

/** De winst per aandeel staat in de valuta van het verslag; wisselt die, dan staat zij per jaar erbij. */
export function winstvaluta(jaren: Boekjaar[]) {
  const munten = new Map(jaren.flatMap(j => [...j.voor ? [[j.voor.jaar, j.voor.winst?.valuta] as const] : [], [j.jaar, j.winst?.valuta] as const])
    .filter(([, valuta]) => valuta));
  const per = perTekst([...munten].map(([jaar, valuta]) => [String(jaar), valuta!]));
  return per.length > 1 ? per.map(([reeks, valuta]) => `${valuta} (${reeks})`).join(", ") : per[0]?.[1];
}
