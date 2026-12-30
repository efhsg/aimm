import { Fragment } from "react";
import { bronregels, Bronnen } from "./bronnen";
import { grenswoord, type Punt, type Reeks } from "./cijfer";
import { lijstcijfer, plek, voorbehoudregel, type Cijferregel } from "./cijferregel";
import type { Uit } from "./cijferkenmerk";
import type { Zin } from "./koerscijfers";
import { Rij, Winstbron, feitregel, miljoenbedrag, type Feit } from "./prijstabel";
import { useBreedte } from "./verdienkracht/grafieken";
import { Tegel } from "./verdienkracht/kerncijfers";
import type { Kasmaat } from "./verdienkracht/model";
import { dag, groot, jarenreeks, klein, metTeken, miljoen, miljoenen, ongeveer, opsomming, perAandeel, percentage, perTekst, punt, terugvalzin } from "./verdienkracht/notatie";
import { Sluiting, bedragsom, procentsom, sluitzin } from "./verdienkracht/optelsom";
import { Bespreek } from "./dialoog/kaarten";
import { AlleenScherm, AlleenTekst } from "./tekstvorm";
import { Opbouwzinnen } from "./verdienkracht/herkomst";
import styles from "./verdienkracht.module.css";

/** Een deel van het uitkeringsrendement met zo nodig de kant waarnaar het begrensd is. */
type Uitkomst = { waarde?: string; status?: string; geschat?: true; grens?: string; reden?: string };
type Veld = "dividend" | "inkoop" | "som" | "kas" | "verschil" | "van_de_kas";
/** De invoer van `verschil` noemt de bedragen die de grafiek toont; bij teken 0 telt een bedrag niet mee. */
type Jaar = { jaar: number } & Record<Veld, Punt>;
export type Rekendag = { status?: string; datum?: string; koers?: string; wisselkoers?: string | null; terugval?: string; beurswaarde?: string; koersvaluta?: string;
  /** Waarom de beurswaarde, en dus elk rendement erop, een schatting is. */
  beurs_geschat?: string };
/** `backend/aimm/analyse/uitkeringskaart.py` vult haar. */
export type Uitkering = { reden: string; periode: { kas?: undefined; van_de_kas: Punt } } | {
  reden?: undefined; reeksen: Record<Veld, Reeks>; jaren: Jaar[];
  rendement: Uitkomst & Rekendag & { dividend?: Uitkomst; inkoop?: Uitkomst };
  /** `toelichting`: welke jaren niet in de som tellen en waarom. `redenen`: dezelfde jaren met de reden die de kaart al bij het jaar noemt. */
  periode: { som?: Punt; kas?: Punt; van_de_kas: Punt; toelichting: (Zin & { redenen?: Zin[] })[] };
  /** De jaren waarin vaststaat dat de uitkering groter was dan de kas. */
  groter: number[];
};
type Bekend = Extract<Uitkering, { reeksen: unknown }>;
type Kasrendement = { waarde?: string; geschat?: true; jaar?: number; grens?: string; kasmaat?: Kasmaat; gemiddeld?: { waarde?: string; geschat?: true; kasmaat?: Kasmaat } };

const SOORTEN = ["dividend", "inkoop"] as const;
const TEKEN: Record<string, string> = { minstens: "≥ ", hoogstens: "≤ " };
/** De bedragen waaruit een cijfer volgens Analyse volgt, en welke daarvan meetellen. */
const invoer = (c: Punt) => c.herkomst?.invoer?.map(({ pad, teken }) => ({ veld: pad.at(-1) as Veld, teken })) ?? [];
const meetellend = (c: Punt) => invoer(c).filter(({ teken }) => teken !== 0);
const uitInvoer = (c: Punt, jaar: number | "periode"): Uit => meetellend(c).map(({ veld }) => ["uitkering", veld, jaar] as const);
const open = (c: Punt) => c.waarde == null;
const met = (grens: string | undefined, tekst: string) => grens ? `${grens} ${tekst}` : tekst;
const kort = ({ grens }: Punt, tekst: string) => grens ? (TEKEN[grens] ?? `${grens} `) + tekst : tekst;
const getal = (c: Punt) => `${ongeveer(c)}${miljoen(c.waarde)}`;
const verschilgetal = (c: Punt) => `${ongeveer(c)}${metTeken(Number(c.waarde), miljoen(c.waarde).replace(/^\u2212/, ""))}`;
export const vanDeKas = (c: Punt) => `${grenswoord(c)}${ongeveer(c)}${percentage(Number(c.waarde), 0)}%`;
/** Hoe een reeks midden in een zin heet. */
const naamIn = (u: Bekend, veld: Veld) => klein(u.reeksen[veld].begrip);
const zonderEindpunt = (tekst: string) => tekst.replace(/\.$/, "");
/** Dividend en inkoop met hun grens, of dat zij open zijn; de eenheid staat één keer als beide bekend zijn. */
function delen(u: Bekend, j: Jaar) {
  const beide = SOORTEN.every(s => !open(j[s]));
  return opsomming.format(SOORTEN.map(s => open(j[s]) ? `${naamIn(u, s)} open`
    : `${naamIn(u, s)} ${grenswoord(j[s])}${miljoen(j[s].waarde)}${beide && s === "dividend" ? "" : ` miljoen ${j[s].eenheid}`}`));
}
/** Waarom dividend of inkoop open of begrensd is; geldt voor beide dezelfde reden, dan één keer. */
const deelredenen = (u: Bekend, j: Jaar) => open(j.dividend) && open(j.inkoop) && j.dividend.reden === j.inkoop.reden
  ? [deelreden(opsomming.format(SOORTEN.map(s => naamIn(u, s))), j.dividend)] : SOORTEN.map(s => deelreden(naamIn(u, s), j[s]));
const deelreden = (naam: string, d: Punt) => d.reden && `${naam} ${d.grens ?? "open"}: ${klein(zonderEindpunt(d.reden))}`;

/** Wat het laatste boekjaar uitkeerde tegenover de beurswaarde, met het kasrendement op dezelfde schaal. */
export function Uitkeringsrendement({ u, kas: k, koersdag }: { u: Uitkering; kas: Kasrendement; koersdag?: string }) {
  if (u.reden !== undefined) return <Tegel naam="Uitkeringsrendement" getal={<Ontbreekt/>} vergelijking={u.reden} status={[]}/>;
  const { rendement: r, reeksen } = u;
  const j = u.jaren.at(-1)!;
  const { kas, van_de_kas: aandeel } = j;
  const kasnaam = klein(reeksen.kas.voluit ?? reeksen.kas.begrip);
  const bedragen = SOORTEN.some(s => !open(j[s])) && delen(u, j);
  const tegenKas = !open(aandeel) ? `${vanDeKas(aandeel)} van de ${kasnaam}`
    : aandeel.woorden && `deel van de ${kasnaam} ${aandeel.woorden}: ${grenswoord(kas)}${getal(kas)} miljoen ${kas.eenheid}`;
  const percentages = opsomming.format(SOORTEN.map(s => r[s]?.waarde == null ? `${s} open` : `${met(r[s].grens, punt(r[s].waarde))}% ${s}`));
  return <Tegel naam="Uitkeringsrendement" periode={`uitkering ${j.jaar}`}
    getal={r.waarde == null ? <Ontbreekt/>
      : <strong>{r.grens && <small>{r.grens} </small>}{ongeveer(r)}{punt(r.waarde)}%</strong>}
    beeld={r.waarde != null && <Balk r={r} kas={k}/>}
    vergelijking={<>
      {r.waarde == null && r.reden && <>{r.reden}<br/></>}
      {[r.waarde == null ? bedragen : percentages, tegenKas].filter(Boolean).join(" · ")}</>}
    status={[
      r.waarde != null && r.terugval && terugvalzin(r.datum!, koersdag!),
      r.waarde != null && r.beurs_geschat && `≈: ${r.beurs_geschat}`,
      r.waarde != null && sluitzin([procentsom(r.waarde, SOORTEN.flatMap(s => r[s]?.waarde ?? []))]),
      ...deelredenen(u, j),
      ...tegenKas ? [kas.geschat && `≈ van de ${naamIn(u, "kas")}: ${kas.geschat}`, typeof kas.opbouw === "string" && kas.opbouw, ...kas.voorbehoud ?? [],
        kas.reden && klein(kas.reden), ...reeksen.kas.voorbehoud?.map(klein) ?? []]
        // Is alleen een deel van de uitkering open, dan staat die reden er al.
        : [aandeel.reden && (open(kas) || !open(j.som)) && `verhouding tot de ${naamIn(u, "kas")} open: ${klein(zonderEindpunt(aandeel.reden))}`]]}/>;
}

const Ontbreekt = () => <span className={styles.ontbreekt}>Ontbreekt</span>;

const [BALK, HOOG] = [32, 22];
/** De breedte van een tekst in de balk, ruim geschat. */
const breedte = (tekst: string) => tekst.length * 6.8;

/** Dividend donker en inkoop licht vanaf nul; de streeplijnen zijn het kasrendement van het jaar en dat met de gemiddelde kas. */
function Balk({ r, kas: k }: { r: { dividend?: Uitkomst; inkoop?: Uitkomst; waarde?: string }; kas: Kasrendement }) {
  const [svg, breed] = useBreedte(380, 240);
  const vlakken = SOORTEN.flatMap(soort => Number(r[soort]?.waarde ?? 0) > 0 ? [{ soort, waarde: Number(r[soort]!.waarde), grens: r[soort]!.grens }] : []);
  // Een kasrendement onder nul staat in zijn eigen tegel; op deze schaal vanaf nul heeft het geen plek.
  const lijnen = [
    { naam: `kas ${k.jaar}`, waarde: k.waarde, grens: k.grens, geschat: k.geschat, y: 14 },
    { naam: "gemiddelde kas", waarde: k.gemiddeld?.waarde, grens: k.gemiddeld?.kasmaat?.grens, geschat: k.gemiddeld?.geschat, y: 82 },
  ].flatMap(l => Number(l.waarde ?? 0) > 0 ? [{ ...l, waarde: Number(l.waarde),
    tekst: `${l.naam} ${met(l.grens, `${ongeveer(l)}${punt(l.waarde!)}%`)}` }] : []);
  const max = Math.max(...vlakken.map((_, i) => vlakken.slice(0, i + 1).reduce((s, v) => s + v.waarde, 0)), ...lijnen.map(l => l.waarde));
  if (!(max > 0)) return null;
  const x = (w: number) => 1 + w / max * (breed - 4);
  const plek = (l: { waarde: number; tekst: string }) => Math.max(0, Math.min(x(l.waarde) + 4, breed - breedte(l.tekst)));
  let begin = 0;
  return <svg ref={svg} viewBox={`0 0 ${breed} 88`} height={88} className={styles.index} role="img"
    aria-label={`Percentage van de beurswaarde vanaf nul. ${groot([...vlakken.map(v => `${v.soort} ${met(v.grens, punt(v.waarde))}%`), ...lijnen.map(l => l.tekst)].join(", "))}.`}>
    {vlakken.map(v => {
      const van = x(begin);
      const lang = x(begin += v.waarde) - van;
      const tekst = `${v.soort} ${v.grens ? TEKEN[v.grens] : ""}${punt(v.waarde)}%`;
      return <g key={v.soort}>
        <rect x={van} y={BALK} width={Math.max(1, lang - 1)} height={HOOG} className={`${v.soort === "dividend" ? styles.kas_vrij : styles.inkoop} ${v.grens ? styles.kas_grens : ""}`}/>
        {lang > breedte(tekst) + 10 && <text x={van + 6} y={BALK + 15} className={v.soort === "dividend" && !v.grens ? styles.opdonker : styles.oplicht}>{tekst}</text>}
      </g>;
    })}
    {lijnen.map(l => <g key={l.naam}>
      <line x1={x(l.waarde)} x2={x(l.waarde)} y1={BALK - 12} y2={BALK + HOOG + 12} className={styles.minigemiddeld}/>
      <text x={plek(l)} y={l.y}>{l.tekst}</text>
    </g>)}
    {!lijnen.some(l => l.y === 82 && plek(l) < 28) && <text x={0} y={82}>0%</text>}
  </svg>;
}

/** Per boekjaar wat er van de kas overbleef na dividend en inkoop, en het deel van de kas over de hele periode. */
export function Uitkeringskaart({ u, naam }: { u: Uitkering; naam: string }) {
  return <div className="card">
    <div className="card-h"><h2>Draagt de kas de uitkering?</h2>
      {u.reden === undefined && <span className="muted">{u.reeksen.verschil.formule}{valutaVan(u.jaren) && ` · miljoenen ${valutaVan(u.jaren)}`}</span>}<Bespreek kaart="uitkering"/></div>
    {u.reden !== undefined ? <div className="card-b"><p><strong>Open.</strong> {u.reden}</p></div> : <Kaartinhoud u={u} naam={naam}/>}
  </div>;
}

const laatsteVerschil = (jaren: Jaar[]) => jaren.findLast(j => !open(j.verschil));
const valutaVan = (jaren: Jaar[]) => laatsteVerschil(jaren)?.verschil.eenheid;

function Kaartinhoud({ u, naam }: { u: Bekend; naam: string }) {
  const { jaren, periode: p, groter, reeksen } = u;
  const valuta = valutaVan(jaren);
  const [kasnaam, over] = [naamIn(u, "kas"), jarenreeks(p.van_de_kas.periode.jaren ?? [])];
  const kas = p.kas ?? laatsteVerschil(jaren)?.kas;
  const kasregels = kas ? [kas.geschat && `≈: de ${kasnaam} is ${kas.geschat}`, typeof kas.opbouw === "string" && kas.opbouw, ...kas.voorbehoud ?? []].filter(t => !!t) as string[] : [];
  const perJaar = (regels: (j: Jaar) => (string | false | undefined)[]) =>
    perTekst(jaren.flatMap(j => regels(j).flatMap(tekst => tekst ? [[String(j.jaar), tekst] as [string, string]] : [])));
  const regels = perJaar(j => [open(j.kas) && j.kas.reden && `${kasnaam} open: ${klein(zonderEindpunt(j.kas.reden))}`, ...deelredenen(u, j),
    // De kas en de uitkering zijn er wel, maar hun grenzen werken elkaar tegen.
    open(j.verschil) && !open(j.kas) && !open(j.som) && j.verschil.reden && `${naamIn(u, "verschil")} open: ${klein(zonderEindpunt(j.verschil.reden))}`,
    ...new Set(SOORTEN.flatMap(s => j[s].voorbehoud ?? []))]);
  // Op het scherm staan deze zinnen bij de bedragen; wat hierboven al staat, komt niet nog eens.
  const bijBedragen = perJaar(({ kas: k, som, verschil, van_de_kas: deel }) => [
    !open(k) && k.reden && !p.toelichting.some(z => z.tekst.includes(klein(zonderEindpunt(k.reden!)))) && `${kasnaam} ${k.grens}: ${klein(zonderEindpunt(k.reden))}`,
    ...(k.voorbehoud ?? []).filter(zin => !kasregels.includes(zin)).map(zin => `${kasnaam}: ${zin}`),
    !open(verschil) && verschil.reden && `${naamIn(u, "verschil")} ${verschil.grens}: ${klein(zonderEindpunt(verschil.reden))}`,
    open(deel) && !open(k) && !open(som) && deel.reden && `${naamIn(u, "van_de_kas")} ${deel.woorden ?? "open"}: ${klein(zonderEindpunt(deel.reden))}`]);
  const [deel, som, totaal] = PERIODE.map(veld => periodetekst(u, veld));
  const zin = (veld: Veld, tekst?: string) => <span {...plek({ id: sleutel(veld, "periode"), bedrag: tekst })}>{tekst}</span>;
  return <>
    <div className="card-b">
      {valuta ? <>
        <AlleenScherm><p className={styles.legenda}>
          {jaren.some(j => j.verschil.betekenis === "overschot") && <span><i className={styles.vrijekas}/>Overschot</span>}
          {jaren.some(j => j.verschil.betekenis === "tekort") && <span><i className={styles.investering}/>Tekort</span>}
          {jaren.some(j => j.verschil.grens && !j.verschil.betekenis) && <span><i className={styles.kasgrens}/>Geen bewezen overschot of tekort</span>}
          {jaren.some(j => j.verschil.grens) && <span>{opsomming.format([...new Set(jaren.flatMap(j => j.verschil.grens ?
            [`${TEKEN[j.verschil.grens] ?? ""}${j.verschil.grens}`] : []))])}: alleen een grens bekend</span>}
          {jaren.some(j => invoer(j.verschil).some(({ teken }) => teken === 0)) && <span>Tussen haakjes: telt niet mee in het {naamIn(u, "verschil")}</span>}
        </p></AlleenScherm>
        <Verschilstaven u={u} valuta={valuta}/>
        <Sluiting sommen={jaren.flatMap(j => open(j.verschil) ? [] : [bedragsom(j.verschil.eenheid, j.verschil.waarde!,
          meetellend(j.verschil).map(({ veld, teken }) => (teken ?? NaN) * Number(j[veld]?.waarde ?? NaN)))])}/>
        <p>{deel ? <>Over {over} keerde {naam} {zin("van_de_kas", deel)} van de kas uit: {zin("som", som)} van {zin("kas", totaal)}.</>
          : <><span {...plek({ id: sleutel("van_de_kas", "periode"), bedrag: p.van_de_kas.woorden })}><strong>Verhouding over de periode {p.van_de_kas.woorden ?? "open"}.</strong> {p.van_de_kas.reden}</span>
            {som && totaal && <> Over {over}: {zin("som", som)} uitgekeerd tegenover {zin("kas", totaal)} kas.</>}</>}
          {groter.length > 0 && ` In ${jarenreeks(groter)} was de uitkering groter dan de kas.`}</p>
      </> : <>
        <p><strong>Open.</strong> {reeksen.verschil.reden}</p>
        {jaren.map(j => <p key={j.jaar}><strong>{j.jaar}</strong> · {[open(j.kas) ? `${kasnaam} open` : `${kasnaam} ${grenswoord(j.kas)}${getal(j.kas)} miljoen ${j.kas.eenheid}`,
          delen(u, j)].join(" · ")}</p>)}
      </>}
      {p.toelichting.map(({ kop, tekst }) => <p key={kop}><strong>{kop}</strong> · {tekst}</p>)}
      {regels.map(([welke, reden]) => <p key={reden} className="muted"><strong>{welke}</strong> · {reden}</p>)}
      <AlleenTekst>{bijBedragen.map(([welke, reden]) => <p key={reden}><strong>{welke}</strong> · {reden}</p>)}</AlleenTekst>
      <Opbouwzinnen reeks={jaren} posten={SOORTEN.map(s => [s, naamIn(u, s)])} opbouw={(j, s) => { const { opbouw } = j[s as Veld]; return typeof opbouw === "string" ? opbouw : undefined; }}/>
      <p className="muted">{[...kasregels.map(groot), ...reeksen.kas.voorbehoud ?? [], "AIMM meldt het verschil, niet waar het vandaan kwam"].join(". ")}.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van kas en uitkering per jaar</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>{reeksen.verschil.formule} per boekjaar</caption>
        <tbody>{jaren.toReversed().map(j => <Fragment key={j.jaar}>{jaarregels(u, j).map(r => <Jaarrij key={r.id} r={r} opKaart/>)}</Fragment>)}</tbody>
      </table></div>
    </details>
  </>;
}

/** Dicht of gearceerd is bewezen, licht niet; een gestreepte rand is een grens. */
const staafstijl = ({ betekenis, grens }: Punt) => [betekenis === "tekort" ? styles.uitkeringstekort : styles.kas_vrij,
  grens && (betekenis ? styles.gestreept : styles.kas_grens)].filter(Boolean).join(" ");

const [PLOT, RIJ] = [130, 74];

/** Staand een staaf per jaar vanaf de nullijn; liggend, met een regel per jaar, zodra kas en uitkering niet onder een staaf passen. */
function Verschilstaven({ u, valuta }: { u: Bekend; valuta: string }) {
  const { jaren, reeksen } = u;
  const [svg, breed] = useBreedte(640);
  const ligt = breed / jaren.length < 150;
  const rijen = jaren.map(j => {
    const past = !open(j.verschil) && j.verschil.eenheid === valuta;
    return { j, waarde: past ? Number(j.verschil.waarde) : undefined, bedragen: invoer(j.verschil).map(({ veld, teken }) => ({ telt: teken !== 0, tekst: open(j[veld]) ? `${naamIn(u, veld)} open`
      : `${naamIn(u, veld)} ${kort(j[veld], getal(j[veld]))}${j[veld].eenheid === valuta ? "" : ` ${j[veld].eenheid}`}` })) };
  });
  const waarden = rijen.flatMap(r => r.waarde ?? []);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  const bereik = hoog - laag || 1;
  // Het verschil staat voorbij het einde van de staaf; daarvoor blijft aan beide kanten ruimte vrij.
  const [voor, na] = ligt ? [laag < 0 ? 118 : 44, hoog > 0 ? 82 : 8] : [22, laag < 0 ? 22 : 6];
  const lengte = (ligt ? breed : voor + PLOT + na) - voor - na;
  const op = (w: number) => ligt ? voor + (w - laag) / bereik * lengte : voor + (hoog - w) / bereik * lengte;
  const kolom = breed / rijen.length;
  const onder = voor + PLOT + na;
  const meeste = Math.max(...rijen.map(r => r.bedragen.length));
  const hoogte = ligt ? rijen.length * RIJ : onder + 32 + meeste * 16;
  const zin = ({ j, bedragen }: typeof rijen[number]) => `${j.jaar}: ${open(j.verschil) ? `${naamIn(u, "verschil")} open`
    : `${grenswoord(j.verschil)}${verschilgetal(j.verschil)}${j.verschil.betekenis ? `, ${j.verschil.betekenis}` : ""}`}, ${bedragen.map(b => b.telt ? b.tekst : `${b.tekst} (telt niet mee)`).join(", ")}`;
  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
    aria-label={`${reeksen.verschil.voluit} per boekjaar in miljoenen ${valuta}. ${rijen.map(zin).join(". ")}.`}>
    <defs><pattern id="uitkering-tekort" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
    </pattern></defs>
    {rijen.map(({ j, waarde, bedragen }, i) => {
      const regels = bedragen.map(b => b.telt ? b.tekst : `(${b.tekst})`);
      const nieuwste = i === rijen.length - 1;
      const midden = ligt ? i * RIJ + 20 : (i + 0.5) * kolom;
      const min = waarde != null && waarde < 0;
      const eind = waarde == null ? 0 : op(waarde);
      const lang = Math.max(3, Math.abs(eind - op(0)));
      const staaf = ligt ? { x: min ? op(0) - lang : op(0), y: midden - 11, width: lang, height: 22 }
        : { x: midden - Math.min(90, kolom * 0.45) / 2, y: min ? op(0) : op(0) - lang, width: Math.min(90, kolom * 0.45), height: lang };
      return <g key={j.jaar}>
        {nieuwste && <rect {...ligt ? { x: 0, y: i * RIJ, width: breed, height: RIJ } : { x: i * kolom, y: 0, width: kolom, height: hoogte }} rx={8} className={styles.nieuwstejaar}/>}
        {waarde == null ? <>
          <rect className={styles.ontbreekvlak} {...ligt ? { x: 44, y: midden - 11, width: breed - 48, height: 22 } : { x: midden - kolom * 0.35, y: voor, width: kolom * 0.7, height: PLOT - na }}/>
          <text x={ligt ? (44 + breed) / 2 : midden} y={ligt ? midden + 4 : voor + PLOT / 2} textAnchor="middle" className={styles.ontbreektekst}>
            {open(j.verschil) ? "open" : `${kort(j.verschil, verschilgetal(j.verschil))} ${j.verschil.eenheid}`}</text>
        </> : <>
          <rect {...staaf} className={staafstijl(j.verschil)}/>
          <text x={ligt ? eind + (min ? -6 : 6) : midden} y={ligt ? midden + 4 : min ? eind + 15 : eind - 7} textAnchor={!ligt ? "middle" : min ? "end" : "start"}
            className={styles.vet}>{kort(j.verschil, verschilgetal(j.verschil))}</text>
        </>}
        <text x={ligt ? 6 : midden} y={ligt ? midden + 4 : onder + 18} textAnchor={ligt ? "start" : "middle"} className={nieuwste ? styles.vet : styles.naam}>{j.jaar}</text>
        {(ligt ? [regels.slice(0, 1).concat(regels.length < 3 ? regels.slice(1) : []).join(" · "), ...regels.length > 2 ? [regels.slice(1).join(" · ")] : []] : regels)
          .map((regel, n) => <text key={regel} x={ligt ? 6 : midden} y={ligt ? midden + 28 + n * 15 : onder + 36 + n * 16} textAnchor={ligt ? "start" : "middle"}>{regel}</text>)}
      </g>;
    })}
    {/* Liggend alleen ter hoogte van de staven: de regels eronder lopen over de volle breedte. */}
    {ligt ? rijen.map(({ j, waarde }, i) => waarde != null && <line key={j.jaar} x1={op(0)} x2={op(0)} y1={i * RIJ + 4} y2={i * RIJ + 36} className={styles.nullijn}/>)
      : <line x1={0} x2={breed} y1={op(0)} y2={op(0)} className={styles.nullijn}/>}
  </svg>;
}

// ---------------------------------------------------------------- de bedragen

/** Een cijfer is te herkennen aan zijn veld en periode, hoe het ook heet. */
const sleutel = (veld: Veld, jaar: number | "periode") => `uitkering|${veld}|${jaar}`;
type Jaarregel = Cijferregel & { bron: Punt };

/** Elk bedrag van één boekjaar in de volgorde van de tabel. */
function jaarregels({ reeksen }: Bekend, j: Jaar): Jaarregel[] {
  const naam = (veld: Veld) => `${reeksen[veld].voluit ?? reeksen[veld].begrip} ${j.jaar}`;
  const bedrag = (c: Punt, circa = ongeveer(c)) => open(c) ? undefined : `${grenswoord(c)}${circa}${miljoenbedrag(c.waarde!)} ${c.eenheid}`;
  const regel = (veld: Veld, deel: Partial<Cijferregel> = {}, c = j[veld]): Jaarregel =>
    ({ id: sleutel(veld, j.jaar), naam: naam(veld), cijfer: c, bron: c, bedrag: bedrag(c), regels: [c.reden, ...c.herkomst?.stappen ?? []].filter(r => !!r) as string[], ...deel });
  const { kas, van_de_kas: deel, verschil } = j;
  const betaald = SOORTEN.map(s => regel(s, { bij: j[s].basis, regels: [j[s].reden, j[s].herkomst?.uitleg].filter(r => !!r) as string[], uitleg: [...herkomstregels(j[s]), ...voorbehoudregel(j[s].voorbehoud)] }));
  const buiten = betaald.filter((_, i) => invoer(verschil).some(({ veld, teken }) => veld === SOORTEN[i] && teken === 0));
  return [
    ...betaald,
    regel("som", { bij: reeksen.som.formule, uit: uitInvoer(j.som, j.jaar) }),
    // Bij de kas zeggen de woorden onder de naam al dat zij een schatting is.
    regel("kas", { bij: [kas.opbouw, kas.geschat].filter(Boolean).join(" · ") || undefined, bedrag: bedrag(kas, ""), uit: [["kas", "Kas na leases en rente", j.jaar]],
      regels: [...kas.voorbehoud ?? [], ...kas.reden ? [kas.reden] : []] }),
    regel("verschil", { uit: uitInvoer(verschil, j.jaar), uitleg: buiten.map(r => `Telt niet mee: ${r.naam}: ${[r.bedrag ?? "open", ...r.regels].join(" · ")}`) }),
    regel("van_de_kas", { uit: uitInvoer(deel, j.jaar),
      bedrag: open(deel) ? deel.woorden : `${grenswoord(deel)}${ongeveer(deel)}${punt(deel.waarde!, 2)}%`, regels: deel.reden ? [deel.reden] : [] }),
  ];
}

const feitgroepen = ({ herkomst: h }: Punt) => [["", h?.feiten], ["Bevestigd door", h?.bevestiging], ["Kan deze betaling bevatten", h?.mogelijk]] as unknown as [string, (Feit & { teken?: number })[]?][];
/** De herkomst van dividend of inkoop in woorden, zoals de tabel haar uitklapt. */
const herkomstregels = (c: Punt) => [...bronregels(c.herkomst), ...feitgroepen(c).flatMap(([kop, feiten = []]) => feiten.flatMap(f =>
  [...kop ? [`${kop}: ${feitregel(f)}`] : [], ...f.teken === -1 ? [`Afgetrokken: ${feitregel(f)}`] : []]))];

/** Eén bedrag met zijn herkomst. `opKaart`: op de kaart die het cijfer toont; Prijsmaatstaven leest de regel uit haar eigen weergave. */
function Jaarrij({ r, opKaart }: { r: Jaarregel; opKaart?: boolean }) {
  // Volgt de reden uit de regels erboven, dan verwijst de tabel daarnaar.
  const regels = r.bedrag ? r.regels : r.regels.slice(-1 * (r.bron.herkomst?.stappen?.length || r.regels.length));
  const groepen = feitgroepen(r.bron);
  return <Rij plek={opKaart ? plek(r) : undefined} status={r.cijfer.status} voorbehoud={r.bron.voorbehoud} naam={r.naam} uit={r.uit} bij={r.bij} bedrag={r.bedrag} geschat={!!r.cijfer.geschat} stappen={regels}>
    {(r.bron.herkomst?.bronnen || groepen.some(([, feiten]) => feiten?.length)) && <>
      <Bronnen bronnen={r.bron.herkomst?.bronnen}/>
      {groepen.flatMap(([kop, feiten = []]) => feiten.map((f, i) => <div key={kop + f.begrip + f.referentie + i}>
        {kop && <p><strong>{kop}</strong></p>}{f.teken === -1 && <p><strong>Afgetrokken</strong></p>}<Winstbron feit={f}/></div>))}
    </>}
  </Rij>;
}

const PERIODE = ["van_de_kas", "som", "kas"] as const;
/** Een bedrag over de periode zoals de leeszin het noemt, of niets als zij het niet noemt. */
function periodetekst({ periode: p }: Bekend, veld: typeof PERIODE[number]) {
  if (veld === "van_de_kas") return open(p.van_de_kas) ? undefined : vanDeKas(p.van_de_kas);
  const c = p[veld];
  return !c || !p.som || open(p.som) || open(c) ? undefined : `${grenswoord(c)}${getal(c)}`;
}

/** De cijfers van de kaart in woorden, voor het gesprek: over de periode en per boekjaar. */
export function uitkeringscijfers(u: Uitkering) {
  if (u.reden !== undefined) return [];
  const { reeksen, periode: p, jaren } = u;
  const buiten = p.toelichting.flatMap(z => z.redenen ?? [z]).map(({ kop, tekst }) => `${kop} · ${tekst}`);
  const periode = valutaVan(jaren) ? PERIODE.flatMap((veld): Cijferregel[] => {
    const c = p[veld], tekst = periodetekst(u, veld) ?? c?.woorden;
    if (!c || !tekst && veld !== "van_de_kas") return [];
    return [{ id: sleutel(veld, "periode"), naam: reeksen[veld].voluit ?? reeksen[veld].begrip, jaar: jarenreeks(p.van_de_kas.periode.jaren ?? []), cijfer: c,
      bedrag: tekst && (veld === "van_de_kas" ? tekst : `${tekst} miljoen ${c.eenheid}`), bij: typeof c.opbouw === "string" ? c.opbouw : undefined, regels: c.reden ? [c.reden] : [],
      uitleg: [...voorbehoudregel(c.voorbehoud), ...voorbehoudregel(veld === "kas" ? reeksen.kas.voorbehoud : []), ...voorbehoudregel(buiten)], uit: uitInvoer(c, "periode") }];
  }) : [];
  return [...periode, ...jaren.toReversed().flatMap(j => jaarregels(u, j))].map(r => lijstcijfer("uitkering", r));
}

/** De beurswaarde onder beide rendementen, op hun rekendag. */
export const BEURSWAARDE = ["prijsmaatstaven", "Beurswaarde voor het kas- en uitkeringsrendement"] as const;

/** De rijen van de tegel in de tabel van Prijs. */
export function Uitkeringsrijen({ u }: { u: Uitkering }) {
  if (u.reden !== undefined) return <Rij naam="Uitkeringsrendement" reden={u.reden}/>;
  const { rendement: r } = u;
  const laatste = u.jaren.at(-1)!;
  const tekst = (d: Uitkomst) => d.waarde == null ? "open" : met(d.grens, `${punt(d.waarde, 2)}%`);
  return <>
    {jaarregels(u, laatste).filter(({ bron }) => bron !== laatste.kas && bron !== laatste.verschil).map(r => <Jaarrij key={r.id} r={r}/>)}
    <Rij status={r.status} uit={[["uitkering", "som", laatste.jaar], BEURSWAARDE]} naam="Uitkeringsrendement" geschat={r.geschat} reden={r.waarde == null ? r.reden : undefined} bij={r.terugval && `berekend op ${dag(r.datum!)}`}
      bedrag={r.waarde && met(r.grens, `${ongeveer(r)}${punt(r.waarde, 2)}%`)} stappen={[...r.dividend && r.inkoop ? [`dividend ${tekst(r.dividend)}`, `inkoop ${tekst(r.inkoop)}`] : [],
        r.waarde && r.beurs_geschat && `≈: ${r.beurs_geschat}`]}>
      {r.waarde && <p>Uitgekeerd{r.wisselkoers && " ÷ wisselkoers"} ÷ beurswaarde × 100%, met onafgeronde bedragen.</p>}
    </Rij>
  </>;
}

/** De beurswaarde waartegen kasrendement en uitkeringsrendement zijn berekend. */
export function Rekendagrij({ r, valuta }: { r: Rekendag; valuta?: string }) {
  return r.beurswaarde && <Rij grondslag status={r.status} naam={BEURSWAARDE[1]} bij={`slotkoers en rekendatum ${dag(r.datum!)}`} geschat={!!r.beurs_geschat}
    bedrag={`${ongeveer({ geschat: r.beurs_geschat })}${miljoenbedrag(r.beurswaarde)} ${r.koersvaluta}`} stappen={[
      `slotkoers ${perAandeel(r.koers!, r.koersvaluta!, 8)}`,
      r.wisselkoers && `wisselkoers ${miljoenen.format(Number(r.wisselkoers))} ${valuta} per ${r.koersvaluta}`]}/>;
}
