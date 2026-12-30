import { Fragment } from "react";
import type { Aandeelhoudersjaar, Kapitaalallocatie as Allocatie, Uitkomst } from "./model";
import { useBreedte } from "./grafieken";
import { ontbreekt, Tegel } from "./kerncijfers";
import { Groeistaven } from "./minigrafiek";
import { dagen, klein, metTeken, miljoen, ongeveer, percentage, verschil } from "./notatie";
import { Grenzen } from "./bronverantwoording";
import { feitregel, miljoenbedrag, Winstbron } from "../prijstabel";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { AlleenScherm, reeksregel, useTekstvorm } from "../tekstvorm";
import { grenswoord, isOpen, metStatus, type Uitkomstcijfer } from "../cijfer";
import { beeld, jaargrens, plaats, voorbehoudregels, type Uit } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

type Compleet = Required<Omit<Allocatie, "reden">>;
type Jaarbedragen = Aandeelhoudersjaar;
type Stap = "winst" | "per_aandeel";
type Jaarveld = keyof Jaarbedragen["cijfers"];

/** De groei van de winst, van het deel per aandeel en van de winst per aandeel, met wat er naar inkoop ging. */
export function Kapitaalallocatie({ analyse, periode }: Uitkomst & { periode: number }) {
  const p = analyse.kapitaalallocatie?.perioden[periode];
  if (!p) return null;
  const compleet = p.keten ? p as Compleet : undefined;
  return <div className="card" id="aandeelhouder">
    <div className="card-h"><h2>Komt de groei bij mij als aandeelhouder aan?</h2><Bespreek kaart="aandeelhouder"/></div>
    <div className="card-b">
      {compleet ? <>
        <p className="muted">{p.van} naar {p.tot}</p>
        <Keten p={compleet}/>
        <Vaststelling p={compleet}/>
        <Verloop p={compleet}/>
        <Grenzen regels={voorbehoudregels(analyse, compleet.jaren.map(j => j.jaar), Object.values(GRENSPAD))}/>
        <p className={styles.allocatienoot}><strong>Let op:</strong> {compleet.voorbehoud.join(" ")}</p>
        <p className="muted">{compleet.jaren[0]!.cijfers.aantal.begrip}: {compleet.zinnen.aantal}</p>
      </> : <><div className={styles.ontbreekt}>Ontbreekt</div><p>{p.reden}</p></>}
    </div>
    {compleet && <Bedragen analyse={analyse} p={compleet}/>}
  </div>;
}

/** Een verandering met teken; wat op nul afrondt, krijgt geen teken. */
function verandering(waarde: string, decimalen = 1) {
  const getal = Number(waarde), tekst = percentage(Math.abs(getal), decimalen);
  return `${/[1-9]/.test(tekst) ? metTeken(getal, tekst) : tekst}%`;
}
/** Het aantal in miljoenen met één decimaal en zijn status. */
const aantaltekst = ({ cijfers: { aantal: a } }: Jaarbedragen) => a.waarde == null ? "open" : `${a.grens ? grenswoord(a) : ongeveer(a)}${percentage(Number(a.waarde) / 1e6)}`;
const grenstekst = (grens: string | null | undefined, open: string) => grens == null ? open : verandering(grens, 0);
const maattekst = (m: Uitkomstcijfer, decimalen = 0) => m.woorden ?? (m.waarde == null ? "open" : `${m.grens ? "≥ " : ""}${percentage(Number(m.waarde), decimalen)}%`);
/** Een verandering in woorden, of niets als zij open is. */
const veranderingtekst = (c: Uitkomstcijfer, decimalen?: number) => c.woorden ?? (c.waarde == null ? undefined : `${ongeveer(c)}${verandering(c.waarde, decimalen)}`);

/** De verandering van het deel per aandeel, of niets als zij open is. */
export const deeltekst = ({ cijfers: { deel } }: NonNullable<Allocatie["keten"]>) =>
  isOpen(deel) ? undefined : [veranderingtekst(deel), ...deel.kort ?? []].join(" · ");

/** Waar het voorbehoud bij een jaarbedrag staat. */
const GRENSPAD = { winst: "moederwinst", gewoon: "teller", inkoop: "inkoop" } as const;
/** De winst waarmee de groei rekent: die van alle of van de gewone aandeelhouders. */
const winstbegrip = ({ keten: { soort }, jaren }: Compleet) => (soort === "gewoon" && jaren.at(-1)!.cijfers.gewoon || jaren.at(-1)!.cijfers.winst).begrip;
const plek = ({ begrip }: Uitkomstcijfer, jaar: string | number) => `aandeelhouder|${begrip}|${jaar}`;
/** De groei van een winst houdt haar teken, ook als zij op nul afrondt. */
const stapwaarde = (c: Uitkomstcijfer) => c.woorden ?? (c.waarde == null ? "open" : `${ongeveer(c)}${verschil(c.waarde)}`);

/** De waarde van een jaarcijfer in woorden, zonder haar status. */
function jaarwaarde(veld: Jaarveld, c: Uitkomstcijfer) {
  if (isOpen(c)) return "open";
  if (veld === "maat") return maattekst(c, 1);
  if (veld === "deel") return veranderingtekst(c, 2)!;
  if (veld === "aantal") return `${c.grens ? grenswoord(c) : ongeveer(c)}${percentage(Number(c.waarde) / 1e6)} miljoen ${c.eenheid}`;
  return `${grenswoord(c)}${ongeveer(c)}${miljoenbedrag(c.waarde!)} ${c.eenheid}`;
}
/** Welk deel van de winst naar inkoop ging. Is een van beide bedragen open, dan staat de reden daar al. */
function maatdeel({ inkoop, winst, maat }: Jaarbedragen["cijfers"]) {
  if (isOpen(maat)) return isOpen(inkoop) || isOpen(winst) ? undefined : `deel van de winst open · ${maat.reden}`;
  return maat.woorden ? maat.reden : `${maattekst(maat, 1)} van de winst${maat.status ? ` (${maat.status})` : ""}`;
}
const JAARVELDEN = ["winst", "gewoon", "aantal", "deel", "inkoop"] as const;

/** De cijfers van de kaart in woorden, voor het cijferpakket en het gesprek: rechtstreeks uit de uitkomst. */
export function aandeelcijferlijst(analyse: Uitkomst["analyse"], periode: number): Lijstcijfer[] {
  const a = analyse.kapitaalallocatie?.perioden[periode];
  if (!a?.keten) return [];
  const p = a as Compleet, { van, tot, keten: { cijfers: stappen } } = p, kaart = KAARTEN.aandeelhouder[1];
  const voorbehoud = (zinnen: string[] = []) => [...new Set(zinnen)].filter(Boolean).map(zin => `Voorbehoud · ${zin}`);
  const item = (c: Uitkomstcijfer, jaar: string | number, waarde: string, bij: (string | undefined)[], uitleg: string[], uit?: Uit): Lijstcijfer => ({
    id: plek(c, jaar), kaart, begrip: c.begrip, jaar: String(jaar), geschat: !!c.geschat, uit,
    tekst: isOpen(c) ? "open" : metStatus([waarde, ...bij].filter(Boolean).join(" · "), c), vooraan: isOpen(c) && c.reden ? [c.reden] : undefined,
    toelichting: [...isOpen(c) ? bij.filter(b => b != null) : [], ...uitleg] });
  const groei = (["winst", "per_aandeel"] as const).map(stap => item(stappen[stap], `${van}–${tot}`, stapwaarde(stappen[stap]), [], voorbehoud(stappen[stap].voorbehoud),
    [van, tot].map(jaar => stap === "winst" ? ["aandeelhouder", winstbegrip(p), jaar] as const : ["groei", "per_aandeel", jaar] as const)));
  return [...groei, ...p.jaren.toReversed().flatMap(({ jaar, cijfers }) => JAARVELDEN.flatMap((veld): Lijstcijfer[] => {
    const c = cijfers[veld];
    if (!c) return [];
    const grens = veld in GRENSPAD ? jaargrens(analyse, GRENSPAD[veld as keyof typeof GRENSPAD], jaar)?.split("\n") : [];
    return [item(c, veld === "deel" ? `${van}–${jaar}` : jaar, jaarwaarde(veld, c), [...c.kort ?? [], ...veld === "inkoop" ? [maatdeel(cijfers)] : []],
      [...herkomstregels(c), ...voorbehoud([...c.voorbehoud ?? [], ...grens ?? []])],
      veld === "deel" ? [van, jaar].map(j => ["aandeelhouder", cijfers.aantal.begrip, j] as const) : undefined)];
  }))];
}
/** De herkomst in regels. Een post zonder rol staat zo in het verslag en spreekt voor zich. */
const herkomstregels = ({ herkomst: h }: Uitkomstcijfer) => [...h?.regels ?? [], ...h?.groepen?.flatMap(({ kop, posten }) => posten.flatMap(({ zinnen, feiten }) => [...zinnen,
  ...kop && feiten.length ? [`${kop}: ${feiten.map(feitregel).join("; ")}`] : feiten.flatMap(f => f.rol ? [`${f.rol}: ${feitregel(f)}`] : [])])) ?? []];

/** De drie stappen op een verhoudingsschaal: groei vermenigvuldigt, dus lengtes tellen pas op na de logaritme. */
function Keten({ p }: { p: Compleet }) {
  const alsTekst = useTekstvorm();
  const { keten: { cijfers }, jaren } = p;
  const { winst, moederwinst, deel, aantal, per_aandeel } = cijfers;
  const log = ({ waarde }: Uitkomstcijfer) => waarde == null ? undefined : Math.log(1 + Number(waarde) / 100);
  const [w, e] = [log(winst), log(per_aandeel)];
  const [laag, hoog] = [Math.min(0, w ?? 0, e ?? 0), Math.max(0, w ?? 0, e ?? 0)];
  const plaatsOp = (x: number) => `${(x - laag) / (hoog - laag || 1) * 100}%`;
  const [begin, eind] = [jaren[0]!, jaren.at(-1)!];
  const rijen: { naam: string; stap?: Stap; daling: boolean; bij: (string | undefined)[]; van: number; tot?: number; tekst: string; soort?: string }[] = [
    { naam: "Winst van het bedrijf", stap: "winst", daling: (w ?? 0) < 0, bij: [winst.basis, moederwinst && `${moederwinst.basis}: ${stapwaarde(moederwinst)}`],
      van: 0, tot: w, tekst: stapwaarde(winst) },
    // Het eigen teken: door afronding kan een kleine stijging op de schaal net omlaag wijzen.
    { naam: deel.begrip, daling: Number(deel.waarde) < 0, bij: [`aantal aandelen ${aantaltekst(begin)} → ${aantaltekst(eind)} miljoen${aantal ? `, ${veranderingtekst(aantal)}` : ""}`],
      van: w ?? 0, tot: deel.waarde == null ? undefined : e, soort: styles.ketendeel, tekst: deeltekst(p.keten) ?? "open" },
    { naam: "Winst per aandeel", stap: "per_aandeel", daling: (e ?? 0) < 0, bij: ["de uitkomst"], van: 0, tot: e, tekst: stapwaarde(per_aandeel) },
  ];
  if (alsTekst) return <ul>{rijen.map(r => <li key={r.naam}>{r.naam} ({r.bij.filter(Boolean).join("; ")}): {r.tekst}</li>)}</ul>;
  return <ul className={`${styles.groeirijen} ${styles.keten}`}>{rijen.map(({ naam, stap, daling, bij, van, tot, tekst, soort }, i) => {
    const [links, rechts] = [Math.min(van, tot ?? van), Math.max(van, tot ?? van)];
    const uitkomst = i === 2;
    // Mijn deel per aandeel staat per jaar bij de bedragen.
    return <li key={naam} {...stap && plaats(plek(cijfers[stap], `${begin.jaar}–${eind.jaar}`), tekst)}>
      <div>{uitkomst ? <strong>{naam}</strong> : naam}{bij.map(b => b && <small key={b} className="muted">{b}</small>)}</div>
      <div className={styles.groeispoor}><div>
        <i className={styles.groeinul} style={{ left: plaatsOp(0) }}/>
        {tot != null && <i className={`${styles.groeistaaf} ${uitkomst ? "" : soort || styles.ketenwinst}${daling ? ` ${styles.groeidaling}` : ""}`}
          style={{ left: plaatsOp(links), width: `${(rechts - links) / (hoog - laag || 1) * 100}%` }}/>}
        {/* De tweede stap begint waar de eerste eindigt en eindigt waar de uitkomst eindigt. */}
        {i === 1 && tot != null && <><i className={`${styles.verbinding} ${styles.omhoog}`} style={{ left: plaatsOp(van) }}/>
          <i className={`${styles.verbinding} ${styles.omlaag}`} style={{ left: plaatsOp(tot) }}/></>}
        <span className={`${styles.groeilabel}${tot == null ? ` ${styles.ketenopen}` : ""}`} style={{ left: plaatsOp(tot == null ? 0 : Math.max(0, rechts)) }}>
          {uitkomst && tot != null ? <strong>{tekst}</strong> : tekst}</span>
      </div></div>
    </li>;
  })}</ul>;
}

/** Eén conclusie; blijft zij open, dan de reden met het verschil in groei. */
function Vaststelling({ p: { zinnen: { conclusie: [voor, kern, na] } } }: { p: Compleet }) {
  return <p>{voor}<strong>{kern}</strong>{na}</p>;
}

/** Deze kaart in één tegel: de groei per aandeel tegenover die van het bedrijf, met de conclusie en de herkomst van de kaart. */
export function Aandeelhouderstegel({ analyse, periode }: Uitkomst & { periode: number }) {
  const p = analyse.kapitaalallocatie?.perioden[periode];
  if (!p) return null;
  const vast = { naam: "Winst per aandeel", link: ["#aandeelhouder", "Groei per aandeel"] as [string, string], periode: p.van != null && `${p.van} → ${p.tot}` };
  if (!p.keten) return <Tegel {...vast} getal={ontbreekt} vergelijking={p.reden} status={[]}/>;
  const compleet = p as Compleet, { zinnen } = compleet;
  const { winst, per_aandeel, aantal } = compleet.keten.cijfers;
  const beide = winst.waarde != null && per_aandeel.waarde != null, [bedrijf, aandeel] = [stapwaarde(winst), stapwaarde(per_aandeel)];
  const naam = compleet.jaren[0]!.cijfers.aantal.begrip;
  return <Tegel {...vast} getal={per_aandeel.waarde != null ? <strong>{aandeel}</strong> : <span className={styles.ontbreekt}>{aandeel}</span>}
    beeld={beide && <Groeistaven label={`Groei van ${p.van} naar ${p.tot} vanaf dezelfde nullijn. ${winstbegrip(compleet)}: ${bedrijf}. Winst per aandeel: ${aandeel}.`}
      staven={[["het bedrijf", Number(winst.waarde), bedrijf], ["per aandeel", Number(per_aandeel.waarde), aandeel]]}/>}
    vergelijking={zinnen.conclusie.join("")}
    status={[...aantal ? [`${naam} ${veranderingtekst(aantal)}`, zinnen.aantal] : [`${naam}: ${zinnen.aantal}`], zinnen.lengte]}/>;
}

const LINKS = 158, RECHTS = 76;

/** Per boekjaar het deel per aandeel met het aantal, en de inkoop als deel van de winst met het bedrag. */
function Verloop({ p }: { p: Compleet }) {
  const { van, jaren, totaal: { cijfers: totaal } } = p;
  // Eén valuta staat in de kop; verschillen de jaren, dan staat zij bij elk bedrag.
  const munten = [...new Set(jaren.flatMap(j => j.cijfers.inkoop.eenheid ?? []))];
  const valuta = munten.length === 1 ? ` ${munten[0]}` : "";
  const alsTekst = useTekstvorm();
  const [ref, breed] = useBreedte<HTMLDivElement>(760);
  const kolom = (breed - LINKS - RECHTS) / jaren.length;
  // In een smalle kolom valt de decimaal weg.
  const decimalen = kolom < 70 ? 0 : 1;
  const deel = ({ cijfers: { deel: c } }: Jaarbedragen, n = decimalen) => c ? veranderingtekst(c, n) ?? "open" : "begin";
  const aantal = ({ cijfers: { aantal: c } }: Jaarbedragen) => c.waarde == null ? "open" : `${c.grens ? "≤ " : ongeveer(c)}${miljoen(c.waarde)}`;
  /** In een verliesjaar tellen mogelijke aandelen niet mee. */
  const zonderMogelijke = ({ cijfers: { aantal: c } }: Jaarbedragen) => !!c.kort;
  const eigenmunt = (c: Uitkomstcijfer) => munten.length > 1 && c.waarde != null ? c.eenheid : undefined;
  const kaal = (c: Uitkomstcijfer) => c.waarde == null ? "open" : `${c.grens ? "≥ " : ""}${miljoen(c.waarde)}`;
  const betaald = (u: Uitkomstcijfer) => [kaal(u), eigenmunt(u)].filter(Boolean).join(" ");
  const marge = (j: Jaarbedragen) => j.deel.ruim ? ` (tussen ${grenstekst(j.deel.grenzen?.[0], "onbekend")} en ${grenstekst(j.deel.grenzen?.[1], "onbekend")})` : "";
  const beschrijving = [
    `Mijn deel per aandeel sinds ${van} · ${reeksregel(jaren.map(j => [j.jaar, deel(j, 1) + marge(j)]))}`,
    `Aantal aandelen in miljoenen, gemiddeld over het jaar · ${reeksregel(jaren.map(j => [j.jaar, aantaltekst(j) + (zonderMogelijke(j) ? ", zonder mogelijke aandelen" : "")]))}`,
    `Inkoop als deel van de winst · ${reeksregel(jaren.map(j => [j.jaar, maattekst(j.cijfers.maat)]))}; hele periode: ${maattekst(totaal.maat)}`,
    `Betaald voor inkoop in miljoenen${valuta} · ${reeksregel(jaren.map(j => [j.jaar, betaald(j.cijfers.inkoop)]))}; hele periode: ${betaald(totaal.inkoop)}`,
    ...p.zinnen.open];
  if (alsTekst) return <ul>{beschrijving.map(regel => <li key={regel}>{regel}</li>)}</ul>;

  // Zonder ruimte voor leesbare waarden krijgt elk boekjaar één regel.
  if (kolom < 62) return <div ref={ref} className={styles.allocatiejaren}><table>
    <caption className="visually-hidden">Verloop per boekjaar</caption>
    <thead><tr><th><span className="visually-hidden">Boekjaar</span></th><th scope="col">Mijn deel<br/>sinds {van}</th><th scope="col">Aandelen<br/>miljoen</th>
      <th scope="col">Inkoop<br/>van winst</th><th scope="col">Betaald<br/>mln{valuta}</th></tr></thead>
    <tbody>{jaren.map(j => <tr key={j.jaar}><th scope="row">{j.jaar}</th>
      <td {...j.cijfers.deel && beeld(j.cijfers.deel.begrip, `${van}–${j.jaar}`)}>{deel(j, 1)}{j.deel.ruim && <small>{grenstekst(j.deel.grenzen?.[0], "?")} tot {grenstekst(j.deel.grenzen?.[1], "?")}</small>}</td>
      <td {...beeld(j.cijfers.aantal.begrip, j.jaar)}>{aantal(j)}{zonderMogelijke(j) && <small>verliesjaar</small>}</td><td>{maattekst(j.cijfers.maat)}</td>
      <td {...beeld(j.cijfers.inkoop.begrip, j.jaar)}>{kaal(j.cijfers.inkoop)}{eigenmunt(j.cijfers.inkoop) && <small>{j.cijfers.inkoop.eenheid}</small>}</td></tr>)}
      <tr><th scope="row">periode</th><td/><td/><td>{maattekst(totaal.maat)}</td><td>{betaald(totaal.inkoop)}</td></tr></tbody>
  </table></div>;

  const PLOT = 80;
  const waarden = jaren.flatMap(j => j.cijfers.deel?.waarde == null ? [] : [Number(j.cijfers.deel?.waarde), ...j.deel.ruim ? j.deel.grenzen!.flatMap(g => g == null ? [] : [Number(g)]) : []]);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  // Minstens vijftien procentpunt, zodat een kleine verandering klein oogt.
  const schaal = PLOT / Math.max(15, hoog - laag);
  const nul = 28 + hoog * schaal;
  const onder = Math.max(nul - laag * schaal + (laag < 0 ? 22 : 6), 52);
  const [aantalregel, scheiding] = [onder + 20, onder + 44];
  const maten = jaren.flatMap(j => j.cijfers.maat.waarde == null ? [] : [Number(j.cijfers.maat.waarde)]);
  const top = Math.max(100, Number(totaal.maat.waarde ?? 0), ...maten);
  const inkoopnul = scheiding + 32 + PLOT;
  const hoogte = (w: number) => w / top * PLOT;
  const alles = inkoopnul + 46;
  // Een waarde die de lijn van de winst zou raken, staat in haar staaf.
  const maatlabel = (w: number) => {
    const boven = inkoopnul - hoogte(w) - 6, lijn = inkoopnul - hoogte(100);
    return boven > lijn - 3 && boven - 11 < lijn + 3 ? { y: Math.max(inkoopnul - hoogte(w), lijn + 3) + 15, erin: true } : { y: boven, erin: false };
  };
  const x = (i: number) => LINKS + (i + 0.5) * kolom;
  const staaf = Math.min(56, kolom * 0.5);
  const totaallabel = maatlabel(Number(totaal.maat.waarde ?? 0));
  const slot = breed - RECHTS / 2 + 4;
  const zonderDeel = waarden.length === 0, zonderInkoop = jaren.every(j => j.cijfers.inkoop.waarde == null);
  return <div ref={ref} className={styles.allocatie}><svg viewBox={`0 0 ${breed} ${alles}`} height={alles} className={styles.index} role="img" aria-label={beschrijving.join(". ")}>
    <defs><pattern id="deel-daling" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="6" height="6" className={styles.deelgrond}/><rect width="1.5" height="6" className={styles.deelstreep}/></pattern></defs>
    <rect x={LINKS + (jaren.length - 1) * kolom + 2} y={4} width={kolom - 4} height={alles - 4} rx={8} className={styles.nieuwstejaar}/>
    <text x={0} y={18} className={styles.vet}>Mijn deel per aandeel</text><text x={0} y={34}>sinds {van}</text>
    {jaren.some(j => j.deel.ruim) && <text x={0} y={50}>streep = afrondingsmarge</text>}
    {zonderDeel ? <Openvlak breed={breed} y={14} hoogte={onder - 20} tekst="open"/> : <line x1={LINKS} x2={breed - RECHTS} y1={nul} y2={nul} className={styles.nullijn}/>}
    <text x={0} y={aantalregel - 6}>aantal aandelen, miljoen</text><text x={0} y={aantalregel + 9}>gemiddeld over het jaar</text>
    <line x1={0} x2={breed} y1={scheiding} y2={scheiding} className={styles.deellijn}/>
    <text x={0} y={scheiding + 26} className={styles.vet}>Inkoop als deel</text><text x={0} y={scheiding + 42} className={styles.vet}>van de winst</text>
    {!zonderInkoop && <text x={0} y={scheiding + 58}>streeplijn = de winst</text>}
    {!zonderInkoop && <text x={0} y={inkoopnul + 18}>betaald, miljoen{valuta}</text>}
    {jaren.map((j, i) => {
      const nieuwste = i === jaren.length - 1;
      const klasse = nieuwste ? styles.vet : undefined;
      const g = j.cijfers.deel?.waarde == null ? undefined : Number(j.cijfers.deel?.waarde);
      const rand = j.deel.ruim ? j.deel.grenzen!.map(w => w == null ? undefined : nul - Number(w) * schaal) : [];
      const min = g != null && g < 0;
      const m = j.cijfers.maat.waarde == null ? undefined : Number(j.cijfers.maat.waarde);
      const label = maatlabel(m ?? 0);
      return <g key={j.jaar}>
        {g != null && <rect x={x(i) - staaf / 2} width={staaf} y={min ? nul : nul - g * schaal} height={Math.max(1, Math.abs(g) * schaal)} rx={2}
          className={j.deel.ruim ? styles.deelruim : min ? styles.deeldaling : nieuwste ? styles.deelnu : styles.deelstaaf}/>}
        {rand[0] != null && rand[1] != null && <path d={`M${x(i) - 5} ${rand[0]}h10M${x(i) - 5} ${rand[1]}h10M${x(i)} ${rand[0]}V${rand[1]}`} className={styles.margelijn}/>}
        {!zonderDeel && <text x={x(i)} y={min ? Math.max(nul - g * schaal, rand[0] ?? 0) + 15 : Math.min(nul - (g ?? 0) * schaal, rand[1] ?? nul) - 7} textAnchor="middle" className={klasse} {...j.cijfers.deel && beeld(j.cijfers.deel.begrip, `${van}–${j.jaar}`)}>{deel(j)}</text>}
        <text x={x(i)} y={aantalregel} textAnchor="middle" className={klasse} {...beeld(j.cijfers.aantal.begrip, j.jaar)}>{aantal(j)}</text>
        {zonderMogelijke(j) && <text x={x(i)} y={aantalregel + 14} textAnchor="middle">verliesjaar</text>}
        {m != null && <rect x={x(i) - staaf / 2} width={staaf} y={inkoopnul - hoogte(m)} height={Math.max(1, hoogte(m))} rx={2} className={nieuwste ? styles.deelnu : styles.deelstaaf}/>}
        {!zonderInkoop && <><text x={x(i)} y={label.y} textAnchor="middle" className={label.erin ? nieuwste ? `${styles.vet} ${styles.opdonker}` : styles.oplicht : klasse}>{maattekst(j.cijfers.maat)}</text>
          <text x={x(i)} y={inkoopnul + 18} textAnchor="middle" className={klasse} {...beeld(j.cijfers.inkoop.begrip, j.jaar)}>{betaald(j.cijfers.inkoop)}</text></>}
        <text x={x(i)} y={inkoopnul + 38} textAnchor="middle" className={klasse}>{j.jaar}</text>
      </g>;
    })}
    {zonderInkoop ? <Openvlak breed={breed} y={scheiding + 14} hoogte={PLOT + 18} tekst={`Open: ${klein(jaren.at(-1)!.inkoop.reden?.split(". ")[0] ?? "")}`}/> : <>
      <line x1={LINKS} x2={breed} y1={inkoopnul - hoogte(100)} y2={inkoopnul - hoogte(100)} className={styles.winstlijn}/>
      <line x1={breed - RECHTS + 4} x2={breed - RECHTS + 4} y1={scheiding + 14} y2={alles - 4} className={styles.deellijn}/>
      {totaal.maat.waarde != null && <rect x={slot - Math.min(staaf, 44) / 2} width={Math.min(staaf, 44)} y={inkoopnul - hoogte(Number(totaal.maat.waarde))}
        height={Math.max(1, hoogte(Number(totaal.maat.waarde)))} rx={2} className={styles.deelperiode}/>}
      <text x={slot} y={totaallabel.y} textAnchor="middle" className={totaallabel.erin ? `${styles.vet} ${styles.opvlak}` : styles.vet}>{maattekst(totaal.maat)}</text>
      <text x={slot} y={inkoopnul + 18} textAnchor="middle" className={styles.vet}>{betaald(totaal.inkoop)}</text>
      <text x={slot} y={inkoopnul + 38} textAnchor="middle" className={styles.vet}>periode</text>
    </>}
    <line x1={LINKS} x2={zonderInkoop ? breed - RECHTS : breed} y1={inkoopnul} y2={inkoopnul} className={styles.nullijn}/>
  </svg></div>;
}

function Openvlak({ breed, y, hoogte, tekst }: { breed: number; y: number; hoogte: number; tekst: string }) {
  return <><rect x={LINKS} y={y} width={breed - LINKS - RECHTS} height={hoogte} className={styles.ontbreekvlak}/>
    <text x={(LINKS + breed - RECHTS) / 2} y={y + hoogte / 2 + 4} textAnchor="middle" className={styles.ontbreektekst}>{tekst}</text></>;
}

/** Per boekjaar de bronbedragen, de berekening van het aantal en de inkoop. */
function Bedragen({ analyse, p }: Uitkomst & { p: Compleet }) {
  const { inkoop, winst, maat } = p.totaal.cijfers;
  const som = (c: Uitkomstcijfer) => c.waarde == null ? `open${c.reden ? ` (${klein(c.reden).replace(/\.$/, "")})` : ""}` : `${grenswoord(c)}${miljoenbedrag(c.waarde)} ${c.eenheid}`;
  return <AlleenScherm><details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="card-b">
      <p className="muted">Het aantal aandelen is het gewogen gemiddelde over het boekjaar en is verwaterd: ook mogelijke aandelen tellen mee. Het kan daardoor
        afwijken van de stand van vandaag op <strong>Prijs</strong>. Mijn deel per aandeel = aantal in {p.van} / aantal in het jaar − 1.
        {p.zinnen.methode && ` ${p.zinnen.methode}`}
        {" "}Inkoop als deel van de winst = betaalde inkoop / winst voor aandeelhouders × 100%.</p>
      <p>{p.van}–{p.tot} · inkoop {som(inkoop)} · winst voor aandeelhouders {som(winst)} · {maattekst(maat, 1)}
        {isOpen(maat) && !isOpen(inkoop) && !isOpen(winst) && ` · ${maat.reden}`}</p>
      {p.jaren.toReversed().map(j => <Boekjaar key={j.jaar} j={j} p={p} bron={analyse.kapitaalallocatie!.boekjaren[j.jaar]!}/>)}
    </div>
  </details></AlleenScherm>;
}

function Boekjaar({ j: { jaar, cijfers }, p, bron: { start, eind } }: { j: Jaarbedragen; p: Compleet; bron: { start?: string; eind?: string } }) {
  return <section className={styles.kasbron}>
    <h3>{jaar}{start && eind && ` · ${dagen(start, eind)}`}</h3>
    <ul>{JAARVELDEN.map(veld => {
      const c = cijfers[veld];
      if (!c) return null;
      const waarde = jaarwaarde(veld, c), naam = veld === "deel" ? `${p.keten.cijfers.deel.begrip} sinds ${p.van}` : c.begrip;
      return <li key={veld} {...plaats(plek(c, veld === "deel" ? `${p.van}–${jaar}` : jaar), waarde)}>
        {[naam, waarde, isOpen(c) ? c.reden : veld === "aantal" && c.status, ...c.kort ?? [], veld === "inkoop" && maatdeel(cijfers)].filter(Boolean).join(" · ")}
        {veld !== "deel" && <Bron naam={`${klein(c.begrip)} ${jaar}`} c={c}/>}</li>;
    })}</ul>
  </section>;
}

/** De herkomst van een cijfer: hoe het is berekend en elke post met zijn rol. */
function Bron({ naam, c: { herkomst: h } }: { naam: string; c: Uitkomstcijfer }) {
  return h && <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <div className={styles.herkomstblok}>{h.regels?.map(regel => <p key={regel}>{regel}</p>)}
      {h.groepen?.map((g, i) => <Fragment key={i}>{g.kop && <p><strong>{g.kop}</strong></p>}
        {g.posten.map((post, n) => <div key={n}>{post.zinnen.map(zin => <p key={zin}>{zin}</p>)}
          {post.feiten.map((f, m) => <Fragment key={m}>{f.rol && <p><strong>{f.rol}</strong></p>}<Winstbron feit={f}/></Fragment>)}</div>)}</Fragment>)}</div></details>;
}
