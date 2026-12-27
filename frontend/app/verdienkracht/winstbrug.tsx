import type { Jaar, Uitkomst, Winstbrug as Brug, Winstbrugpost, Winstbrugpunt } from "./model";
import { MIN, bedragNotatie, jarenreeks, klein, lengtetekst, metTeken, opsomming, perTekst, samenOfPerJaar, vaststellingzin } from "./notatie";
import { Herkomst } from "./herkomst";
import { Bespreek } from "../dialoog/kaarten";
import { reeksregel, useTekstvorm } from "../tekstvorm";
import { beeld, cijfer } from "../cijferkenmerk";
import tabel from "../verdienkracht.module.css";
import styles from "../winstbrug.module.css";

export const WINSTBRUGVRAAG = "Waardoor verschilt de groepswinst van het bedrijfsresultaat?";
const POSTEN: [Winstbrugpost, naam: string, herkomst: string[]][] = [["resultaat", "Bedrijfsresultaat", ["resultaat"]],
  ["saldo", "Rente, deelnemingen en overig", ["winstbrug", "saldo"]], ["belasting", "Winstbelasting", ["winstbelasting", "bedrag"]],
  ["groepswinst", "Groepswinst", ["kas", "groepswinst"]]];
const VOORTGEZET = "Voortgezette activiteiten";
type Brugjaar = Jaar & Required<Pick<Jaar, "winstbrug">>;

/** Alleen een jaar met vastgelegde bedragen; een oudere uitkomst heeft ze niet. */
const brugjaren = (jaren: Jaar[]) => jaren.filter((r): r is Brugjaar => !!r.winstbrug);
const valutas = (r: Brugjaar) => POSTEN.flatMap(([veld]) => r.winstbrug[veld].valuta ?? []);

/** Een bijdrage krijgt een teken; het bedrijfsresultaat en de groepswinst zijn stand en geen bijdrage. Alle bedragen even precies,
    zodat zij ook na afronding optellen. */
function notatie(rijen: Brugjaar[]) {
  const bedrag = bedragNotatie(rijen.flatMap(r => POSTEN.map(([veld]) => r.winstbrug[veld].bedrag)));
  return (veld: Winstbrugpost, w: string) => veld === "saldo" || veld === "belasting" ? metTeken(Number(w), bedrag(w)) : bedrag(w).replace(/^-/, MIN);
}

/** Hoe een bedrag is vastgesteld en waarover het gaat. */
function status(veld: Winstbrugpost, p: Winstbrugpunt) {
  if (p.bedrag == null) return undefined;
  if (veld === "saldo") return `berekend verschil${p.afgeleid ? ", rust op een afgeleid bedrag" : ""}`;
  const vaststelling = p.status !== "afgeleid" ? p.status : veld === "resultaat" ? "afgeleid volgens AIMM" : "afgeleid uit meerdere posten";
  return [vaststelling, veld === "belasting" && Number(p.bedrag) > 0 && "belastingbate", p.basis && klein(p.basis)].filter(Boolean).join(", ");
}

/** Van bedrijfsresultaat naar groepswinst, met begin- en eindjaar van de groeikaart naast elkaar. */
export function Winstbrug({ analyse, periode }: Uitkomst & { periode: number }) {
  const brug = analyse.winstbrug?.perioden[periode];
  const rijen = brugjaren(analyse.jaren);
  if (!brug || !rijen.length) return null;
  const getal = notatie(rijen);
  const kolommen = rijen.filter(r => r.jaar === brug.van || r.jaar === brug.tot);
  return <div className="card" id="winstbrug">
    <div className="card-h"><h2>{WINSTBRUGVRAAG}</h2><Bespreek kaart="winstbrug"/></div>
    <div className="card-b">
      <p>{brug.reden === undefined ? <strong>{oorzaakzin(brug, kolommen)}</strong>
        : <><strong>Vergelijking open.</strong> {brug.reden}</>}</p>
      {kolommen.length > 0 && <Beeld kolommen={kolommen} getal={getal}/>}
      {voorbehouden(brug).map(regel => <p key={regel}><strong>Beperkt vergelijkbaar:</strong> {regel}</p>)}
      <Open rijen={rijen}/>
      <p><strong>Let op:</strong> “Rente, deelnemingen en overig” is wat overblijft tussen bedrijfsresultaat, winstbelasting en groepswinst.
        AIMM splitst het niet uit. {winstbasis(rijen)}</p>
    </div>
    <Bedragen rijen={rijen} getal={getal}/>
  </div>;
}

const richting = (w: number) => w > 0 ? "steeg" : w < 0 ? "daalde" : "bleef gelijk";

/** De beweging van beide bedragen en de grootste bijdrage in de richting van het verschil. Rangorde en oorzaak komen uit de analyse. */
function oorzaakzin({ verandering, verschil, oorzaken, enige }: Extract<Brug, { verschil: string }>, [begin, eind]: Brugjaar[]) {
  const [winst, resultaat, v] = [verandering.groepswinst, verandering.resultaat, verschil].map(Number) as [number, number, number];
  if (v === 0) return "Het verschil tussen groepswinst en bedrijfsresultaat bleef gelijk.";
  const beweging = winst * resultaat > 0
    ? `De groepswinst ${richting(winst)} in ${eind!.winstbrug.groepswinst.valuta} ${v * winst > 0 ? "meer" : "minder"} dan het bedrijfsresultaat`
    : `De groepswinst ${richting(winst)}, terwijl het bedrijfsresultaat ${richting(resultaat)}`;
  const namen = oorzaken.map(post => post === "saldo" ? `het ${Number(verandering.saldo) > 0 ? "hogere" : "lagere"} saldo van rente, deelnemingen en overig`
    : belastingoorzaak(Number(begin!.winstbrug.belasting.bedrag), Number(eind!.winstbrug.belasting.bedrag)));
  return `${beweging}, ${namen.length > 1 ? `evenveel door ${namen.join(" als door ")}` : `${enige ? "" : "vooral "}door ${namen[0]}`}.`;
}

/** Beide als bijdrage aan de winst: een last is negatief, een bate positief. */
function belastingoorzaak(was: number, nu: number) {
  if (was * nu < 0) return nu > 0 ? "een belastingbate in plaats van een last" : "een belastinglast in plaats van een bate";
  return was > 0 || nu > 0 ? `de ${nu > was ? "hogere" : "lagere"} belastingbate` : `de ${nu < was ? "hogere" : "lagere"} belasting`;
}

const voorbehouden = ({ van, tot, lengte, vaststelling }: Brug) => van == null || tot == null ? [] : [
  ...lengte ? [`${lengtetekst(van, tot, lengte)}. De bedragen zijn niet omgerekend.`] : [],
  ...vaststelling ? [`het bedrijfsresultaat van ${vaststellingzin(van, tot, vaststelling)}`] : []];

/** Waarover belasting en groepswinst gaan; een verschil daartussen zit in het saldo. */
function winstbasis(rijen: Brugjaar[]) {
  const bases = rijen.flatMap(({ jaar, winstbrug: { groepswinst: { basis } } }) => basis ? [{ jaar, voortgezet: basis === VOORTGEZET }] : []);
  const voortgezet = bases.filter(b => b.voortgezet).map(b => b.jaar);
  return ["De winstbelasting betreft de voortgezette activiteiten.",
    voortgezet.length > 0 && `In ${jarenreeks(voortgezet)} betreft ook de groepswinst alleen die activiteiten.`,
    voortgezet.length < bases.length && `${voortgezet.length ? "In de andere jaren betreft de groepswinst" : "De groepswinst betreft"
      } de hele groep; een resultaat uit beëindigde activiteiten zit dan in het saldo.`].filter(Boolean).join(" ");
}

/** Waarom bedragen openblijven. Dezelfde reden bij meer bedragen staat er eenmaal. */
function Open({ rijen }: { rijen: Brugjaar[] }) {
  const namen = new Map<string, string[]>();
  for (const [veld, naam] of POSTEN) for (const [jaren, reden] of perTekst(rijen.flatMap(r => {
    const { reden } = r.winstbrug[veld];
    return reden ? [[String(r.jaar), reden] as [string, string]] : [];
  }))) namen.set(`${jaren}: open · ${reden}`, [...namen.get(`${jaren}: open · ${reden}`) ?? [], naam]);
  return namen.size > 0 && <ul>{[...namen].map(([regel, posten]) => <li key={regel}>
    {posten.length === POSTEN.length ? "Alle bedragen" : opsomming.format(posten.map((naam, i) => i ? klein(naam) : naam))} {regel}</li>)}</ul>;
}

/** Per bedrag beide jaren onder elkaar op één schaal. Met een bekend saldo begint elke bijdrage waar de vorige eindigt; anders staat
    elk bekend bedrag vanaf nul. Een bedrag in een andere valuta dan die van de schaal staat alleen in tekst. */
function Beeld({ kolommen, getal }: { kolommen: Brugjaar[]; getal: ReturnType<typeof notatie> }) {
  const alsTekst = useTekstvorm();
  const munt = kolommen.flatMap(valutas).at(-1);
  const los = kolommen.some(r => r.winstbrug.saldo.bedrag == null);
  const jaren = opsomming.format(kolommen.map(r => String(r.jaar))).replace(" en ", " naast ");
  if (alsTekst) return <><p>{jaren}; een plus telt op bij de winst, een min gaat eraf</p>
    <ul>{POSTEN.map(([veld, naam]) => <li key={veld}>{naam} · {reeksregel(kolommen.map(r => [r.jaar, tekst(veld, r.winstbrug[veld], getal)]))}</li>)}</ul></>;
  const balken = kolommen.map(r => {
    const w = (veld: Winstbrugpost) => Number(r.winstbrug[veld].bedrag);
    const stand = r.winstbrug.saldo.bedrag == null ? undefined : w("resultaat") + w("saldo");
    const van: Record<Winstbrugpost, number> = { resultaat: 0, saldo: stand == null ? 0 : w("resultaat"), belasting: stand ?? 0, groepswinst: 0 };
    return new Map(POSTEN.flatMap(([veld]) => r.winstbrug[veld].bedrag == null || r.winstbrug[veld].valuta !== munt ? []
      : [[veld, [van[veld], van[veld] + w(veld)] as const]]));
  });
  const grenzen = balken.flatMap(b => [...b.values()].flat());
  const [laag, hoog] = [Math.min(0, ...grenzen), Math.max(0, ...grenzen)];
  const plaats = (w: number) => (w - laag) / (hoog - laag || 1) * 100;
  return <>
    <p className={styles.legenda}><span>{jaren} · miljoen {munt}</span>
      {kolommen.map((r, i) => <span key={r.jaar}><i className={`${styles.vak} ${i === kolommen.length - 1 ? styles.eind : ""}`}/>{r.jaar}</span>)}
      <span><i className={`${styles.vak} ${styles.min}`}/>gearceerd met een min gaat eraf</span>
      {los && <span>zonder saldo staat elk bedrag vanaf nul</span>}</p>
    <ul className={styles.brug}>{POSTEN.map(([veld, naam]) => <li key={veld}>
      <div><strong>{naam}</strong><small className="muted">{samenOfPerJaar(kolommen.filter(r => r.winstbrug[veld].bedrag != null)
        .map(r => [r.jaar, status(veld, r.winstbrug[veld])]))}</small></div>
      <div className={styles.sporen}><i className={styles.nul} style={{ left: `calc((100% - var(--jaar) - var(--label)) * ${plaats(0) / 100} + var(--jaar))` }}/>
        {kolommen.map((r, i) => {
          const p = r.winstbrug[veld], balk = balken[i]!.get(veld);
          const [links, rechts] = balk ? [Math.min(...balk), Math.max(...balk)] : [0, 0];
          return <div key={r.jaar} className={styles.regel} {...beeld(naam, r.jaar)}><small>{r.jaar}</small><span className={styles.spoor}>
            {balk && rechts > links && <i className={`${styles.staaf} ${i === kolommen.length - 1 ? styles.eind : ""} ${balk[1] < balk[0] ? styles.min : ""}`}
              style={{ left: `${plaats(links)}%`, width: `${plaats(rechts) - plaats(links)}%` }}/>}
            <span className={styles.label} style={{ left: `${plaats(rechts)}%` }}>{p.bedrag == null ? <span className="muted">open</span>
              : <strong>{getal(veld, p.bedrag)}{p.valuta !== munt && ` ${p.valuta}`}</strong>}</span>
          </span></div>;
        })}</div>
    </li>)}</ul>
  </>;
}

/** Eén bedrag met eenheid en status, of open. */
const tekst = (veld: Winstbrugpost, p: Winstbrugpunt, getal: ReturnType<typeof notatie>) => p.bedrag == null ? "open"
  : `${getal(veld, p.bedrag)} miljoen ${p.valuta}, ${status(veld, p)}`;

/** De twee bijdragen per jaar zoals de kaart ze toont, voor de vergelijking na verversen. Resultaat en groepswinst vergelijkt die al. Elk
    bedrag houdt zijn eigen decimalen, zodat een wijziging elders het niet anders laat lijken. */
export const bijdragen = (jaren: Jaar[]) => POSTEN.filter(([veld]) => veld === "saldo" || veld === "belasting").map(([veld, naam]) =>
  [`${naam}, bijdrage aan de groepswinst`, new Map(jaren.map(({ jaar, winstbrug }) => [jaar, winstbrug?.[veld].bedrag == null ? undefined
    : tekst(veld, winstbrug[veld], (_, w) => metTeken(Number(w), bedragNotatie([w])(w)))]))] as const);

/** De vier bedragen van elk jaar van de periode met hun herkomst. */
function Bedragen({ rijen, getal }: { rijen: Brugjaar[]; getal: ReturnType<typeof notatie> }) {
  const munt = rijen.flatMap(valutas).at(-1);
  return <details className={tabel.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box"><table className={`table ${tabel.kas}`}>
      <caption>Miljoenen {munt} · een plus telt op bij de winst, een min gaat eraf. Het verslag meldt een belastinglast zelf als positief bedrag en een bate als negatief.</caption>
      <thead><tr><th scope="col">Bedrag</th>{rijen.map(r => <th className="num" scope="col" key={r.jaar}>{r.jaar}</th>)}</tr></thead>
      <tbody>{POSTEN.map(([veld, naam, pad]) => <tr key={veld}>
        <th scope="row">{naam}<br/><small className="muted">{samenOfPerJaar(rijen.filter(r => r.winstbrug[veld].bedrag != null)
          .map(r => [r.jaar, status(veld, r.winstbrug[veld])]))}</small></th>
        {rijen.map(r => {
          const p = r.winstbrug[veld];
          return <td className="num" key={r.jaar} {...cijfer(naam, r.jaar, { tekst: p.bedrag == null ? undefined : tekst(veld, p, getal).replace(", ", " · ") })}>
            {p.bedrag == null ? "open" : getal(veld, p.bedrag)}{p.bedrag != null && p.valuta !== munt && ` ${p.valuta}`}
            <Herkomst rij={r} pad={pad} naam={`${naam} ${r.jaar}`} eenheid={p.valuta && `miljoenen ${p.valuta}`}/></td>;
        })}
      </tr>)}</tbody>
    </table></div>
  </details>;
}

/** De vier bedragen van begin- naar eindjaar voor de openingsvraag van een gesprek. */
export function brugcijfers(analyse: Uitkomst["analyse"] | undefined, periode: number): [naam: string, tekst?: string][] {
  const brug = analyse?.winstbrug?.perioden[periode];
  const rijen = brugjaren(analyse?.jaren ?? []);
  const getal = notatie(rijen);
  const kolommen = rijen.filter(r => r.jaar === brug?.van || r.jaar === brug?.tot);
  return POSTEN.map(([veld, naam]) => [klein(naam), kolommen.some(r => r.winstbrug[veld].bedrag != null)
    ? kolommen.map(r => `${r.jaar}: ${tekst(veld, r.winstbrug[veld], getal)}`).join(" → ") : undefined]);
}

export function brugvoorbehoud(analyse: Uitkomst["analyse"], periode: number) {
  const brug = analyse.winstbrug?.perioden[periode];
  return brug ? [brug.reden, ...voorbehouden(brug)] : [];
}
