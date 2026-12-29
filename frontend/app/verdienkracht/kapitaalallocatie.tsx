import type { ReactNode } from "react";
import type { Aandeelhoudersbron, Aandeelhoudersjaar, Kapitaalallocatie as Allocatie, Uitkomst } from "./model";
import { useBreedte } from "./grafieken";
import { groeitekst } from "./groei";
import { ontbreekt, Tegel } from "./kerncijfers";
import { Groeistaven } from "./minigrafiek";
import { dagen, gemeld, klein, lengtetekst, metTeken, miljoen, percentage, perTekst } from "./notatie";
import { postnamen } from "./namen";
import { verhouding } from "../prijshistorie";
import { miljoenbedrag, WINST, Winstbron } from "../prijstabel";
import { Bespreek } from "../dialoog/kaarten";
import { AlleenScherm, reeksregel, useTekstvorm } from "../tekstvorm";
import { beeld, cijfer } from "../cijferkenmerk";
import styles from "../verdienkracht.module.css";

type Compleet = Required<Omit<Allocatie, "reden">>;
type Jaarbedragen = Aandeelhoudersjaar;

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
        <p className={styles.allocatienoot}><strong>Let op:</strong> {compleet.voorbehoud.join(" ")}</p>
        <p className="muted">{AANTAL}: {herkomstregel(analyse, compleet)}</p>
      </> : <><div className={styles.ontbreekt}>Ontbreekt</div><p>{p.reden}</p></>}
    </div>
    {compleet && <Bedragen analyse={analyse} p={compleet}/>}
  </div>;
}

type Onzeker = { onzeker?: boolean; ruim?: boolean };
const geschat = (u: Onzeker) => !!(u.onzeker || u.ruim);
const circa = (u: Onzeker) => geschat(u) ? "≈ " : "";
/** Een verandering met teken; wat op nul afrondt, krijgt geen teken. */
function verandering(waarde: string, decimalen = 1) {
  const getal = Number(waarde), tekst = percentage(Math.abs(getal), decimalen);
  return `${/[1-9]/.test(tekst) ? metTeken(getal, tekst) : tekst}%`;
}
/** Het aantal in miljoenen met één decimaal en zijn status. */
const aantaltekst = ({ aantal: a }: Jaarbedragen) => a.waarde == null ? "open"
  : `${a.grens ? `${a.grens} ` : circa(a)}${percentage(Number(a.waarde) / 1e6)}`;
const grenstekst = (grens: string | null | undefined, open: string) => grens == null ? open : verandering(grens, 0);
const maattekst = (m: Jaarbedragen["maat"], decimalen = 0) => m.verlies ? "verlies" : m.waarde == null ? "open"
  : `${m.grens ? "≥ " : ""}${percentage(Number(m.waarde), decimalen)}%`;

/** De verandering van het deel per aandeel, of niets als zij open is. */
export const deeltekst = ({ deel, reden }: NonNullable<Allocatie["keten"]>) => reden ? undefined
  : deel.onbeslist ? `niet vast te stellen · tussen ${grenstekst(deel.grenzen?.[0], "onbekend")} en ${grenstekst(deel.grenzen?.[1], "onbekend")}`
    : `${circa(deel)}${verandering(deel.groei!)}`;

/** Waarom een getal openblijft: per reden de boekjaren, en wat alleen voor de hele periode geldt. */
function openredenen({ jaren, totaal }: Compleet) {
  const begin = jaren[0]!.aantal.reden;
  const soorten: [string, (j: Jaarbedragen) => string | undefined][] = [
    ["Aantal aandelen", j => j.aantal.reden],
    // Een open aantal in dit jaar of het beginjaar staat hierboven al.
    ["Mijn deel per aandeel", j => j.deel.reden === j.aantal.reden || j.deel.reden === begin ? undefined : j.deel.reden],
    ["Betaald voor inkoop", j => j.inkoop.reden],
    ["Winst voor aandeelhouders", j => j.winst.reden],
    ["Inkoop als deel van de winst", j => j.maat.reden]];
  const perJaar = soorten.flatMap(([naam, reden]) => perTekst(jaren.flatMap(j => reden(j) ? [[String(j.jaar), reden(j)!] as [string, string]] : []))
    .map(([boekjaren, tekst]) => `${naam} open in ${boekjaren} · ${tekst}`));
  const periode = new Set([totaal.inkoop.reden, totaal.winst.reden, totaal.maat.reden]);
  return [...perJaar, ...[...periode].flatMap(r => r && !jaren.some(j => j.inkoop.reden === r || j.winst.reden === r) ? [`Hele periode open · ${r}`] : [])];
}

/** De drie stappen op een verhoudingsschaal: groei vermenigvuldigt, dus lengtes tellen pas op na de logaritme. */
function Keten({ p: { keten, jaren, voorbehoud } }: { p: Compleet }) {
  const alsTekst = useTekstvorm();
  const { winst, moederwinst, deel, per_aandeel, reden } = keten;
  const log = (groei?: string) => groei == null ? undefined : Math.log(1 + Number(groei) / 100);
  const [w, e] = [log(winst.groei), log(per_aandeel.groei)];
  const [laag, hoog] = [Math.min(0, w ?? 0, e ?? 0), Math.max(0, w ?? 0, e ?? 0)];
  const plaats = (x: number) => `${(x - laag) / (hoog - laag || 1) * 100}%`;
  const [begin, eind] = [jaren[0]!, jaren.at(-1)!];
  const rijen = [
    { naam: "Winst van het bedrijf", begrip: `Groei van de winst voor ${keten.soort === "gewoon" ? "gewone " : ""}aandeelhouders`,
      uit: [begin.jaar, eind.jaar].map(jaar => ["aandeelhouder", winstnaam(keten), jaar] as const), daling: (w ?? 0) < 0, bij: [`voor ${keten.soort === "gewoon" ? "gewone " : ""}aandeelhouders`,
      moederwinst && `voor alle aandeelhouders van de moeder: ${groeitekst(moederwinst) ?? moederwinst.woorden ?? "open"}`],
      van: 0, tot: w, tekst: groeitekst(winst) ?? winst.woorden ?? "open", geschat: winst.geschat, soort: "" },
    // Het eigen teken: door afronding kan een kleine stijging op de schaal net omlaag wijzen.
    { naam: "Mijn deel per aandeel", daling: Number(deel.groei) < 0, bij: [`aantal aandelen ${aantaltekst(begin)} → ${aantaltekst(eind)} miljoen${
      aantalverandering(deel) ? `, ${aantalverandering(deel)}` : ""}`],
      van: w ?? 0, tot: reden || deel.onbeslist ? undefined : e, soort: styles.ketendeel,
      tekst: deeltekst(keten) ?? "open" },
    { naam: "Winst per aandeel", begrip: "Groei van de winst per aandeel", uit: [["groei", "Winst per aandeel", begin.jaar], ["groei", "Winst per aandeel", eind.jaar]] as const, daling: (e ?? 0) < 0, bij: ["de uitkomst"], van: 0, tot: e, tekst: groeitekst(per_aandeel) ?? per_aandeel.woorden ?? "open", geschat: per_aandeel.geschat, soort: "" },
  ];
  if (alsTekst) return <ul>{rijen.map(r => <li key={r.naam}>{r.naam} ({r.bij.filter(Boolean).join("; ")}): {r.tekst}</li>)}</ul>;
  return <ul className={`${styles.groeirijen} ${styles.keten}`}>{rijen.map(({ naam, begrip, uit, daling, bij, van, tot, tekst, geschat, soort }, i) => {
    const [links, rechts] = [Math.min(van, tot ?? van), Math.max(van, tot ?? van)];
    const uitkomst = i === 2;
    // Mijn deel per aandeel staat per jaar bij de bedragen.
    return <li key={naam} {...begrip && cijfer(begrip, `${begin.jaar}–${eind.jaar}`, { uit: uit && [...uit], tekst, geschat, status: tot != null && "berekend",
      voorbehoud: voorbehoud.join(" ") })}>
      <div>{uitkomst ? <strong>{naam}</strong> : naam}{bij.map(b => b && <small key={b} className="muted">{b}</small>)}</div>
      <div className={styles.groeispoor}><div>
        <i className={styles.groeinul} style={{ left: plaats(0) }}/>
        {tot != null && <i className={`${styles.groeistaaf} ${uitkomst ? "" : soort || styles.ketenwinst}${daling ? ` ${styles.groeidaling}` : ""}`}
          style={{ left: plaats(links), width: `${(rechts - links) / (hoog - laag || 1) * 100}%` }}/>}
        {/* De tweede stap begint waar de eerste eindigt en eindigt waar de uitkomst eindigt. */}
        {i === 1 && tot != null && <><i className={`${styles.verbinding} ${styles.omhoog}`} style={{ left: plaats(van) }}/>
          <i className={`${styles.verbinding} ${styles.omlaag}`} style={{ left: plaats(tot) }}/></>}
        <span className={`${styles.groeilabel}${tot == null ? ` ${styles.ketenopen}` : ""}`} style={{ left: plaats(tot == null ? 0 : Math.max(0, rechts)) }}>
          {uitkomst && tot != null ? <strong>{tekst}</strong> : tekst}</span>
      </div></div>
    </li>;
  })}</ul>;
}

/** Eén conclusie; blijft zij open, dan de reden met het verschil in groei. */
function Vaststelling({ p }: { p: Compleet }) {
  const [voor, kern, na] = conclusiedelen(p);
  return <p>{voor}<strong>{kern}</strong>{na}</p>;
}
const conclusiedelen = ({ keten, conclusie: [voor, kern, na] }: Compleet) => [voor && `${voor} `, kern, [
  na && `${na.startsWith(",") ? "" : " "}${na}`, keten.reden && ` ${keten.reden}`,
  keten.verschil && ` De groei van de winst per aandeel ligt ${percentage(Math.abs(Number(keten.verschil)))} procentpunt ${
    Number(keten.verschil) < 0 ? "lager" : "hoger"} dan die van de winst.`].filter(Boolean).join("")] as const;

/** Deze kaart in één tegel: de groei per aandeel tegenover die van het bedrijf, met de conclusie en de herkomst van de kaart. */
export function Aandeelhouderstegel({ analyse, periode }: Uitkomst & { periode: number }) {
  const p = analyse.kapitaalallocatie?.perioden[periode];
  if (!p) return null;
  const vast = { naam: "Winst per aandeel", link: ["#aandeelhouder", "Groei per aandeel"] as [string, string], periode: p.van != null && `${p.van} → ${p.tot}` };
  if (!p.keten) return <Tegel {...vast} getal={ontbreekt} vergelijking={p.reden} status={[]}/>;
  const compleet = p as Compleet;
  const { winst, per_aandeel, deel } = compleet.keten;
  const [bedrijf, aandeel] = [groeitekst(winst), groeitekst(per_aandeel)];
  const aantal = aantalverandering(deel), herkomst = herkomstregel(analyse, compleet);
  const lengte = winst.lengte ?? per_aandeel.lengte;
  return <Tegel {...vast} getal={aandeel ? <strong>{aandeel}</strong> : <span className={styles.ontbreekt}>{per_aandeel.woorden ?? "open"}</span>}
    beeld={bedrijf && aandeel && <Groeistaven label={`Groei van ${p.van} naar ${p.tot} vanaf dezelfde nullijn. ${winstnaam(compleet.keten)}: ${bedrijf}. Winst per aandeel: ${aandeel}.`}
      staven={[["het bedrijf", Number(winst.groei), bedrijf], ["per aandeel", Number(per_aandeel.groei), aandeel]]}/>}
    vergelijking={conclusiedelen(compleet).join("")}
    status={[...aantal ? [`${AANTAL} ${aantal}`, herkomst] : [`${AANTAL}: ${herkomst}`],
      lengte && `beperkt vergelijkbaar: ${lengtetekst(compleet.van, compleet.tot, lengte)}`]}/>;
}

const AANTAL = "Aantal aandelen";
const winstnaam = ({ soort }: Compleet["keten"]) => `Winst voor ${soort === "gewoon" ? "gewone " : ""}aandeelhouders`;
/** De verandering van het aantal aandelen, of niets als zij niet vaststaat. */
const aantalverandering = (deel: Compleet["keten"]["deel"]) => deel.aantal != null && !deel.onbeslist ? `${circa(deel)}${verandering(deel.aantal)}` : undefined;

/** De bron van het aantal aandelen, in één regel. */
function herkomstregel(analyse: Uitkomst["analyse"], { methode, jaren, keten }: Compleet) {
  const splitsing = jaren.some(j => analyse.groei?.winst_per_aandeel[j.jaar]?.splitsingen?.length);
  const status = methode === "gemeld" ? "gemeld" : jaren.some(j => j.aantal.grens) ? "hoogstens (≤), afgeleid" : `${jaren.some(j => j.aantal.onzeker) ? "≈ " : ""}afgeleid`;
  const afgerond = keten.winst.geschat || keten.per_aandeel.geschat || jaren.some(j => j.aantal.ruim || j.deel.ruim);
  return [`${status}${splitsing ? ", omgerekend voor de splitsing" : ""}, gemiddeld over het jaar`,
    afgerond && `≈ ${jaren.some(j => j.aantal.onzeker) ? "ook " : ""}door afronding in het verslag`].filter(Boolean).join(" · ");
}

const LINKS = 158, RECHTS = 76;

/** Per boekjaar het deel per aandeel met het aantal, en de inkoop als deel van de winst met het bedrag. */
function Verloop({ p }: { p: Compleet }) {
  const { van, jaren, totaal } = p;
  // Eén valuta staat in de kop; verschillen de jaren, dan staat zij bij elk bedrag.
  const munten = [...new Set(jaren.flatMap(j => j.inkoop.valuta ?? []))];
  const valuta = munten.length === 1 ? ` ${munten[0]}` : "";
  const alsTekst = useTekstvorm();
  const [ref, breed] = useBreedte<HTMLDivElement>(760);
  const kolom = (breed - LINKS - RECHTS) / jaren.length;
  // In een smalle kolom valt de decimaal weg.
  const decimalen = kolom < 70 ? 0 : 1;
  const deeltekst = (j: Jaarbedragen, n = decimalen) => j.jaar === van ? "begin" : j.deel.groei == null ? "open" : `${j.deel.ruim ? "≈ " : ""}${verandering(j.deel.groei, n)}`;
  const aantal = (j: Jaarbedragen) => j.aantal.waarde == null ? "open" : `${j.aantal.grens ? "≤ " : circa(j.aantal)}${miljoen(j.aantal.waarde)}`;
  const eigenmunt = (u: Compleet["totaal"]["inkoop"]) => munten.length > 1 && u.waarde != null ? u.valuta : undefined;
  const kaal = (u: Compleet["totaal"]["inkoop"]) => u.waarde == null ? "open" : `${u.grens ? "≥ " : ""}${miljoen(u.waarde)}`;
  const betaald = (u: Compleet["totaal"]["inkoop"]) => [kaal(u), eigenmunt(u)].filter(Boolean).join(" ");
  const marge = (j: Jaarbedragen) => j.deel.ruim ? ` (tussen ${grenstekst(j.deel.grenzen?.[0], "onbekend")} en ${grenstekst(j.deel.grenzen?.[1], "onbekend")})` : "";
  const beschrijving = [
    `Mijn deel per aandeel sinds ${van} · ${reeksregel(jaren.map(j => [j.jaar, deeltekst(j, 1) + marge(j)]))}`,
    `Aantal aandelen in miljoenen, gemiddeld over het jaar · ${reeksregel(jaren.map(j => [j.jaar, aantaltekst(j) + (j.aantal.verlies && j.aantal.waarde != null ? ", zonder mogelijke aandelen" : "")]))}`,
    `Inkoop als deel van de winst · ${reeksregel(jaren.map(j => [j.jaar, maattekst(j.maat)]))}; hele periode: ${maattekst(totaal.maat)}`,
    `Betaald voor inkoop in miljoenen${valuta} · ${reeksregel(jaren.map(j => [j.jaar, betaald(j.inkoop)]))}; hele periode: ${betaald(totaal.inkoop)}`,
    ...openredenen(p)];
  if (alsTekst) return <ul>{beschrijving.map(regel => <li key={regel}>{regel}</li>)}</ul>;

  // Zonder ruimte voor leesbare waarden krijgt elk boekjaar één regel.
  if (kolom < 62) return <div ref={ref} className={styles.allocatiejaren}><table>
    <caption className="visually-hidden">Verloop per boekjaar</caption>
    <thead><tr><th><span className="visually-hidden">Boekjaar</span></th><th scope="col">Mijn deel<br/>sinds {van}</th><th scope="col">Aandelen<br/>miljoen</th>
      <th scope="col">Inkoop<br/>van winst</th><th scope="col">Betaald<br/>mln{valuta}</th></tr></thead>
    <tbody>{jaren.map(j => <tr key={j.jaar}><th scope="row">{j.jaar}</th>
      <td {...j.jaar !== van && beeld("Groei van mijn deel per aandeel", `${van}–${j.jaar}`)}>{deeltekst(j, 1)}{j.deel.ruim && <small>{grenstekst(j.deel.grenzen?.[0], "?")} tot {grenstekst(j.deel.grenzen?.[1], "?")}</small>}</td>
      <td {...beeld("Aantal aandelen", j.jaar)}>{aantal(j)}{j.aantal.verlies && j.aantal.waarde != null && <small>verliesjaar</small>}</td><td>{maattekst(j.maat)}</td>
      <td {...beeld("Betaald voor inkoop", j.jaar)}>{kaal(j.inkoop)}{eigenmunt(j.inkoop) && <small>{j.inkoop.valuta}</small>}</td></tr>)}
      <tr><th scope="row">periode</th><td/><td/><td>{maattekst(totaal.maat)}</td><td>{betaald(totaal.inkoop)}</td></tr></tbody>
  </table></div>;

  const PLOT = 80;
  const waarden = jaren.flatMap(j => j.deel.groei == null ? [] : [Number(j.deel.groei), ...j.deel.ruim ? j.deel.grenzen!.flatMap(g => g == null ? [] : [Number(g)]) : []]);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  // Minstens vijftien procentpunt, zodat een kleine verandering klein oogt.
  const schaal = PLOT / Math.max(15, hoog - laag);
  const nul = 28 + hoog * schaal;
  const onder = Math.max(nul - laag * schaal + (laag < 0 ? 22 : 6), 52);
  const [aantalregel, scheiding] = [onder + 20, onder + 44];
  const maten = jaren.flatMap(j => j.maat.waarde == null ? [] : [Number(j.maat.waarde)]);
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
  const zonderDeel = waarden.length === 0, zonderInkoop = jaren.every(j => j.inkoop.waarde == null);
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
      const g = j.deel.groei == null ? undefined : Number(j.deel.groei);
      const rand = j.deel.ruim ? j.deel.grenzen!.map(w => w == null ? undefined : nul - Number(w) * schaal) : [];
      const min = g != null && g < 0;
      const m = j.maat.waarde == null ? undefined : Number(j.maat.waarde);
      const label = maatlabel(m ?? 0);
      return <g key={j.jaar}>
        {g != null && <rect x={x(i) - staaf / 2} width={staaf} y={min ? nul : nul - g * schaal} height={Math.max(1, Math.abs(g) * schaal)} rx={2}
          className={j.deel.ruim ? styles.deelruim : min ? styles.deeldaling : nieuwste ? styles.deelnu : styles.deelstaaf}/>}
        {rand[0] != null && rand[1] != null && <path d={`M${x(i) - 5} ${rand[0]}h10M${x(i) - 5} ${rand[1]}h10M${x(i)} ${rand[0]}V${rand[1]}`} className={styles.margelijn}/>}
        {!zonderDeel && <text x={x(i)} y={min ? Math.max(nul - g * schaal, rand[0] ?? 0) + 15 : Math.min(nul - (g ?? 0) * schaal, rand[1] ?? nul) - 7} textAnchor="middle" className={klasse} {...j.jaar !== van && beeld("Groei van mijn deel per aandeel", `${van}–${j.jaar}`)}>{deeltekst(j)}</text>}
        <text x={x(i)} y={aantalregel} textAnchor="middle" className={klasse} {...beeld("Aantal aandelen", j.jaar)}>{aantal(j)}</text>
        {j.aantal.verlies && j.aantal.waarde != null && <text x={x(i)} y={aantalregel + 14} textAnchor="middle">verliesjaar</text>}
        {m != null && <rect x={x(i) - staaf / 2} width={staaf} y={inkoopnul - hoogte(m)} height={Math.max(1, hoogte(m))} rx={2} className={nieuwste ? styles.deelnu : styles.deelstaaf}/>}
        {!zonderInkoop && <><text x={x(i)} y={label.y} textAnchor="middle" className={label.erin ? nieuwste ? `${styles.vet} ${styles.opdonker}` : styles.oplicht : klasse}>{maattekst(j.maat)}</text>
          <text x={x(i)} y={inkoopnul + 18} textAnchor="middle" className={klasse} {...beeld("Betaald voor inkoop", j.jaar)}>{betaald(j.inkoop)}</text></>}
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
  const { totaal, methode } = p;
  const som = (u: Compleet["totaal"]["inkoop"]) => u.waarde == null ? `open${u.reden ? ` (${klein(u.reden).replace(/\.$/, "")})` : ""}`
    : `${u.grens ? `${u.grens} ` : ""}${miljoenbedrag(u.waarde)} ${u.valuta}`;
  return <AlleenScherm><details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="card-b">
      <p className="muted">Het aantal aandelen is het gewogen gemiddelde over het boekjaar en is verwaterd: ook mogelijke aandelen tellen mee. Het kan daardoor
        afwijken van de stand van vandaag op <strong>Prijs</strong>. Mijn deel per aandeel = aantal in {p.van} / aantal in het jaar − 1.
        {methode === "afgeleid" && " Aantal = winst voor gewone aandeelhouders / verwaterde winst per aandeel, omdat het begin- of eindjaar geen totaal meldt."}
        {" "}Inkoop als deel van de winst = betaalde inkoop / winst voor aandeelhouders × 100%.</p>
      <p>{p.van}–{p.tot} · inkoop {som(totaal.inkoop)} · winst voor aandeelhouders {som(totaal.winst)} · {maattekst(totaal.maat, 1)}
        {totaal.maat.reden && ` · ${totaal.maat.reden}`}</p>
      {p.jaren.toReversed().map(j => <Boekjaar key={j.jaar} j={j} p={p} analyse={analyse} bron={analyse.kapitaalallocatie!.boekjaren[j.jaar]!}/>)}
    </div>
  </details></AlleenScherm>;
}

function Boekjaar({ j, p, analyse, bron }: Uitkomst & { j: Jaarbedragen; p: Compleet; bron: Aandeelhoudersbron }) {
  const { aantal, deel } = j;
  const { teller, moederwinst, inkoop, valuta } = bron;
  const bedrag = (w?: string) => `${miljoenbedrag(w!)} ${valuta}`;
  const eigen = teller?.waarde != null && teller.status === "bewezen";
  return <section className={styles.kasbron}>
    <h3>{j.jaar}{bron.start && bron.eind && ` · ${dagen(bron.start, bron.eind)}`}</h3>
    <ul>
      <li {...cijfer("Winst voor aandeelhouders", j.jaar, { status: moederwinst.waarde != null && "gerapporteerd" })}>Winst voor aandeelhouders · {moederwinst.waarde == null ? `open · ${moederwinst.reden}` : bedrag(moederwinst.waarde)}
        {moederwinst.feiten && <Bron naam={`winst voor aandeelhouders ${j.jaar}`}>
          {moederwinst.groepswinst && <p>Het verslag meldt geen winst voor minderheden. De {klein(postnamen(analyse).groepswinst)} is dan volledig voor de aandeelhouders.</p>}
          {moederwinst.feiten.map(f => <Winstbron key={f.begrip} feit={f}/>)}</Bron>}</li>
      {eigen && <li {...cijfer("Winst voor gewone aandeelhouders", j.jaar, { status: (teller.feiten?.length ?? 0) > 1 ? "afgeleid uit meerdere posten" : "gerapporteerd" })}>Winst voor gewone aandeelhouders · {bedrag(teller.waarde)}
        <Bron naam={`winst voor gewone aandeelhouders ${j.jaar}`}>{teller.feiten?.map(f => <div key={f.begrip}>{f.teken === -1 && <p><strong>Afgetrokken</strong></p>}<Winstbron feit={f}/></div>)}
          {teller.verloop && <><p>Het hele jaar bestond het eigen vermogen van de aandeelhouders alleen uit gewoon kapitaal en reserves. De kolommen{" "}
            {teller.verloop.kolommen.map((k, i) => <span key={k}>{i > 0 && ", "}<code>{k}</code></span>)} tellen aan het begin en het einde op tot het totaal
            en sluiten op alle gemelde mutaties. Daarom telt de hele winst van de aandeelhouders voor gewone aandeelhouders.</p>
            {teller.verloop.feiten.map(f => <Winstbron key={f.eind} feit={f}/>)}</>}</Bron></li>}
      <li {...cijfer("Aantal aandelen", j.jaar, { geschat: aantal.waarde != null && !aantal.grens && geschat(aantal), voorbehoud: aantal.waarde != null && "Gewogen gemiddelde over het boekjaar, verwaterd." })}>Aantal aandelen · {aantal.waarde == null ? `open · ${aantal.reden}` : `${aantaltekst(j)} miljoen aandelen · ${p.methode === "gemeld" ? "rechtstreeks gemeld" : "afgeleid"}`}
        {aantal.verlies && aantal.waarde != null && " · door het verlies tellen mogelijke aandelen niet mee"}
        {aantal.waarde != null && <Aantalbron j={j} p={p} analyse={analyse} bron={bron}/>}</li>
      {j.jaar !== p.van && <li {...cijfer("Groei van mijn deel per aandeel", `${p.van}–${j.jaar}`, { uit: [["aandeelhouder", "Aantal aandelen", p.van], ["aandeelhouder", "Aantal aandelen", j.jaar]], status: deel.groei != null && "berekend uit de aantallen aandelen", geschat: deel.groei != null && geschat(deel),
        voorbehoud: [`Berekend als aantal in ${p.van} / aantal in ${j.jaar} − 1.`, ...p.voorbehoud].join(" ") })}><span data-naam="">Mijn deel per aandeel sinds {p.van} · </span>{deel.groei == null ? `open · ${deel.reden}`
        : `${circa(deel)}${verandering(deel.groei, 2)} · aantal aandelen ${verandering(deel.aantal!, 2)}`}
        {deel.grenzen && ` · door afronding tussen ${deel.grenzen[0] == null ? "onbekend" : verandering(deel.grenzen[0], 2)} en ${deel.grenzen[1] == null ? "onbekend" : verandering(deel.grenzen[1], 2)}`}</li>}
      <li {...cijfer("Betaald voor inkoop", j.jaar, { status: j.inkoop.waarde != null && ((inkoop.feiten?.length ?? 0) > 1 ? "afgeleid uit meerdere posten" : "gerapporteerd") })}>Betaald voor inkoop · {j.inkoop.waarde == null ? `open · ${j.inkoop.reden}` : `${miljoenbedrag(j.inkoop.waarde)} ${j.inkoop.valuta} · vóór verrekening van uitgifte`}
        {j.maat.reden && ` · deel van de winst open · ${j.maat.reden}`}
        {(j.maat.waarde != null || j.maat.verlies) && ` · ${j.maat.verlies ? "verlies, dus geen percentage" : `${maattekst(j.maat, 1)} van de winst (berekend)`}`}
        {!!(inkoop.feiten?.length || inkoop.mogelijk?.length || inkoop.uitleg) && <Bron naam={`inkoop ${j.jaar}`}>
          {inkoop.verslag && <p>Volgens {inkoop.verslag}.</p>}{inkoop.uitleg && <p>{inkoop.uitleg}</p>}
          {inkoop.feiten?.map(f => <Winstbron key={f.begrip} feit={f}/>)}
          {inkoop.mogelijk?.map(f => <div key={f.begrip}><p><strong>Kan deze betaling bevatten</strong></p><Winstbron feit={f}/></div>)}
          {inkoop.bevestiging?.map(f => <div key={f.begrip}><p><strong>Bevestigd door</strong></p><Winstbron feit={f}/></div>)}</Bron>}</li>
    </ul>
  </section>;
}

/** De gemelde of afgeleide herkomst van het aantal, met de status van de teller en de splitsingen. */
function Aantalbron({ j, p, analyse, bron }: Uitkomst & { j: Jaarbedragen; p: Compleet; bron: Aandeelhoudersbron }) {
  const w = analyse.groei!.winst_per_aandeel[j.jaar];
  const splitsingen = w?.splitsingen ?? [];
  const { teller, aantal: feit } = bron;
  const factoren = splitsingen.map(s => ` × ${Number(s.nieuw)} / ${Number(s.oud)}`).join("");
  const afgeleid = p.methode === "afgeleid";
  return <Bron naam={`aantal aandelen ${j.jaar}`}>
    {afgeleid && teller && w?.gemeld ? <>
      <p>Berekening · {miljoenbedrag(teller.waarde!)} {bron.valuta} / {gemeld(w.gemeld, w.valuta!)}{factoren} = {aantaltekst(j)} miljoen aandelen</p>
      {j.aantal.grens && j.aantal.hoog && <p>De afronding kan de bovengrens zelf verhogen tot {percentage(Number(j.aantal.hoog) / 1e6)} miljoen. Het werkelijke aantal kan lager zijn.</p>}
      {j.aantal.laag && <p>De afronding van de gebruikte bedragen laat {percentage(Number(j.aantal.laag) / 1e6)} tot {j.aantal.hoog ? percentage(Number(j.aantal.hoog) / 1e6) : "onbekend"} miljoen toe.</p>}
      {teller.status === "onzeker" && <p>Het verslag meldt geen winst voor gewone aandeelhouders en geen vergoeding op andere eigenvermogensinstrumenten. Het
        bewijst ook niet dat die er niet is. De berekening gaat uit van geen vergoeding.</p>}
      {teller.aanwijzing && <><p><strong>Niet afgetrokken</strong><br/>Dit bedrag wijst op andere eigenvermogensinstrumenten. Uit de verankering en de rekenrelaties blijkt niet
        dat het een vergoeding aan de houders daarvan is. Daarom is het aantal een bovengrens.</p><Winstbron feit={teller.aanwijzing}/></>}
      {teller.feiten?.map(f => <Winstbron key={f.begrip} feit={f}/>)}
      <p>{WINST}{bron.alle_soorten && ", gemeld zonder uitsplitsing naar soort: zij geldt voor alle soorten aandelen samen"}</p>
      {w.feit && <Winstbron feit={w.feit}/>}
    </> : feit && <><Winstbron feit={feit.feit}/>
      {factoren && <p>Berekening · {percentage(Number(feit.waarde) / 1e6, 3)} miljoen{factoren} = {percentage(Number(j.aantal.waarde) / 1e6, 3)} miljoen aandelen</p>}</>}
    {splitsingen.map(s => <div key={s.datum}><p>Omgerekend voor de splitsing van {verhouding(s)}, zoals de winst per aandeel. Het jaarverslag over {s.verslag} meldt die verhouding.</p>
      <Winstbron feit={s.feit}/></div>)}
  </Bron>;
}

function Bron({ naam, children }: { naam: string; children: ReactNode }) {
  return <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
    <div className={styles.herkomstblok}>{children}</div></details>;
}
