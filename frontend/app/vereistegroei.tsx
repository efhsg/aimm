import { Bespreek } from "./dialoog/kaarten";
import { grenswoord, type Reeks, type Uitkomstcijfer } from "./cijfer";
import { lijstcijfer, plek, voorbehoudregel, type Cijferregel } from "./cijferregel";
import type { Uit } from "./cijferkenmerk";
import type { Zin } from "./koerscijfers";
import { miljoenbedrag } from "./prijstabel";
import { AlleenTekst, useTekstvorm } from "./tekstvorm";
import { BEURSWAARDE } from "./uitkering";
import { bereik, dag, groot, jarenreeks, klein, miljoenen, ongeveer, ophaaldatum, perAandeel, punt } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** Eén kasbedrag met zijn cijfers, een per rendementseis, of het ene cijfer dat openblijft. */
type Regel = {
  sleutel: "jaar" | "gemiddeld"; naam: string; kas?: Uitkomstcijfer; kasrendement?: Uitkomstcijfer; cijfers?: Uitkomstcijfer[]; open?: Uitkomstcijfer;
  met_ontvangsten?: { begrip: string; ontvangsten: Uitkomstcijfer; cijfers: Uitkomstcijfer[] };
};
type Winst = "groepswinst" | "per_aandeel";
/** De uitkomst van de kaart; `backend/aimm/analyse/groeikaart.py` vult haar. */
export type VereisteGroei = {
  eisen: number[]; /** Heeft een reden als geen enkele regel te berekenen is. */ reeks: Reeks; regels?: Regel[];
  /** Zoals geleverd: ook de waardering gebruikt haar. */
  rente: { valuta: string; waarde?: string; datum?: string; bron?: string; meting?: string; link?: string; opgehaald_op?: string; reden?: string } | null;
  /** `toelichting`, `terugval` en `aanname` gelden voor elke berekende groei. */
  grens?: Uitkomstcijfer; toelichting: Zin[]; aanname: string; terugval?: string; zonder_groei: Uitkomstcijfer;
  invoer: Partial<Record<"slotkoers" | "beurswaarde" | "beurswaarde_koersvaluta" | "wisselkoers" | "rente", Uitkomstcijfer>>;
  /** `jaren`: het eerste en laatste jaar. Ontbreken zij, dan heeft de reeks een reden. */
  eigen: Reeks & { jaren?: [number, number]; buiten?: string; cijfers: Record<Winst, Uitkomstcijfer> };
};

const WINSTEN: Winst[] = ["groepswinst", "per_aandeel"];
const zonderEindpunt = (tekst: string) => tekst.replace(/\.$/, "");
const jarenVan = ({ periode }: Uitkomstcijfer) => periode?.jaren ?? (periode?.jaar == null ? [] : [periode.jaar]);
const bronVan = (c?: Uitkomstcijfer) => c?.herkomst?.bronnen?.[0];
const bronnaam = (c: Uitkomstcijfer) => bronVan(c)?.naam ? ` (${bronVan(c)!.naam})` : "";
/** De uitleg van elke toets die bij een van de cijfers staat, een keer per tekst. */
const toetsuitleg = (regels: Regel[]) => [...new Map(regels.flatMap(r => r.cijfers ?? []).flatMap(({ toets: t }) =>
  t?.uitleg ? [[`${t.woorden}|${t.uitleg}`, { kop: t.woorden, tekst: t.uitleg }] as const] : [])).values()];

/** Een percentage zonder min bij een afgeronde nul. */
const procent = (waarde: string, decimalen = 1) => `${punt(waarde, decimalen).replace(/^\u2212(?=[0,]+$)/, "")}%`;
const celtekst = (c: Uitkomstcijfer, decimalen?: number) => `${grenswoord(c)}${ongeveer(c)}${procent(c.waarde!, decimalen)}`;
/** Eén cel in woorden: het percentage en wat vaststaat tegenover de rente. */
const celzin = (c: Uitkomstcijfer) => [celtekst(c), c.toets?.woorden && klein(c.toets.woorden)].filter(Boolean).join(", ");
const groeitekst = (c: Uitkomstcijfer) => c.waarde != null ? `${ongeveer(c)}${procent(c.waarde)} per ${c.per}` : c.woorden ? groot(c.woorden) : undefined;
/** Waarom de groei openblijft en wat haar begrenst. */
const groeistatus = (c: Uitkomstcijfer) => [...!groeitekst(c) && c.reden ? [c.reden] : [], ...c.voorbehoud ?? []];
const zonderGroei = (c: Uitkomstcijfer) => c.waarde != null ? `${ongeveer(c)}${procent(c.waarde, 0)}` : undefined;

/** Elke regel met een cijfer. Een cijfer is te herkennen aan zijn veld, periode en eis, hoe het ook heet. */
const sleutel = (...delen: (string | number)[]) => ["vereistegroei", ...delen].join("|");
const celregel = (r: Regel, c: Uitkomstcijfer, v: VereisteGroei): Cijferregel => ({
  id: sleutel(r.sleutel, c.eis ?? "open"), naam: `${c.voluit ?? c.begrip}, ${c.basis}`, jaar: bereik(jarenVan(c)), cijfer: c, regels: c.reden ? [c.reden] : [],
  bedrag: c.waarde == null ? undefined : [celtekst(c), c.status, c.toets?.woorden && klein(c.toets.woorden)].filter(Boolean).join(" · "),
  uit: [...r.kas ? [["prijsmaatstaven", r.sleutel === "jaar" ? `Kas na leases en rente ${jarenreeks(jarenVan(c))}` : r.naam.replace(/^op de /, "").replace(/^./, l => l.toUpperCase())] as const] : [], BEURSWAARDE] satisfies Uit,
  uitleg: [...c.toets?.uitleg ? [c.toets.uitleg] : [], ...voorbehoudregel(c.voorbehoud), ...c.waarde == null ? [] : voorAlle(v).flatMap(zin => voorbehoudregel([zin]))] });
const voorAlle = ({ toelichting, invoer, terugval, aanname }: VereisteGroei) =>
  [...toelichting.map(({ kop, tekst }) => `${kop}. ${tekst}`), ...invoer.beurswaarde?.voorbehoud ?? [], ...terugval ? [terugval] : [], ...aanname ? [aanname] : []];
const zonderregel = (c: Uitkomstcijfer): Cijferregel => ({ id: sleutel("zonder_groei"), naam: c.begrip, jaar: String(c.periode?.jaar ?? ""), cijfer: c, bedrag: zonderGroei(c),
  regels: c.reden ? [c.reden] : [], uitleg: voorbehoudregel(c.voorbehoud), uit: [["prijsmaatstaven", "Koers / winst"]] });
const winstregel = (veld: Winst, c: Uitkomstcijfer, [van, tot]: [number, number], buiten?: string): Cijferregel => ({ id: sleutel(veld), naam: c.voluit!, jaar: `${van}–${tot}`, cijfer: c,
  bedrag: groeitekst(c), regels: !groeitekst(c) && c.reden ? [c.reden] : [], uitleg: [...voorbehoudregel(c.voorbehoud), ...buiten ? voorbehoudregel([buiten]) : []],
  uit: c.herkomst?.invoer?.map(({ pad, naam, jaar }) => [pad[0], naam, jaar] as unknown as Uit[number]) });
/** Geen van de regels is te berekenen: dan staat er één open cijfer. */
const openregel = (id: string, { begrip, voluit, reden }: Reeks, kort?: boolean): Cijferregel =>
  ({ id: sleutel(id), naam: kort ? begrip : voluit ?? begrip, cijfer: {}, regels: reden ? [reden] : [] });

/** De cijfers van de kaart in woorden, voor het gesprek. */
export const vereistegroeicijfers = (v: VereisteGroei) => [
  ...v.regels ? v.regels.flatMap(r => (r.cijfers ?? [r.open!]).map(c => celregel(r, c, v))) : [openregel("open", v.reeks, true)],
  ...v.eigen.jaren ? WINSTEN.map(veld => winstregel(veld, v.eigen.cijfers[veld], v.eigen.jaren!, v.eigen.buiten)) : [openregel("eigen", v.eigen)],
  zonderregel(v.zonder_groei),
].map(r => lijstcijfer("vereistegroei", r));

/** De uitkomst in woorden bij een kaart in een gesprek: per kasbedrag alle vier de eisen, zonder voorkeur. */
export function vereistecijfers(v?: VereisteGroei): [naam: string, tekst?: string][] {
  if (!v) return [];
  const naam = klein(v.reeks.begrip);
  return [
    ...v.regels?.map((r): [string, string?] => [`${naam} ${r.naam}`,
      r.cijfers && [r.cijfers.map(c => `${celzin(c)} bij een eis van ${c.eis}%`).join("; "), ...r.cijfers[0]?.voorbehoud ?? []].join(", ")]) ?? [[naam] as [string]],
    ...WINSTEN.map((veld): [string, string?] => [`${klein(v.eigen.begrip)} van de ${klein(v.eigen.cijfers[veld].begrip)} ${v.eigen.jaren?.join("–") ?? ""}`, groeitekst(v.eigen.cijfers[veld])]),
  ];
}

/** Hoeveel de kas blijvend moet groeien om de koers te verklaren, naast de groei die het bedrijf liet zien. Zonder oordeel. */
export function VereisteGroeikaart({ v }: { v: VereisteGroei }) {
  const { reeks, regels = [], grens, zonder_groei: z, invoer: { slotkoers, rente, beurswaarde } } = v;
  const alsTekst = useTekstvorm();
  const krimp = regels.some(r => r.cijfers?.some(c => procent(c.waarde!).startsWith("\u2212")));
  const deel = zonderGroei(z);
  const kasjaren = regels.flatMap(r => jarenVan((r.cijfers?.[0] ?? r.open)!));
  return <div className="card" id="vereistegroei">
    <div className="card-h"><h2>Welke groei vraagt de koers?</h2><Bespreek kaart="vereistegroei"/></div>
    <div className="card-b">
      <div className={styles.vereist}>
        <div>
          {!v.regels ? <><p className={styles.ontbreekt} {...plek(openregel("open", reeks))}>Vereiste groei ontbreekt</p><p>{reeks.reden}</p></>
            : alsTekst ? <><p>{reeks.voluit}:</p><ul>{regels.map(r => <li key={r.sleutel}>{r.naam}: {r.cijfers
              ? r.cijfers.map(c => `${c.eis}%: ${celzin(c)}`).join("; ") : `open (${zonderEindpunt(r.open!.reden ?? "")})`}
              {voorbehoudVan(r).map(t => <div key={t}>{t}</div>)}</li>)}</ul></>
              : <Tabel v={v}/>}
          {krimp && <p>Een negatief percentage betekent dat de kas mag krimpen.</p>}
          {[...toetsuitleg(regels), ...v.toelichting].map(({ kop, tekst }) => <p key={kop + tekst}><strong>{kop}.</strong> {tekst}</p>)}
          {grens && <p>{grens.begrip}: <strong>{punt(grens.waarde!, 2)}%</strong>, {grens.voluit} op {dag(grens.peildatum!)}. AIMM vergelijkt vóór afronding.</p>}
        </div>
        <EigenGroei eigen={v.eigen}/>
      </div>
      <p {...plek(zonderregel(z))}>
        <strong>Rekenvoorbeeld bij {z.eis}%.</strong> {deel ? <>Zonder groei verklaart de winst over {z.periode?.jaar} {deel} van de koers.</>
          : <>Het deel van de koers zonder groei blijft open. {z.reden}</>}
        {z.voorbehoud?.map(zin => ` ${zin}`)}</p>
      <p><strong>Aanname.</strong> {v.aanname}</p>
      {beurswaarde?.voorbehoud && <AlleenTekst><p>{beurswaarde.voorbehoud.join(" ")}.</p></AlleenTekst>}
      <p className="muted">{[slotkoers && `Koers van ${dag(slotkoers.peildatum!)}${bronnaam(slotkoers)}`,
        kasjaren.length > 0 && `kas uit de jaarcijfers over ${bereik(kasjaren)}`,
        rente && `rente van ${dag(rente.peildatum!)}${bronnaam(rente)}`].filter(Boolean).join(" · ")}
        {v.terugval && <><br/>{v.terugval}</>}</p>
    </div>
    {regels.length > 0 && <Bedragen v={v} regels={regels}/>}
  </div>;
}

/** Wat voor elk cijfer van deze regel geldt. */
const voorbehoudVan = (r: Regel) => (r.cijfers?.[0] ?? r.open)?.voorbehoud ?? [];

function Tabel({ v }: { v: VereisteGroei }) {
  const { reeks, regels = [], eisen } = v;
  return <div className={`table-box ${styles.vereistetabel}`}><table className="table">
    <thead><tr><th scope="col">{reeks.voluit}</th>{eisen.map(e => <th key={e} scope="col">{e}%</th>)}</tr></thead>
    <tbody>{regels.map(r => {
      // Geldt voor elk percentage hetzelfde, dan staat het er één keer.
      const toets = r.cijfers?.[0]?.toets?.woorden;
      const overal = toets && r.cijfers!.every(c => c.toets?.woorden === toets) ? toets : undefined;
      return <tr key={r.sleutel}>
      <th scope="row">{r.naam}{voorbehoudVan(r).map(t => <small key={t} className="muted">{t}</small>)}
        {overal && <small><strong>Bij elk percentage:</strong> {klein(overal)}</small>}</th>
      {r.cijfers ? r.cijfers.map(c => <td key={c.eis} {...plek(celregel(r, c, v))}>
        <strong>{celtekst(c)}</strong>{c.toets?.woorden && !overal && <small>{c.toets.woorden}</small>}</td>)
        : <td colSpan={eisen.length} {...plek(celregel(r, r.open!, v))}><strong>Open</strong><small>{r.open!.reden}</small></td>}
    </tr>;
    })}</tbody>
  </table></div>;
}

function EigenGroei({ eigen: e }: { eigen: VereisteGroei["eigen"] }) {
  return <section className={styles.eigengroei}>
    <h3>De {klein(e.begrip)}{e.jaren && ` ${e.jaren.join("–")}`}</h3>
    {!e.jaren ? <p {...plek(openregel("eigen", e))}><strong>Open.</strong> {e.reden}</p> : <ul>{WINSTEN.map(veld => {
      const c = e.cijfers[veld];
      return <li key={veld} {...plek(winstregel(veld, c, e.jaren!))}>
        <span>{c.begrip}</span> <strong>{groeitekst(c) ?? "open"}</strong>{groeistatus(c).map(t => <small key={t} className="muted">{t}</small>)}</li>;
    })}</ul>}
    {e.buiten && <p className="muted">{e.buiten}</p>}
  </section>;
}

/** De invoer en de uitkomst met twee decimalen, om na te rekenen. */
function Bedragen({ v, regels }: { v: VereisteGroei; regels: Regel[] }) {
  const { reeks, eigen, invoer: { slotkoers, beurswaarde, beurswaarde_koersvaluta: inKoers, wisselkoers, rente } } = v;
  const bedrag = (c: Uitkomstcijfer) => `${grenswoord(c)}${ongeveer(c)}${miljoenbedrag(c.waarde!)} ${c.eenheid}`;
  const { regels: [link] = [], opgehaald_op: opgehaald } = bronVan(rente) ?? {};
  return <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van de vereiste groei</span></summary>
    <div className="card-b">
      <p>Vereiste groei = {reeks.formule}, met onafgeronde bedragen. Kasrendement = {regels.find(r => r.kasrendement)?.kasrendement!.herkomst?.formule}.</p>
      <ul>
        {beurswaarde && <li>{beurswaarde.begrip} · {bedrag(beurswaarde)}{wisselkoers && inKoers && ` = ${bedrag(inKoers)} × ${miljoenen.format(Number(wisselkoers.waarde))} ${wisselkoers.eenheid}`}
          {" "}· slotkoers {perAandeel(slotkoers!.waarde!, slotkoers!.eenheid!, 8)} op {dag(slotkoers!.peildatum!)}</li>}
        {regels.map(({ sleutel: naam, kas, kasrendement: k }) => kas && <li key={naam}>{kas.begrip} · {bedrag(kas)}
          {k && ` · ${klein(k.begrip)} ${ongeveer(k)}${punt(k.waarde!, 2)}%${k.voorbehoud ? ` (${k.voorbehoud.join("; ")})` : ""}`}</li>)}
        {rente && <li>{rente.begrip} · {punt(rente.waarde!, 2)}% op {dag(rente.peildatum!)}{typeof link === "object" && <> · {link.tekst} · <a href={link.link} target="_blank" rel="noopener noreferrer">{link.linktekst}</a></>}{opgehaald && `, opgehaald op ${ophaaldatum(opgehaald, "short")}`}</li>}
      </ul>
      {regels.some(r => r.cijfers) && <div className={`table-box ${styles.vereistetabel}`}><table className="table">
        <caption>Vereiste groei met twee decimalen</caption>
        <thead><tr><th scope="col">Rendementseis</th>{v.eisen.map(e => <th key={e} scope="col">{e}%</th>)}</tr></thead>
        <tbody>{regels.flatMap(({ sleutel: naam, naam: rijnaam, cijfers, met_ontvangsten: ruim }) => cijfers ? [
          <tr key={naam}><th scope="row">{rijnaam}</th>{cijfers.map(c => <td key={c.eis}>{celtekst(c, 2)}</td>)}</tr>,
          ruim && <tr key={`${naam} ruim`}><th scope="row">{rijnaam}, {ruim.begrip}{jarenVan(cijfers[0]!).length > 1 &&
            <small className="muted">{miljoenbedrag(ruim.ontvangsten.waarde!)} {ruim.ontvangsten.eenheid} per {ruim.ontvangsten.per}</small>}</th>
            {ruim.cijfers.map(c => <td key={c.eis}>{celtekst(c, 2)}</td>)}</tr>] : [])}</tbody>
      </table></div>}
      <p>{eigen.voluit} = {eigen.formule}. <a href="#prijsbedragen">Bekijk de herkomst van koers, kas en beurswaarde</a></p>
    </div>
  </details>;
}
