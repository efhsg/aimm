import Link from "next/link";
import { useState } from "react";
import { Melding } from "../melding";
import { haal } from "../toegang";
import { Herkomst } from "../verdienkracht/herkomst";
import type { Jaarcijfers } from "../verdienkracht/jaarcijfers";
import { dag, dagen, jarenreeks, klein, miljoen, ophaaldatum, perAandeel, perTekst } from "../verdienkracht/notatie";
import { Ophaalmelding, Verslagmelding } from "../verslagmelding";
import type { Bewaard } from "../waardering/gegevens";
import { Keuze as Keuzeveld, Veldje } from "../waardering/invoer";
import { naarVeld, vanServer, type Basis, type Invoer, type Uitkomst } from "../waardering/model";
import { Antwoord as Positie } from "../waardering/positie";
import { Antwoord as Prijsgrenzen } from "../waardering/prijsgrenzen";
import { Balken } from "../waardering/uitkomst";
import vorm from "../waardering/waardering.module.css";
import vel from "../verdienkracht.module.css";
import { KEUZES, LEGE_TOETS, type Beslissingsstand, type Besluit, type Concept, type Getoetst, type Keuze, type Punt, type Richting, type Toets } from "./gegevens";
import { STAND, opRij } from "./stand";
import styles from "./beslissing.module.css";

type Notering = { id: number; code: string };

/** Wat de belegger besloot, waarom, en welke jaarcijfers dat kunnen tegenspreken. Elke stand komt uit de analyse. */
export function Beslissing({ aandeel, b, cijfers, verdienkracht }: { aandeel: Notering; b: Beslissingsstand; cijfers: Jaarcijfers; verdienkracht: string }) {
  const { gegevens: g } = b;
  const [actief, ...eerder] = g?.besluiten ?? [];
  return <section>
    <Ophaalmelding cijfers={cijfers} getroffen="De stand hieronder rekent" knop={<Link className="btn" href={verdienkracht}>Naar Verdienkracht</Link>}/>
    <Verslagmelding cijfers={cijfers} pagina={verdienkracht}/>
    {b.laadfout && <Melding soort="fout" kop="Je besluiten laden mislukt." knop={<button type="button" onClick={b.opnieuw}>Opnieuw proberen</button>}>{b.laadfout}</Melding>}
    {!g && !b.laadfout && <p role="status" className="muted">Besluiten laden…</p>}
    {actief && <div className="card" id="besluit">
      <div className="card-h"><h2>Geldt mijn reden nog?</h2></div>
      <div className={`card-b ${vorm.kaart}`}><Inhoud key={actief.id} besluit={actief} aandeel={aandeel}/>
        <p className="muted">AIMM vergelijkt alleen het cijfer met je grens. Of je reden nog geldt, beoordeel je zelf. Dit is geen advies en er volgt geen order.</p></div>
    </div>}
    {g && <Formulier key={actief?.id ?? 0} b={b} aandeel={aandeel} verdienkracht={verdienkracht} bezig={cijfers.bezig}/>}
    {g && eerder.length > 0 && <div className="card" id="eerdere-besluiten">
      <div className="card-h"><h2>Wat besloot ik eerder?</h2></div>
      {eerder.map((e, i) => <details key={e.id} className={vel.bedragen}>
        <summary>{KEUZES[e.keuze]} · {ophaaldatum(e.bewaard_op, "short")} <span className={vorm.kort}>· bij vervanging: {STAND[e.stand]}</span></summary>
        <div className={`${vorm.inhoud} ${vorm.kaart}`}><Inhoud besluit={e} aandeel={aandeel} vervangen={g.besluiten[i]!.bewaard_op}/></div>
      </details>)}
    </div>}
  </section>;
}

/** Eén besluit: de stand, de reden en de verwachting met het verloop sindsdien. Een vervangen besluit houdt zijn laatste stand. */
function Inhoud({ besluit: x, aandeel, vervangen }: { besluit: Besluit; aandeel: Notering; vervangen?: string }) {
  return <>
    <p className={styles.stand}><strong>{STAND[x.stand]}</strong><br/>
      <span className="muted">{vervangen ? `Stand bij vervanging op ${ophaaldatum(vervangen, "short")}, met` : "Met"} de jaarcijfers t/m {x.laatste}, opgehaald op {ophaaldatum(x.bijgewerkt_met, "short")}</span></p>
    {!vervangen && x.achter && <Melding soort="info" kop="Dit is de laatste bekende stand.">De jaarcijfers van nu ontbreken of lopen niet tot en met {x.laatste}. De stand verandert pas als zij weer zo ver lopen.</Melding>}
    <p><strong>{KEUZES[x.keuze]}</strong> · vastgelegd op {ophaaldatum(x.bewaard_op, "short")}</p>
    <blockquote className={styles.reden}>{x.reden}</blockquote>
    <Toetsen getoetst={x}/>
    {x.waardering ? <Onderbouwing key={x.waardering.id} w={x.waardering} aandeel={aandeel}>
      {x.waardering.wijkt_af && <> Je besluit <strong>{klein(KEUZES[x.keuze])}</strong> wijkt af van de modelzone {x.waardering.zone} van deze berekening. Dat mag; de zone volgt uit je aannames van toen.</>}
    </Onderbouwing> : <p className="muted">Zonder gekoppelde berekening.</p>}
  </>;
}

const Toetsen = ({ getoetst: x }: { getoetst: Getoetst }) => <>
  <div className={x.toetsen.length > 1 ? vorm.naast : undefined}>{x.toetsen.map(t => <Verloop key={t.maat} t={t} x={x}/>)}</div>
  <p className="muted">Vertrekjaar {x.vertrekjaar}: het nieuwste boekjaar bij het vastleggen, uit {x.verslag} volgens {x.grondslag ?? "een open grondslag"}, opgehaald op {ophaaldatum(x.opgehaald_op, "short")}.
    {x.waarschuwing && <> <strong>Let op:</strong> {x.waarschuwing}</>}</p>
</>;

const PUNT = { binnen: "binnen je grens", buiten: "buiten je grens", open: "open" } as const;
const waarde = (p: Punt) => p.getoond === undefined ? "Open" : `${naarVeld(p.getoond)}%`;
const oordeel = (p: Punt) => p.stand && p.stand !== "open" ? ` · ${PUNT[p.stand]}` : "";
const grenstekst = (t: Toets) => t.richting && t.grens !== null ? `${t.richting} ${naarVeld(t.grens)}%` : "nog geen grens";

/** Eén verwachting met de boekjaren van toen, elk later boekjaar en wat er is herzien. `vooraf`: nog niet vastgelegd. */
function Verloop({ t, x, vooraf }: { t: Toets; x: Getoetst; vooraf?: boolean }) {
  const toen = t.uitgang.at(-1)!, nieuwste = t.later.at(-1), alle = [...t.uitgang, ...t.later];
  const met = (stand: Punt["stand"]) => t.uitgang.filter(p => p.stand === stand).map(p => p.jaar);
  const [buiten, open] = [met("buiten"), met("open")];
  const gemist = Array.from({ length: x.laatste - x.vertrekjaar }, (_, i) => x.vertrekjaar + 1 + i).filter(j => !t.later.some(p => p.jaar === j));
  const nu = t.vertrek_nu, gewoon = alle.filter(p => !nu || p !== toen);
  const anders = [...nu ? [nu] : [], ...t.later].filter(p => p.grondslag !== undefined && p.grondslag !== x.grondslag);
  const rij = (p: Punt, later: boolean) => {
    const herzien = p === toen ? t.vertrek_nu : null;
    return { sleutel: String(p.jaar), nadruk: p === (nieuwste ?? toen), waarde: p.waarde === undefined ? undefined : Number(p.waarde),
      naam: <>{p.jaar}<small className="muted">{later ? "na je besluit" : p === toen ? "vertrekjaar" : "ter vergelijking"}</small></>,
      tekst: <><strong>{waarde(p)}</strong>{herzien && <small>toen</small>}{p.stand && p.stand !== "open" && <small>{PUNT[p.stand]}</small>}
        {p.eerder?.map((e, i) => <small key={i}>Herzien, eerder {waarde(e)}{oordeel(e)}</small>)}
        {herzien && <small><strong>{herzien.getoond === p.getoond ? "Onderbouwing herzien" : <>Herzien, nu {waarde(herzien)}</>}</strong>{oordeel(herzien)}</small>}</> };
  };
  return <section>
    <h3>{t.naam}: {grenstekst(t)}</h3>
    {vooraf ? <p>
      {t.grens !== null && t.richting && <>{buiten.length ? <><strong>Buiten je grens:</strong> {jarenreeks(buiten)}. </> : "Geen van deze jaren ligt buiten je grens. "}</>}
      {open.length > 0 && <><strong>Open:</strong> {jarenreeks(open)}. </>}
      {toen.stand === "buiten" ? <>Je vertrekjaar {toen.jaar} ligt nu al buiten je grens.</> : toen.stand === "open" ? <>Je vertrekjaar {toen.jaar} is open.</> : `Je vertrekjaar wordt ${toen.jaar}.`}
    </p> : <p><strong>{STAND[t.stand]}</strong>{t.stand === "buiten" && ` · ${opRij(t.op_rij)} sinds je besluit`}{t.stand === "open" && `. ${nieuwste!.jaar}: ${nieuwste!.reden}`}</p>}
    <Balken label={`${t.naam} per boekjaar in procent, naast je grens`} streep={t.grens === null ? undefined : Number(t.grens)}
      rijen={[...t.uitgang.map(p => rij(p, false)), ...t.later.map(p => rij(p, true))]}/>
    {t.grens !== null && <p className="muted">Streeplijn: je grens van {naarVeld(t.grens)}%. Precies op je grens telt als binnen.</p>}
    <Redenen punten={gewoon}/>
    {nu && <><Redenen punten={[toen]} wanneer="Bij je besluit"/><Redenen punten={[nu]} wanneer="Nu"/></>}
    {gemist.length > 0 && <p>Over {jarenreeks(gemist)} is bij dit besluit geen cijfer bekend.</p>}
    {anders.length > 0 && <p><strong>Andere grondslag.</strong> {jarenreeks(anders.map(p => p.jaar))} volgt {anders.at(-1)!.grondslag ?? "een open grondslag"}, je besluit {x.grondslag ?? "een open grondslag"}. De cijfers zijn beperkt vergelijkbaar.</p>}
    <details><summary>Bekijk bedragen</summary>
      <p className="muted">{t.naam} = {t.formule}</p>
      <ul className={styles.bedragen}>{alle.toReversed().map(p => <Bedragen key={p.jaar} p={p} toen={p === toen && !!t.vertrek_nu}/>)}
        {t.vertrek_nu && <Bedragen p={t.vertrek_nu} nu/>}</ul>
    </details>
  </section>;
}

/** Waarom jaren open of beperkt zijn. `wanneer` scheidt bij een herzien vertrekjaar wat toen gold van wat nu geldt. */
const Redenen = ({ punten, wanneer }: { punten: Punt[]; wanneer?: string }) => <>
  <Regels kop={wanneer ? `${wanneer} open` : "Open"} regels={punten.filter(p => p.reden).map(p => [String(p.jaar), p.reden!])}/>
  <Regels kop={wanneer ? `${wanneer} beperkt` : "Beperkt"} regels={punten.flatMap(p => (p.beperkingen ?? []).map((r): [string, string] => [String(p.jaar), r]))}/>
</>;

const Regels = ({ kop, regels }: { kop: string; regels: [string, string][] }) => regels.length > 0
  ? <ul className={styles.regels}>{perTekst(regels).map(([jaren, tekst]) => <li key={tekst}><strong>{kop} {jaren}.</strong> {tekst}</li>)}</ul> : null;

/** De bedragen van één boekjaar met hun herkomst, zoals zij toen in Verdienkracht stonden. */
function Bedragen({ p, toen, nu }: { p: Punt; toen?: boolean; nu?: boolean }) {
  return <li><strong>{p.jaar}{toen && " · toen"}{nu && " · nu"}: {waarde(p)}</strong>
    {p.start && p.datum && <span className="muted"> · {dagen(p.start, p.datum)}</span>}
    <ul>{p.posten?.map(post => <li key={post.naam}>{post.naam}: {post.bedrag === null ? "open" : `${miljoen(post.bedrag)} miljoen ${post.valuta ?? ""}`}
      <Herkomst rij={post.bron} pad={post.pad} naam={`${post.naam} in ${p.jaar}`}/></li>)}</ul></li>;
}

/** Waaraan de belegger een bewaarde berekening herkent. */
const kenmerken = (w: Bewaard) => [w.naam || (w.soort === "eigen" ? "eigen verwachting" : "rekenproef"), `bewaard op ${ophaaldatum(w.bewaard_op, "short")}`,
  w.koers && `koers ${perAandeel(w.koers, w.koersvaluta)}${w.koersdatum ? ` van ${dag(w.koersdatum)}` : ""}`, w.horizon && `horizon ${w.horizon} jaar`].filter(Boolean).join(" · ");

function Onderbouwing({ w, aandeel, children }: { w: Bewaard; aandeel: Notering; children?: React.ReactNode }) {
  return <div className={styles.onderbouwing}>
    <p><strong>Onderbouwd met:</strong> {kenmerken(w)}. {w.soort === "rekenproef" && <mark>Rekenproef, geen verwachting over dit aandeel</mark>}{children}</p>
    <Berekening nummer={w.id} aandeel={aandeel}/>
  </div>;
}

/** De bewaarde berekening zelf, alleen om te lezen. Zij wordt pas gelezen als de belegger haar opent. */
function Berekening({ nummer, aandeel: { id, code } }: { nummer: number; aandeel: Notering }) {
  const [gelezen, toon] = useState<{ u: Uitkomst; i: Invoer; basis: Basis }>();
  const [fout, meld] = useState(false);
  async function lees() {
    meld(false);
    try {
      const reactie = await haal(`/api/v1/aandelen/${id}/waardering/${nummer}?${new URLSearchParams({ code })}`, { signal: AbortSignal.timeout(30000) });
      if (!reactie.ok) throw new Error();
      const b = await reactie.json();
      toon({ u: b.uitkomst, i: vanServer(b.invoer), basis: JSON.parse(b.basis.tekst) });
    } catch { meld(true); }
  }
  return <details onToggle={e => { if (e.currentTarget.open && !gelezen) lees(); }}>
    <summary>Bekijk deze berekening</summary>
    {fout ? <Melding soort="fout" kop="Berekening laden mislukt." knop={<button type="button" onClick={lees}>Opnieuw proberen</button>}/>
      : !gelezen ? <p role="status" className="muted">Berekening laden…</p>
        : <><Prijsgrenzen {...gelezen} g={gelezen.u.persoonlijk}/><Positie s={gelezen.u.positie}/></>}
  </details>;
}

/** Het voorbereiden van een besluit. AIMM vult geen keuze, richting of grens in. */
function Formulier({ b, aandeel, verdienkracht, bezig }: { b: Beslissingsstand; aandeel: Notering; verdienkracht: string; bezig: boolean }) {
  const { gegevens, concept: c, vooraf } = b, { maten, berekeningen, besluiten, versie } = gegevens!;
  const [begin, open] = useState(false);
  const vervangt = besluiten.length > 0;
  if (!versie) return <div className="card"><div className="card-h"><h2>Wat besluit ik?</h2></div><div className="card-b">
    <Melding soort="info" kop="Er zijn nog geen jaarcijfers om je verwachting aan te toetsen.">{bezig ? "Het ophalen loopt nog." : "Zonder jaarreeks kun je niets vastleggen."} Bekijk <Link href={verdienkracht}>Verdienkracht</Link>.</Melding></div></div>;
  if (vervangt && !begin && !b.begonnen) return <p><button type="button" onClick={() => open(true)}>Nieuw besluit voorbereiden</button></p>;
  const zet = (nummer: number, deel: Partial<Concept["toetsen"][number]>) => b.wijzig({ toetsen: c.toetsen.map((t, i) => i === nummer ? { ...t, ...deel } : t) });
  const gekoppeld = berekeningen.find(w => String(w.id) === c.waardering);
  return <div className="card" id="nieuw-besluit">
    <div className="card-h"><h2>{vervangt ? "Wat besluit ik nu?" : "Wat besluit ik?"}</h2>
      {(vervangt || b.begonnen) && <button type="button" onClick={() => { if (!b.begonnen || confirm("Je besluit is nog niet vastgelegd. Toch wissen?")) { b.wis(); open(false); } }}>{b.begonnen ? "Wissen" : "Sluiten"}</button>}</div>
    <div className={`card-b ${vorm.kaart}`}>
      {vervangt && <p>Een nieuw besluit vervangt je besluit van {ophaaldatum(besluiten[0]!.bewaard_op, "short")}. Dat blijft leesbaar met zijn stand van nu.</p>}
      <div className={vorm.velden}>
        <Keuzeveld<"" | Keuze> naam="Mijn keuze" waarde={c.keuze} zet={keuze => b.wijzig({ keuze })} opties={[["", "Nog geen keuze"], ...Object.entries(KEUZES) as [Keuze, string][]]} uitleg="er volgt geen order"/>
      </div>
      <Veldje naam="Waarom?" lang waarde={c.reden} zet={reden => b.wijzig({ reden })} uitleg="in je eigen woorden, met een eventuele voorwaarde"/>
      <h3>Welk jaarcijfer kan mijn verwachting tegenspreken?</h3>
      {c.toetsen.map((t, i) => {
        const getoetst = vooraf?.toetsen.find(v => v.maat === t.maat);
        const elders = c.toetsen.filter((_, j) => j !== i).map(a => a.maat);
        return <fieldset key={i}><legend>{i ? "Tweede jaarcijfer" : "Jaarcijfer"}</legend>
          <div className={vorm.velden}>
            <Keuzeveld naam="Cijfer" waarde={t.maat} zet={maat => zet(i, { maat })} opties={[["", "Kies een cijfer"], ...maten.filter(m => !elders.includes(m.maat)).map((m): [string, string] => [m.maat, m.naam])]}/>
            <Keuzeveld<"" | Richting> naam="Ik verwacht" waarde={t.richting} zet={richting => zet(i, { richting })} opties={[["", "Kies een richting"], ["minstens", "Minstens"], ["hoogstens", "Hoogstens"]]}/>
            <Veldje naam="Mijn grens in procent" soort="getal" waarde={t.grens} zet={grens => zet(i, { grens })} uitleg="nul en een minteken mogen; AIMM stelt geen grens voor"/>
          </div>
          {getoetst && <div className={b.actueel ? undefined : vorm.oud} aria-busy={!b.actueel}><Verloop t={getoetst} x={vooraf!} vooraf/></div>}
          {i > 0 && <button type="button" onClick={() => b.wijzig({ toetsen: c.toetsen.slice(0, 1) })}>Tweede jaarcijfer weghalen</button>}
        </fieldset>;
      })}
      {c.toetsen.length < 2 && maten.length > 1 && <p><button type="button" onClick={() => b.wijzig({ toetsen: [...c.toetsen, LEGE_TOETS] })}>Tweede jaarcijfer toevoegen</button></p>}
      <h3>Waarop rust mijn besluit?</h3>
      {berekeningen.length ? <Keuzeveld naam="Bewaarde berekening van deze notering" waarde={c.waardering} zet={waardering => b.wijzig({ waardering })}
        opties={[["", "Geen berekening koppelen"], ...berekeningen.map((w): [string, string] => [String(w.id), `${ophaaldatum(w.bewaard_op, "short")} · ${w.naam || (w.soort === "eigen" ? "eigen verwachting" : "rekenproef")}`])]}
        uitleg="mag leeg blijven; een latere berekening vervangt je keuze niet"/> : <p className="muted">Er is nog geen bewaarde berekening van deze notering. Je kunt ook zonder vastleggen.</p>}
      {gekoppeld && <Onderbouwing key={gekoppeld.id} w={gekoppeld} aandeel={aandeel}/>}
      {b.letop.length > 0 && <Melding soort="fout" kop="Kijk eerst opnieuw.">{b.letop.map(t => <span key={t}><br/>{t}</span>)}</Melding>}
      {b.fout && <Melding soort="fout" kop="Dat lukte niet.">{b.fout}</Melding>}
      {b.mist.length > 0 && <p className="muted">Nog nodig: {b.mist.join("; ")}.</p>}
      <button type="button" className="btn-primary" disabled={!b.actueel || b.bezig || b.mist.length > 0} onClick={b.bewaar}>{b.bezig ? "Vastleggen…" : "Leg besluit vast"}</button>
    </div>
  </div>;
}
