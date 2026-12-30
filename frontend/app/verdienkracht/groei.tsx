import type { Groei as Periodegroei, Groeipunt, Groeireeks, Jaar, Uitkomst } from "./model";
import { bedragNotatie, dagen, klein, metTeken, miljoen, MIN, opsomming, perAandeel, percentage, punt } from "./notatie";
import { Herkomst, herkomstVan, toelichting } from "./herkomst";
import { postnamen } from "./namen";
import { ontbreekt, type Tegelinhoud } from "./kerncijfers";
import { WINST, Winstbron } from "../prijstabel";
import { grenswoord, isOpen, type Uitkomstcijfer } from "../cijfer";
import { voorbehoudregel } from "../cijferregel";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { AlleenTekst, openTekst, reeksregel, useTekstvorm } from "../tekstvorm";
import { jaargrens, plaats, voorbehoudregels } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import { openregels } from "./jaarkaart";
import { winstbrugvraag } from "./winstbrug";
import styles from "../verdienkracht.module.css";

/** De vier reeksen in de volgorde van de kaart. */
const REEKSEN: readonly Groeireeks[] = ["omzet", "resultaat", "groepswinst", "per_aandeel"];
/** De naam van elke reeks, ook als de uitkomst haar niet kan vergelijken. */
export function reeksnamen(analyse?: Uitkomst["analyse"]): [Groeireeks, string][] {
  const { inkomsten, resultaat, groepswinst } = postnamen(analyse);
  return [["omzet", inkomsten], ["resultaat", resultaat], ["groepswinst", groepswinst], ["per_aandeel", "Winst per aandeel"]];
}
type Reeksen = NonNullable<Periodegroei["reeksen"]>;
/** Een periode waarin AIMM de reeksen kon vergelijken. */
type Vergeleken = Periodegroei & { van: number; tot: number; reeksen: Reeksen };
const isVergeleken = (g?: Periodegroei): g is Vergeleken => !!g?.reeksen && g.van != null && g.tot != null;
const over = ({ van, tot }: Vergeleken) => `${van}–${tot}`;

/** Hoe omzet, bedrijfsresultaat, groepswinst en winst per aandeel over dezelfde jaren groeiden. */
export function Groei({ analyse, periode }: Uitkomst & { periode: number }) {
  const groei = analyse.groei?.perioden[periode];
  if (!analyse.groei || !groei) return null;
  const { inkomsten } = postnamen(analyse);
  // Waar elk cijfer op de kaart staat, met zijn waarde zoals de lijst haar noemt.
  const waarden = new Map(groeicijfers(analyse, periode).map(c => [c.id, c.tekst.split(" · ")[0]!]));
  const wijs = (id: string) => waarden.has(id) ? plaats(id, waarden.get(id)!) : {};
  return <div className="card" id="groei">
    <div className="card-h"><h2>Groeit de winst mee met de {klein(inkomsten)}?</h2><Bespreek kaart="groei"/></div>
    <div className="card-b">
      {!isVergeleken(groei) ? <><div className={styles.ontbreekt}>Ontbreekt</div><p>{groei.reden}</p></> : <>
        <Periode groei={groei} wijs={wijs}/>
        <Verloop groei={groei}/>
        <Toelichting analyse={analyse} groei={groei}/>
      </>}
      {groei.zinnen.buiten.map(regel => <p key={regel}>{regel}</p>)}
      <AlleenTekst><p>{WINST} per boekjaar · {reeksregel(analyse.jaren.map(({ jaar }) => {
        const c = analyse.groei!.cijfers.per_aandeel[jaar];
        return [jaar, !c || isOpen(c) ? openTekst(c?.reden) : [`${getal(c)} ${c.eenheid}`, c.herkomst?.stappen && c.status, c.toets?.woorden].filter(Boolean).join(", ")];
      }))}</p></AlleenTekst>
    </div>
    {isVergeleken(groei) && <Bedragen analyse={analyse} groei={groei} wijs={wijs}/>}
  </div>;
}

/** Een bedrag zo kort als de kaart het toont, met zijn eenheid. */
const getal = (c: Uitkomstcijfer) => c.per ? perAandeel(c.waarde!, "", 3).trim() : miljoen(c.waarde);
const eenheid = ({ per, eenheid: valuta = "" }: Uitkomstcijfer) => `${per ? "" : "miljoen "}${valuta}`.trim();
export const groeitekst = ({ groei, geschat }: { groei?: string; geschat?: unknown }) => groei == null ? undefined
  : `${geschat ? "≈ " : ""}${metTeken(Number(groei), punt(Math.abs(Number(groei))))}%`;
/** De groei als percentage of in woorden; een open groei heeft geen van beide. */
export const groeiwaarde = (c: Uitkomstcijfer) => groeitekst({ groei: c.waarde, geschat: c.geschat }) ?? c.woorden;
const begin = ({ punten }: Reeksen[Groeireeks]) => punten[0]!.cijfer;
const eind = ({ punten }: Reeksen[Groeireeks]) => punten.at(-1)!.cijfer;

/** Beide bedragen met hun jaar en eenheid. */
function bedragen(reeks: Reeksen[Groeireeks]) {
  const [van, tot] = [begin(reeks), eind(reeks)];
  const zelfde = isOpen(van) || isOpen(tot) || van.eenheid === tot.eenheid;
  const deel = (c: Uitkomstcijfer) => `${isOpen(c) ? "open" : getal(c)}${!zelfde && !isOpen(c) ? ` ${eenheid(c)}` : ""} (${c.periode.jaar})`;
  return `${deel(van)} → ${deel(tot)}${zelfde ? ` ${eenheid(van.eenheid ? van : tot)}` : ""}`;
}

/** Hoe een jaarbedrag is vastgesteld en waarover het gaat. */
const jaarstatus = (c: Uitkomstcijfer) => [...c.kort ?? [], c.status, c.basis?.toLowerCase(), c.toets?.woorden].filter(Boolean).join(" · ");

/** De groei van één reeks zonder beeld: het getal, beide jaarbedragen en elk voorbehoud van de kaart dat hierover gaat. */
export function groeimaatstaf(analyse: Uitkomst["analyse"], periode: number, veld: Groeireeks): Tegelinhoud {
  const groei = analyse.groei?.perioden[periode];
  if (!isVergeleken(groei)) return { getal: ontbreekt, vergelijking: groei?.reden, status: groei?.zinnen.buiten ?? [] };
  const reeks = groei.reeksen[veld], c = reeks.cijfer;
  return { periode: over(groei), vergelijking: bedragen(reeks),
    getal: c.waarde == null ? <span className={styles.ontbreekt}>{c.woorden ?? "open"}</span> : <strong>{groeiwaarde(c)}</strong>,
    status: [reeks.bedragstatus, ...groei.zinnen.buiten, ...c.vergelijking ?? []] };
}

/** Een groei in woorden, voor het cijferpakket en een gesprek. De status achteraan geldt alleen voor de jaarbedragen. */
const groeidelen = (reeks: Reeksen[Groeireeks]) => {
  const { cijfer: c, bedragstatus } = reeks;
  return [c.geschat, ...c.kort ?? [], `${c.status ? `${c.status} door AIMM uit ` : ""}${bedragen(reeks)}`, bedragstatus && `status van de jaarbedragen: ${bedragstatus}`].filter(d => !!d) as string[];
};

const jaarsleutel = (veld: Groeireeks, jaar: number) => `groei|${veld}|${jaar}`;
const groeisleutel = (veld: Groeireeks, groei: Vergeleken) => `groei|groei.${veld}|${over(groei)}`;
/** Waar de grens van een jaarbedrag in de uitkomst staat: bij zijn plek in de jaarrij, of bij zijn eigen naam als het daar niet staat. */
const grenspad = (veld: Groeireeks, c: Uitkomstcijfer) => c.herkomst?.pad?.join(".") ?? veld;

/** Een jaarbedrag met alle decimalen uit het verslag; alle bedragen in miljoenen hebben er evenveel. */
function bedragVoluit({ reeksen }: Vergeleken) {
  const notatie = bedragNotatie(REEKSEN.flatMap(veld => reeksen[veld].punten.flatMap(({ cijfer: c }) => c.per ? [] : [c.waarde])));
  return (c: Uitkomstcijfer) => `${grenswoord(c)}${c.per ? getal(c) : notatie(c.waarde).replace(/^-/, MIN)} ${eenheid(c)}`;
}

/** De cijfers van de kaart in woorden, voor het gesprek: de groei van elke reeks en per boekjaar de bedragen, rechtstreeks uit de uitkomst. */
export function groeicijfers(analyse: Uitkomst["analyse"], periode: number): Lijstcijfer[] {
  const groei = analyse.groei?.perioden[periode];
  if (!isVergeleken(groei)) return [];
  const { van, tot, reeksen } = groei, voluit = bedragVoluit(groei), kaart = KAARTEN.groei[1];
  const rijen = new Map(analyse.jaren.map(r => [r.jaar, r]));
  return [...REEKSEN.map((veld): Lijstcijfer => {
    const reeks = reeksen[veld], c = reeks.cijfer, waarde = groeiwaarde(c), delen = groeidelen(reeks);
    return { id: groeisleutel(veld, groei), kaart, begrip: c.begrip, jaar: over(groei), geschat: !!c.geschat, uit: [["groei", veld, van], ["groei", veld, tot]],
      tekst: waarde ? [waarde, ...delen].join(" · ") : "open", vooraan: waarde || !c.reden ? [] : [c.reden], toelichting: [...waarde ? [] : delen, ...voorbehoudregel(c.voorbehoud)] };
  }), ...reeksen.omzet.punten.toReversed().flatMap(({ jaar }) => REEKSEN.flatMap((veld): Lijstcijfer[] => {
    const c = reeksen[veld].punten.find(p => p.jaar === jaar)?.cijfer, rij = rijen.get(jaar);
    if (!c) return [];
    const h = rij && c.herkomst?.pad ? herkomstVan(c, rij) : undefined, open = isOpen(c), grens = jaargrens(analyse, grenspad(veld, c), jaar);
    return [{ id: jaarsleutel(veld, jaar), kaart, begrip: c.begrip, jaar: String(jaar), geschat: !!c.geschat, tekst: open ? "open" : [voluit(c), jaarstatus(c)].filter(Boolean).join(" · "),
      vooraan: open && c.reden ? [c.reden] : [],
      toelichting: [...new Set([...h && rij ? open ? openregels(h) : toelichting(rij, h, `${c.begrip} ${jaar}`, `miljoenen ${c.eenheid}`) : aandeelregels(c),
        ...c.toets?.uitleg ? [c.toets.uitleg] : [], ...voorbehoudregel(grens ? grens.split("\n") : [])])] }];
  }))];
}

/** De groei van begin- naar eindjaar op één schaal, met de groei van de omzet als streeplijn. */
function Periode({ groei, wijs }: { groei: Vergeleken; wijs: (id: string) => object }) {
  const { van, tot, reeksen } = groei;
  if (useTekstvorm()) return <><p>Groei van {van} naar {tot}</p><ul>{REEKSEN.map(veld => <li key={veld}>{begin(reeksen[veld]).begrip}: {
    [groeiwaarde(reeksen[veld].cijfer) ?? "groei open", ...groeidelen(reeksen[veld])].join(" · ")}</li>)}</ul></>;
  const waarden = REEKSEN.flatMap(veld => reeksen[veld].cijfer.waarde ?? []).map(Number);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  const plek = (w: number) => `${(w - laag) / (hoog - laag || 1) * 100}%`;
  const omzet = reeksen.omzet.cijfer.waarde;
  const vastgesteld = [...new Set(REEKSEN.flatMap(veld => reeksen[veld].cijfer.status ?? []))];
  return <>
    <p className="muted">Groei van {van} naar {tot}{vastgesteld.length > 0 && `, door AIMM ${opsomming.format(vastgesteld)} uit de jaarbedragen`}{omzet != null && ` · de streeplijn is de groei van de ${klein(begin(reeksen.omzet).begrip)}`}</p>
    <ul className={styles.groeirijen}>{REEKSEN.map(veld => {
      const reeks = reeksen[veld], c = reeks.cijfer, w = c.waarde == null ? undefined : Number(c.waarde);
      return <li key={veld} {...wijs(groeisleutel(veld, groei))}>
        <div><strong>{begin(reeks).begrip}</strong><small className="muted">{bedragen(reeks)}</small><small className="muted">{reeks.bedragstatus}</small></div>
        <div className={styles.groeispoor}><div>
          <i className={styles.groeinul} style={{ left: plek(0) }}/>
          {omzet != null && <i className={styles.groeiomzet} style={{ left: plek(Number(omzet)) }}/>}
          {w != null && <i className={`${styles.groeistaaf}${w < 0 ? ` ${styles.groeidaling}` : ""}`}
            style={{ left: plek(Math.min(0, w)), width: `${Math.abs(w) / (hoog - laag || 1) * 100}%` }}/>}
          <span className={styles.groeilabel} style={{ left: plek(Math.max(0, w ?? 0)) }}>
            {w == null ? <span className={styles.ontbreekt}>{c.woorden ?? "open"}</span> : <strong>{groeiwaarde(c)}</strong>}
            {c.kort?.map(tekst => <small key={tekst}>{tekst}</small>)}</span>
        </div></div>
      </li>;
    })}</ul>
  </>;
}

/** Per jaar de index met het beginjaar op 100, of het bedrag waar een index niet kan. */
function Verloop({ groei: { van, reeksen } }: { groei: Vergeleken }) {
  const alsTekst = useTekstvorm();
  const jaren = reeksen.omzet.punten.map(p => p.jaar);
  const rijen = REEKSEN.map(veld => {
    const { index, punten } = reeksen[veld];
    const laatste = punten.findLast(p => !isOpen(p.cijfer))?.cijfer;
    // De eenheid staat bij de reeks; een bedrag in een andere valuta noemt die zelf.
    const bedrag = ({ cijfer: c }: Groeipunt, voluit?: boolean) => `${getal(c)}${voluit ? ` ${eenheid(c)}` : c.eenheid === laatste?.eenheid ? "" : ` ${c.eenheid}`}`;
    return { veld, naam: begin(reeksen[veld]).begrip, punten, bedrag, index, eenheid: laatste && eenheid(laatste), metBedrag: punten.some(p => !isOpen(p.cijfer) && p.index == null) };
  });
  const index = (p: Groeipunt) => `${p.geschat ? "≈ " : ""}${percentage(Number(p.index), 0)}`;
  if (alsTekst) return <><p>Verloop per jaar, {van} = 100; waar geen index kan, staat het bedrag</p><ul>{rijen.map(r =>
    <li key={r.veld}>{r.naam} · {reeksregel(r.punten.map(p => [p.jaar, isOpen(p.cijfer) ? "open"
      : [p.index != null ? index(p) : r.bedrag(p, true), p.merk, p.beperkt && "beperkt vergelijkbaar"].filter(Boolean).join(", ")]))}</li>)}</ul></>;
  return <div className={`table-box ${styles.groeiverloop}`}><table className="table">
    <caption>Verloop per jaar · {van} = 100</caption>
    <thead><tr><th><span className="visually-hidden">Reeks</span></th>{jaren.map(j => <th key={j} scope="col">{j}</th>)}</tr></thead>
    <tbody>{rijen.map(r => <tr key={r.veld}><th scope="row">{r.naam}
      {r.metBedrag && <small className="muted">{r.index ? "zonder index: " : ""}bedrag in {r.eenheid}</small>}</th>
      {r.punten.map(p => <td key={p.jaar}>{isOpen(p.cijfer) ? <span className="muted">open</span>
        : p.index != null ? index(p) : r.bedrag(p)}
        {p.merk && <small>{p.merk}</small>}{p.beperkt && <small>beperkt</small>}</td>)}</tr>)}</tbody>
  </table></div>;
}

/** Wat vaststaat, wat een groei begrenst en wat de kaart niet bewijst. */
function Toelichting({ analyse, groei: { zinnen, reeksen } }: Uitkomst & { groei: Vergeleken }) {
  const naam = (veld: Groeireeks) => klein(begin(reeksen[veld]).begrip);
  const { voorbehoud, redenen = [] } = zinnen;
  return <>
    <p><strong>Wat vaststaat:</strong> {zinnen.vaststaat}</p>
    <Grenzen regels={voorbehoudregels(analyse, reeksen.omzet.punten.map(p => p.jaar), REEKSEN.map(veld => grenspad(veld, begin(reeksen[veld]))))} genoemd={[voorbehoud?.tekst]}/>
    {zinnen.afronding && <p>{zinnen.afronding}</p>}
    {voorbehoud && <p><strong>Voorbehoud</strong> {voorbehoud.bij} · {voorbehoud.tekst}.</p>}
    {redenen.length > 0 && <ul>{redenen.map(r => <li key={r}>{r}</li>)}</ul>}
    <p><strong>Let op:</strong> deze kaart verklaart het verschil in groei niet. Tussen {naam("resultaat")} en {naam("groepswinst")} staan rente, belasting en
      overige posten.{analyse.winstbrug && <>{" "}Wat zij deden, staat in <a href="#winstbrug">{winstbrugvraag({ resultaat: naam("resultaat"), groepswinst: naam("groepswinst") })}</a></>} Wat het aantal aandelen met de winst per aandeel deed, staat
      in <a href="#aandeelhouder">Komt de groei bij mij als aandeelhouder aan?</a>
      {zinnen.basisverschil.map(tekst => ` ${tekst}`)}</p>
  </>;
}

/** Per boekjaar de vier bedragen met hun herkomst. */
function Bedragen({ analyse, groei, wijs }: Uitkomst & { groei: Vergeleken; wijs: (id: string) => object }) {
  const rijen = new Map(analyse.jaren.map(r => [r.jaar, r]));
  const { reeksen } = groei, voluit = bedragVoluit(groei);
  const onzeker = reeksen.per_aandeel.punten.find(p => p.cijfer.toets)?.cijfer.toets;
  return <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="card-b">
      <p className="muted">Groei = bedrag in het eindjaar / bedrag in het beginjaar − 1. De winst per aandeel staat op de aandelenbasis van het laatste
        jaarverslag{onzeker && `, behalve waar “${onzeker.woorden}” staat`}. Die basis volgt uit de jaarverslagen
        zelf: een later verslag herhaalt eerdere bedragen of meldt de splitsing die het verschil verklaart.</p>
      {reeksen.omzet.punten.toReversed().map(({ jaar, cijfer: { periode: { start, eind: slot } } }) => {
        const rij: Jaar | undefined = rijen.get(jaar);
        return <section key={jaar} className={styles.kasbron}>
          <h3>{jaar}{start && slot && ` · ${dagen(start, slot)}`}</h3>
          <ul>{REEKSEN.map(veld => {
            const c = reeksen[veld].punten.find(q => q.jaar === jaar)!.cijfer, pad = c.herkomst?.pad;
            return <li key={veld} {...wijs(jaarsleutel(veld, jaar))}>{c.begrip} · {isOpen(c) ? `open · ${c.reden}` : `${voluit(c)} · ${jaarstatus(c)}`}
              {pad ? rij && <Herkomst rij={rij} pad={pad} naam={`${c.begrip} ${jaar}`} eenheid={c.eenheid && `miljoenen ${c.eenheid}`}/>
                : <>{c.toets?.uitleg && <p>{c.toets.uitleg}</p>}<Aandeelbron c={c} jaar={jaar}/></>}</li>;
          })}</ul>
        </section>;
      })}
    </div>
  </details>;
}

/** Hoe het bedrag per aandeel uit de jaarverslagen volgt, zonder de bronposten. */
const aandeelregels = ({ herkomst: h }: Uitkomstcijfer) => [...h?.regels ?? [], ...h?.groepen?.flatMap(g => g.posten.flatMap(p => p.zinnen)) ?? [],
  ...h?.stappen?.map(stap => `Berekening · ${stap}`) ?? []];

/** Het gemelde bedrag per aandeel en elke splitsing waarvoor het is omgerekend, met het bewijs uit de jaarverslagen. */
function Aandeelbron({ c: { herkomst: h, begrip }, jaar }: { c: Uitkomstcijfer; jaar: number }) {
  if (!h?.groepen) return null;
  return <details className={styles.uitklap}>
    <summary>Herkomst<span className="visually-hidden"> van {klein(begrip)} {jaar}</span></summary>
    <div className={styles.herkomstblok}>
      {h.regels?.map(regel => <p key={regel}>{regel}</p>)}
      {h.groepen.flatMap(g => g.posten).map(({ zinnen, feiten }, i) => <div key={i}>{zinnen.map(zin => <p key={zin}>{zin}</p>)}
        {feiten.map((feit, n) => <Winstbron key={n} feit={feit}/>)}</div>)}
      {h.stappen?.map(stap => <p key={stap}>Berekening · {stap}</p>)}
    </div>
  </details>;
}
