import { useState, type ReactNode } from "react";
import { Winstbron, miljoenbedrag } from "../prijstabel";
import { circa, geschat, kasbedrag, kasgrens, markering } from "../verdienkracht/kasmaat";
import { keer } from "../verdienkracht/weerbaarheid";
import { Herkomst } from "../verdienkracht/herkomst";
import type { Balanspost, Rentedekking, Weerbaarjaar } from "../verdienkracht/model";
import { MIN, dag, groot, jarenreeks, klein, ongeveer, opsomming, ophaaldatum, perAandeel, punt } from "../verdienkracht/notatie";
import { KAPITAAL, KERN, OVERIG, PADEN, PADNAMEN, naarVeld, type Basis, type Basisjaar, type Financiering, type Invoer, type Kapitaalveld, type Pad, type Paduitkomst, type Plaats, type Uitkomst, type Vereist } from "./model";
import vel from "../verdienkracht.module.css";
import styles from "./waardering.module.css";

/** Rente, dekking en verplichtingen zoals de vastgelegde basis van een waardering ze noemt, met hun grenswoord. */
const woord = (grens?: string) => grens === "minstens" || grens === "hoogstens" ? `${grens} ` : "";
const rentegrens = (r: Partial<Weerbaarjaar["rente"]>) => r.onbewezen ? woord("minstens") : ongeveer(r) + (r.soort === "financieringslasten" ? woord("hoogstens") : "");
const dekkingtekst = (d: Rentedekking, onderdeel?: boolean) => d.verlies ? `verlies${onderdeel ? " na rente in de bedrijfslasten" : ""}`
  : d.waarde == null ? undefined : `${ongeveer(d)}${woord(d.grens)}${keer(d.waarde, 1)} keer`;
const verplichtingtekst = ({ laag, hoog }: { laag: string | null; hoog: string | null }, bedrag: (w: string) => string) =>
  laag && laag === hoog ? bedrag(laag) : laag && hoog ? `${bedrag(laag)} tot ${bedrag(hoog)}` : laag ? woord("minstens") + bedrag(laag) : hoog ? woord("hoogstens") + bedrag(hoog) : undefined;

export const pct = (w: string | number, decimalen = 2) => `${punt(w, decimalen)}%`;
/** Miljoenen met twee decimalen, zoals in de tabellen per jaar. */
const mln = (w?: string | null) => w == null ? "—" : punt(w, 2);
const opKoers = (u: Paduitkomst) => u.in_koersvaluta ?? u.waarde;

/** Een liggende balk vanaf nul, met één streeplijn als vergelijkingspunt op dezelfde schaal. */
export function Balken({ rijen, streep, label }: { rijen: { naam: ReactNode; sleutel: string; waarde?: number; tekst: ReactNode; aanname?: boolean; nadruk?: boolean }[]; streep?: number; label: string }) {
  const waarden = [0, ...rijen.flatMap(r => r.waarde ?? []), ...streep === undefined ? [] : [streep]];
  const [laag, hoog] = [Math.min(...waarden), Math.max(...waarden) || 1];
  const plek = (w: number) => (w - laag) / (hoog - laag) * 100;
  return <ul className={styles.balken} aria-label={label}>{rijen.map(r => <li key={r.sleutel} data-nadruk={r.nadruk || undefined}>
    <span>{r.naam}</span>
    <span className={styles.spoor} aria-hidden="true">
      {r.waarde !== undefined && <i className={`${styles.balk}${r.aanname ? ` ${styles.aanname}` : ""}${r.waarde < 0 ? ` ${styles.min}` : ""}`}
        style={{ left: `${plek(Math.min(0, r.waarde))}%`, width: `${Math.abs(plek(r.waarde) - plek(0))}%` }}/>}
      {streep !== undefined && <i className={styles.streep} style={{ left: `${plek(streep)}%` }}/>}
    </span>
    <span>{r.tekst}</span>
  </li>)}</ul>;
}

/** Waar de vereiste marge ligt tussen de eigen boekjaren, zonder te zeggen of dat haalbaar is. */
function plaats(v: Vereist) {
  const h = v.historie ?? [];
  const deel = (soort: string, woord: string) => {
    const jaren = h.filter(j => j.plaats === soort);
    return jaren.length ? `${woord} ${opsomming.format(jaren.map(j => `${pct(j.marge)} (${j.jaar})`))}` : undefined;
  };
  const delen = [deel("boven", "boven"), deel("gelijk", "gelijk aan"), deel("onder", "onder")].filter((d): d is string => !!d);
  return delen.length ? `Dat ligt ${opsomming.format(delen)}.` : "Er is geen eigen marge om mee te vergelijken.";
}

/** Wat de koers vraagt, naast wat het bedrijf liet zien. */
export function Koerseis({ u, basis }: { u: Uitkomst; basis: Basis }) {
  const { vereist: v } = u;
  const marges = basis.jaren.filter(j => j.marge != null);
  const reeks = u.aannames.basis.marge ?? [], aanname = reeks.at(-1);
  return <section>
    <h3>Welke marge vraagt de koers?</h3>
    {v.stand === "gevonden" ? <p>Bij een koers van <strong>{koerstekst(u, basis)}</strong> vraagt het basispad elk jaar <strong>{pct(v.marge!)}</strong> operationele marge, ook daarna. {plaats(v)}</p>
      : <p><strong>{{ open: "Open", geen: "Geen oplossing", meerdere: "Meerdere oplossingen", onbruikbaar: "Geen bruikbare oplossing", gevonden: "" }[v.stand]}.</strong> {v.reden}
        {v.marges && ` Gevonden: ${opsomming.format(v.marges.map(m => pct(m)))}.`}</p>}
    <Balken label="Operationele marge per boekjaar, en de marge die de koers vraagt" streep={v.marge === undefined ? undefined : Number(v.marge)} rijen={[
      ...marges.map(j => ({ sleutel: String(j.jaar), naam: j.jaar, waarde: Number(j.marge), tekst: pct(j.marge!) })),
      ...aanname ? [{ sleutel: "aanname", naam: reeks.length > 1 ? `Aanname basis, jaar ${reeks.length}` : "Aanname basis", waarde: Number(aanname), tekst: pct(aanname), aanname: true }] : [],
      ...v.marge !== undefined ? [{ sleutel: "vereist", naam: "Vraagt de koers", waarde: Number(v.marge), tekst: <strong>{pct(v.marge)}</strong>, aanname: true, nadruk: true }] : []]}/>
    <p className="muted">Dichte balk: gerapporteerd boekjaar. Gestreepte balk: aanname of uitkomst van dit model.{v.marge !== undefined && " Streeplijn: de vereiste marge."}</p>
  </section>;
}

export const koerstekst = (u: Uitkomst, basis: Basis) => u.koers.genoteerd ? perAandeel(u.koers.genoteerd, basis.koersvaluta) : "onbekend";

/** De waarde per pad naast de toetskoers. */
export function Waarden({ u, basis }: { u: Uitkomst; basis: Basis }) {
  const vergelijkbaar = u.koers.waarde !== undefined;
  const valuta = vergelijkbaar ? basis.koersvaluta : basis.rekenvaluta;
  const koers = vergelijkbaar ? Number(u.koers.genoteerd) : undefined;
  const open = PADNAMEN.filter(([pad]) => !u.paden[pad].waarde);
  // Wat bij elk pad ontbreekt, staat er één keer.
  const overal = (soort: "ontbreekt" | "fout") => (u.paden.negatief[soort] ?? []).filter(t => PADNAMEN.every(([pad]) => u.paden[pad][soort]?.includes(t)));
  const gedeeld = { ontbreekt: overal("ontbreekt"), fout: overal("fout") };
  return <section>
    <h3>Wat is het aandeel waard in vier paden?</h3>
    {open.length < PADNAMEN.length && <Balken label={`Economische waarde per aandeel in ${valuta}`} streep={koers} rijen={PADNAMEN.map(([pad, naam]) => {
      const p = u.paden[pad], w = opKoers(p);
      return { sleutel: pad, naam: <>{naam}<small className="muted">{aannames(u, pad)}</small></>, waarde: w === undefined ? undefined : Number(w), aanname: true, nadruk: pad === "basis",
        tekst: w === undefined ? <strong>Open</strong> : <><strong>{perAandeel(w, valuta)}</strong>{p.tegenover_koers && <small className="muted">{verschil(p)}</small>}</> };
    })}/>}
    {koers !== undefined && open.length < 4 && <p className="muted">Streeplijn: de toetskoers van {perAandeel(koers, valuta)}. Elke waarde geldt alleen als haar aannames uitkomen.</p>}
    {!vergelijkbaar && <p><strong>Niet naast de koers te leggen.</strong> {u.koers.reden}</p>}
    {gedeeld.ontbreekt.length > 0 && <p><strong>Nog nodig voor elk pad:</strong> {gedeeld.ontbreekt.join(", ")}.</p>}
    {gedeeld.fout.length > 0 && <p><strong>Past niet, bij elk pad:</strong> {gedeeld.fout.join("; ")}.</p>}
    {(u.kapitaal.ontbreekt?.length ?? 0) > 0 && <p><strong>Nog nodig voor de kapitaalkosten:</strong> {u.kapitaal.ontbreekt!.join(", ")}.</p>}
    {(u.kapitaal.fout?.length ?? 0) > 0 && <p><strong>Past niet bij de kapitaalkosten:</strong> {u.kapitaal.fout!.join("; ")}.</p>}
    {redenen(u, open.map(([pad]) => pad), gedeeld).map(([namen, reden]) => <p key={reden}><strong>{namen} open.</strong> {reden}</p>)}
  </section>;
}

/** Per reden de paden waarvoor zij geldt, zonder wat al bij elk pad ontbreekt. */
function redenen(u: Uitkomst, open: Pad[], gedeeld: Record<"ontbreekt" | "fout", string[]>) {
  const groepen = new Map<string, string[]>();
  for (const pad of open) {
    const p = u.paden[pad];
    const mist = [...(p.ontbreekt ?? []).filter(t => !gedeeld.ontbreekt.includes(t)).map(t => `${t} ontbreekt`), ...(p.fout ?? []).filter(t => !gedeeld.fout.includes(t))];
    // Een tekort in een bekend jaar staat vast, ook als er voor de waarde nog invoer ontbreekt.
    const tekst = [p.reden, mist.length > 0 && `${groot(mist.join("; "))}.`].filter(Boolean).join(" ");
    if (tekst) groepen.set(tekst, [...groepen.get(tekst) ?? [], PADEN[pad]]);
  }
  return [...groepen].map(([reden, namen]) => [opsomming.format(namen), reden] as const);
}

const PLAATS: Record<Plaats, string> = { boven: "boven de koers", onder: "onder de koers", gelijk: "gelijk aan de koers" };
export const verschil = ({ plaats, tegenover_koers: w }: Paduitkomst) => plaats === "gelijk" ? PLAATS.gelijk
  : `${Math.abs(Number(w)) < 0.05 ? "minder dan 0,1" : punt(Math.abs(Number(w)))}% ${PLAATS[plaats!]}`;
/** Een aanname zoals de analyse haar gebruikte; per jaar gescheiden als zij verschilt. */
const geldt = (u: Uitkomst, pad: Pad, veld: string) => {
  const reeks = u.aannames[pad][veld] ?? [];
  return reeks.every(w => w === null) ? "" : reeks.map(w => w === null ? "leeg" : naarVeld(w)).join("; ");
};
export const aannames = (u: Uitkomst, pad: Pad) => [["groei", "groei"], ["marge", "marge"], ["capex", "investeringen"]].flatMap(([veld, naam]) => geldt(u, pad, veld!) ? [`${geldt(u, pad, veld!)}% ${naam}`] : []).join(" · ");

/** Wat minder concurrentievoordeel met winst, rendement en waarde doet, eerst alleen het rendement en dan alles samen. */
export function Concurrentievoordeel({ u, basis }: { u: Uitkomst; basis: Basis }) {
  const { basis: b, negatief: n } = u.paden;
  const gelijk = b.bij_kapitaalkosten;
  if (!b.waarde && !gelijk?.waarde && !n.waarde) return null;
  const rij = (naam: string, bij: string, p: { winst?: string; rendement?: string | null; waarde?: string; reden?: string }) => <tr>
    <th scope="row">{naam}<small className="muted">{bij}</small></th><td data-kop="Duurzame winst" className="num">{mln(p.winst)}</td>
    <td data-kop="Rendement op nieuw eigen vermogen" className="num">{p.rendement ? pct(p.rendement) : "—"}</td>
    <td data-kop="Waarde per aandeel" className={p.waarde ? "num" : undefined}>{p.waarde ? <strong>{perAandeel(p.waarde, basis.rekenvaluta)}</strong> : `Open. ${p.reden ?? "De invoer is niet volledig."}`}</td></tr>;
  return <section>
    <h3>Wat kost minder concurrentievoordeel?</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Pad</th><th scope="col" className="num">Duurzame winst, miljoen {basis.rekenvaluta}</th><th scope="col" className="num">Rendement op nieuw eigen vermogen</th><th scope="col" className="num">Waarde per aandeel</th></tr></thead>
      <tbody>
        {rij("Basis", aannames(u, "basis"), { ...b.eindfase, waarde: b.waarde, reden: b.reden })}
        {rij("Basis, zonder extra rendement op nieuwe groei", "alleen het nieuwe rendement daalt tot de kosten van eigen vermogen", { winst: b.eindfase?.winst, rendement: u.kapitaal.eigen, ...gelijk })}
        {rij("Negatief pad, alles samen", aannames(u, "negatief"), { ...n.eindfase, waarde: n.waarde, reden: n.reden })}
      </tbody>
    </table></div>
  </section>;
}

const MOMENT = { start: () => "bij de start", eind: (j: number) => `eind jaar ${j}`, binnen: (j: number) => `binnen jaar ${j}` };
export const STAND = { tekort: "Ongedekt tekort", buffertekort: "Onder de buffer", open: "Nog open", voldoet: "Buffer gehaald" };
const standtekst = (f: Financiering, jaren: number) => <span><strong>{STAND[f.stand]}</strong>
  {f.hoogstens && <small>Ook als de ontbrekende invoer zo gunstig mogelijk uitvalt</small>}
  {!!f.begrensd?.length && <small>Alleen een ondergrens van het tekort: {opsomming.format(f.begrensd.map(m => MOMENT[m.moment](m.jaar)))}</small>}
  {f.stand === "tekort" ? !f.hoogstens && <small>De toets stopt bij dit moment</small> : <>
  {f.getoetst_tot < jaren && <small>{f.getoetst_tot ? `Jaareinde volledig getoetst tot en met jaar ${f.getoetst_tot} van ${jaren}` : "Nog geen jaareinde volledig getoetst"}</small>}
  {f.tussentijds_open.length > 0 ? <small>Binnen het jaar niet getoetst: jaar {jarenreeks(f.tussentijds_open)}</small>
    : !f.begrensd?.some(m => m.moment === "binnen") && <small>Ook binnen elk jaar getoetst</small>}</>}</span>;

/** Per pad en bij de vereiste marge het krapste moment dat is getoetst. */
export function Financierbaarheid({ u, basis, jaren }: { u: Uitkomst; basis: Basis; jaren: number }) {
  const rijen: [string, Financiering?][] = [...PADNAMEN.map(([pad, naam]): [string, Financiering?] => [naam, u.paden[pad].financiering]), ["Bij de vereiste marge", u.vereist.pad?.financiering]];
  if (!rijen.some(([, f]) => f)) return null;
  return <section>
    <h3>Kan het bedrijf elk pad betalen?</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Pad</th><th scope="col">Krapste moment</th><th scope="col" className="num">Kas</th><th scope="col" className="num">Buffer</th><th scope="col" className="num">Ruimte</th><th scope="col">Uitkomst</th></tr></thead>
      <tbody>{rijen.map(([naam, f]) => <tr key={naam}><th scope="row">{naam}</th>{f ? <>
        <td data-kop="Krapste moment">{groot(MOMENT[f.moment](f.jaar))}</td><td data-kop="Kas" className="num">{f.hoogstens && "hoogstens "}{mln(f.kas)}</td><td data-kop="Buffer" className="num">{mln(f.buffer)}</td>
        <td data-kop="Ruimte" className="num">{f.hoogstens && f.ruimte != null && "hoogstens "}{mln(f.ruimte)}</td><td data-kop="Uitkomst">{standtekst(f, jaren)}</td></> : <td colSpan={5}>Open</td>}</tr>)}</tbody>
    </table></div>
    <p className="muted">Miljoenen {basis.rekenvaluta}. De bestaande schuld wordt telkens doorgerold. Onbekende kredietruimte telt niet als geld. De toets van kredietvoorwaarden leg je vast bij <a href="#prijsgrenzen">je eigen prijsgrenzen</a>.
      Een waarde bij een tekort aan buffer of zonder toets binnen het jaar is voorwaardelijk.</p>
  </section>;
}

/** Dezelfde basis met een andere schuld en financieringsverhouding. */
export function Schuldvariant({ u, basis, invoer }: { u: Uitkomst; basis: Basis; invoer: Invoer }) {
  const v = u.variant;
  if (!v) return null;
  const { kapitaal: k, pad, vereist } = v;
  const naast = (naam: string, nu: string | undefined, dan: string | undefined, notatie: (w: string) => string) => <tr><th scope="row">{naam}</th>
    <td data-kop="Nu" className="num">{nu === undefined ? "Open" : notatie(nu)}</td><td data-kop="Andere schuld" className="num">{dan === undefined ? "Open" : <strong>{notatie(dan)}</strong>}</td></tr>;
  return <section>
    <h3>Wat als de schuld anders is?</h3>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Basispad</th><th scope="col" className="num">Nu</th><th scope="col" className="num">Andere schuld</th></tr></thead>
      <tbody>
        <tr><th scope="row">Schuld, miljoen {basis.rekenvaluta}</th><td data-kop="Nu" className="num">{invoer.start.schuld || "Open"}</td><td data-kop="Andere schuld" className="num">{invoer.variant.schuld}</td></tr>
        <tr><th scope="row">Schuld ÷ eigen vermogen</th><td data-kop="Nu" className="num">{invoer.kapitaal.verhouding.waarde || "—"}%</td><td data-kop="Andere schuld" className="num">{invoer.variant.verhouding}%</td></tr>
        {naast("Kosten van eigen vermogen", u.kapitaal.eigen, k.eigen, pct)}
        {naast("Waarde per aandeel", u.paden.basis.waarde, pad.waarde, w => perAandeel(w, basis.rekenvaluta))}
        {naast("Vereiste marge", u.vereist.marge, vereist.marge, pct)}
      </tbody>
    </table></div>
    <p>{vereist.stand === "gevonden" ? `De koers vraagt dan ${pct(vereist.marge!)} marge. ${plaats(vereist)}` : vereist.reden}{!pad.waarde && pad.reden && !vereist.reden?.includes(pad.reden) && ` ${pad.reden}`}</p>
  </section>;
}

/** Hoe de kosten van eigen vermogen tot stand komen, met bron, datum en motivering per aanname. */
export function Kapitaalkosten({ u, invoer }: { u: Uitkomst; invoer: Invoer }) {
  const { kapitaal: k } = u;
  return <Uitklap titel="Kapitaalkosten" kort={k.eigen && `eigen vermogen ${pct(k.eigen)}`}>
    <div className={`table-box ${styles.stapel}`}><table className="table">
      <thead><tr><th scope="col">Aanname</th><th scope="col" className="num">Waarde</th><th scope="col">Bron en datum</th><th scope="col">Motivering</th></tr></thead>
      <tbody>{(Object.keys(KAPITAAL) as Kapitaalveld[]).map(veld => {
        const p = invoer.kapitaal[veld];
        return <tr key={veld}><th scope="row">{KAPITAAL[veld][0]}</th><td data-kop="Waarde" className="num">{p.waarde ? `${p.waarde}${veld === "beta" ? "" : "%"}` : "Ontbreekt"}</td>
          <td data-kop="Bron en datum">{[p.bron, p.datum].filter(Boolean).join(" · ") || "Ontbreekt"}</td><td data-kop="Motivering">{p.motivering || "Ontbreekt"}</td></tr>;
      })}</tbody>
    </table></div>
    <p><strong>Vergelijkingsgroep:</strong> {invoer.vergelijkingsgroep || "ontbreekt"}</p>
    {k.eigen && <p>Bèta na schuld = {invoer.kapitaal.beta.waarde} × (1 + (1 − {invoer.kapitaal.voordeel.waarde}%) × {invoer.kapitaal.verhouding.waarde}%) = {punt(k.beta!, 4)}.<br/>
      Kosten van eigen vermogen = {invoer.kapitaal.rente.waarde}% + {punt(k.beta!, 4)} × {invoer.kapitaal.premie.waarde}% = <strong>{pct(k.eigen, 5)}</strong>.
      {k.schuld && <><br/>Rente op schuld = {invoer.kapitaal.rente.waarde}% + {invoer.kapitaal.opslag.waarde} procentpunt = {pct(k.schuld, 4)}.</>}</p>}
    {u.schuld_op_beurswaarde && <p>Ter controle: schuld ÷ beurswaarde bij de toetskoers is {pct(u.schuld_op_beurswaarde)}. Daarbij staat de schuld tegen haar boekwaarde.</p>}
  </Uitklap>;
}

/** De bekende boekjaren en waar het model begint. De start is een schatting, geen gepubliceerde balans. */
export function Aanloop({ basis, invoer }: { basis: Basis; invoer: Invoer }) {
  const jaren = basis.jaren;
  const laatste = jaren.at(-1);
  const start = (tekst: string) => tekst || "Ontbreekt";
  const kas = (veld: string) => (j: Basisjaar) => {
    const waarde = kasbedrag(j.kas, veld), grens = kasgrens(j.kas, veld), merk = j.kas?.markeringen?.[veld];
    return waarde == null ? open(j.kas?.ontbreekt?.[veld]) : <>{grens && `${grens} `}{circa(merk)}{mln(String(Number(waarde) / 1e6))}
      {[markering(merk), veld === "leases" && j.leasebetekenis].filter(Boolean).map(t => <small key={String(t)}>{t}</small>)}
      <Herkomst rij={j} pad={["kas", veld]} naam={`${naamVan[veld]} ${j.jaar}`} eenheid={`miljoenen ${j.kas?.valuta ?? j.valuta}`} uitkomst={merk ? waarde : undefined} geschat={geschat(merk)}/></>;
  };
  const balans = (naam: string, d: { waarde?: string; posten?: Balanspost[]; reden?: string } | undefined, voor = "") =>
    d?.waarde == null ? open(d?.reden) : <>{voor}{mln(String(Number(d.waarde) / 1e6))}<Posten naam={naam} posten={d.posten}/></>;
  const rijen: [string, (j: Basisjaar) => ReactNode, string?][] = [
    ["Omzet", j => j.omzet == null ? open() : <>{mln(String(Number(j.omzet) / 1e6))}{j.voorbehoud && <small>{j.voorbehoud}</small>}<Herkomst rij={j} pad={["omzet"]} naam={`Omzet ${j.jaar}`} eenheid={`miljoenen ${j.valuta}`}/></>, invoer.start.omzet],
    ["Operationeel resultaat", j => j.resultaat == null ? open() : <>{mln(String(Number(j.resultaat) / 1e6))}<Herkomst rij={j} pad={["resultaat"]} naam={`Operationeel resultaat ${j.jaar}`} eenheid={`miljoenen ${j.valuta}`}/></>],
    ["Operationele marge", j => j.marge == null ? open() : pct(j.marge)],
    ["Investeringen", kas("investeringen")], ["Afschrijvingen", kas("afschrijvingen")], ["Leasebetalingen", kas("leases")],
    ["Kas", j => balans(`Kas ${j.jaar}`, j.weerbaarheid.kas, woord(j.weerbaarheid.kas?.grens)), invoer.start.kas],
    ["Rentelast", j => balans(`Rentelast ${j.jaar}`, j.weerbaarheid.rente, rentegrens(j.weerbaarheid.rente ?? {}))],
    ["Financiële verplichtingen", j => {
      const t = j.weerbaarheid.totaal;
      return !t || t.reden !== undefined ? open(t?.reden) : <>{verplichtingtekst(t, w => mln(String(Number(w) / 1e6)))}{t.aanname && <small>aanname van AIMM</small>}
        <Posten naam={`Financiële verplichtingen ${j.jaar}`} posten={t.zeker}/></>;
    }, invoer.start.schuld],
    ["Resultaat ÷ rente", j => { const d = j.weerbaarheid.dekking; return d && dekkingtekst(d, j.weerbaarheid.per_onderdeel) || open(d?.reden); }],
  ];
  return <Uitklap titel="Van de laatste cijfers naar de start" kort={laatste && `${jarenreeks(jaren.map(j => j.jaar))} en jouw start`}>
    {jaren.length === 0 ? <p>Er zijn geen jaarcijfers opgeslagen.</p> : <div className="table-box"><table className={`table ${styles.jaren}`}>
      <caption>Miljoenen {basis.rekenvaluta}. Links uit de jaarverslagen, met ≈ voor een schatting; rechts jouw start{invoer.start.koersdatum && ` op ${dag(invoer.start.koersdatum)}`}</caption>
      <thead><tr><th scope="col">Post</th>{jaren.map(j => <th key={j.jaar} scope="col" className="num">{j.jaar}</th>)}<th scope="col" className="num">Start<small>aanname</small></th></tr></thead>
      <tbody>{rijen.map(([naam, cel, begin]) => <tr key={naam}><th scope="row">{naam}</th>{jaren.map(j => <td key={j.jaar} className="num">{cel(j)}</td>)}
        <td className="num">{begin === undefined ? "" : start(begin)}</td></tr>)}</tbody>
    </table></div>}
    {basis.balansregels?.map(regel => <p key={regel}>{regel}</p>)}
    {laatste && <p>De publicatie over {laatste.jaar} is geen openingsbalans van de koersdatum. Omzet, kas en schuld bij de start zijn schattingen.{invoer.start.toelichting && <> Jouw toelichting: {invoer.start.toelichting}</>}</p>}
    <p>Koers {basis.koers.waarde ? `${perAandeel(basis.koers.waarde, basis.koersvaluta)} op ${dag(basis.koers.datum!)} (EODHD, opgehaald op ${ophaaldatum(basis.koers.opgehaald_op!, "short")})` : `open. ${basis.koers.reden ?? ""}`}
      {basis.koers.wisselkoers && ` · ${naarVeld(basis.koers.wisselkoers)} ${basis.rekenvaluta} per ${basis.koersvaluta}`}{basis.koers.wisselreden && ` · wisselkoers open: ${basis.koers.wisselreden}`}
      <br/>Gewone aandelen {basis.aandelen.waarde ? `${mln(String(Number(basis.aandelen.waarde) / 1e6))} miljoen (${basis.aandelen.bron}${basis.aandelen.peildatum ? `, per ${dag(basis.aandelen.peildatum)}` : ", zonder peildatum"})` : `open. ${basis.aandelen.reden ?? ""}`}
      {" "}<a href="#prijsbedragen">Bekijk de herkomst van koers en aandelen</a></p>
  </Uitklap>;
}
const naamVan: Record<string, string> = { investeringen: "Investeringen", afschrijvingen: "Afschrijvingen", leases: "Leasebetalingen" };
const open = (reden?: string) => <span className={styles.open}>Open{reden && <small>{reden}</small>}</span>;

const Posten = ({ naam, posten }: { naam: string; posten?: Balanspost[] }) => posten?.length ? <details className={vel.uitklap}>
  <summary>Herkomst<span className="visually-hidden"> van {naam}</span></summary>
  {posten.map(p => <div key={p.begrip}>{posten.length > 1 && <p><strong>{p.naam}</strong> · {miljoenbedrag(p.waarde)} {p.eenheid}</p>}{p.feiten.map((f, i) => <Winstbron key={i} feit={f}/>)}</div>)}</details> : null;

/** `open` geldt alleen bij het begin; daarna beslist de belegger. */
export function Uitklap({ titel, kort, open: begin, children }: { titel: string; kort?: ReactNode; open?: boolean; children: ReactNode }) {
  const [open] = useState(begin);
  return <details className={vel.bedragen} open={open}><summary>{titel}{kort && <span className={styles.kort}> · {kort}</span>}</summary><div className={styles.inhoud}>{children}</div></details>;
}

/** Het hele pad per jaar, de eindfase en de optelling tot de waarde. */
export function Jaarpad({ naam, p, basis, eigen }: { naam: string; p: Paduitkomst; basis: Basis; eigen?: string }) {
  const { jaren, eindfase: e } = p;
  if (!jaren?.length) return null;
  const heeft = (veld: "eenmalig" | "nieuwe_schuld" | "aflossing" | "beloning" | "emissie" | "inkoop" | "werkkapitaal") => jaren.some(j => Number(j[veld]) !== 0);
  type J = typeof jaren[number];
  const rijen: ([string, (j: J) => ReactNode, true?] | false)[] = [
    ["Omzet", j => <>{mln(j.omzet)}<small>{pct(j.groei)} groei</small></>], ["Operationeel resultaat", j => <>{mln(j.resultaat)}<small>{pct(j.marge)} marge</small></>],
    ["− Rente op schuld", j => mln(j.rente)], ["+ Rente op kas", j => mln(j.cashrente)], ["− Belasting", j => mln(j.belasting)], ["Winst na belasting", j => mln(j.winst), true],
    ["− Investeringen", j => mln(j.capex)], ["+ Afschrijvingen", j => mln(j.afschrijvingen)], ["− Aflossing van leases", j => mln(j.leases)],
    heeft("werkkapitaal") && ["− Extra werkkapitaal", j => mln(j.werkkapitaal)], heeft("beloning") && ["+ Beloning in aandelen", j => mln(j.beloning)],
    heeft("nieuwe_schuld") && ["+ Nieuwe schuld", j => mln(j.nieuwe_schuld)], heeft("aflossing") && ["− Aflossing van schuld", j => mln(j.aflossing)],
    ["Samen: herinvestering", j => <>{mln(j.herinvestering)}{j.herinvestering_deel != null && <small>{pct(j.herinvestering_deel, 1)} van de winst</small>}</>],
    heeft("eenmalig") && ["− Eenmalige uitgave", j => mln(j.eenmalig)],
    ["Kasstroom voor aandeelhouders", j => mln(j.kasstroom), true], heeft("emissie") && ["+ Emissie van aandelen", j => mln(j.emissie)], heeft("inkoop") && ["− Inkoop van aandelen", j => mln(j.inkoop)],
    ["Kas vóór uitkering", j => mln(j.kas_voor_uitkering)], ["Uitkering boven de buffer", j => mln(j.uitkering), true], ["Kas aan het eind van het jaar", j => <>{mln(j.kas)}<small>buffer {mln(j.buffer)}</small></>],
    jaren.some(j => j.tussentijds !== null) && ["Laagste kas binnen het jaar", j => j.tussentijds === null ? "niet getoetst" : mln(j.tussentijds)],
    ["Schuld aan het eind van het jaar", j => mln(j.schuld)], ["Aandelen, miljoen", j => mln(j.aandelen)], ["Uitkering per aandeel", j => j.per_aandeel ? punt(j.per_aandeel, 4) : "—"],
    p.waarde !== undefined && ["Contante waarde per aandeel", j => punt(j.contant!, 4), true]];
  const laatste = jaren.at(-1)!;
  const deel = (d?: string | null) => d == null ? "een niet te bepalen deel" : pct(d, 1);
  return <>
    <div className="table-box"><table className={`table ${styles.jaren}`}>
      <caption>{naam}: miljoenen {basis.rekenvaluta}, per aandeel in {basis.rekenvaluta}</caption>
      <thead><tr><th scope="col">Post</th>{jaren.map(j => <th key={j.jaar} scope="col" className="num">Jaar {j.jaar}</th>)}</tr></thead>
      <tbody>{rijen.map(r => r && <tr key={r[0]} data-som={r[2]}><th scope="row">{r[0]}</th>{jaren.map(j => <td key={j.jaar} className="num">{r[1](j)}</td>)}</tr>)}</tbody>
    </table></div>
    {e && <>
      <h4>Eindfase na jaar {laatste.jaar}</h4>
      <ul>
        <li>Duurzame winst <strong>{mln(e.winst)}</strong> = ({mln(laatste.omzet)} omzet × {pct(e.marge)} marge − {mln(e.rente)} rente) − {mln(e.belasting)} belasting.
          {Number(e.winst) !== Number(laatste.winst) && ` De winst in jaar ${laatste.jaar} was ${mln(laatste.winst)}; rente op kas telt in de duurzame winst niet mee.`}</li>
        {e.groei != null && <li>De winst groeit daarna elk jaar {pct(e.groei)}, na {pct(laatste.groei)} omzetgroei in jaar {laatste.jaar}.</li>}
        {e.herinvestering_deel && <li>Daarvoor is {pct(e.herinvestering_deel, 1)} van de winst nodig (groei ÷ {pct(e.rendement!)} rendement op nieuw eigen vermogen). In jaar {laatste.jaar} was dat {deel(laatste.herinvestering_deel)}.</li>}
        {e.uitkering_volgend && <li>In jaar {laatste.jaar + 1}: winst {mln(e.winst_volgend)} − herinvestering {mln(e.herinvestering)} = uitkering {mln(e.uitkering_volgend)}.</li>}
        {e.eindwaarde && eigen && <li>Eindwaarde <strong>{punt(e.eindwaarde, 3)}</strong> miljoen voor alle aandelen = {mln(e.uitkering_volgend)} ÷ ({pct(eigen)} − {pct(e.groei!)}), vóór discontering.</li>}
        {e.dekking && <li><strong>Buffer nog niet vol.</strong> Aan het eind van jaar {laatste.jaar} ontbreekt {mln(e.aanvulling)}. {{
          gedekt: `Dat gaat eerst van de uitkering in jaar ${laatste.jaar + 1} af${e.aanvulling_contant ? ` en verlaagt de eindwaarde met ${mln(e.aanvulling_contant)}` : ""}.`,
          tekort: "De uitkering van het jaar erna dekt dat niet.", open: "Of de uitkering van het jaar erna dat dekt, staat nog niet vast." }[e.dekking]}</li>}
        {p.waarde && <li>Waarde per aandeel <strong>{perAandeel(p.waarde, basis.rekenvaluta)}</strong> = uitkeringen {punt(p.uitkeringen_contant!, 4)} + eindfase {punt(e.contant!, 4)}.
          De eindfase is {pct(e.deel!, 1)} van de waarde. De schuld zit al in de rente en telt niet nog eens mee.</li>}
      </ul></>}
    {!p.waarde && <p><strong>Geen bruikbare waarde.</strong> {[p.reden, p.ontbreekt && `Nog nodig: ${p.ontbreekt.join(", ")}.`, p.fout && `Past niet: ${p.fout.join("; ")}.`].filter(Boolean).join(" ")}</p>}
  </>;
}

export function Jaarpaden({ u, basis }: { u: Uitkomst; basis: Basis }) {
  const { vereist: v, variant } = u;
  const kort = (p: Paduitkomst) => p.waarde ? perAandeel(p.waarde, basis.rekenvaluta) : "open";
  return <>
    {PADNAMEN.filter(([pad]) => u.paden[pad].jaren).map(([pad, naam]) => <Uitklap key={pad} titel={`Jaren en eindfase: ${klein(naam)}`} kort={kort(u.paden[pad])}><Jaarpad naam={naam} p={u.paden[pad]} basis={basis} eigen={u.kapitaal.eigen}/></Uitklap>)}
    {v.pad && <Uitklap titel="Terugrekening bij de vereiste marge" kort={pct(v.marge!)}>
      <p>AIMM zocht tussen {pct(v.van!)} en {pct(v.tot!)} naar één marge die elk jaar en in de eindfase geldt. Onafgerond: {naarVeld(v.marge!.slice(0, 11))}%.
        De waarde komt dan uit op {perAandeel(v.pad.waarde!, basis.rekenvaluta)}{u.koers.waarde && `, tegenover een toetskoers van ${perAandeel(u.koers.waarde, basis.rekenvaluta)}`}.
        Groei, investeringen, financiering, kapitaalkosten, duurzame groei en rendement zijn die van het basispad.</p>
      <Jaarpad naam="Vereiste marge" p={v.pad} basis={basis} eigen={u.kapitaal.eigen}/></Uitklap>}
    {variant?.pad.jaren && <Uitklap titel="Jaren en eindfase: basis met de andere schuld" kort={kort(variant.pad)}><Jaarpad naam="Basis met andere schuld" p={variant.pad} basis={basis} eigen={variant.kapitaal.eigen}/></Uitklap>}
  </>;
}

/** Elke aanname per pad, ook zonder het invoerformulier te openen. */
export function Aannames({ u }: { u: Uitkomst }) {
  return <Uitklap titel="Alle aannames per pad">
    <div className="table-box"><table className={`table ${styles.jaren}`}><thead><tr><th scope="col">Aanname</th>{PADNAMEN.map(([pad, naam]) => <th key={pad} scope="col" className="num">{naam}</th>)}</tr></thead>
      <tbody>{[...KERN, ...OVERIG].map(v => <tr key={v.veld}><th scope="row">{v.naam}<small className="muted">{[v.eenheid === "%" ? "%" : v.eenheid === "koers" ? "per aandeel" : "miljoen", v.uitleg].filter(Boolean).join(", ")}</small></th>
        {PADNAMEN.map(([pad]) => <td key={pad} className="num">{geldt(u, pad, v.veld) || "leeg"}</td>)}</tr>)}</tbody></table></div>
    <p>De uitkering is elk jaareinde de kas boven de buffer; een tekort aan buffer wordt eerst aangevuld. Een {MIN}teken bij een eenmalige uitgave is een ontvangst.</p>
  </Uitklap>;
}
