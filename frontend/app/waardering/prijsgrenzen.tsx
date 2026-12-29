import { Bewaarknop, berekeningstand } from ".";
import { dag, groot, klein, opsomming, perAandeel, punt } from "../verdienkracht/notatie";
import { Soort } from "./bewaard";
import type { Waarderingsstand } from "./gegevens";
import { Keuzeformulier } from "./keuzes";
import { PADEN, PADNAMEN, VERKOOP, naarVeld, peilUit, type Basis, type Grens, type Invoer, type Persoonlijk, type Prijsgrenzen, type Reden, type Sleutel, type Uitkomst, type Weging, type Zone } from "./model";
import { Balken, Uitklap, aannames, pct } from "./uitkomst";
import styles from "./waardering.module.css";

type Eigen = { u: Uitkomst; g: Prijsgrenzen; i: Invoer; basis: Basis };

/** Het jaarrendement dat uit de koers en de eigen verwachtingen volgt, met de koop- en houdgrens. Alle uitkomsten en statussen komen
    uit de analyse. De kaart hoort bij dezelfde berekening als de economische waarde, maar verandert die niet. */
export function Prijsgrenzenkaart({ w }: { w: Waarderingsstand }) {
  const { concept: c, uitkomst: u } = w;
  if (!c || !u) return null;
  const { invoer: i, basis } = c, g = u.persoonlijk;
  const deel = { u, g, i, basis };
  const zet = (doe: (p: Persoonlijk) => Persoonlijk) => w.wijzig(v => ({ ...v, persoonlijk: doe(v.persoonlijk) }));
  const begin = !Object.values(i.persoonlijk.gewichten.waarden).some(t => t.trim());
  return <div className="card" id="prijsgrenzen">
    <div className="card-h"><h2>Welk rendement geeft deze koers mij?</h2><div className={styles.knoppen}><Bewaarknop w={w}/></div></div>
    <div className={`card-b ${styles.kaart}`}>
      <p><strong>Jouw koop- en houdgrens</strong> · <Soort soort={i.soort} rekenproef="Rekenproef met aannames, geen verwachting over dit aandeel"/>
        <br/><span role="status" className="muted">{berekeningstand(w)} · hoort bij <a href="#waardering">de vier paden hierboven</a> en verandert de economische waarde niet</span></p>
      <div className={w.bijgewerkt ? undefined : styles.oud} aria-busy={w.rekent}>
        <Antwoord {...deel}/>
        <Nalopen g={g} zet={zet} actueel={w.bijgewerkt}/>
        {g.paden && g.horizon && <><Bijdragen {...deel}/><Ontvangsten {...deel}/><Verkoop {...deel} zet={zet}/></>}
        <Normvergelijking {...deel}/>
      </div>
    </div>
    <Keuzeformulier key={c.ronde} p={i.persoonlijk} g={g} basis={basis} zet={zet} begin={begin}/>
  </div>;
}

const paden = (r: Reden) => r.paden.length === 0 || r.paden.length === PADNAMEN.length ? "" : `${opsomming.format(r.paden.map(pad => PADEN[pad]))}: `;
const Redenen = ({ redenen }: { redenen: Reden[] }) => <ul>{redenen.map(r => <li key={r.tekst}>{paden(r)}{paden(r) ? klein(r.tekst) : r.tekst}</li>)}</ul>;
const norm = (w: string) => `${naarVeld(w)}%`;
/** Wat het rendement haalt, met de norm erbij. */
const haalt = (w: Weging, { koop, houd }: Prijsgrenzen["normen"]) => w.haalt && { koop: `haalt je koopnorm van ${norm(koop)}`, houd: `haalt je houdnorm van ${norm(houd ?? "")}, niet je koopnorm`,
  geen: houd === null ? `blijft onder je koopnorm van ${norm(koop)}` : `blijft onder je houdnorm van ${norm(houd)}` }[w.haalt];
/** De grens naast de koers, in de valuta van de koers als die er is. */
const opKoers = (grens: Grens, basis: Basis) => grens.in_koersvaluta ? perAandeel(grens.in_koersvaluta, basis.koersvaluta) : perAandeel(grens.waarde, basis.rekenvaluta);
const afstand = ({ afstand: a }: Grens) => a === null ? undefined : Number(a) === 0 ? "gelijk aan de koers" : `${Math.abs(Number(a)) < 0.05 ? "minder dan 0,1" : punt(Math.abs(Number(a)))}% ${Number(a) > 0 ? "boven" : "onder"} de koers`;
const HANDELING: readonly Zone[] = ["KOPEN", "HOUDEN", "VERKOPEN"];

/** Ook te lezen bij een besluit dat op een bewaarde berekening rust. */
export function Antwoord({ u, g, i, basis }: Eigen) {
  const { normen } = g;
  const koers = u.koers.genoteerd, omgerekend = basis.koersvaluta !== basis.rekenvaluta, { wisselkoers, wisseldatum } = i.start;
  const valuta = koers ? basis.koersvaluta : basis.rekenvaluta;
  const rijen = ([["koop", "Koopgrens", g.koopgrens, normen.koop], ["houd", "Houdgrens", g.houdgrens, normen.houd]] as const).map(([sleutel, naam, grens, n]) => ({
    sleutel, naam: <>{naam}<small className="muted">{n === null ? "houdnorm staat uit" : `bij ${norm(n)} per jaar`}</small></>, aanname: true, nadruk: sleutel === "koop",
    waarde: grens && Number(grens.in_koersvaluta ?? grens.waarde),
    tekst: grens ? <><strong>{opKoers(grens, basis)}</strong>{afstand(grens) && <small className="muted">{afstand(grens)}</small>}</>
      : <strong>{n === null ? "Niet van toepassing" : g.stand === "geblokkeerd" ? "Geblokkeerd" : "Open"}</strong> }));
  const bij = koers && <>Bij een koers van <strong>{perAandeel(koers, basis.koersvaluta)}</strong></>;
  const voldoet = g.stand === "bruikbaar" && g.zone !== "onbekend";
  return <section>
    <div className={styles.naast}>
      <div>
        <h3>Jouw grenzen naast de koers</h3>
        <Balken label={`Koop- en houdgrens per aandeel in ${valuta}, naast de toetskoers`} streep={koers ? Number(koers) : undefined} rijen={rijen}/>
        <p className="muted">{koers ? `Streeplijn: de toetskoers van ${perAandeel(koers, basis.koersvaluta)}.` : `Niet naast de koers te leggen. ${u.koers.reden}`} Een grens is de hoogste prijs waarbij je aannames je norm nog opleveren.</p>
        {normen.reden && <p><strong>Deze norm past niet.</strong> {normen.reden}</p>}
      </div>
      <div>
        <h3>Modelzone: {g.zone ? HANDELING.includes(g.zone) ? <strong>{g.zone}</strong> : g.zone : "onbekend"}</h3>
        {g.stand === "geblokkeerd" ? <>
          <p><strong>Geblokkeerd.</strong> Je koopgrens, houdgrens, kooptoets en modelzone gelden niet zolang het bedrijf dit niet kan uitvoeren:</p><Redenen redenen={g.redenen}/>
          {g.rendement && <p className="muted">Technisch volgt uit deze ontvangsten {pct(g.rendement)} per jaar. Dat getal is niet bruikbaar.</p>}</>
        : g.stand === "open" ? <><p><strong>Nog geen gewogen uitkomst.</strong></p><Redenen redenen={g.redenen}/></>
        : g.rendement ? <p>{bij} leveren je verwachtingen <strong>{pct(g.rendement)} per jaar</strong> op over {g.horizon} jaar. {g.haalt && `Dat ${haalt(g, normen)}.`}
            {g.zone === "niet van toepassing" && " Je houdnorm staat uit; daarom is er geen houdgrens en geen modelzone. De kooptoets blijft."}</p>
        : <p><strong>Geen rendement.</strong> {g.rendementreden}</p>}
        {g.stand === "voorwaardelijk" && <><p><strong>Voorwaardelijk, zonder handelingslabel.</strong> Dit staat nog open:</p><Redenen redenen={g.voorbehouden ?? []}/></>}
        {(g.stand === "geblokkeerd" || g.stand === "open") && (g.voorbehouden?.length ?? 0) > 0 && <><p>Daarnaast staat nog open:</p><Redenen redenen={g.voorbehouden!}/></>}
        {voldoet && <p className="muted">De modelzone volgt uit jouw aannames en normen. Zij is geen advies en geen besluit.</p>}
      </div>
    </div>
    <p className="muted">Toetskoers {koers ? perAandeel(koers, basis.koersvaluta) : i.start.koers || "onbekend"}{i.start.koersdatum && ` van ${dag(i.start.koersdatum)}`} · prognose {i.jaren} jaar · verkoop {g.horizon ? `aan het eind van jaar ${g.horizon}` : "open"} · padversie {g.versies.alle.slice(0, 8)}.
      Nominale bedragen per aandeel in {basis.rekenvaluta}, vóór je eigen belasting en kosten.
      {omgerekend && koers && wisseldatum && ` De grenzen naast de koers zijn omgerekend met ${wisselkoers} ${basis.rekenvaluta} per ${basis.koersvaluta} van ${dag(wisseldatum)}. Zo'n grens geldt vandaag en voorspelt niet je rendement in ${basis.koersvaluta}.`}</p>
  </section>;
}

const sleutelnaam = (s: Sleutel | null) => s === null ? "" : s === "alle" ? " voor alle paden" : ` voor ${PADEN[s]}`;
const DEEL = { gewichten: "je gewichten", ontvangst: "de uitkering als ontvangst", verkoop: "je verkoopaanname", krediet: "je krediettoets", normen: "je afwijkende normen" };

/** Welke aannames na een wijziging opnieuw onderbouwing vragen en welke er nog geen hebben. Alleen de belegger bevestigt,
    en alleen als deze lijst bij de invoer van nu hoort (`actueel`): anders kan de keuze al gewist of veranderd zijn. */
function Nalopen({ g, zet, actueel }: { g: Prijsgrenzen; zet: Zet; actueel: boolean }) {
  const herzien = g.herzien ?? [], mist = g.onderbouwing ?? [];
  if (!herzien.length && !mist.length) return null;
  return <section>
    {herzien.length > 0 && <><h3>Kijk opnieuw naar deze aannames</h3>
      <ul className={styles.nalopen}>{herzien.map(({ deel, sleutel, door }) => <li key={`${deel}${sleutel}`}>
        <span><strong>{groot(DEEL[deel])}{sleutelnaam(sleutel)}</strong>: {{ horizon: "vastgelegd bij een andere horizon", pad: "vastgelegd bij een eerdere versie van de paden", wijziging: "gewijzigd en nog niet bevestigd" }[door]}.</span>
        <button type="button" disabled={!actueel} onClick={() => zet(p => bevestig(p, g, deel, sleutel))}>{g.horizon && deel === "verkoop" && door !== "pad" ? `Geldt voor jaar ${g.horizon}` : "Klopt voor deze paden"}<span className="visually-hidden"> van {DEEL[deel]}{sleutelnaam(sleutel)}</span></button></li>)}</ul></>}
    {mist.length > 0 && <p><strong>Nog zonder onderbouwing:</strong> {opsomming.format(mist.map(m => `${DEEL[m.deel]}${sleutelnaam(m.sleutel)}`))}. De uitkomst rust daar wel op.</p>}
  </section>;
}
export type Zet = (doe: (p: Persoonlijk) => Persoonlijk) => void;
export const momentNu = (g: Prijsgrenzen, sleutel: Sleutel) => g.horizon ? { horizon: g.horizon, versie: g.versies[sleutel] } : null;
function bevestig(p: Persoonlijk, g: Prijsgrenzen, deel: "gewichten" | "ontvangst" | "verkoop" | "krediet", sleutel: Sleutel | null): Persoonlijk {
  const bij = momentNu(g, sleutel ?? "alle");
  // Alleen de gekozen wijze: wat bij een andere keuze staat, is nu niet beoordeeld.
  const keuze = <T extends { keuzes: object }>(o: T, naam: string): T => ({ ...o, keuzes: { ...o.keuzes, [naam]: { ...(o.keuzes as Record<string, object>)[naam], bij } } });
  if (deel === "verkoop") return { ...p, verkoop: { ...p.verkoop, [sleutel!]: keuze(p.verkoop[sleutel!], p.verkoop[sleutel!].wijze) } };
  if (deel === "krediet") return { ...p, krediet: { ...p.krediet, [sleutel!]: keuze(p.krediet[sleutel!], p.krediet[sleutel!].stand) } };
  return { ...p, [deel]: { ...p[deel], bij } };
}

const keer = (w?: string | null) => w == null ? undefined : `${punt(w, 2)} keer de kasstroom`;

/** Wat elk pad weegt en bijdraagt, naast zijn economische waarde. */
function Bijdragen({ u, g, basis }: Eigen) {
  const bedrag = (w?: string | null) => w == null ? "—" : perAandeel(w, basis.rekenvaluta);
  const h = g.horizon!;
  return <section>
    <h3>Wat draagt elk pad bij?</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Pad</th><th scope="col" className="num">Gewicht</th><th scope="col" className="num">Economische waarde nu</th><th scope="col" className="num">Vervolgwaarde jaar {h}</th>
        <th scope="col" className="num">Jouw verkoop jaar {h}</th><th scope="col" className="num">Prijs bij {norm(g.normen.koop)}</th><th scope="col" className="num">Bijdrage aan koopgrens</th></tr></thead>
      <tbody>{PADNAMEN.map(([pad, naam]) => { const p = g.paden![pad]; return <tr key={pad}><th scope="row">{naam}<small className="muted">{aannames(u, pad)}</small></th>
        <td data-kop="Gewicht" className="num">{p.gewicht === null ? "Ontbreekt" : pct(p.gewicht, 1)}</td><td data-kop="Economische waarde nu" className="num">{bedrag(u.paden[pad].waarde)}</td>
        <td data-kop={`Vervolgwaarde jaar ${h}`} className="num">{bedrag(p.vervolgwaarde)}</td>
        <td data-kop={`Jouw verkoop jaar ${h}`} className="num"><span>{p.verkoop === null ? "Open" : bedrag(p.verkoop)}<small className="muted">{p.wijze ? klein(VERKOOP[p.wijze]) : "nog niet gekozen"}{keer(p.verkoopverhouding) && `; ${keer(p.verkoopverhouding)}`}</small></span></td>
        <td data-kop={`Prijs bij ${norm(g.normen.koop)}`} className="num">{p.geblokkeerd ? "Geblokkeerd" : bedrag(p.modelprijs)}</td><td data-kop="Bijdrage aan koopgrens" className="num">{p.geblokkeerd ? "Geblokkeerd" : bedrag(p.bijdrage)}</td></tr>; })}
        <tr data-som><th scope="row">Gewogen</th><td data-kop="Gewicht" className="num">{g.paden!.basis.gewicht === null ? "—" : "100%"}</td><td data-kop="Economische waarde nu" className="num">—</td><td data-kop={`Vervolgwaarde jaar ${h}`} className="num">—</td>
          <td data-kop={`Jouw verkoop jaar ${h}`} className="num">{bedrag(g.verkoop)}</td><td data-kop={`Prijs bij ${norm(g.normen.koop)}`} className="num">—</td><td data-kop="Bijdrage aan koopgrens" className="num">{g.stand === "geblokkeerd" ? "Geblokkeerd" : bedrag(g.koopgrens?.waarde)}</td></tr></tbody>
    </table></div>
    <p className="muted">De gewichten zijn van jou en worden samen op 100% gezet. Het rendement volgt uit de gewogen ontvangsten, niet uit een gemiddelde van vier rendementen.
      {PADNAMEN.some(([pad]) => g.paden![pad].krediet.stand !== "onbekend") && ` Kredietvoorwaarden: ${PADNAMEN.map(([pad, naam]) => `${naam} ${g.paden![pad].krediet.stand}`).join(", ")}.`}</p>
    <Krediet g={g}/>
  </section>;
}

/** De getoetste voorwaarden met grens, uitkomst en ruimte. Eén regel als alle paden dezelfde toets volgen. */
function Krediet({ g }: { g: Prijsgrenzen }) {
  const toetsen = [...new Map(PADNAMEN.map(([pad]) => g.paden![pad].krediet).filter(k => k.voorwaarden?.length).map(k => [k.sleutel!, k.voorwaarden!]))];
  return toetsen.length === 0 ? null : <div className={`table-box ${styles.stapel}`}><table className="table">
    <thead><tr><th scope="col">Kredietvoorwaarde</th><th scope="col">Moment</th><th scope="col" className="num">Grens</th><th scope="col" className="num">Uitkomst</th><th scope="col" className="num">Ruimte</th></tr></thead>
    <tbody>{toetsen.flatMap(([sleutel, voorwaarden]) => voorwaarden.map((v, n) => <tr key={`${sleutel}${n}`}><th scope="row">{v.definitie}<small className="muted">{sleutel === "alle" ? "alle paden" : PADEN[sleutel]}</small></th>
      <td data-kop="Moment">{v.moment}</td><td data-kop="Grens" className="num">{v.soort} {punt(v.grens, 2)}</td><td data-kop="Uitkomst" className="num">{punt(v.uitkomst, 2)}</td>
      <td data-kop="Ruimte" className="num">{punt(v.ruimte, 2)}{Number(v.ruimte) < 0 && " · geschonden"}</td></tr>))}</tbody></table></div>;
}

/** Per jaar wat één blijvend aandeel ontvangt, per pad en gewogen, en wat dat nu waard is bij elke norm. */
function Ontvangsten({ g, i, basis }: Eigen) {
  const { opbouw = {}, normen } = g, h = g.horizon!;
  const cel = (kop: string, w?: string | null, sterk?: boolean) => <td key={kop} data-kop={kop} className="num">{w == null ? "—" : sterk ? <strong>{punt(w, 4)}</strong> : punt(w, 4)}</td>;
  const kolom = { koop: `Nu waard bij ${norm(normen.koop)}`, houd: normen.houd && `Nu waard bij ${norm(normen.houd)}` };
  const rij = (naam: string, bij: string | undefined, perPad: (string | null | undefined)[], gewogen: string | null | undefined, plek: number) => <tr key={naam}><th scope="row">{naam}{bij && <small className="muted">{bij}</small>}</th>
    {PADNAMEN.map(([, kop], n) => cel(kop, perPad[n]))}{cel("Gewogen", gewogen, true)}{opbouw.koop && cel(kolom.koop, opbouw.koop[plek])}{opbouw.houd && cel(kolom.houd!, opbouw.houd[plek])}</tr>;
  const grens = (w?: Grens) => w && (w.in_koersvaluta ?? w.waarde).replace(/(\.\d{20})\d+$/, "$1");
  const ongerond = [g.koopgrens && `koopgrens ${naarVeld(grens(g.koopgrens))}`, g.houdgrens && `houdgrens ${naarVeld(grens(g.houdgrens))}`].filter(Boolean);
  return <section>
    <h3>Wat ontvangt één aandeel dat je houdt?</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <caption className="visually-hidden">Ontvangsten per aandeel in {basis.rekenvaluta}</caption>
      <thead><tr><th scope="col">{basis.rekenvaluta} per aandeel</th>{PADNAMEN.map(([pad, naam]) => <th key={pad} scope="col" className="num">{naam}</th>)}<th scope="col" className="num">Gewogen</th>
        {opbouw.koop && <th scope="col" className="num">{kolom.koop}</th>}{opbouw.houd && <th scope="col" className="num">{kolom.houd}</th>}</tr></thead>
      <tbody>{Array.from({ length: h }, (_, t) => rij(`Uitkering jaar ${t + 1}`, undefined, PADNAMEN.map(([pad]) => g.paden![pad].ontvangsten?.[t]), g.uitkeringen?.[t], t))}
        {rij(`Verkoop eind jaar ${h}`, "na de uitkering", PADNAMEN.map(([pad]) => g.paden![pad].verkoop), g.verkoop, h)}
        {opbouw.koop && <tr data-som><th scope="row">Samen: je grens</th>{PADNAMEN.map(([, kop]) => cel(kop))}{cel("Gewogen")}{cel(kolom.koop, g.koopgrens!.waarde, true)}{opbouw.houd && cel(kolom.houd!, g.houdgrens!.waarde, true)}</tr>}</tbody>
    </table></div>
    <p>De uitkering is wat het bedrijf per aandeel kan uitkeren boven zijn buffer, geen toegezegd dividend. Keert het minder uit, dan ontvang je later of via de verkoop.
      {i.persoonlijk.ontvangst.motivering.trim() && <> Jouw onderbouwing: {i.persoonlijk.ontvangst.motivering}</>} <a href="#waardering">Bekijk de jaren per pad</a>.</p>
    {ongerond.length > 0 && <p className={`muted ${styles.lang}`}>Onafgerond in {g.koopgrens?.in_koersvaluta ? basis.koersvaluta : basis.rekenvaluta}: {ongerond.join("; ")}.</p>}
  </section>;
}

/** Hoeveel van de uitkomst afhangt van wat een volgende koper betaalt. */
function Verkoop({ g, i, basis, zet }: Eigen & { zet: Zet }) {
  const h = g.horizon!, { vereist, verhouding: v, normen } = g;
  const dicht = g.stand === "geblokkeerd";
  const grens = (w: Weging, n: "koopgrens" | "houdgrens") => w[n] ? perAandeel(w[n].waarde, basis.rekenvaluta) : n === "houdgrens" && normen.houd === null ? "n.v.t." : dicht ? "Geblokkeerd" : "Open";
  const rij = (naam: string, bij: string | undefined, w: Weging) => <tr key={naam}><th scope="row">{naam}{bij && <small className="muted">{bij}</small>}</th>
    <td data-kop="Gewogen verkoop" className="num">{w.verkoop == null ? "Open" : perAandeel(w.verkoop, basis.rekenvaluta)}</td><td data-kop="Koopgrens" className="num">{grens(w, "koopgrens")}</td><td data-kop="Houdgrens" className="num">{grens(w, "houdgrens")}</td>
    <td data-kop="Rendement per jaar" className="num"><span>{w.rendement ? pct(w.rendement) : "Open"}<small className="muted">{dicht ? w.rendement && "technisch, niet bruikbaar" : [w.rendement && w.voorwaardelijk && "voorwaardelijk", haalt(w, normen)].filter(Boolean).join("; ")}</small></span></td></tr>;
  const peil = peilUit(i.start), anders = JSON.stringify(peil) !== JSON.stringify(peilUit({ ...i.start, ...i.persoonlijk.peil }));
  const mee = PADNAMEN.filter(([pad]) => Number(g.paden![pad].gewicht) > 0);
  const nodig = (deel: NonNullable<NonNullable<typeof vereist>["koop"]>, doel: string) => deel.nodig
    ? <li>{doel} is gewogen <strong>{perAandeel(deel.verkoop, basis.rekenvaluta)}</strong> verkoop nodig{deel.verhouding && `, ${keer(deel.verhouding)}${deel.verhouding_paden && deel.verhouding_paden.length < mee.length ? ` in ${opsomming.format(deel.verhouding_paden.map(pad => PADEN[pad]))}, terwijl de andere paden hun gekozen verkoop houden` : ""}`}{deel.tegenover !== null && `. Dat is ${punt(Math.abs(Number(deel.tegenover)))}% ${Number(deel.tegenover) < 0 ? "onder" : "boven"} je verkoopaanname`}.</li>
    : <li>{doel} is geen verkoopopbrengst nodig: de uitkeringen volstaan.</li>;
  const NAAM = { realisatie: "Lagere of hogere realisatie", vervolgwaarde: VERKOOP.vervolgwaarde, verhouding: "Huidige waarderingsverhouding blijft" };
  return <section>
    <h3>Hoeveel hangt af van de verkoopprijs?</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Verkoop aan het eind van jaar {h}</th><th scope="col" className="num">Gewogen verkoop</th><th scope="col" className="num">Koopgrens</th><th scope="col" className="num">Houdgrens</th><th scope="col" className="num">Rendement per jaar</th></tr></thead>
      <tbody>{rij("Jouw verkoopaanname", undefined, g)}
        {g.varianten?.map(x => rij(NAAM[x.soort], x.soort === "realisatie" ? `${naarVeld(x.deel)}% van je verkoopaanname, in elk pad` : undefined, x))}</tbody>
    </table></div>
    <p className="muted">Uitkeringen, gewichten en normen zijn in elke regel gelijk. {basis.rekenvaluta} per aandeel.</p>
    {vereist && <ul>{vereist.koop && nodig(vereist.koop, `Voor je koopnorm van ${norm(vereist.koop.norm)}`)}{vereist.quitte && nodig(vereist.quitte, "Om quitte te spelen")}</ul>}
    {v && <p>{v.waarde ? <><strong>Huidige waarderingsverhouding: {punt(v.waarde, 2)}</strong> = ({perAandeel(v.koers_rekenvaluta!, basis.rekenvaluta)} × {punt(v.aandelen!)} miljoen aandelen − {punt(v.overtollig!, 2)} overtollige kas) ÷ {punt(v.kasstroom!, 2)} miljoen {basis.rekenvaluta}.
        De referentie is de kasstroom voor aandeelhouders in prognosejaar 1 van het basispad. In jaar {h} geldt per pad dezelfde maat: na rente, leases, investeringen, schuldmutaties en alle beloning, zonder rente op kas en zonder eenmalige uitgave.
        Dit is een vergelijking, geen voorspelling dat de markt zo blijft waarderen.</>
      : <><strong>Geen vergelijking met de huidige waarderingsverhouding.</strong> {v.reden}</>}
      {" "}Peilkoers: {v.koers ? `${perAandeel(v.koers, basis.koersvaluta)}${v.datum ? ` van ${dag(v.datum)}` : ""}` : "ontbreekt"}. Die beweegt niet mee met de toetskoers.
      {" "}{anders && <button type="button" onClick={() => zet(p => ({ ...p, peil }))}>Neem de toetskoers als peilkoers</button>}</p>}
  </section>;
}

/** Alleen bij een eigen norm: dezelfde ontvangsten bij de standaardnormen. */
function Normvergelijking({ g, i, basis }: Eigen) {
  const { standaard: s, normen: { standaard, wijkt_af, koop, houd } } = g;
  if (!wijkt_af) return null;
  const rij = (naam: string, q: string, r: string | null, w: Weging & { zone?: Zone }) => <tr><th scope="row">{naam}<small className="muted">koop {norm(q)}, houd {r === null ? "uit" : norm(r)}</small></th>
    <td data-kop="Koopgrens" className="num">{w.koopgrens ? opKoers(w.koopgrens, basis) : "—"}</td><td data-kop="Houdgrens" className="num">{w.houdgrens ? opKoers(w.houdgrens, basis) : "—"}</td><td data-kop="Modelzone">{w.zone ?? "onbekend"}</td></tr>;
  return <section>
    <h3>Jouw normen naast de standaard</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Normen per jaar</th><th scope="col" className="num">Koopgrens</th><th scope="col" className="num">Houdgrens</th><th scope="col">Modelzone</th></tr></thead>
      <tbody>{rij("Jouw normen", koop, houd, g)}{rij("Standaard", standaard.koop, standaard.houd, s ?? {})}</tbody></table></div>
    <p><strong>Waarom je afwijkt:</strong> {i.persoonlijk.normmotivering.trim() || "nog niet onderbouwd."}</p>
  </section>;
}
