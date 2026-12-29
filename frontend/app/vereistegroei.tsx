import { Bespreek } from "./dialoog/kaarten";
import { cijfer, type Uit } from "./cijferkenmerk";
import { miljoenbedrag } from "./prijstabel";
import type { Prijsanalyse } from "./prijs";
import { useTekstvorm } from "./tekstvorm";
import { BEURSWAARDE } from "./uitkering";
import { ONZEKER, reeksnamen } from "./verdienkracht/groei";
import { afleiding, circa, geschat, ontbrekendeBetalingen, ontvangsten, rendementteken, voorbehoud } from "./verdienkracht/kasmaat";
import type { Kasmaat, Lengte, Uitkomst } from "./verdienkracht/model";
import { kasnamen } from "./verdienkracht/namen";
import { bereik, dag, groot, jarenreeks, klein, lengtetekst, miljoenen, opsomming, ophaaldatum, perAandeel, perTekst, punt } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

/** `toets`: wat vaststaat tegenover de rente. Zonder toets is er geen overschrijding, of geen rente om mee te vergelijken. */
type Cel = { eis: number; waarde: string; met_ontvangsten?: string; toets?: "meer" | "onzeker" | "niet_uitgesloten" };
type Regel = { jaren?: number[]; reden?: string; grens?: "minstens" | "hoogstens"; ontvangsten_per_jaar?: string; cellen?: Cel[] };
type Punt = { bedrag?: string; valuta?: string; basis?: string; status?: string; basis_onzeker?: string[] };
type Winstgroei = { per_jaar?: string; woorden?: string; reden?: string; geschat?: boolean; lengte?: Lengte; begin: Punt; eind: Punt };
export type VereisteGroei = {
  eisen: number[]; reden?: string; beurswaarde?: string; regels?: Record<"jaar" | "gemiddeld", Regel>;
  rente: { valuta: string; waarde?: string; datum?: string; bron?: string; meting?: string; link?: string; opgehaald_op?: string; reden?: string } | null;
  zonder_groei: { eis: number; jaar?: number; waarde?: string; datum?: string; reden?: string };
  eigen: { reden?: string; van?: number; tot?: number; buiten?: number[]; groepswinst?: Winstgroei; per_aandeel?: Winstgroei };
};
type Kas = Prijsanalyse["kasrendement"];

const TOETS = { meer: "Meer dan de rente", onzeker: "Overschrijding onzeker", niet_uitgesloten: "Overschrijding van de rente niet uitgesloten" };
const winstnamen = (analyse?: Uitkomst["analyse"]) => reeksnamen(analyse).flatMap(([veld, naam]) => veld === "groepswinst" || veld === "per_aandeel" ? [[veld, naam] as const] : []);
const EIS = "Vereiste groei per jaar bij een rendementseis van";
const zonderEindpunt = (tekst: string) => tekst.replace(/\.$/, "");

/** Een percentage zonder min bij een afgeronde nul. */
const procent = (waarde: string, decimalen = 1) => `${punt(waarde, decimalen).replace(/^\u2212(?=[0,]+$)/, "")}%`;

type Rij = { sleutel: "jaar" | "gemiddeld"; naam: string; kas: string; jaren?: number[]; bedrag?: string; rendement?: string; maat?: Kasmaat; regel: Regel; regels: string[]; uit: Uit };

/** Beide kasbedragen met hun uitkomst en elk voorbehoud van de tegel Kasrendement dat voor dat bedrag geldt. */
function rijen({ regels }: VereisteGroei, k: Kas, namen: Record<string, string>): Rij[] {
  if (!regels) return [];
  const g = k.gemiddeld;
  const bij = (maat: Kasmaat | undefined, jaren: number[], reden?: string) => [
    geschat(maat?.markeringen) && "≈: de kas is geschat", afleiding(maat?.markeringen), ontbrekendeBetalingen(maat, jaren.length),
    ...voorbehoud(maat && { ...maat, voor: [], ontvangsten: undefined }, k.valuta),
    Number(maat?.ontvangsten ?? 0) > 0 && `${ontvangsten(maat!, k.valuta)} aan ${klein(namen.overige_ontvangsten!)} over ${bereik(jaren)}`,
    maat?.grens && (reden ? klein(zonderEindpunt(reden)) : `van de kas staat ${jaren.length > 1 ? "in een of meer jaren " : ""}alleen een bovengrens vast`),
  ].filter((t): t is string => !!t);
  const jaren = g?.jaren ?? [];
  return [
    { sleutel: "jaar", naam: `op de kas over ${k.jaar}`, kas: `Kas over ${k.jaar}`, jaren: [k.jaar!], bedrag: k.bedrag, rendement: k.waarde, maat: k.kasmaat, regel: regels.jaar,
      regels: bij(k.kasmaat, [k.jaar!], k.grens_reden), uit: [["prijsmaatstaven", `${namen.vrij} ${k.jaar}`], BEURSWAARDE] },
    { sleutel: "gemiddeld", naam: `op de gemiddelde kas${jaren.length ? ` ${jarenreeks(jaren)}` : ""}`, kas: `Gemiddelde kas${jaren.length ? ` ${jarenreeks(jaren)}` : ""}`, jaren,
      bedrag: g?.bedrag, rendement: g?.waarde, maat: g?.kasmaat, regel: regels.gemiddeld,
      regels: [...bij(g?.kasmaat, jaren), ...jaren.length ? perTekst(Object.entries(g?.uitgesloten ?? {})).map(([welke, reden]) => `${welke} telt niet mee: ${klein(zonderEindpunt(reden))}`) : []],
      uit: [["prijsmaatstaven", `Gemiddelde kas ${jarenreeks(jaren)}`], BEURSWAARDE] },
  ];
}

const celtekst = (rij: Rij, waarde: string, decimalen?: number) =>
  `${rij.regel.grens ? `${rij.regel.grens} ` : ""}${circa(rij.maat?.markeringen)}${procent(waarde, decimalen)}`;
/** Eén cel in woorden: het percentage en wat vaststaat tegenover de rente. */
const celzin = (rij: Rij, c: Cel) => [celtekst(rij, c.waarde), c.toets && klein(TOETS[c.toets])].filter(Boolean).join(", ");

const groeitekst = (g: Winstgroei) => g.per_jaar != null ? `${g.geschat ? "≈ " : ""}${procent(g.per_jaar)} per jaar` : g.woorden ? groot(g.woorden) : undefined;
/** Wat de eigen groei begrenst, zoals op Verdienkracht. */
const groeistatus = (g: Winstgroei, van: number, tot: number) => [
  !groeitekst(g) && g.reden, g.geschat && "≈: de afronding in het verslag kan deze uitkomst merkbaar veranderen",
  g.lengte && `beperkt vergelijkbaar: ${klein(lengtetekst(van, tot, g.lengte))}`,
  [g.begin, g.eind].some(p => p.status === "afgeleid") && "afgeleid uit meerdere posten",
  g.eind.basis === "Voortgezette activiteiten" && klein(g.eind.basis),
  [g.begin, g.eind].some(p => p.basis_onzeker) && ONZEKER].filter((t): t is string => !!t);

/** De uitkomst in woorden bij een kaart in een gesprek: per kasbedrag alle vier de eisen, zonder voorkeur. */
export function vereistecijfers(a: Prijsanalyse, analyse?: Uitkomst["analyse"]): [naam: string, tekst?: string][] {
  const v = a.vereiste_groei;
  if (!v) return [];
  return [
    ...v.regels ? rijen(v, a.kasrendement, kasnamen(analyse)).map((r): [string, string?] => [`vereiste groei per jaar ${r.naam}`,
      r.regel.cellen && [r.regel.cellen.map(c => `${celzin(r, c)} bij een eis van ${c.eis}%`).join("; "), ...r.regels].join(", ")])
      : [["vereiste groei per jaar"] as [string]],
    ...winstnamen(analyse).map(([veld, naam]): [string, string?] => [`eigen groei van de ${klein(naam)} ${v.eigen.van ? `${v.eigen.van}–${v.eigen.tot}` : ""}`,
      v.eigen[veld] && groeitekst(v.eigen[veld])]),
  ];
}

/** Hoeveel de kas blijvend moet groeien om de koers te verklaren, naast de groei die het bedrijf liet zien. Zonder oordeel. */
export function VereisteGroeikaart({ a, analyse, v }: { a: Prijsanalyse; analyse?: Uitkomst["analyse"]; v: VereisteGroei }) {
  const { kasrendement: k, koers } = a;
  const { rente, zonder_groei: z } = v;
  const alsTekst = useTekstvorm();
  const namen = kasnamen(analyse);
  const lijst = rijen(v, k, namen);
  const cellen = lijst.flatMap(r => r.regel.cellen ?? []);
  const krimp = lijst.some(r => r.regel.cellen?.some(c => procent(c.waarde).startsWith("\u2212")));
  const heeft = (toets: Cel["toets"]) => cellen.some(c => c.toets === toets);
  return <div className="card" id="vereistegroei">
    <div className="card-h"><h2>Welke groei vraagt de koers?</h2><Bespreek kaart="vereistegroei"/></div>
    <div className="card-b">
      <div className={styles.vereist}>
        <div>
          {v.reden !== undefined ? <><p className={styles.ontbreekt}>Vereiste groei ontbreekt</p><p>{v.reden}</p></>
            : alsTekst ? <><p>{EIS}:</p><ul>{lijst.map(r => <li key={r.sleutel}>{r.naam}: {r.regel.cellen
              ? r.regel.cellen.map(c => `${c.eis}%: ${celzin(r, c)}`).join("; ") : `open (${zonderEindpunt(r.regel.reden!)})`}
              {r.regels.map(t => <div key={t}>{t}</div>)}</li>)}</ul></>
              : <Tabel v={v} lijst={lijst}/>}
          {krimp && <p>Een negatief percentage betekent dat de kas mag krimpen.</p>}
          {heeft("meer") && <p><strong>Meer dan de rente.</strong> Hier vraagt de koers meer dan blijvende groei kan leveren. Deze eenvoudige berekening volstaat dan niet.</p>}
          {heeft("onzeker") && <p><strong>Overschrijding onzeker.</strong> Tellen de mogelijke extra ontvangsten bij de kas, dan kan de vereiste groei op of onder de rente liggen.</p>}
          {cellen.length > 0 && rente && (rente.waarde
            ? <p>De grens voor blijvende groei: <strong>{punt(rente.waarde, 2)}%</strong>, de rente op tienjaars staatsleningen in {rente.valuta} op {dag(rente.datum!)}. AIMM vergelijkt vóór afronding.</p>
            : <p><strong>Niet getoetst.</strong> AIMM kon niet toetsen of deze groei blijvend kan zijn. {rente.reden}</p>)}
        </div>
        <EigenGroei eigen={v.eigen} namen={winstnamen(analyse)}/>
      </div>
      <p {...cijfer(`Deel van de koers zonder groei bij een eis van ${z.eis}%`, z.jaar, { tekst: z.waarde ? `≈ ${procent(z.waarde, 0)} · berekend` : "open", geschat: !!z.waarde, uit: [["prijsmaatstaven", "Koers / winst"]] })}>
        <strong>Rekenvoorbeeld bij {z.eis}%.</strong> {z.waarde ? <>Zonder groei verklaart de winst over {z.jaar} ≈ {procent(z.waarde, 0)} van de koers.</>
          : <>Het deel van de koers zonder groei blijft open. {z.reden}</>}
        {z.waarde && a.winst.voortgezet && " Dit is de winst uit voortgezette activiteiten."}</p>
      <p><strong>Aanname.</strong> De groei houdt voor altijd aan en de uitkering volgt de kas. Kortere, snellere groei vraagt een hoger percentage.</p>
      <p className="muted">{[koers.datum && `Koers van ${dag((k.beurswaarde ? k.datum : z.datum) ?? koers.datum)} (EODHD)`,
        v.regels && k.jaar && `kas uit de jaarcijfers over ${bereik([k.jaar, ...k.gemiddeld?.jaren ?? []])}`,
        v.regels && rente?.waarde && `rente van ${dag(rente.datum!)} (${rente.bron})`].filter(Boolean).join(" · ")}
        {k.terugval && <><br/>Berekend op {dag(k.datum!)}; voor {dag(koers.datum!)} ontbreekt nog de wisselkoers.</>}</p>
    </div>
    {lijst.length > 0 && <Bedragen v={v} k={k} lijst={lijst} namen={namen}/>}
  </div>;
}

function Tabel({ v, lijst }: { v: VereisteGroei; lijst: Rij[] }) {
  return <div className={`table-box ${styles.vereistetabel}`}><table className="table">
    <thead><tr><th scope="col">{EIS}</th>{v.eisen.map(e => <th key={e} scope="col">{e}%</th>)}</tr></thead>
    <tbody>{lijst.map(r => {
      // Geldt voor elk percentage hetzelfde, dan staat het er één keer.
      const overal = r.regel.cellen?.every(c => c.toets === r.regel.cellen![0]!.toets) && r.regel.cellen[0]!.toets;
      return <tr key={r.sleutel}>
      <th scope="row">{r.naam}{r.regels.map(t => <small key={t} className="muted">{t}</small>)}
        {overal && <small><strong>Bij elk percentage:</strong> {klein(TOETS[overal])}</small>}</th>
      {r.regel.cellen ? r.regel.cellen.map(c => <td key={c.eis} {...cijfer(`Vereiste groei per jaar bij een eis van ${c.eis}%, ${r.naam.replace(/ \d.*$/, "")}`, bereik(r.jaren), {
        tekst: [celtekst(r, c.waarde), "berekend", c.toets && klein(TOETS[c.toets])].filter(Boolean).join(" · "), uit: r.uit, geschat: geschat(r.maat?.markeringen), voorbehoud: r.regels.join("; ") })}>
        <strong>{celtekst(r, c.waarde)}</strong>{c.toets && !overal && <small>{TOETS[c.toets]}</small>}</td>)
        : <td colSpan={v.eisen.length}><strong>Open</strong><small>{r.regel.reden}</small></td>}
    </tr>;
    })}</tbody>
  </table></div>;
}

function EigenGroei({ eigen: e, namen }: { eigen: VereisteGroei["eigen"]; namen: ReturnType<typeof winstnamen> }) {
  const { van, tot } = e;
  return <section className={styles.eigengroei}>
    <h3>De eigen groei{van && ` ${van}–${tot}`}</h3>
    {van == null || tot == null ? <p><strong>Open.</strong> {e.reden}</p> : <ul>{namen.map(([veld, naam]) => {
      const g = e[veld]!;
      const status = groeistatus(g, van, tot);
      return <li key={veld} {...cijfer(`Eigen groei per jaar van de ${klein(naam)}`, `${van}–${tot}`, { uit: [["groei", naam, van], ["groei", naam, tot]],
        tekst: [groeitekst(g) ?? "open", g.per_jaar != null && "berekend"].filter(Boolean).join(" · "), geschat: g.geschat, voorbehoud: status.join("; ") })}>
        <span>{naam}</span> <strong>{groeitekst(g) ?? "open"}</strong>{status.map(t => <small key={t} className="muted">{t}</small>)}</li>;
    })}</ul>}
    {!!e.buiten?.length && <p className="muted">{opsomming.format(e.buiten.map(String))} ontbreekt in de jaarcijfers.</p>}
  </section>;
}

/** De invoer en de uitkomst met twee decimalen, om na te rekenen. */
function Bedragen({ v, k, lijst, namen }: { namen: Record<string, string>; v: VereisteGroei; k: Kas; lijst: Rij[] }) {
  const { rente } = v;
  const rijnaam = (r: Rij) => <th scope="row">{r.naam}</th>;
  return <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van de vereiste groei</span></summary>
    <div className="card-b">
      <p>Vereiste groei = (rendementseis − kasrendement) ÷ (1 + kasrendement), met onafgeronde bedragen. Kasrendement = {klein(namen.vrij ?? "")} ÷ beurswaarde.</p>
      <ul>
        <li>Beurswaarde · {miljoenbedrag(v.beurswaarde!)} {k.valuta}{k.wisselkoers && ` = ${miljoenbedrag(k.beurswaarde!)} ${k.koersvaluta} × ${miljoenen.format(Number(k.wisselkoers))} ${k.valuta} per ${k.koersvaluta}`}
          {" "}· slotkoers {perAandeel(k.koers!, k.koersvaluta!, 8)} op {dag(k.datum!)}</li>
        {lijst.map(r => r.bedrag && <li key={r.sleutel}>{r.kas} · {r.maat?.grens ? `${r.maat.grens} ` : ""}{circa(r.maat?.markeringen)}{miljoenbedrag(r.bedrag)} {k.valuta}
          {r.rendement != null && ` · kasrendement ${rendementteken(k.geschat, r.maat)}${punt(r.rendement, 2)}%${k.geschat ? ` (${k.geschat})` : ""}`}</li>)}
        {rente?.waarde && <li>Rente · {punt(rente.waarde, 2)}% op {dag(rente.datum!)} · {rente.meting}, tien jaar · <a href={rente.link} target="_blank" rel="noopener noreferrer">{rente.bron}</a>,
          opgehaald op {ophaaldatum(rente.opgehaald_op!, "short")}</li>}
      </ul>
      {lijst.some(r => r.regel.cellen) && <div className={`table-box ${styles.vereistetabel}`}><table className="table">
        <caption>Vereiste groei met twee decimalen</caption>
        <thead><tr><th scope="col">Rendementseis</th>{v.eisen.map(e => <th key={e} scope="col">{e}%</th>)}</tr></thead>
        <tbody>{lijst.flatMap(r => r.regel.cellen ? [
          <tr key={r.sleutel}>{rijnaam(r)}{r.regel.cellen.map(c => <td key={c.eis}>{celtekst(r, c.waarde, 2)}</td>)}</tr>,
          r.regel.cellen.some(c => c.met_ontvangsten) && <tr key={`${r.sleutel} ruim`}><th scope="row">{r.naam}, met de {klein(namen.overige_ontvangsten!)}{r.jaren!.length > 1 &&
            <small className="muted">{miljoenbedrag(r.regel.ontvangsten_per_jaar!)} {k.valuta} per jaar</small>}</th>
            {r.regel.cellen.map(c => <td key={c.eis}>{c.met_ontvangsten && celtekst(r, c.met_ontvangsten, 2)}</td>)}</tr>] : [])}</tbody>
      </table></div>}
      <p>Eigen groei per jaar = (winst in het laatste jaar ÷ winst in het eerste jaar) tot de macht (1 ÷ aantal jaren ertussen) − 1. <a href="#prijsbedragen">Bekijk de herkomst van koers, kas en beurswaarde</a></p>
    </div>
  </details>;
}
