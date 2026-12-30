import { rondeStap, useBreedte } from "./verdienkracht/grafieken";
import { getalOfDeel, dag, groot, jarenreeks, klein, miljoenen, ongeveer, opsomming, perAandeel, percentage, perTekst } from "./verdienkracht/notatie";
import { bronregels } from "./bronnen";
import type { Uitkomstcijfer } from "./cijfer";
import { lijstcijfer, voorbehoudregel, type Cijferregel } from "./cijferregel";
import type { Band } from "./winstschaal";
import styles from "./verdienkracht.module.css";

/** `terug`: zit al in de koers en nog niet in de winst, dus de koers gaat terug naar de oude aandelenbasis. */
export type Splitsing = { datum: string; nieuw: string; oud: string; terug?: boolean };
type Grondslag = "zelf" | "ervoor";
/** Een boekjaareinde: koers / winst op de winst van het jaar zelf en van het jaar ervoor, en de bedragen waaruit zij volgt. */
export type Boekjaar = {
  jaar: number; eind?: string; zelf: Uitkomstcijfer; ervoor?: Uitkomstcijfer;
  invoer: Partial<Record<"slotkoers" | `winst_${Grondslag}` | `wisselkoers_${Grondslag}`, Uitkomstcijfer>>;
  /** Splitsingen die deze winst per aandeel wel bevat en die van het jaar ervoor niet. */
  overgang?: string[];
};
const WAARDEN = ["laagste", "middelste", "hoogste"] as const;
/** De drie waarden op één grondslag over de jaren die meetellen, of waarom zij ontbreken. */
type Spreiding = { basis: string; jaren: number[]; reden?: string } & Record<typeof WAARDEN[number], Uitkomstcijfer>;
/** De uitkomst van de kaart; `backend/aimm/analyse/historiekaart.py` vult haar. */
export type Historie = { reden: string; spreiding: Record<Grondslag, Spreiding> } | { reden?: undefined; jaren: Boekjaar[]; spreiding: Record<Grondslag, Spreiding>; /** Geldt voor elke berekende uitkomst. */ voorbehoud?: string[] };
type Bekend = Extract<Historie, { jaren: unknown }>;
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
export const berekend = (reeks: (Uitkomstcijfer | undefined)[]) => reeks.some(c => c?.waarde != null);
/** De tweede grondslag in een zin die de winst al noemt. */
export const nogmaals = (basis: string) => basis.replace("op de winst", "op die");
const getal = (w: string | number) => percentage(Number(w));
const eps = (winst?: Uitkomstcijfer) => winst?.waarde == null ? "\u2014" : perAandeel(winst.waarde, "").trim();
const stand = (c?: Uitkomstcijfer) => c?.woorden ?? "open";
const OUDER = "ouder dan in beide reeksen";

/** De leeftijd van een winst in hele maanden. */
export const oud = (maanden: number, eenheid = maanden === 1 ? "maand" : "maanden") =>
  maanden ? `${maanden} ${eenheid} oud` : "minder dan een maand oud";

const [BOVEN, PLOT, REGEL, STRAAL] = [16, 190, 16, 6];

/** Koers / winst aan het eind van elk boekjaar op twee winsten, en de laatste. Liggend, met een regel per jaar, zodra
    twee waarden en hun winst niet naast elkaar in een kolom passen. */
export function Historiegrafiek({ historie: { jaren, spreiding }, actueel }: { historie: Bekend; actueel?: Actueel }) {
  const [svg, breed] = useBreedte(640);
  const { jaarwinst, twaalf } = actueel ?? {};
  const rijen = [
    ...jaren.map(j => ({ kop: String(j.jaar), nu: false, geschat: false, open: j.ervoor?.waarde, dicht: j.zelf.waarde, leeg: stand(j.zelf), regels: [
      `${eps(j.invoer.winst_ervoor)} \u2192 ${eps(j.invoer.winst_zelf)}`,
      // Ontbreken beide punten om dezelfde reden, dan zegt het grijze vlak dat al.
      ...j.ervoor?.waarde == null && (j.zelf.waarde != null || stand(j.ervoor) !== stand(j.zelf)) ? [`jaar ervoor: ${stand(j.ervoor)}`] : [],
      ...j.zelf.waarde == null && j.ervoor?.waarde != null ? [`jaar zelf: ${stand(j.zelf)}`] : [],
      ...j.overgang?.map(s => `splitsing ${s}`) ?? []] })),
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
  const winst = (c?: Uitkomstcijfer) => c?.waarde == null ? "" : `, ${klein(c.begrip)} ${perAandeel(c.waarde, c.eenheid!)}`;

  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
    aria-label={`Koers / winst aan het eind van elk boekjaar. ${jaren.map(j => `${j.jaar}: ${spreiding.ervoor.basis} ${
      j.ervoor?.waarde ? getal(j.ervoor.waarde) : stand(j.ervoor)}${winst(j.invoer.winst_ervoor)}; ${nogmaals(spreiding.zelf.basis)} ${
      j.zelf.waarde ? getal(j.zelf.waarde) : stand(j.zelf)}${winst(j.invoer.winst_zelf)}${
      j.overgang ? `; splitsing ${opsomming.format(j.overgang)}` : ""}`).join(". ")}.${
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

/** Beide reeksen als band voor de tegel. Heeft er maar één genoeg jaren, dan zegt `reden` waarom de andere ontbreekt. */
export function historiebanden(h: Historie): { banden: Band[]; reden?: string } {
  if (h.reden !== undefined) return { banden: [] };
  const reeksen = [h.spreiding.zelf, h.spreiding.ervoor];
  const banden = reeksen.flatMap(({ basis, jaren, laagste, middelste, hoogste }) => laagste.waarde && middelste.waarde && hoogste.waarde
    ? [{ naam: groot(basis), laagste: laagste.waarde, mediaan: middelste.waarde, hoogste: hoogste.waarde, jaren }] : []);
  return { banden, reden: banden.length === 1 ? reeksen.find(r => r.reden)?.reden : undefined };
}

/** Wat de grafiek laat zien, in één zin, zonder een van beide reeksen te kiezen. */
export function historiezin({ spreiding }: Bekend) {
  const [ervoor, zelf] = [spreiding.ervoor, spreiding.zelf].map(({ basis, jaren, reden, laagste, middelste, hoogste }) => ({ basis, reden, jaren: jarenreeks(jaren),
    tussen: laagste.waarde && middelste.waarde && hoogste.waarde && `tussen ${getal(laagste.waarde)} en ${getal(hoogste.waarde)}, met ongeveer ${getal(middelste.waarde)} in het midden` })) as [Zindeel, Zindeel];
  if (ervoor.tussen && zelf.tussen && ervoor.jaren === zelf.jaren)
    return `Aan het eind van de boekjaren ${ervoor.jaren} lag koers / winst ${ervoor.basis} ${ervoor.tussen}; ${zelf.basis} ${zelf.tussen}.`;
  const deel = (r: Zindeel) => r.tussen ? `${groot(r.basis)} lag koers / winst aan het eind van de boekjaren ${r.jaren} ${r.tussen}` : r.reden ?? "";
  return `${deel(ervoor)}; ${klein(deel(zelf))}.`;
}
type Zindeel = { basis: string; reden?: string; jaren: string; tussen?: string };

/** De jaren met een ontbrekend punt, per reden. Vervallen beide punten om dezelfde reden, dan staat die er één keer. */
export function zonderPunt(jaren: Boekjaar[]) {
  const regel = (c: Uitkomstcijfer | undefined, winst?: Uitkomstcijfer) => c?.reden
    // Een uitkomst in woorden noemt de winst al in haar reden.
    ? [`${c.basis}${winst?.waarde != null && !c.woorden ? ` (${perAandeel(winst.waarde, winst.eenheid!)})` : ""}: ${klein(c.reden)}`] : [];
  return perTekst(jaren.flatMap(({ jaar, zelf, ervoor, invoer }) => (!ervoor || !zelf.woorden && ervoor.reden === zelf.reden ? zelf.reden ? [zelf.reden] : []
    : [...regel(ervoor, invoer.winst_ervoor), ...regel(zelf, invoer.winst_zelf)]).map((tekst): [string, string] => [String(jaar), tekst])));
}
/** De jaarwinsten die niet over alle activiteiten gaan; op het scherm staat dat bij de bedragen. */
export const winstbasis = (jaren: Boekjaar[]) => perTekst([...new Map(jaren.flatMap(({ invoer }) => [invoer.winst_ervoor, invoer.winst_zelf])
  .flatMap(c => c?.basis ? [[String(c.periode.jaar), c.basis] as [string, string]] : []))]);

/** De naam van de winst per aandeel met de valuta van het verslag; wisselt die, dan staat zij per jaar erbij. */
export function winstvaluta(jaren: Boekjaar[]) {
  const winsten = jaren.flatMap(({ invoer }) => [invoer.winst_ervoor, invoer.winst_zelf]);
  const munten = new Map(winsten.flatMap(c => c?.eenheid ? [[c.periode.jaar!, c.eenheid] as const] : []));
  const per = perTekst([...munten].map(([jaar, valuta]) => [String(jaar), valuta]));
  const valuta = per.length > 1 ? per.map(([reeks, munt]) => `${munt} (${reeks})`).join(", ") : per[0]?.[1];
  return valuta && `${klein(winsten.find(c => c?.eenheid)!.begrip)} in ${valuta}`;
}

// ---------------------------------------------------------------- de bedragen

/** Een regel van de tabel met de jaarwinst waarvan zij de herkomst uitklapt. */
export type Historieregel = Cijferregel & { winst?: Uitkomstcijfer };

/** Elk cijfer in de volgorde van de tabel: per boekjaar op beide winsten en daarna de spreiding. */
export function historieregels({ jaren, spreiding, voorbehoud }: Bekend): Historieregel[] {
  return [
    ...jaren.toReversed().flatMap(({ jaar, eind, invoer, ...v }) => (["zelf", "ervoor"] as const).flatMap((grondslag): Historieregel[] => {
      const c = v[grondslag], winst = invoer[`winst_${grondslag}`];
      return c ? [{ id: `prijshistorie|${grondslag}|${jaar}`, naam: c.begrip, cijfer: c, bij: eind && `boekjaar tot en met ${dag(eind)}`, winst,
        bedrag: c.waarde == null ? c.woorden : getal(c.waarde), regels: [...c.reden ? [c.reden] : [], ...c.herkomst?.stappen ?? []],
        uitleg: [...bronregels(winst?.herkomst), ...voorbehoudregel(c.voorbehoud), ...c.waarde == null ? [] : voorbehoudregel(voorbehoud)] }] : [];
    })),
    ...([["zelf", spreiding.zelf], ["ervoor", spreiding.ervoor]] as const).flatMap(([grondslag, s]): Historieregel[] => {
      const delen = WAARDEN.map(w => s[w]).filter(c => c.waarde != null);
      const bedragen = delen.map(c => percentage(Number(c.waarde), 2));
      // De status van de drie staat bij elk cijfer in de uitkomst; de regel noemt haar niet.
      return delen.length ? [{ id: `prijshistorie|spreiding|${grondslag}`, naam: groot(opsomming.format(delen.map(c => klein(c.begrip)))), cijfer: {}, bij: s.basis,
        bedrag: bedragen.join(" · "), bedragen, regels: [], uitleg: voorbehoudregel(voorbehoud) }] : [];
    })];
}
/** De cijfers van de kaart in woorden, voor het gesprek. */
export const historiecijfers = (h: Historie) => h.reden !== undefined ? [] : historieregels(h).map(r => lijstcijfer("prijshistorie", r));
