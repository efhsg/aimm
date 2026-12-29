import type { Groei as Periodegroei, Groeipunt, Groeireeks, Jaar, Uitkomst } from "./model";
import { bedragNotatie, dagen, gemeld, groot, jarenreeks, klein, lengtetekst, metTeken, miljoen, MIN, opsomming, perAandeel, perTekst, percentage, punt, samenOfPerJaar, vaststellingzin } from "./notatie";
import { Herkomst } from "./herkomst";
import { postnamen } from "./namen";
import { ontbreekt, type Tegelinhoud } from "./kerncijfers";
import { verhouding } from "../prijshistorie";
import { WINST, Winstbron } from "../prijstabel";
import { Bespreek } from "../dialoog/kaarten";
import { AlleenScherm, AlleenTekst, openTekst, reeksregel, useTekstvorm } from "../tekstvorm";
import { cijfer, jaargrens, type Jaargrens } from "../cijferkenmerk";
import { winstbrugvraag } from "./winstbrug";
import styles from "../verdienkracht.module.css";

type Reeksnaam = [Groeireeks, string, lidwoord: string];
/** De vier reeksen met de naam uit de uitkomst; de winst per aandeel heeft daar geen eigen naam. */
export function reeksnamen(analyse?: Uitkomst["analyse"]): Reeksnaam[] {
  const { inkomsten, resultaat, groepswinst } = postnamen(analyse);
  return [["omzet", inkomsten, "de"], ["resultaat", resultaat, "het"], ["groepswinst", groepswinst, "de"], ["per_aandeel", "Winst per aandeel", "de"]];
}
/** De naam van een reeks binnen een zin. */
export const naamIn = (namen: Reeksnaam[], reeks: Groeireeks) => klein(namen.find(([veld]) => veld === reeks)![1]);
export const ONZEKER = "aandelenbasis onzeker";
type Reeks = NonNullable<Periodegroei["reeksen"]>[Groeireeks];
type Uitkomstgroei = Reeks["groei"];

/** Hoe omzet, bedrijfsresultaat, groepswinst en winst per aandeel over dezelfde jaren groeiden. */
export function Groei({ analyse, periode }: Uitkomst & { periode: number }) {
  const groei = analyse.groei?.perioden[periode];
  if (!analyse.groei || !groei) return null;
  const { van, tot, reeksen } = groei;
  const namen = reeksnamen(analyse);
  return <div className="card" id="groei">
    <div className="card-h"><h2>Groeit de winst mee met de {naamIn(namen, "omzet")}?</h2><Bespreek kaart="groei"/></div>
    <div className="card-b">
      {!reeksen || van == null || tot == null ? <><div className={styles.ontbreekt}>Ontbreekt</div><p>{groei.reden}</p></> : <>
        <Periode groei={groei} van={van} tot={tot} reeksen={reeksen} namen={namen}/>
        <Verloop van={van} reeksen={reeksen} namen={namen}/>
        <Toelichting groei={groei} van={van} tot={tot} reeksen={reeksen} namen={namen} metBrug={!!analyse.winstbrug}/>
      </>}
      {buitenPeriode(analyse, groei).map(regel => <p key={regel}>{regel}</p>)}
      <AlleenTekst><p>{WINST} per boekjaar · {reeksregel(analyse.jaren.map(({ jaar }) => {
        const w = analyse.groei!.winst_per_aandeel[jaar];
        return [jaar, w?.bedrag == null ? openTekst(w?.reden) : `${perAandeel(w.bedrag, w.valuta!, 3)}${w.splitsingen?.length ? ", omgerekend voor een splitsing" : ""}${w.basis_onzeker ? `, ${ONZEKER}` : ""}`];
      }))}</p></AlleenTekst>
    </div>
    {reeksen && <Bedragen analyse={analyse} reeksen={reeksen} namen={namen}/>}
  </div>;
}

/** Elk jaar dat buiten de vergeleken periode valt, met de reden. */
const buitenPeriode = (analyse: Uitkomst["analyse"], groei?: Periodegroei) => perTekst((groei?.buiten ?? []).map(b => [String(b.jaar), b.reden]))
  .map(([jaren, reden]) => `${jaren} · niet in deze vergelijking, de ${klein(postnamen(analyse).inkomsten)} is open · ${reden}`);

const inMiljoenen = (veld: Groeireeks) => veld !== "per_aandeel";
const eenheid = (veld: Groeireeks, valuta?: string) => `${inMiljoenen(veld) ? "miljoen " : ""}${valuta ?? ""}`.trim();
const getal = (veld: Groeireeks, bedrag: string) => inMiljoenen(veld) ? miljoen(bedrag) : perAandeel(bedrag, "", 3).trim();
export const groeitekst = ({ groei, geschat }: Uitkomstgroei) => groei == null ? undefined
  : `${geschat ? "≈ " : ""}${metTeken(Number(groei), punt(Math.abs(Number(groei))))}%`;
export const beperkt = (p: Pick<Groeipunt, "lengte" | "vaststelling">) => !!(p.lengte || p.vaststelling);

/** Beide bedragen met hun jaar en eenheid. */
function bedragen(veld: Groeireeks, begin: Groeipunt, eind: Groeipunt) {
  const zelfde = begin.bedrag == null || eind.bedrag == null || begin.valuta === eind.valuta;
  const deel = (p: Groeipunt, valuta: boolean) => `${p.bedrag == null ? "open" : getal(veld, p.bedrag)}${
    valuta && p.bedrag != null ? ` ${eenheid(veld, p.valuta)}` : ""} (${p.jaar})`;
  return `${deel(begin, !zelfde)} → ${deel(eind, !zelfde)}${zelfde ? ` ${eenheid(veld, begin.valuta ?? eind.valuta)}` : ""}`;
}

/** Hoe beide bedragen zijn vastgesteld en waarover zij gaan. */
function status(veld: Groeireeks, begin: Groeipunt, eind: Groeipunt) {
  const per = (tekst: (p: Groeipunt) => string | undefined) =>
    samenOfPerJaar([begin, eind].filter(p => p.bedrag != null).map(p => [p.jaar, tekst(p)]));
  return [veld === "per_aandeel" && `verwaterd${begin.soort || eind.soort ? ", gewoon aandeel" : ""}`, per(p => p.status), per(p => p.basis?.toLowerCase()),
    per(p => p.basis_onzeker && ONZEKER)]
    .filter(Boolean).join(" · ");
}

/** De groei van één reeks zonder beeld: het getal, beide jaarbedragen en elk voorbehoud van de kaart dat hierover gaat. */
export function groeimaatstaf(analyse: Uitkomst["analyse"], periode: number, veld: Groeireeks): Tegelinhoud {
  const groei = analyse.groei?.perioden[periode];
  const { van, tot, reeksen } = groei ?? {};
  if (!reeksen || van == null || tot == null) return { getal: ontbreekt, vergelijking: groei?.reden, status: buitenPeriode(analyse, groei) };
  const { punten, groei: g } = reeksen[veld];
  const [begin, eind] = [punten[0]!, punten.at(-1)!];
  const redenen = perTekst([begin, eind].flatMap(p => {
    const reden = puntreden(p);
    return reden ? [[String(p.jaar), reden] as [string, string]] : [];
  }));
  return { periode: `${van}–${tot}`, vergelijking: bedragen(veld, begin, eind),
    getal: g.groei == null ? <span className={styles.ontbreekt}>{g.woorden ?? "open"}</span> : <strong>{groeitekst(g)}</strong>,
    status: [status(veld, begin, eind), ...buitenPeriode(analyse, groei),
      g.geschat && AFRONDING,
      g.lengte && `beperkt vergelijkbaar: ${lengtezin(van, tot, g.lengte)}`,
      g.vaststelling && `beperkt vergelijkbaar: ${vaststellingzin(van, tot, g.vaststelling)}`,
      g.voorbehoud && `voorbehoud bij de ${naamIn(reeksnamen(analyse), "omzet")} van ${jarenreeks(g.voorbehoud.jaren)}: ${g.voorbehoud.tekst}`,
      ...redenen.length ? redenen.map(([jaren, reden]) => `${jaren}: ${reden}`) : [g.groei == null && !g.woorden && g.reden],
      ...veld === "per_aandeel" ? basisverschillen(groei!, reeksnamen(analyse)) : []] };
}

const AFRONDING = "≈ De afronding in het verslag kan deze uitkomst merkbaar veranderen.";
const lengtezin = (van: number, tot: number | string, lengte: NonNullable<Groeipunt["lengte"]>) => `${lengtetekst(van, tot, lengte)}. De groei is niet omgerekend.`;
/** Waarom een jaarbedrag openblijft of niet met het beginjaar te vergelijken is. */
function puntreden(p: Groeipunt) {
  const reden = p.onvergelijkbaar ?? p.reden;
  if (reden) return `${p.onvergelijkbaar ? "niet te vergelijken met het beginjaar" : "open"} · ${reden}`;
  // Zonder index en zonder vergelijking staat de onzekere basis nergens anders.
  return p.index == null && p.basis_onzeker ? `${ONZEKER} · ${p.basis_onzeker[0]}` : undefined;
}

/** Een groei in woorden, voor het cijferpakket en een gesprek. De status achteraan geldt alleen voor de jaarbedragen. */
const groeiregel = (groei: Uitkomstgroei, bedragen: string, status: string, open: string) => [groeitekst(groei) ?? groei.woorden ?? open,
  groei.geschat && "geschat", beperkt(groei) && "beperkt vergelijkbaar", `${groei.status ? `${groei.status} door AIMM uit ` : ""}${bedragen}`, status && `status van de jaarbedragen: ${status}`]
  .filter(Boolean).join(" · ");

/** De groei van begin- naar eindjaar op één schaal, met de groei van de omzet als streeplijn. */
function Periode({ groei: alles, van, tot, reeksen, namen }: { namen: Reeksnaam[]; groei: Periodegroei; van: number; tot: number; reeksen: NonNullable<Periodegroei["reeksen"]> }) {
  const alsTekst = useTekstvorm();
  const rijen = namen.map(([veld, naam, lidwoord]) => {
    const { punten, groei } = reeksen[veld];
    const [begin, eind] = [punten[0]!, punten.at(-1)!];
    return { veld, naam, lidwoord, groei, basis: veld === "groepswinst" || veld === "per_aandeel" ? basisverschillen(alles, namen) : [], bedragen: bedragen(veld, begin, eind), status: status(veld, begin, eind) };
  });
  if (alsTekst) return <><p>Groei van {van} naar {tot}</p><ul>{rijen.map(r => <li key={r.veld}>{r.naam}: {groeiregel(r.groei, r.bedragen, r.status, "groei open")}</li>)}</ul></>;
  const waarden = rijen.flatMap(r => r.groei.groei == null ? [] : [Number(r.groei.groei)]);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  const plaats = (w: number) => `${(w - laag) / (hoog - laag || 1) * 100}%`;
  const omzet = reeksen.omzet.groei.groei;
  const vastgesteld = [...new Set(rijen.flatMap(r => r.groei.status ?? []))];
  return <>
    <p className="muted">Groei van {van} naar {tot}{vastgesteld.length > 0 && `, door AIMM ${opsomming.format(vastgesteld)} uit de jaarbedragen`}{omzet != null && ` · de streeplijn is de groei van de ${naamIn(namen, "omzet")}`}</p>
    <ul className={styles.groeirijen}>{rijen.map(({ veld, naam, groei, ...r }) => {
      const w = groei.groei == null ? undefined : Number(groei.groei);
      return <li key={veld} {...cijfer(`Groei van ${r.lidwoord} ${klein(naam)}`, `${van}–${tot}`, { uit: [["groei", naam, van], ["groei", naam, tot]], tekst: groeiregel(groei, r.bedragen, r.status, "open"), geschat: groei.geschat,
        voorbehoud: [groei.geschat && "De afronding in het verslag kan deze uitkomst merkbaar veranderen.", ...r.basis].filter(Boolean).join(" ") })}>
        <div><strong>{naam}</strong><small className="muted">{r.bedragen}</small><small className="muted">{r.status}</small></div>
        <div className={styles.groeispoor}><div>
          <i className={styles.groeinul} style={{ left: plaats(0) }}/>
          {omzet != null && <i className={styles.groeiomzet} style={{ left: plaats(Number(omzet)) }}/>}
          {w != null && <i className={`${styles.groeistaaf}${w < 0 ? ` ${styles.groeidaling}` : ""}`}
            style={{ left: plaats(Math.min(0, w)), width: `${Math.abs(w) / (hoog - laag || 1) * 100}%` }}/>}
          <span className={styles.groeilabel} style={{ left: plaats(Math.max(0, w ?? 0)) }}>
            {w == null ? <span className={styles.ontbreekt}>{groei.woorden ?? "open"}</span> : <strong>{groeitekst(groei)}</strong>}
            {beperkt(groei) && <small>beperkt vergelijkbaar</small>}</span>
        </div></div>
      </li>;
    })}</ul>
  </>;
}

/** Per jaar de index met het beginjaar op 100, of het bedrag waar een index niet kan. */
function Verloop({ van, reeksen, namen }: { namen: Reeksnaam[]; van: number; reeksen: NonNullable<Periodegroei["reeksen"]> }) {
  const alsTekst = useTekstvorm();
  const jaren = reeksen.omzet.punten.map(p => p.jaar);
  const rijen = namen.map(([veld, naam]) => {
    const { index, punten } = reeksen[veld];
    const valuta = punten.findLast(p => p.bedrag != null)?.valuta;
    // De eenheid staat bij de reeks; een bedrag in een andere valuta noemt die zelf.
    const bedrag = (p: Groeipunt, voluit?: boolean) => `${getal(veld, p.bedrag!)}${voluit ? ` ${eenheid(veld, p.valuta)}` : p.valuta === valuta ? "" : ` ${p.valuta}`}`;
    return { veld, naam, punten, bedrag, index, valuta, metBedrag: punten.some(p => p.bedrag != null && p.index == null) };
  });
  const cijfer = (p: Groeipunt) => `${p.geschat ? "≈ " : ""}${percentage(Number(p.index), 0)}`;
  const teken = (p: Groeipunt) => Number(p.bedrag) < 0 ? "verlies" : p.onvergelijkbaar ? "niet vergelijkbaar"
    : p.index == null && p.basis_onzeker ? ONZEKER : undefined;
  if (alsTekst) return <><p>Verloop per jaar, {van} = 100; waar geen index kan, staat het bedrag</p><ul>{rijen.map(r =>
    <li key={r.veld}>{r.naam} · {reeksregel(r.punten.map(p => [p.jaar, p.bedrag == null ? "open"
      : [p.index != null ? cijfer(p) : r.bedrag(p, true), teken(p), beperkt(p) && "beperkt vergelijkbaar"].filter(Boolean).join(", ")]))}</li>)}</ul></>;
  return <div className={`table-box ${styles.groeiverloop}`}><table className="table">
    <caption>Verloop per jaar · {van} = 100</caption>
    <thead><tr><th><span className="visually-hidden">Reeks</span></th>{jaren.map(j => <th key={j} scope="col">{j}</th>)}</tr></thead>
    <tbody>{rijen.map(r => <tr key={r.veld}><th scope="row">{r.naam}
      {r.metBedrag && <small className="muted">{r.index ? "zonder index: " : ""}bedrag in {eenheid(r.veld, r.valuta)}</small>}</th>
      {r.punten.map(p => <td key={p.jaar}>{p.bedrag == null ? <span className="muted">open</span>
        : p.index != null ? cijfer(p) : r.bedrag(p)}
        {p.bedrag != null && teken(p) && <small>{teken(p)}</small>}{beperkt(p) && <small>beperkt</small>}</td>)}</tr>)}</tbody>
  </table></div>;
}

/** Wat vaststaat, wat een groei begrenst en wat de kaart niet bewijst. */
function Toelichting({ groei, van, tot, reeksen, namen, metBrug }: { namen: Reeksnaam[]; groei: Periodegroei; van: number; tot: number; reeksen: NonNullable<Periodegroei["reeksen"]>; metBrug: boolean }) {
  const punten = namen.flatMap(([veld, naam]) => reeksen[veld].punten.map(p => ({ ...p, naam })));
  // De lengte geldt voor alle reeksen tegelijk; eenmaal noemen volstaat.
  const lengtes = perTekst(punten.flatMap(p => p.lengte ? [[String(p.jaar), `${p.lengte.van}-${p.lengte.tot}`] as [string, string]] : [])
    .filter(([jaar, l], i, alle) => alle.findIndex(([j, m]) => j === jaar && m === l) === i));
  const vaststelling = perTekst(reeksen.resultaat.punten.flatMap(p => p.vaststelling
    ? [[String(p.jaar), `${p.vaststelling.van}-${p.vaststelling.tot}`] as [string, string]] : []));
  const redenen = namen.flatMap(([veld, naam]) => perTekst(reeksen[veld].punten.flatMap(p => {
    const reden = puntreden(p);
    return reden ? [[String(p.jaar), reden] as [string, string]] : [];
  })).map(([jaren, reden]) => `${naam} ${jaren}: ${reden}`));
  const voorbehoud = reeksen.omzet.groei.voorbehoud;
  return <>
    <p><strong>Wat vaststaat:</strong> {vaststaat(namen, van, tot, reeksen)}</p>
    {lengtes.map(([jaren, l]) => { const [was, nu] = l.split("-").map(Number); return <p key={l}><strong>Beperkt vergelijkbaar:</strong>{" "}
      {lengtezin(van, jaren, { van: was!, tot: nu! })}</p>; })}
    {vaststelling.map(([jaren, s]) => { const [was, nu] = s.split("-"); return <p key={s}><strong>{groot(naamIn(namen, "resultaat"))} beperkt vergelijkbaar:</strong>{" "}
      {vaststellingzin(van, jaren, { van: was!, tot: nu! })}</p>; })}
    {punten.some(p => p.geschat) && <p>{AFRONDING}</p>}
    {voorbehoud && <p><strong>Voorbehoud</strong> bij de {naamIn(namen, "omzet")} van {jarenreeks(voorbehoud.jaren)} · {voorbehoud.tekst}.</p>}
    {redenen.length > 0 && <ul>{redenen.map(r => <li key={r}>{r}</li>)}</ul>}
    <p><strong>Let op:</strong> deze kaart verklaart het verschil in groei niet. Tussen {naamIn(namen, "resultaat")} en {naamIn(namen, "groepswinst")} staan rente, belasting en
      overige posten.{metBrug && <>{" "}Wat zij deden, staat in <a href="#winstbrug">{winstbrugvraag({ resultaat: naamIn(namen, "resultaat"), groepswinst: naamIn(namen, "groepswinst") })}</a></>} Wat het aantal aandelen met de winst per aandeel deed, staat
      in <a href="#aandeelhouder">Komt de groei bij mij als aandeelhouder aan?</a>
      {basisverschillen(groei, namen).map(tekst => ` ${tekst}`)}</p>
  </>;
}

const activiteiten = (basis: string) => basis === "Hele groep" ? "de hele groep" : `alleen de ${klein(basis)}`;

/** In welke jaren groepswinst en winst per aandeel over andere activiteiten gaan. */
export const basisverschillen = (groei: Periodegroei, namen: Reeksnaam[]) => perTekst((groei.basisverschil ?? []).map(b => [String(b.jaar),
  `de ${naamIn(namen, "groepswinst")} betreft ${activiteiten(b.groepswinst)}, de winst per aandeel ${activiteiten(b.per_aandeel)}`]))
  .map(([jaren, tekst]) => `In ${jaren} verschilt ook de winstbasis: ${tekst}.`);

/** Welke reeks harder ging dan de omzet en welke achterbleef, in één zin. */
function vaststaat(namen: Reeksnaam[], van: number, tot: number, reeksen: NonNullable<Periodegroei["reeksen"]>) {
  const omzet = reeksen.omzet.groei, omzetnaam = naamIn(namen, "omzet");
  const beweging = (g: Uitkomstgroei) => Number(g.groei) === 0 ? "bleef gelijk"
    : `${Number(g.groei) > 0 ? "groeide" : "daalde"} met ${g.geschat ? "≈ " : ""}${punt(Math.abs(Number(g.groei)))}%`;
  const winst = namen.slice(1).map(([veld, naam, lid]) => ({ naam: `${lid} ${klein(naam)}`, groei: reeksen[veld].groei }));
  const plaats = (soort: string, een: string, meer: string) => {
    const deel = winst.filter(w => w.groei.tegenover_omzet === soort);
    return deel.length ? [`${opsomming.format(deel.map(w => `${w.naam} (${groeitekst(w.groei)})`))} ${deel.length > 1 ? meer : een}`] : [];
  };
  const open = winst.filter(w => w.groei.groei == null && !w.groei.woorden);
  return `van ${van} naar ${tot} ${[
    omzet.groei == null ? `blijft de groei van de ${omzetnaam} open${omzet.woorden ? ` (${omzet.woorden})` : ""}` : beweging(omzet).replace(/^\S+/, `$& de ${omzetnaam}`),
    ...plaats("harder", "lag daarboven", "lagen daarboven"),
    ...plaats("gelijk", "ging ongeveer gelijk op", "gingen ongeveer gelijk op"),
    ...plaats("minder", "lag daaronder", "lagen daaronder"),
    ...winst.filter(w => w.groei.groei != null && !w.groei.tegenover_omzet).map(w => `${w.naam} ${beweging(w.groei)}`),
    ...[...new Set(winst.flatMap(w => w.groei.woorden ?? []))].map(woorden =>
      `bij ${opsomming.format(winst.filter(w => w.groei.woorden === woorden).map(w => w.naam))}: ${woorden}`),
    ...open.length ? [`de groei van ${opsomming.format(open.map(w => w.naam))} blijft open`] : [],
  ].join("; ")}.`;
}

/** Welke jaarbedragen beperkt of niet met het beginjaar te vergelijken zijn, met de reden uit de uitkomst. */
function jaargrenzen(van: number, reeksen: NonNullable<Periodegroei["reeksen"]>, namen: Reeksnaam[]): Jaargrens[] {
  return namen.flatMap(([veld, naam]) => {
    const { punten, groei: { voorbehoud } } = reeksen[veld];
    /** Punten met dezelfde grens samen, met het beginjaar erbij als de grens daar ook over gaat. */
    const samen = (sleutel: (p: Groeipunt) => string | undefined, tekst: (p: Groeipunt, jaren: string) => string, metBegin = true) =>
      [...Map.groupBy(punten.filter(sleutel), sleutel).values()].map(groep => {
        const jaren = groep.map(p => p.jaar);
        return { begrippen: [naam], jaren: metBegin ? [van, ...jaren] : jaren, tekst: tekst(groep[0]!, jarenreeks(jaren)) };
      });
    return [
      ...samen(p => p.lengte && `${p.lengte.van}-${p.lengte.tot}`, (p, jaren) => `Beperkt vergelijkbaar: ${lengtetekst(van, jaren, p.lengte!)}. De bedragen zijn niet omgerekend.`),
      ...samen(p => p.vaststelling && `${p.vaststelling.van}-${p.vaststelling.tot}`, (p, jaren) => `Beperkt vergelijkbaar: ${vaststellingzin(van, jaren, p.vaststelling!)}`),
      ...samen(p => p.onvergelijkbaar, (p, jaren) => `Niet te vergelijken met ${van}: ${jaren}. ${p.onvergelijkbaar}`),
      ...samen(p => p.basis_onzeker?.join(" "), (p, jaren) => `${groot(ONZEKER)} in ${jaren}. ${p.basis_onzeker!.join(" ")}`, false),
      ...voorbehoud ? [{ begrippen: [naam], jaren: voorbehoud.jaren, tekst: `${jarenreeks(voorbehoud.jaren)}: ${voorbehoud.tekst}.` }] : [],
    ];
  });
}

/** Per boekjaar de vier bedragen met hun herkomst. */
function Bedragen({ analyse, reeksen, namen }: Uitkomst & { namen: Reeksnaam[]; reeksen: NonNullable<Periodegroei["reeksen"]> }) {
  const rijen = new Map(analyse.jaren.map(r => [r.jaar, r]));
  const grenzen = jaargrenzen(reeksen.omzet.punten[0]!.jaar, reeksen, namen);
  const notatie = bedragNotatie(namen.filter(([veld]) => inMiljoenen(veld)).flatMap(([veld]) => reeksen[veld].punten.map(p => p.bedrag)));
  const paden: Record<Groeireeks, string[] | undefined> = { omzet: ["omzet"], resultaat: ["resultaat"], groepswinst: ["kas", "groepswinst"], per_aandeel: undefined };
  return <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="card-b">
      <p className="muted">Groei = bedrag in het eindjaar / bedrag in het beginjaar − 1. De winst per aandeel staat op de aandelenbasis van het laatste
        jaarverslag{reeksen.per_aandeel.punten.some(p => p.basis_onzeker) && `, behalve waar “${ONZEKER}” staat`}. Die basis volgt uit de jaarverslagen
        zelf: een later verslag herhaalt eerdere bedragen of meldt de splitsing die het verschil verklaart.</p>
      {reeksen.omzet.punten.toReversed().map(({ jaar, start, datum }) => {
        const rij: Jaar | undefined = rijen.get(jaar);
        return <section key={jaar} className={styles.kasbron}>
          <h3>{jaar}{start && datum && ` · ${dagen(start, datum)}`}</h3>
          <ul>{namen.map(([veld, naam]) => {
            const p = reeksen[veld].punten.find(q => q.jaar === jaar)!;
            const pad = paden[veld];
            return <li key={veld} {...cijfer(naam, jaar, { voorbehoud: jaargrens(grenzen, naam, jaar) })}>{naam} · {p.bedrag == null ? `open · ${p.reden}`
              : <>{pad ? `${notatie(p.bedrag).replace(/^-/, MIN)} ` : `${getal(veld, p.bedrag)} `}{eenheid(veld, p.valuta)} · {status(veld, p, p)}</>}
              {pad ? rij && <Herkomst rij={rij} pad={pad} naam={`${naam} ${jaar}`} eenheid={p.valuta && `miljoenen ${p.valuta}`}/>
                : <>{p.basis_onzeker?.map(reden => <p key={reden}>{reden}</p>)}<Aandeelbron jaar={jaar} analyse={analyse}/></>}</li>;
          })}</ul>
        </section>;
      })}
    </div>
  </details>;
}

/** Het gemelde bedrag per aandeel en elke splitsing waarvoor het is omgerekend, met het bewijs uit de jaarverslagen. */
function Aandeelbron({ jaar, analyse }: Uitkomst & { jaar: number }) {
  const w = analyse.groei!.winst_per_aandeel[jaar];
  if (!w?.feit) return null;
  return <details className={styles.uitklap}>
    <summary>Herkomst<span className="visually-hidden"> van winst per aandeel {jaar}</span></summary>
    <div className={styles.herkomstblok}>
      <p>{WINST} {w.verslag === jaar ? "uit" : `over ${jaar}, als vergelijkend cijfer in`} het jaarverslag over {w.verslag}.</p>
      <Winstbron feit={w.feit}/>
      {w.splitsingen?.map(s => <div key={s.datum}>
        <p>Omgerekend voor de splitsing van {verhouding(s)}. Het jaarverslag over {s.verslag} meldt die verhouding en rekent eerdere jaren ermee om.</p>
        <Winstbron feit={s.feit}/></div>)}
      {!!w.splitsingen?.length && <p>Berekening · {[gemeld(w.gemeld!, w.valuta!), ...w.splitsingen.map(s => `× ${Number(s.oud)} / ${Number(s.nieuw)}`)].join(" ")} = {perAandeel(w.bedrag!, w.valuta!, 6)}</p>}
    </div>
  </details>;
}
