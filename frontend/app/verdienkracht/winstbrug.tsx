import { useId, useState } from "react";
import type { Brugveld, Jaar, Uitkomst, Winstbrugpost } from "./model";
import { MIN, bedragNotatie, groot, klein, metTeken, miljoen, opsomming, perTekst, samenOfPerJaar } from "./notatie";
import { useBreedte } from "./grafieken";
import { Herkomst, toelichting, vind } from "./herkomst";
import { openregels } from "./jaarkaart";
import { postnamen } from "./namen";
import { Sluiting, bedragsom, sluitzin } from "./optelsom";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { openTekst, reeksregel, useTekstvorm, useVoluit } from "../tekstvorm";
import { grenswoord, isOpen, type Uitkomstcijfer } from "../cijfer";
import { beeld, jaargrens, plaats, voorbehoudregels } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import tabel from "../verdienkracht.module.css";
import styles from "../winstbrug.module.css";

const POSTEN = ["resultaat", "deelnemingen", "overig", "belasting", "rente", "groepswinst"] as const;
const VELDEN = [...POSTEN, "per_100"] as const;
/** Wat tussen beide uiteinden erbij komt of eraf gaat. */
const BIJDRAGEN = ["deelnemingen", "overig", "belasting", "rente"] as const;
type Uiteinden = Pick<ReturnType<typeof postnamen>, "resultaat" | "groepswinst">;
type Brugjaar = Jaar & Required<Pick<Jaar, "winstbrug">>;
type Getal = (waarde: string) => string;

/** Alleen een jaar met de cijfers van de stroom. */
const brugjaren = (analyse?: Uitkomst["analyse"]) => (analyse?.jaren ?? []).filter((r): r is Brugjaar => !!r.winstbrug?.cijfers);
export const winstbrugvraag = ({ groepswinst, resultaat }: Uiteinden) => `Waardoor verschilt de ${klein(groepswinst)} van het ${klein(resultaat)}?`;
const muntVan = (rijen: Brugjaar[]) => rijen.flatMap(r => POSTEN.flatMap(veld => r.winstbrug.cijfers[veld].eenheid ?? [])).at(-1);

/** Een bijdrage krijgt een teken; bedrijfsresultaat en groepswinst zijn een stand en geen bijdrage. */
function bedragtekst(veld: Winstbrugpost, c: Uitkomstcijfer, getal: Getal) {
  const tekst = veld === "resultaat" || veld === "groepswinst" ? getal(c.waarde!).replace(/^-/, MIN) : metTeken(Number(c.waarde), getal(c.waarde!.replace(/^-/, "")));
  return grenswoord(c) + tekst;
}

/** Alle bedragen even precies, zodat zij ook na afronding optellen. */
const volledig = (rijen: Brugjaar[]): Getal => bedragNotatie(rijen.flatMap(r => POSTEN.map(veld => r.winstbrug.cijfers[veld].waarde)));

/** Hoe een bedrag is vastgesteld en waarover het gaat. */
const status = (c: Uitkomstcijfer) => isOpen(c) ? undefined : [c.status, ...c.kort ?? [], c.basis].filter(Boolean).join(", ");

/** Eén bedrag met eenheid, of de groepswinst tegenover elke 100 bedrijfsresultaat in hele eenheden. */
const waarde = (veld: Brugveld, c: Uitkomstcijfer, getal: Getal) => isOpen(c) ? "open"
  : veld === "per_100" ? per100(c) : `${bedragtekst(veld, c, getal)} miljoen ${c.eenheid}`;
const per100 = (c: Uitkomstcijfer) => c.woorden ?? (c.waarde == null ? "open" : Math.round(Number(c.waarde)).toLocaleString("nl-NL"));
/** Hetzelfde met de status, of open met de reden. */
const tekst = (veld: Brugveld, c: Uitkomstcijfer, getal: Getal) => isOpen(c) ? openTekst(c.reden) : `${waarde(veld, c, getal)}, ${status(c)}`;

const plek = (c: Uitkomstcijfer, jaar: number) => `winstbrug|${c.begrip}|${jaar}`;

/** De cijfers van de kaart in woorden, voor het cijferpakket en het gesprek: rechtstreeks uit de uitkomst. */
export function winstbruglijst(analyse: Uitkomst["analyse"], periode: number): Lijstcijfer[] {
  const rijen = analyse.winstbrug?.perioden[periode] ? brugjaren(analyse) : [], getal = volledig(rijen);
  return VELDEN.flatMap(veld => rijen.map((r): Lijstcijfer => {
    const c = r.winstbrug.cijfers[veld], open = isOpen(c), h = c.herkomst?.pad && vind(r, c.herkomst.pad), naam = `${c.begrip} ${r.jaar}`;
    return { id: plek(c, r.jaar), kaart: KAARTEN.winstbrug[1], begrip: c.begrip, jaar: String(r.jaar), geschat: !!c.geschat,
      tekst: [waarde(veld, c, getal), !c.woorden && status(c)].filter(Boolean).join(" · "), vooraan: open && c.reden ? [c.reden] : undefined,
      toelichting: [...c.woorden && c.reden ? [groot(c.reden)] : [], ...h ? open ? openregels(h) : toelichting(r, h, naam, c.eenheid && `miljoenen ${c.eenheid}`) : [],
        ...jaargrens(analyse, grenspad(veld), r.jaar)?.split("\n").filter(Boolean).map(zin => `Voorbehoud · ${zin}`) ?? []] };
  }));
}

/** Van bedrijfsresultaat naar groepswinst: per boekjaar één stroom, met een knop per jaar van de gekozen periode. */
export function Winstbrug({ analyse, periode }: Uitkomst & { periode: number }) {
  const [keuze, kies] = useState<number>();
  const alsTekst = useTekstvorm(), voluit = useVoluit();
  const verschillen = analyse.winstbrug?.perioden[periode];
  const rijen = brugjaren(analyse);
  if (!verschillen || !rijen.length) return null;
  const gekozen = rijen.find(r => r.jaar === keuze) ?? rijen.at(-1)!;
  return <div className="card" id="winstbrug">
    <div className="card-h"><h2>{winstbrugvraag(postnamen(analyse))}</h2><Bespreek kaart="winstbrug"/></div>
    <div className="card-b">
      {alsTekst ? <Reeksen rijen={rijen}/> : <>
        {(voluit ? rijen : [gekozen]).map(r => <Boekjaar key={voluit ? r.jaar : "gekozen"} rij={r}/>)}
        <div className={styles.jaren} role="group" aria-label={`Boekjaar, met de ${klein(gekozen.winstbrug.cijfers.per_100.begrip)}`}>{rijen.map(r =>
          <button type="button" key={r.jaar} aria-pressed={r === gekozen} className={r === gekozen ? "btn-primary" : undefined}
            onClick={() => kies(r.jaar)}>{r.jaar} · {per100(r.winstbrug.cijfers.per_100)}</button>)}</div>
      </>}
      {verschillen.zinnen.basis && <p className={styles.noot}><strong>Let op:</strong> {verschillen.zinnen.basis}</p>}
      <Grenzen regels={voorbehoudregels(analyse, rijen.map(r => r.jaar), VELDEN.map(grenspad))}/>
    </div>
    <Bedragen rijen={rijen}/>
  </div>;
}

/** Bedrijfsresultaat en bijdragen tellen op tot de groepswinst. */
const jaarsom = ({ winstbrug: { cijfers: c } }: Brugjaar) =>
  bedragsom(c.resultaat.eenheid, c.groepswinst.waarde ?? 0, ["resultaat" as const, ...BIJDRAGEN].map(veld => c[veld].waarde ?? 0));

/** Het gekozen jaar: de stroom, bij een verlies de bedragen als tekst, of waarom het jaar openblijft. */
function Boekjaar({ rij }: { rij: Brugjaar }) {
  const { jaar, winstbrug: { cijfers, zinnen: { kern: [kop, rest], uitleg } } } = rij;
  if (isOpen(cijfers.overig)) return <p aria-live="polite"><strong>{kop}</strong> {rest}</p>;
  const munt = cijfers.resultaat.eenheid, verlies = !!cijfers.per_100.woorden;
  return <>
    <p aria-live="polite" className={styles.kern}><strong>{kop}</strong>{rest && ` ${rest}`}</p>
    {verlies
      ? <ul>{POSTEN.filter(veld => !isOpen(cijfers[veld])).map(veld => <li key={veld} {...beeld(cijfers[veld].begrip, jaar)}>{cijfers[veld].begrip}: <strong>{
        bedragtekst(veld, cijfers[veld], miljoen)} miljoen {munt}</strong>, {status(cijfers[veld])}</li>)}</ul>
      : <Stroom rij={rij}/>}
    <Sluiting sommen={[jaarsom(rij)]}/>
    <p className={styles.noot}>{!verlies && <>Miljoen {munt}. De breedte volgt het bedrag; gearceerd gaat eraf. Elk jaar heeft
      zijn eigen schaal. </>}{uitleg.join(" ")}</p>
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
  const { jaar, winstbrug: { cijfers } } = rij;
  const [ref, breedte] = useBreedte<HTMLDivElement>(480, 60);
  const arcering = useId();
  const waarde = (veld: Winstbrugpost) => Number(cijfers[veld].waarde ?? 0);
  const bekend = BIJDRAGEN.filter(veld => !isOpen(cijfers[veld]));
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
    <li key={veld} style={{ top: midden }} {...beeld(cijfers[veld].begrip, jaar)}><span>{cijfers[veld].begrip}</span>{" "}
      <strong>{bedragtekst(veld, cijfers[veld], miljoen)}</strong></li>)}</ul>;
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

/** Een post en haar jaren per naam: het ene verslag meldt brutorente, het andere alleen de totale financieringslasten. */
const perNaam = (rijen: Brugjaar[], veld: Winstbrugpost) => [...Map.groupBy(rijen, r => r.winstbrug.cijfers[veld].begrip)];

/** Dezelfde bedragen van elk jaar als tekst. Hier staan zij volledig; wat de belegger bij een jaar op het scherm leest, staat erbij. */
function Reeksen({ rijen }: { rijen: Brugjaar[] }) {
  const getal = volledig(rijen), { groepswinst, per_100 } = rijen[0]!.winstbrug.cijfers;
  const afgerond = sluitzin(rijen.filter(r => !isOpen(r.winstbrug.cijfers.overig)).map(r => ({ ...jaarsom(r), jaar: r.jaar })));
  return <><p>Een plus telt op bij de winst, een min gaat eraf. De bedragen van een jaar sluiten op de {klein(groepswinst.begrip)}.</p>
    <ul>{POSTEN.flatMap(veld => perNaam(rijen, veld).map(([naam, jaren]) => <li key={naam}>{naam} · {
      reeksregel(jaren.map(r => [r.jaar, tekst(veld, r.winstbrug.cijfers[veld], getal)]))}</li>))}
    <li>{per_100.begrip} · {reeksregel(rijen.map(r => [r.jaar, tekst("per_100", r.winstbrug.cijfers.per_100, getal)]))}</li>
    {renteuitleg(rijen).map(regel => <li key={regel}>{regel}</li>)}</ul>
    {afgerond && <p>Het scherm toont deze bedragen afgerond, per boekjaar. {afgerond}.</p>}</>;
}

const renteuitleg = (rijen: Brugjaar[]) => perTekst(rijen.flatMap(({ jaar, winstbrug: { cijfers: { rente } } }) => rente.betekenis
  ? [[String(jaar), `${rente.begrip} · ${rente.betekenis}`] as [string, string]] : [])).map(([jaren, regel]) => `${regel} (${jaren})`);

/** De bijdragen per jaar zoals de tabel ze toont, voor de vergelijking na verversen. Resultaat en groepswinst vergelijkt die al. Elk
    bedrag houdt zijn eigen decimalen, zodat een wijziging elders het niet anders laat lijken. */
export function bijdragen(analyse: Uitkomst["analyse"]) {
  const rijen = brugjaren(analyse);
  return rijen.length ? BIJDRAGEN.map(veld => [rijen[0]!.winstbrug.cijfers[veld].voluit!, new Map(rijen.map(({ jaar, winstbrug: { cijfers } }) => {
    const c = cijfers[veld];
    return [jaar, isOpen(c) ? undefined : tekst(veld, c, bedragNotatie([c.waarde]))];
  }))] as const) : [];
}

/** Bedrijfsresultaat en groepswinst zijn dezelfde bedragen als op de andere kaarten. */
const grenspad = (veld: Brugveld) => veld === "resultaat" ? veld : veld === "groepswinst" ? "kas.groepswinst" : `winstbrug.${veld}`;

/** De bedragen van elk jaar van de periode met hun herkomst. */
function Bedragen({ rijen }: { rijen: Brugjaar[] }) {
  const munt = muntVan(rijen), getal = volledig(rijen);
  return <details className={tabel.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${tabel.kas}`}>
      <caption>Miljoenen {munt} · een plus telt op bij de winst, een min gaat eraf. Het verslag meldt een belastinglast zelf als positief bedrag en een bate als negatief.</caption>
      <thead><tr><th scope="col">Bedrag</th>{rijen.map(r => <th className="num" scope="col" key={r.jaar}>{r.jaar}</th>)}</tr></thead>
      <tbody>{VELDEN.map(veld => {
        const cijfers = rijen.map(r => [r, r.winstbrug.cijfers[veld]] as const);
        const namen = [...new Set(cijfers.map(([, c]) => c.begrip))];
        return <tr key={veld}>
          <th scope="row">{groot(opsomming.format(namen.map(klein)))}<br/><small className="muted">{
            samenOfPerJaar(cijfers.filter(([, c]) => c.waarde != null).map(([r, c]) => [r.jaar, status(c)]))}</small></th>
          {cijfers.map(([r, c]) => <td className="num" key={r.jaar} {...plaats(plek(c, r.jaar), waarde(veld, c, getal))}>
            {veld === "per_100" ? per100(c) : isOpen(c) ? "open" : <>{bedragtekst(veld, c, getal)}{c.eenheid !== munt && ` ${c.eenheid}`}</>}
            <Herkomst rij={r} pad={c.herkomst?.pad} naam={`${c.begrip} ${r.jaar}`} eenheid={c.eenheid && `miljoenen ${c.eenheid}`}/></td>)}
        </tr>;
      })}</tbody>
    </table></div>
  </details>;
}

/** Het getal per 100 van elk jaar en de bedragen van het nieuwste jaar, voor de openingsvraag van een gesprek. */
export function brugcijfers(analyse: Uitkomst["analyse"] | undefined): [naam: string, tekst?: string][] {
  const rijen = brugjaren(analyse), nieuwste = rijen.at(-1), getal = volledig(rijen), { groepswinst, resultaat } = postnamen(analyse);
  return [[klein(nieuwste?.winstbrug.cijfers.per_100.begrip ?? `${groepswinst} per 100 ${klein(resultaat)}`), rijen.some(r => r.winstbrug.cijfers.per_100.waarde != null)
    ? reeksregel(rijen.map(r => [r.jaar, tekst("per_100", r.winstbrug.cijfers.per_100, getal)])) : undefined],
    ...POSTEN.map((veld): [string, string?] => {
      const c = nieuwste?.winstbrug.cijfers[veld];
      return [klein(c?.begrip ?? veld), !c || isOpen(c) ? undefined : `${nieuwste!.jaar}: ${tekst(veld, c, bedragNotatie([c.waarde]))}`];
    })];
}

export function brugvoorbehoud(analyse: Uitkomst["analyse"], periode: number) {
  const zinnen = analyse.winstbrug?.perioden[periode]?.zinnen, laatste = brugjaren(analyse).slice(-1);
  return zinnen ? [...laatste.map(({ winstbrug: { cijfers: { per_100: c } } }) => isOpen(c) ? c.reden : undefined), ...renteuitleg(laatste), ...zinnen.vergelijking] : [];
}
