import { useId, useState } from "react";
import type { Jaar, Uitkomst, Winstbrug as Verschillen, Winstbrugpost, Winstbrugpunt } from "./model";
import { MIN, bedragNotatie, groot, jarenreeks, klein, metTeken, miljoen, opsomming, perTekst, samenOfPerJaar } from "./notatie";
import { useBreedte } from "./grafieken";
import { Herkomst, vind } from "./herkomst";
import { invoernaam, postnamen } from "./namen";
import { Sluiting, bedragsom, sluitzin } from "./optelsom";
import { Bespreek } from "../dialoog/kaarten";
import { openTekst, reeksregel, useTekstvorm } from "../tekstvorm";
import { beeld, cijfer, jaargrens, type Jaargrens } from "../cijferkenmerk";
import tabel from "../verdienkracht.module.css";
import styles from "../winstbrug.module.css";

const VOORTGEZET = "Voortgezette activiteiten";
const POSTEN: [Winstbrugpost, herkomst: string[]][] = [["resultaat", ["resultaat"]], ["deelnemingen", ["winstposten", "deelnemingen"]],
  ["overig", ["winstbrug", "overig"]], ["belasting", ["winstbelasting", "bedrag"]], ["rente", ["winstposten", "rente"]],
  ["groepswinst", ["kas", "groepswinst"]]];
/** Wat tussen beide uiteinden erbij komt of eraf gaat. */
const BIJDRAGEN = ["deelnemingen", "overig", "belasting", "rente"] as const;
const UITSPLITSINGEN = ["deelnemingen", "rente"] as const;
type Uiteinden = Pick<ReturnType<typeof postnamen>, "resultaat" | "groepswinst">;
/** Met de namen van beide uiteinden uit de uitkomst. */
type Brugjaar = Jaar & Required<Pick<Jaar, "winstbrug">> & { namen: ReturnType<typeof brugnamen> };
type Getal = (waarde: string) => string;

/** Alleen een jaar met de bedragen van de stroom; een oudere vastgelegde uitkomst heeft ze niet. */
const brugjaren = (analyse?: Uitkomst["analyse"], namen = brugnamen(analyse)): Brugjaar[] => (analyse?.jaren ?? []).flatMap(r => r.winstbrug?.overig ? [{ ...r, winstbrug: r.winstbrug, namen }] : []);
export const winstbrugvraag = ({ groepswinst, resultaat }: Uiteinden) => `Waardoor verschilt de ${klein(groepswinst)} van het ${klein(resultaat)}?`;
const per100naam = ({ groepswinst, resultaat }: Uiteinden) => `${groepswinst} per 100 ${klein(resultaat)}`;
const muntVan = (rijen: Brugjaar[]) => rijen.flatMap(r => POSTEN.flatMap(([veld]) => r.winstbrug[veld].valuta ?? [])).at(-1);

const REST = ["winstbrug", "overig"];
/** De namen van de brug. De uitkomst noemt deelnemingen en belasting alleen in de berekening van de rest, en de rest zelf niet. */
const brugnamen = (analyse?: Uitkomst["analyse"]) => ({ ...postnamen(analyse), overig: "Overig",
  deelnemingen: invoernaam(analyse?.jaren ?? [], REST, "winstposten.deelnemingen", "Deelnemingen"),
  belasting: invoernaam(analyse?.jaren ?? [], REST, "winstbelasting.bedrag", "Winstbelasting") });
const naamVan = (veld: Winstbrugpost, { namen, winstbrug }: Pick<Brugjaar, "namen" | "winstbrug">) => veld !== "rente" ? namen[veld]
  : winstbrug.rente.soort === "financieringslasten" ? "Financieringslasten" : "Rentelasten";

/** Een bijdrage krijgt een teken; bedrijfsresultaat en groepswinst zijn stand en geen bijdrage. */
function bedragtekst(veld: Winstbrugpost, p: Winstbrugpunt, getal: Getal) {
  const tekst = veld === "resultaat" || veld === "groepswinst" ? getal(p.bedrag!).replace(/^-/, MIN) : metTeken(Number(p.bedrag), getal(p.bedrag!.replace(/^-/, "")));
  return p.minstens ? `minstens ${tekst}` : tekst;
}

/** Alle bedragen even precies, zodat zij ook na afronding optellen. */
const volledig = (rijen: Brugjaar[]): Getal => bedragNotatie(rijen.flatMap(r => POSTEN.map(([veld]) => r.winstbrug[veld].bedrag)));

/** Hoe een bedrag is vastgesteld en waarover het gaat. */
function status(veld: Winstbrugpost, p: Winstbrugpunt) {
  if (p.bedrag == null) return undefined;
  return [p.status, veld === "belasting" && Number(p.bedrag) > 0 && "belastingbate", p.basis && klein(p.basis)].filter(Boolean).join(", ");
}

/** Eén bedrag met eenheid en status, of open. */
const tekst = (veld: Winstbrugpost, p: Winstbrugpunt, getal: Getal) => p.bedrag == null ? openTekst(p.reden)
  : `${bedragtekst(veld, p, getal)} miljoen ${p.valuta}, ${status(veld, p)}`;

/** De groepswinst tegenover elke 100 bedrijfsresultaat in hele eenheden, of waarom dat getal er niet is. */
const per100 = ({ winstbrug: { per_100: p } }: Brugjaar) => p.waarde != null ? Math.round(Number(p.waarde)).toLocaleString("nl-NL") : p.verlies ? "verlies" : "open";
function per100tekst(r: Brugjaar) {
  const p = r.winstbrug.per_100;
  return p.waarde == null ? p.verlies ? "verlies, geen getal per 100" : openTekst(p.reden)
    : `${per100(r)}, ${p.status}`;
}

/** Van bedrijfsresultaat naar groepswinst: per boekjaar één stroom, met een knop per jaar van de gekozen periode. */
export function Winstbrug({ analyse, periode }: Uitkomst & { periode: number }) {
  const [keuze, kies] = useState<number>();
  const alsTekst = useTekstvorm();
  const verschillen = analyse.winstbrug?.perioden[periode];
  const rijen = brugjaren(analyse);
  if (!verschillen || !rijen.length) return null;
  const bevestigd = rijen.filter(r => r.winstbrug.overig.bedrag != null);
  const gekozen = rijen.find(r => r.jaar === keuze) ?? rijen.at(-1)!;
  return <div className="card" id="winstbrug">
    <div className="card-h"><h2>{winstbrugvraag(gekozen.namen)}</h2><Bespreek kaart="winstbrug"/></div>
    <div className="card-b">
      {alsTekst ? <Reeksen rijen={rijen}/> : <>
        <Boekjaar rij={gekozen}/>
        <div className={styles.jaren} role="group" aria-label={`Boekjaar, met de ${klein(per100naam(gekozen.namen))}`}>{rijen.map(r =>
          <button type="button" key={r.jaar} aria-pressed={r === gekozen} className={r === gekozen ? "btn-primary" : undefined}
            onClick={() => kies(r.jaar)}>{r.jaar} · {per100(r)}</button>)}</div>
      </>}
      {bevestigd.length > 0 && <p className={styles.noot}><strong>Let op:</strong> {[winstbasis(bevestigd), ...voorbehouden(verschillen, gekozen.namen)].join(" ")}</p>}
    </div>
    <Bedragen rijen={rijen} grenzen={jaargrenzen(verschillen, gekozen.namen)}/>
  </div>;
}

/** Bedrijfsresultaat en bijdragen tellen op tot de groepswinst. */
const jaarsom = ({ winstbrug: w }: Brugjaar) =>
  bedragsom(w.resultaat.valuta, w.groepswinst.bedrag ?? 0, ["resultaat" as const, ...BIJDRAGEN].map(veld => w[veld].bedrag ?? 0));

/** Het gekozen jaar: de stroom, bij een verlies de bedragen als tekst, of waarom het jaar openblijft. */
function Boekjaar({ rij }: { rij: Brugjaar }) {
  const { jaar, winstbrug: w } = rij;
  if (w.overig.bedrag == null) return <p aria-live="polite"><strong>{jaar} is open.</strong> {w.per_100.reden}</p>;
  const munt = w.resultaat.valuta;
  const getoond = POSTEN.filter(([veld]) => w[veld].bedrag != null);
  return <>
    <p aria-live="polite" className={styles.kern}>{w.per_100.verlies
      ? <><strong>Verlies in {jaar}.</strong> Het {klein(rij.namen.resultaat)} of de {klein(rij.namen.groepswinst)} is niet positief. Daarom is er geen stroom en geen getal per 100.</>
      : <strong>Tegenover elke 100 {munt} {klein(rij.namen.resultaat)} stond in {jaar} {per100(rij)} {munt} {klein(rij.namen.groepswinst)}.</strong>}</p>
    {w.per_100.verlies
      ? <ul>{getoond.map(([veld]) => <li key={veld} {...beeld(naamVan(veld, rij), jaar)}>{naamVan(veld, rij)}: <strong>{
        bedragtekst(veld, w[veld], miljoen)} miljoen {munt}</strong>, {status(veld, w[veld])}</li>)}</ul>
      : <Stroom rij={rij}/>}
    <Sluiting sommen={[jaarsom(rij)]}/>
    <p className={styles.noot}>{!w.per_100.verlies && <>Miljoen {munt}. De breedte volgt het bedrag; gearceerd gaat eraf. Elk jaar heeft
      zijn eigen schaal. {w.resultaat.opbouw && `Het ${klein(rij.namen.resultaat)} en het getal per 100 zijn ${w.resultaat.opbouw}. `}
      Overig is de {w.overig.opbouw}{w.rente.opbouw && `, ${klein(naamVan("rente", rij))} ${w.rente.opbouw}`}. </>}
      {UITSPLITSINGEN.map(veld => <span key={veld}>{w[veld].reden
        ? `${naamVan(veld, rij)} staan niet apart: ${w[veld].reden}. `
        : w[veld].uitleg && `${naamVan(veld, rij)}: ${w[veld].uitleg} `}</span>)}</p>
  </>;
}

const HOOGTE = 180, LABEL = 40, TUSSEN = 14;
type Band = { veld: Winstbrugpost; dikte: number; /** Bovenkant bij het label en in de stam. */ y: number; stam: number; midden: number };

/** De banden van één kant: bovenaan het uiteinde, daaronder wat erbij komt of eraf gaat. Een label krijgt altijd zijn eigen hoogte. */
function kant(velden: Winstbrugpost[], dikte: (veld: Winstbrugpost) => number, boven: number): Band[] {
  let y = boven, stam = boven;
  return velden.map((veld, i) => {
    const d = dikte(veld), ruimte = i ? Math.max(0, LABEL - d) / 2 : 0;
    const band = { veld, dikte: d, y: y + ruimte, stam, midden: y + ruimte + d / 2 };
    y = Math.max(y + 2 * ruimte + d, band.midden + LABEL / 2) + TUSSEN;
    stam += d;
    return band;
  });
}

/** Links komt binnen, rechts gaat eruit. Bedrijfsresultaat en groepswinst lopen bovenaan op één lijn door; in de stam is de som van
    links gelijk aan die van rechts. Een vastgesteld bedrag van nul staat zonder band aan de gewone kant van zijn post. */
function Stroom({ rij }: { rij: Brugjaar }) {
  const { jaar, winstbrug: w } = rij;
  const [ref, breedte] = useBreedte<HTMLDivElement>(480, 60);
  const arcering = useId();
  const waarde = (veld: Winstbrugpost) => Number(w[veld].bedrag ?? 0);
  const bekend = BIJDRAGEN.filter(veld => w[veld].bedrag != null);
  const gaatEraf = (veld: Winstbrugpost) => waarde(veld) < 0 || waarde(veld) === 0 && (veld === "belasting" || veld === "rente");
  const erbij = bekend.filter(veld => !gaatEraf(veld)), eraf = bekend.filter(gaatEraf);
  const totaal = ["resultaat" as const, ...erbij].reduce((som, veld) => som + waarde(veld), 0);
  const dikte = (veld: Winstbrugpost) => Math.abs(waarde(veld)) / totaal * HOOGTE;
  const boven = Math.max(0, LABEL - Math.min(dikte("resultaat"), dikte("groepswinst"))) / 2;
  const links = kant(["resultaat", ...erbij], dikte, boven), rechts = kant(["groepswinst", ...eraf], dikte, boven);
  const hoogte = Math.ceil(Math.max(...[...links, ...rechts].flatMap(b => [b.y + b.dikte, b.midden + LABEL / 2])));
  const [van, tot] = [breedte * 0.4, breedte * 0.6];
  /** Een band van het label naar de stam. Een klein bedrag blijft als streep zichtbaar. */
  const baan = (b: Band, x: number, stam: number) => {
    if (!b.dikte) return undefined;
    const m = (x + stam) / 2, d = Math.max(b.dikte, 1.5);
    return `M${x},${b.y}C${m},${b.y} ${m},${b.stam} ${stam},${b.stam}V${b.stam + d}C${m},${b.stam + d} ${m},${b.y + d} ${x},${b.y + d}Z`;
  };
  const m = breedte / 2, [in_, uit] = [boven + links[0]!.dikte, boven + rechts[0]!.dikte];
  const labels = (banden: Band[], klasse?: string) => <ul className={klasse}>{banden.map(({ veld, midden }) =>
    <li key={veld} style={{ top: midden }} {...beeld(naamVan(veld, rij), jaar)}><span>{naamVan(veld, rij)}</span>{" "}
      <strong>{bedragtekst(veld, w[veld], miljoen)}</strong></li>)}</ul>;
  return <div className={styles.stroom} style={{ height: hoogte }}>
    {labels(links, styles.links)}
    <div ref={ref}><svg width={breedte} height={hoogte} aria-hidden="true">
      <defs><pattern id={arcering} width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="6" height="6" className={styles.grond}/><rect width="2" height="6" className={styles.streep}/></pattern></defs>
      <rect x={van} y={boven} width={tot - van} height={HOOGTE} className={styles.erbij}/>
      {links.slice(1).map(b => <path key={b.veld} d={baan(b, 0, van)} className={styles.erbij}/>)}
      {rechts.slice(1).map(b => <path key={b.veld} d={baan(b, breedte, tot)} fill={`url(#${arcering})`} className={styles.eraf}/>)}
      <path className={styles.door} d={`M0,${boven}H${breedte}V${uit}H${tot}C${m},${uit} ${m},${in_} ${van},${in_}H0Z`}/>
    </svg></div>
    {labels(rechts)}
  </div>;
}

/** Waarover belasting en groepswinst gaan; een verschil daartussen zit in Overig. */
function winstbasis(rijen: Brugjaar[]) {
  const bases = rijen.flatMap(({ jaar, winstbrug: { groepswinst: { basis } } }) => basis ? [{ jaar, voortgezet: basis === VOORTGEZET }] : []);
  const winst = klein(rijen[0]!.namen.groepswinst);
  const voortgezet = bases.filter(b => b.voortgezet).map(b => b.jaar);
  return [`De ${klein(rijen[0]!.namen.belasting)} betreft de ${klein(VOORTGEZET)}.`,
    voortgezet.length > 0 && `In ${jarenreeks(voortgezet)} betreft ook de ${winst} alleen die activiteiten.`,
    voortgezet.length < bases.length && `${voortgezet.length ? `In de andere jaren betreft de ${winst}` : `De ${winst} betreft`
      } de hele groep; een resultaat uit beëindigde activiteiten zit dan in ${rijen[0]!.namen.overig}.`].filter(Boolean).join(" ");
}

/** Waarin de jaren verder verschillen: de lengte van het boekjaar en hoe het bedrijfsresultaat is vastgesteld. */
const voorbehouden = ({ weken, vaststelling }: Verschillen, { resultaat }: Uiteinden) => [
  ...weken ? [`Beperkt vergelijkbaar: ${opsomming.format(Object.entries(weken).map(([n, jaren]) => `${jarenreeks(jaren)} ${jaren.length > 1 ? "tellen" : "telt"} ${n} weken`))
    }; de bedragen zijn niet omgerekend.`] : [],
  ...vaststelling ? [`Beperkt vergelijkbaar: het ${klein(resultaat)} is ${opsomming.format(Object.entries(vaststelling).map(([hoe, jaren]) =>
    `${hoe} in ${jarenreeks(jaren)}`))}. Andere baten en lasten kunnen meetellen.`] : []];

/** Dezelfde verschillen bij de cijfers zelf. */
function jaargrenzen(verschillen: Verschillen, namen: Uiteinden & { overig: string }): Jaargrens[] {
  const jaren = (deel?: Record<string, number[]>) => Object.values(deel ?? {}).flat();
  return [{ jaren: jaren(verschillen.weken), tekst: voorbehouden({ weken: verschillen.weken }, namen).join(" ") },
    { begrippen: [namen.resultaat, namen.overig, per100naam(namen)], jaren: jaren(verschillen.vaststelling), tekst: voorbehouden({ vaststelling: verschillen.vaststelling }, namen).join(" ") }];
}

/** Een post en haar jaren per naam: het ene verslag meldt brutorente, het andere alleen de totale financieringslasten. */
function perNaam(rijen: Brugjaar[], veld: Winstbrugpost) {
  const enige = rijen.find(r => r.winstbrug[veld].bedrag != null);
  const namen = new Map<string, Brugjaar[]>();
  for (const r of rijen) {
    const naam = naamVan(veld, r.winstbrug[veld].bedrag == null && enige ? enige : r);
    namen.set(naam, [...namen.get(naam) ?? [], r]);
  }
  return [...namen];
}

/** Dezelfde bedragen van elk jaar als tekst. Hier staan zij volledig; wat de belegger bij een jaar op het scherm leest, staat erbij. */
function Reeksen({ rijen }: { rijen: Brugjaar[] }) {
  const getal = volledig(rijen);
  const per100titel = per100naam(rijen[0]!.namen);
  const afgerond = sluitzin(rijen.filter(r => r.winstbrug.overig.bedrag != null).map(r => ({ ...jaarsom(r), jaar: r.jaar })));
  return <><p>Een plus telt op bij de winst, een min gaat eraf. De bedragen van een jaar sluiten op de {klein(rijen[0]!.namen.groepswinst)}.</p>
    <ul>{POSTEN.flatMap(([veld]) => perNaam(rijen, veld).map(([naam, jaren]) => <li key={naam}>{naam} · {
      reeksregel(jaren.map(r => [r.jaar, tekst(veld, r.winstbrug[veld], getal)]))}</li>))}
    <li>{per100titel} · {reeksregel(rijen.map(r => [r.jaar, per100tekst(r)]))}</li>
    {renteuitleg(rijen).map(regel => <li key={regel}>{regel}</li>)}</ul>
    {afgerond && <p>Het scherm toont deze bedragen afgerond, per boekjaar. {afgerond}.</p>}</>;
}

const renteuitleg = (rijen: Brugjaar[]) => perTekst(rijen.flatMap(r => r.winstbrug.rente.uitleg
  ? [[String(r.jaar), `${naamVan("rente", r)} · ${r.winstbrug.rente.uitleg}`] as [string, string]] : [])).map(([jaren, regel]) => `${regel} (${jaren})`);

/** De bijdragen per jaar zoals de tabel ze toont, voor de vergelijking na verversen. Resultaat en groepswinst vergelijkt die al. Elk
    bedrag houdt zijn eigen decimalen, zodat een wijziging elders het niet anders laat lijken. */
export const bijdragen = (analyse: Uitkomst["analyse"]) => BIJDRAGEN.map(veld => [
  `${veld === "rente" ? "Rentelasten of financieringslasten" : brugnamen(analyse)[veld]}, bijdrage aan de ${klein(postnamen(analyse).groepswinst)}`,
  new Map(analyse.jaren.map(({ jaar, winstbrug }) => {
    const p = winstbrug?.[veld];
    return [jaar, p?.bedrag == null ? undefined : tekst(veld, p, bedragNotatie([p.bedrag]))];
  }))] as const);

/** De bedragen van elk jaar van de periode met hun herkomst. */
function Bedragen({ rijen, grenzen }: { rijen: Brugjaar[]; grenzen: Jaargrens[] }) {
  const munt = muntVan(rijen), getal = volledig(rijen), per100titel = per100naam(rijen[0]!.namen);
  return <details className={tabel.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${tabel.kas}`}>
      <caption>Miljoenen {munt} · een plus telt op bij de winst, een min gaat eraf. Het verslag meldt een belastinglast zelf als positief bedrag en een bate als negatief.</caption>
      <thead><tr><th scope="col">Bedrag</th>{rijen.map(r => <th className="num" scope="col" key={r.jaar}>{r.jaar}</th>)}</tr></thead>
      <tbody>{POSTEN.map(([veld, pad]) => <tr key={veld}>
        <th scope="row">{groot(opsomming.format(perNaam(rijen, veld).map(([naam]) => klein(naam))))}<br/><small className="muted">{
          samenOfPerJaar(rijen.filter(r => r.winstbrug[veld].bedrag != null).map(r => [r.jaar, status(veld, r.winstbrug[veld])]))}</small></th>
        {rijen.map(r => {
          const p = r.winstbrug[veld], naam = perNaam(rijen, veld).find(([, jaren]) => jaren.includes(r))![0];
          return <td className="num" key={r.jaar} {...cijfer(naam, r.jaar, { voorbehoud: jaargrens(grenzen, naam, r.jaar), tekst: p.bedrag != null ? tekst(veld, p, getal).replace(", ", " · ")
            : vind(r, pad) ? undefined : `open · ${p.reden}` })}>
            {p.bedrag == null ? "open" : bedragtekst(veld, p, getal)}{p.bedrag != null && p.valuta !== munt && ` ${p.valuta}`}
            <Herkomst rij={r} pad={pad} naam={`${naam} ${r.jaar}`} eenheid={p.valuta && `miljoenen ${p.valuta}`}/></td>;
        })}
      </tr>)}
      <tr><th scope="row">{per100titel}<br/><small className="muted">{samenOfPerJaar(rijen.filter(r => r.winstbrug.per_100.waarde != null)
        .map(r => [r.jaar, r.winstbrug.per_100.status]))}</small></th>
        {rijen.map(r => <td className="num" key={r.jaar} {...cijfer(per100titel, r.jaar, { voorbehoud: jaargrens(grenzen, per100titel, r.jaar), tekst: r.winstbrug.per_100.waarde != null
          ? per100tekst(r).replace(", ", " · ") : `open · ${r.winstbrug.per_100.reden ?? "een verlies geeft geen getal per 100"}` })}>
          {per100(r)}<Herkomst rij={r} pad={["winstbrug", "per_100"]} naam={`${per100titel} ${r.jaar}`}/></td>)}</tr>
      </tbody>
    </table></div>
  </details>;
}

/** Het getal per 100 van elk jaar en de bedragen van het nieuwste jaar, voor de openingsvraag van een gesprek. */
export function brugcijfers(analyse: Uitkomst["analyse"] | undefined): [naam: string, tekst?: string][] {
  const rijen = brugjaren(analyse), nieuwste = rijen.at(-1);
  return [[klein(per100naam(postnamen(analyse))), rijen.some(r => r.winstbrug.per_100.waarde != null) ? reeksregel(rijen.map(r => [r.jaar, per100tekst(r)])) : undefined],
    ...POSTEN.map(([veld]): [string, string?] => {
      const p = nieuwste?.winstbrug[veld];
      return [klein(nieuwste ? naamVan(veld, nieuwste) : veld), p?.bedrag == null ? undefined : `${nieuwste!.jaar}: ${tekst(veld, p, bedragNotatie([p.bedrag]))}`];
    })];
}

export function brugvoorbehoud(analyse: Uitkomst["analyse"], periode: number) {
  const verschillen = analyse.winstbrug?.perioden[periode];
  const rijen = brugjaren(analyse);
  return verschillen ? [rijen.at(-1)?.winstbrug.per_100.reden, ...renteuitleg(rijen.slice(-1)), ...voorbehouden(verschillen, postnamen(analyse))] : [];
}
