import type { Jaar, Kaskaart, Uitkomst } from "./model";
import { MIN, bedragNotatie, bereik, groot, jarenreeks, klein, miljoen, ongeveer, opsomming, perTekst, punt } from "./notatie";
import { useBreedte } from "./grafieken";
import { Openredenen, Opbouwzinnen, Herkomst, Status, herkomstVan, toelichting, vind } from "./herkomst";
import { Sluiting, bedragsom, procentsom, type Optelsom } from "./optelsom";
import { AlleenScherm, useTekstvorm } from "../tekstvorm";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { grenswoord, inMiljoenen, metStatus, samenstelling, uitReeks, type Uitkomstcijfer } from "../cijfer";
import { voorbehoudregel } from "../cijferregel";
import { plaats, type Uit } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import styles from "../verdienkracht.module.css";

const CONCLUSIE = "conclusie";
const open = (c?: Uitkomstcijfer) => c?.waarde == null;
/** Of het bedrag een schatting is en hoe het is vastgesteld, als dat iets anders is dan zijn bronposten zeggen. */
const bijschrift = (c: Uitkomstcijfer, rij: Jaar) =>
  [c.status !== vind(rij, c.herkomst?.pad ?? [""])?.status && c.status, c.geschat].filter(Boolean).join(" · ") || undefined;

/** Per boekjaar de cijfers van de kaart, compleet met hun naam. */
function kasjaren({ jaren }: Uitkomst["analyse"], { reeksen, jaren: per }: Kaskaart) {
  return jaren.flatMap(rij => per[rij.jaar] ? [{ jaar: rij.jaar, rij, conclusie: per[rij.jaar]![CONCLUSIE] as Uitkomstcijfer | undefined,
    cijfers: Object.fromEntries(Object.entries(reeksen).map(([veld, reeks]) => [veld, uitReeks(reeks, per[rij.jaar]![veld]!)])) as Record<string, Uitkomstcijfer> }] : []);
}
type Kasjaar = ReturnType<typeof kasjaren>[number];

/** Een bedrag voluit; alle bedragen van de kaart hebben evenveel decimalen. */
const notatie = (reeks: Kasjaar[], { totalen = {} }: Kaskaart) =>
  bedragNotatie([...reeks.flatMap(({ cijfers }) => Object.values(cijfers)), ...Object.values(totalen)].map(c => c.waarde));

/** Een cijfer is te herkennen aan zijn veld en periode, hoe het ook heet. */
const sleutel = (veld: string, jaar: number | "periode") => `kas|${veld}|${jaar}`;
const PERIODE = "periode";
/** Een veld over de periode, waar de herkomst haar aanwijst. */
const [TOTAAL, DEEL] = ["totaal", "deel"];
/** De cijfers waaruit een cijfer volgens zijn herkomst volgt. */
const uitInvoer = (c: Uitkomstcijfer, jaar: number | "periode"): Uit | undefined => c.herkomst?.invoer?.map(({ pad }) =>
  ["kas", pad[0] === "totalen" ? `${TOTAAL}.${pad.at(-1)}` : pad.at(-1)!, jaar] as const);

/** Wat naast een cijfer staat en niet in zijn waarde telt: elk bedrag onder zijn eigen naam. */
const buitentekst = (c: Uitkomstcijfer, cijfers: Record<string, Uitkomstcijfer> = {}) => (c.buiten ?? []).flatMap(veld => cijfers[veld] ?? []);
const kortbedrag = (c: Uitkomstcijfer) => `${miljoen(c.waarde)} miljoen ${c.eenheid}`;
/** Waarom een conclusie openblijft, met het bedrag dat buiten de som blijft. */
export function openreden(c: Uitkomstcijfer, cijfers?: Record<string, Uitkomstcijfer>) {
  const bedragen = buitentekst(c, cijfers).map(kortbedrag);
  return `${c.reden ?? ""}${bedragen.length ? ` (${opsomming.format(bedragen)})` : ""}`;
}
/** De uitkomst in woorden. Zonder woorden is de conclusie open. */
const oordeel = (c: Uitkomstcijfer) => c.woorden ?? `${c.begrip} open`;
const percentage = (c: Uitkomstcijfer, decimalen: number) => `${grenswoord(c)}${ongeveer(c)}${punt(c.waarde!, decimalen)}%`;
/** Of een deel bij de operationele kasstroom is opgeteld in plaats van ervan afgegaan. */
const isOpgeteld = (veld: string, totalen: Kaskaart["totalen"]) => veld === "saldo_rente" && Number(totalen?.[veld]?.waarde ?? 0) > 0;
/** Een deel van de operationele kasstroom, met waarom een post niet of niet in elk jaar meetelt. */
function deeltekst(veld: string, c: Uitkomstcijfer, totalen: Kaskaart["totalen"]) {
  const kort = c.kort ?? [];
  if (open(c)) return c.woorden ?? (kort.join(", ") || "ontbreekt");
  // Wat erbij is opgeteld, zegt dat als eerste.
  const delen = isOpgeteld(veld, totalen) ? [`+${percentage(c, 0)} ${kort[0] ?? ""}`.trimEnd(), ...kort.slice(1)] : [percentage(c, 0), ...kort];
  return `${delen[0]}${delen.length > 1 ? ` (${delen.slice(1).join(", ")})` : ""}`;
}

/** De cijfers van de kaart in woorden, voor het gesprek: over de periode en per boekjaar, rechtstreeks uit de uitkomst. */
export function kascijfers(analyse: Uitkomst["analyse"], periode: number): Lijstcijfer[] {
  const p = analyse.kaskaart?.perioden[periode];
  if (!p) return [];
  const reeks = kasjaren(analyse, p), bedrag = notatie(reeks, p);
  const maak = (veld: string, jaar: number | "periode", c: Uitkomstcijfer, tekst: string | undefined, uitleg: string[] = [], bron?: Jaar): Lijstcijfer => {
    const herkomst = herkomstVan(c, bron), naam = `${c.begrip} ${jaar}`;
    return { id: sleutel(veld, jaar), kaart: KAARTEN.kas[1], begrip: c.begrip, geschat: !!c.geschat, jaar: jaar === PERIODE ? jarenreeks(c.periode.jaren ?? []) : String(jaar),
      tekst: tekst == null ? "open" : metStatus(tekst, c), uit: uitInvoer(c, jaar), vooraan: tekst == null && c.reden ? [`Open · ${c.reden}`] : [],
      toelichting: [...new Set([...bron && herkomst ? toelichting(bron, herkomst, naam, `miljoenen ${c.eenheid ?? bron.valuta ?? ""}`)
        : [...herkomst?.formule ? [`Berekening · ${herkomst.formule}`] : [], ...c.grens && c.reden ? [c.reden] : []],
        ...uitleg, ...voorbehoudregel([...c.voorbehoud ?? [], ...c.vergelijking ?? []])])] };
  };
  const van = (c: Uitkomstcijfer, cijfers?: Record<string, Uitkomstcijfer>) => buitentekst(c, cijfers).map(b => `${b.begrip}: ${kortbedrag(b)}.`);
  const conclusie = (jaar: number | "periode", c: Uitkomstcijfer, cijfers?: Record<string, Uitkomstcijfer>, uitleg: string[] = []) =>
    maak(CONCLUSIE, jaar, c, c.woorden, [...van(c, cijfers), ...uitleg]);
  const totalen = Object.entries(p.totalen ?? {}).filter(([, c]) => !open(c) || !p.verdeling);
  return [
    maak("verhouding", PERIODE, p.verhouding, open(p.verhouding) ? undefined : percentage(p.verhouding, 1), [...p.verhouding.kort ?? [],
      ...p.verhouding.geschat ? p.merk_uitleg : [], ...p.toelichting.map(({ kop, tekst }) => [kop, tekst].filter(Boolean).join(" · "))]),
    ...p.conclusie ? [conclusie(PERIODE, p.conclusie, p.buiten, p.per_jaar ? [`Per jaar: ${p.per_jaar}`] : [])] : [],
    ...p.volgorde.flatMap(veld => totalen.filter(([v]) => v === veld)).map(([veld, c]) => maak(`${TOTAAL}.${veld}`, PERIODE, c,
      open(c) ? c.woorden : totaaltekst(c, bedrag, true), [...c.kort ?? [], ...veld === "operationeel" && p.geen_verdeling ? [`Geen balk: ${p.geen_verdeling}`] : []])),
    ...Object.entries(p.buiten ?? {}).map(([veld, c]) => maak(`${TOTAAL}.${veld}`, PERIODE, c, totaaltekst(c, bedrag, true))),
    ...DELEN.flatMap(veld => p.verdeling?.[veld] ? [maak(`${DEEL}.${veld}`, PERIODE, { ...p.verdeling[veld]!, begrip: `Deel ${klein(p.verdeling[veld]!.begrip)}` },
      open(p.verdeling[veld]) ? p.verdeling[veld]!.woorden : deeltekst(veld, p.verdeling[veld]!, p.totalen))] : []),
    ...reeks.toReversed().flatMap(({ jaar, conclusie: c, cijfers }) => c ? [conclusie(jaar, c, cijfers)] : []),
    ...p.volgorde.flatMap(veld => reeks.map(({ jaar, rij, cijfers }) => {
      const c = cijfers[veld]!;
      return maak(veld, jaar, c, open(c) ? undefined : [`${grenswoord(c)}${inMiljoenen(bedrag(c.waarde), c)}`, c.inbegrepen].filter(Boolean).join(" · "),
        [...van(c, cijfers), ...c.toets ? [`${groot(c.toets.woorden)} · ${c.toets.uitleg}`] : []], rij);
    })),
  ];
}
/** Een totaal zoals de regel in Bekijk bedragen het noemt. */
const totaaltekst = (c: Uitkomstcijfer, bedrag: (w?: string) => string, metEenheid = false) => {
  const tekst = `${grenswoord(c)}${bedrag(c.waarde).replace(/^-/, MIN)}`, bij = [samenstelling({ opbouw: c.opbouw }), c.geschat].filter(Boolean).join(" · ");
  return metEenheid ? [inMiljoenen(tekst, c), samenstelling({ opbouw: c.opbouw })].filter(Boolean).join(" · ") : `${tekst}${bij ? ` (${bij})` : ""}`;
};
/** De delen van de balk, in de volgorde van de balk. */
const DELEN = ["vrij", "investeringen", "leases", "saldo_rente", "groepswinst"] as const;

export function Winstkwaliteit({ analyse, periode }: Uitkomst & { periode: number }) {
  const p = analyse.kaskaart?.perioden[periode];
  if (!p) return null;
  const { reeksen, volgorde } = p;
  const naam = (veld: string) => klein(reeksen[veld]?.begrip ?? "");
  const reeks = kasjaren(analyse, p);
  const bedrag = notatie(reeks, p);
  const nieuwste = reeks.at(-1);
  // Waar elk cijfer op de kaart staat, met zijn waarde zoals de lijst haar noemt.
  const waarden = new Map(kascijfers(analyse, periode).map(c => [c.id, c.tekst.split(" · ")[0]!]));
  const wijs = (veld: string, jaar: number | "periode" = PERIODE) => { const id = sleutel(veld, jaar); return waarden.has(id) ? plaats(id, waarden.get(id)!) : {}; };
  return <div className="card" id="kas">
    <div className="card-h"><h2>{p.beantwoord ? "Wordt de winst ook kas?" : "Van winst naar kas"}</h2><Bespreek kaart="kas"/></div>
    <div className="card-b">
      <Kerncijfer p={p} wijs={wijs}/>
      {nieuwste && <div className={styles.kaskaart}>
        <Waterval p={p} jaar={nieuwste}/>
        <Kasjaren reeks={reeks} p={p} wijs={wijs}/>
      </div>}
      <Periode p={p} wijs={wijs}/>
      <Sluiting sommen={[...nieuwste ? watervalsommen(p.waterval, nieuwste.cijfers) : [], ...periodesommen(p)]}/>
      <Begrenzing reeks={reeks} p={p} wijs={wijs}/>
      {/* Wat het kasbedrag zelf begrenst, gaat vóór wat de vergelijking van een jaar begrenst. Een bovengrens die apart staat, volgt hieronder. */}
      <Grenzen regels={[...reeks.flatMap(({ jaar, cijfers }) => volgorde.flatMap(veld => cijfers[veld]!.voorbehoud ?? [])
          .filter(zin => !p.toelichting.some(t => t.jaren?.includes(jaar) && t.tekst.includes(zin))).map((zin): [number, string] => [jaar, zin])),
        ...reeks.flatMap(({ jaar, cijfers }) => [...new Set(volgorde.flatMap(veld => cijfers[veld]!.vergelijking ?? []))].map((zin): [number, string] => [jaar, zin]))]}/>
      {p.toelichting.map(({ kop, tekst }) => <p key={tekst}>{[kop, tekst].filter(Boolean).join(" · ")}</p>)}
      <Opbouwzinnen reeks={reeks} posten={volgorde.map(veld => [veld, reeksen[veld]!.begrip] as const)} opbouw={({ cijfers, rij }, veld) => herkomstVan(cijfers[veld]!, rij)?.opbouw}/>
      {/* De reden van een uitgesloten groepswinst staat al bij de grafiek. */}
      <Openredenen kop="Open bedragen" posten={volgorde.map(veld => ({ naam: reeksen[veld]!.begrip,
        jaren: Object.fromEntries(reeks.flatMap(({ jaar, cijfers }) => cijfers[veld]!.toets?.uitleg?.includes(cijfers[veld]!.reden ?? "") ? [] : [[jaar, cijfers[veld]!]])) }))}/>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="card-b">
      <p className="muted">{["vrij", "na_investeringen", "saldo_rente"].map(veld => reeksen[veld]).filter(r => r?.formule).map(r => `${r!.begrip} = ${klein(r!.formule!)}.`).join(" ")} Wat al in de {naam("operationeel")} zit, telt niet opnieuw mee. Ontbreekt
        een betaling, dan is het getal de som van de bekende posten, vóór die betaling. {reeksen.overige_ontvangsten?.begrip} tellen
        niet mee; ze bepalen alleen of een conclusie standhoudt. Desinvesteringen en financiële beleggingen tellen niet mee.
        {reeksen.beloning?.begrip} kan het verschil met de {naam("groepswinst")} deels verklaren en wordt niet opnieuw afgetrokken. De cijfers
        laten niet zien welk deel van de investeringen voor groei is.</p>
      {p.totalen && <p>Opgeteld over {jarenreeks(p.verhouding.periode.jaren ?? [])}, in miljoenen {p.totalen.vrij?.eenheid}: {volgorde.filter(veld => !open(p.totalen![veld])).map((veld, i) =>
        <span key={veld} {...wijs(`${TOTAAL}.${veld}`)}>{i > 0 && " · "}{klein(p.totalen![veld]!.begrip)} {totaaltekst(p.totalen![veld]!, bedrag)}</span>)}.</p>}
    </div>
    <div className="table-box">
      <table className={`table ${styles.kas}`}>
        <caption>Bedragen in miljoenen · Uitgaven positief weergegeven</caption>
        <thead><tr><th scope="col">Boekjaar</th>
          {reeks.map(({ jaar, cijfers }) => <th className="num" scope="col" key={jaar}>{jaar} {cijfers.operationeel?.eenheid}</th>)}
        </tr></thead>
        <tbody>{volgorde.map(veld => <tr key={veld} className={veld === "vrij" ? styles.vrij : undefined}>
          <th scope="row">{reeksen[veld]!.begrip}</th>
          {reeks.map(({ jaar, rij, cijfers }) => {
            const c = cijfers[veld]!, bij = bijschrift(c, rij);
            return <td className="num" key={jaar} {...wijs(veld, jaar)}>{c.grens && <><small>{c.grens}</small><br/></>}{bedrag(c.waarde)}
              {c.inbegrepen && <small className="muted"> {c.inbegrepen}</small>}
              {c.eenheid !== cijfers.operationeel?.eenheid && ` ${c.eenheid}`}
              <Status tekst={bij}/>
              <Herkomst rij={rij} bron={herkomstVan(c, rij)} naam={`${c.begrip} ${jaar}`} uitkomst={bij && c.waarde} geschat={!!c.geschat} eenheid={`miljoenen ${c.eenheid ?? rij.valuta ?? ""}`}/>
            </td>;
          })}
        </tr>)}</tbody>
      </table>
    </div>
      <div className="card-b">{reeks.toReversed().map(({ jaar, rij, cijfers }) => {
        const { kas } = rij, { basis, eenheid, periode: { start, eind } } = cijfers.operationeel!;
        return start && <section key={jaar} className={styles.kasbron}>
          <h3>{jaar} · {basis} · {eenheid} · {start} t/m {eind}</h3>
          <p>{analyse.bron} · {analyse.grondslag ?? "grondslag open"} · {kas?.publicatie} · {kas?.referentie}</p>
          <ul>{volgorde.map(veld => {
            const c = cijfers[veld]!, h = herkomstVan(c, rij), bij = bijschrift(c, rij);
            const bron = veld === "groepswinst" && kas?.winstbron;
            const posten = kas?.bronnen?.[veld];
            const reden = kas?.ontbreekt?.[veld] && c.reden;
            if (!posten && !reden && !kas?.uitleg?.[veld]) return null;
            return <li key={veld}>{c.begrip}{veld === "groepswinst" && ` (${c.basis})`} · {c.grens && `${grenswoord(c)}${bedrag(c.waarde)} miljoen ${c.eenheid}. `}{reden && `${reden}. `}
              {bron && <span>{bron.publicatie} · {bron.referentie} · {c.periode.start} t/m {c.periode.eind} · </span>}
              {Object.entries(posten ?? {}).map(([tag, waarde]) =>
                <span key={tag}>{tag} · {bedrag(waarde)} miljoen {c.eenheid} </span>)}
              {bij && `${bedrag(c.waarde)} miljoen ${c.eenheid} · ${bij}. `}
              {kas?.uitleg?.[veld]}
              <Herkomst rij={rij} bron={h} naam={`${c.begrip} ${jaar}`} uitkomst={bij && c.waarde} geschat={!!c.geschat} eenheid={`miljoenen ${c.eenheid}`}/>
            </li>;
          })}</ul>
        </section>;
      })}</div>
    </details>
  </div>;
}

type Wijs = (veld: string, jaar?: number | "periode") => object;

/** Bovenaan zoals in een tegel: het getal, het oordeel en de twee bedragen. */
function Kerncijfer({ p: { verhouding, conclusie, totalen, per_jaar }, wijs }: { p: Kaskaart; wijs: Wijs }) {
  return <div className={styles.kerncijfer}>
    <div className="muted">{[verhouding.begrip, bereik(verhouding.periode.jaren)].filter(Boolean).join(" · ")}</div>
    <div>{!open(verhouding) ? <strong {...wijs("verhouding")}>{verhouding.grens && <small>{verhouding.grens} </small>}{ongeveer(verhouding)}{punt(verhouding.waarde!)}%</strong>
      : <span className={styles.ontbreekt} {...wijs("verhouding")}>Ontbreekt</span>}{conclusie && <span {...wijs(CONCLUSIE)}>{` ${oordeel(conclusie)}`}</span>}</div>
    {open(verhouding) && verhouding.reden && <div>{verhouding.reden}</div>}
    {per_jaar && <div><b>Per jaar:</b> {per_jaar}</div>}
    {totalen && <div className="muted">{[`${grenswoord(totalen.vrij!)}${ongeveer(totalen.vrij)}${miljoen(totalen.vrij!.waarde)} tegenover ${miljoen(totalen.groepswinst!.waarde)} miljoen ${totalen.vrij!.eenheid}`,
      ...totalen.vrij!.kort ?? [], ...totalen.groepswinst!.kort ?? []].join(" · ")}</div>}
  </div>;
}

/** Onder de beelden, elk feit één keer: wat `≈` betekent, waarom een conclusie open is en welke betalingen ontbreken. */
function Begrenzing({ reeks, p: { conclusie, buiten, merk_uitleg, verhouding }, wijs }: { reeks: Kasjaar[]; p: Kaskaart; wijs: Wijs }) {
  // Per reden de jaren; het bedrag dat buiten de som blijft, verschilt per jaar en staat erachter.
  const openjaren = new Map<string, Kasjaar[]>();
  for (const r of reeks) if (r.conclusie?.kort && !r.conclusie.woorden) openjaren.set(r.conclusie.reden ?? "", [...openjaren.get(r.conclusie.reden ?? "") ?? [], r]);
  const som = conclusie && !conclusie.woorden ? conclusie.reden ?? "" : undefined;
  if (som != null && !openjaren.has(som)) openjaren.set(som, []);
  const periode = jarenreeks(verhouding.periode.jaren ?? []);
  // Het bedrag dat over de periode buiten de som blijft, staat bij de open conclusie en anders in haar voorbehoud.
  const metBedrag = conclusie && buitentekst(conclusie, buiten).length > 0;
  const bedragplek = Object.assign({}, ...Object.keys(buiten ?? {}).map(veld => wijs(`${TOTAAL}.${veld}`)));
  return <>
    {merk_uitleg.map(tekst => <p key={tekst}>{tekst}</p>)}
    {[...openjaren].map(([tekst, rijen]) => {
      const bedragen = [...rijen.flatMap(r => buitentekst(r.conclusie!, r.cijfers).map(b => `${kortbedrag(b)} in ${r.jaar}`)),
        ...som === tekst ? buitentekst(conclusie!, buiten).map(b => rijen.length ? `${kortbedrag(b)} over ${periode} opgeteld` : kortbedrag(b)) : []];
      return <p key={tekst} {...som === tekst && metBedrag && bedragplek}>{oordeel(rijen[0]?.conclusie ?? conclusie!)} {[rijen.length > 0 && `voor ${jarenreeks(rijen.map(r => r.jaar))}`,
        som === tekst && `over ${periode} opgeteld`].filter(Boolean).join(" en ")}: {tekst}{bedragen.length > 0 && ` (${opsomming.format(bedragen)})`}.</p>;
    })}
    {conclusie?.voorbehoud?.map((zin, i) => <p key={zin} {...!i && !metBedrag && bedragplek}>{zin}</p>)}
  </>;
}

/** De sommen in de waterval: elke stand met de vorige stand en de stappen ertussen. */
function watervalsommen({ stappen = [] }: Kaskaart["waterval"], cijfers: Kasjaar["cijfers"]): Optelsom[] {
  let delen: number[] = [];
  return stappen.flatMap(({ veld, stand, teken = 0, woorden }) => {
    const c = cijfers[veld]!, waarde = woorden ? 0 : Number(c.waarde);
    if (!stand) { delen.push(teken * waarde); return []; }
    const som = delen.length ? [bedragsom(c.eenheid, c.waarde!, delen)] : [];
    delen = [waarde];
    return som;
  });
}

/** De som over de periode: de delen van de balk van 100, of zonder balk de bedragen in de zin. */
function periodesommen({ totalen, verdeling }: Kaskaart): Optelsom[] {
  if (!totalen) return [];
  const { waarde, eenheid, herkomst } = totalen.vrij!;
  return verdeling ? [{ ...procentsom(100, DELEN.filter(veld => veld !== "groepswinst" && !isOpgeteld(veld, totalen)).map(veld => verdeling[veld]?.waarde ?? 0), 0), samen: true }]
    : [bedragsom(eenheid, waarde!, herkomst?.invoer?.map(({ pad, teken = 0 }) => teken * Number(totalen[pad.at(-1)!]?.waarde)) ?? [])];
}

/** De kleur van elke post; een bijtelling heeft een eigen kleur. */
const SOORTEN: Record<string, string | undefined> = { operationeel: styles.kasstroom, investeringen: styles.investering, materieel: styles.investering, na_investeringen: styles.vrijekas,
  na_materieel: styles.vrijekas, leases: styles.lease, saldo_rente: styles.rentesaldo, vrij: styles.vrijekas };

/** Van operationele kasstroom via investeringen, leases en het saldo van rente en dividend naar de eindstand van het nieuwste jaar:
    elke stap op een eigen regel met een liggende staaf vanaf één nullijn. */
function Waterval({ p: { waterval, reeksen }, jaar: { jaar, cijfers } }: { p: Kaskaart; jaar: Kasjaar }) {
  const alsTekst = useTekstvorm();
  const { groepswinst, beloning: b } = cijfers;
  const beloning = b && !open(b) && <p className={styles.beloning}>
    <strong>{b.begrip} {kortbedrag(b)}</strong>
    {" "}drukt de winst zonder dezelfde kasuitgave. Dit bedrag is niet opnieuw afgetrokken.</p>;
  if (!waterval.stappen) return <div>
    <h3>{waterval.titel}</h3>
    <p>Geen waterval voor {jaar}: {waterval.reden}.</p>
    {beloning}
  </div>;
  let hier = 0;
  const staven = waterval.stappen.map(({ veld, begrip, stand, teken = 0, woorden }, i) => {
    const c = cijfers[veld]!, waarde = woorden ? 0 : teken * Number(c.waarde);
    if (stand) {
      hier = Number(c.waarde);
      return { naam: begrip, van: 0, tot: hier, soort: SOORTEN[veld], tekst: ongeveer(c) + miljoen(c.waarde), grens: c.grens, eind: i > 2 };
    }
    const van = hier;
    hier += waarde;
    const staaf = { naam: begrip, van: Math.min(van, hier), tot: Math.max(van, hier), grens: c.grens };
    // Een ontbrekende of al verwerkte post is een vak zonder hoogte.
    if (woorden) return { ...staaf, tekst: "", vak: woorden };
    // De grens hoort bij de uitgave zelf: "minstens −52" keert haar in losse tekst om. Daar staat de aftrek dus in de naam.
    if (teken < 0) return { ...staaf, soort: SOORTEN[veld], ...alsTekst && { naam: `Af: ${klein(begrip)}` }, tekst: ongeveer(c) + (alsTekst ? miljoen(c.waarde) : `${MIN}${miljoen(c.waarde).replace(MIN, "")}`) };
    return { ...staaf, soort: waarde < 0 ? SOORTEN[veld] : styles.optelling, tekst: ongeveer(c) + (waarde > 0 ? "+" : "") + miljoen(c.waarde) };
  });
  const winst = groepswinst && !open(groepswinst) && !groepswinst.toets ? Number(groepswinst.waarde) : undefined;
  const getallen = staven.flatMap(({ van, tot }) => [van, tot]).concat(winst ?? []);
  const hoog = Math.max(0, ...getallen);
  const laag = Math.min(0, ...getallen);
  const x = (w: number) => (w - laag) / (hoog - laag || 1) * 100;
  const mist = waterval.open ? cijfers[waterval.open] : undefined;
  return <div>
    <h3>{waterval.titel} <small className="muted">miljoenen {cijfers.operationeel?.eenheid}</small></h3>
    <ol className={styles.waterval}>
      {staven.map(({ naam, van, tot, soort, tekst, vak, grens, eind: laatste }: Staaf) => {
        const eind = laatste ? styles.weind : "";
        return <li key={naam}>
          <span className={`${styles.wnaam} ${eind}`}>{naam}<Status tekst={grens}/></span>
          {vak ? <span className={styles.onbekend}>{vak}</span> : <span className={`${styles.wbedrag} ${eind}`}>{tekst}</span>}
          <span className={styles.spoor}>
            {!vak && <i className={soort} style={{ left: `${x(Math.min(van, tot))}%`, width: `max(1px, ${x(Math.max(van, tot)) - x(Math.min(van, tot))}%)` }}/>}
            <i className={styles.nul} style={{ left: `${x(0)}%` }}/>
            {winst != null && <i className={styles.wwinst} style={{ left: `${x(winst)}%` }}/>}
          </span>
        </li>;
      })}
    </ol>
    <p>{winst != null ? <><i className={`${styles.legendastreep} ${styles.rechtop}`}/> {reeksen.groepswinst!.begrip} <strong>{miljoen(winst)}</strong> miljoen {cijfers.operationeel?.eenheid}</>
      : groepswinst?.toets && !open(groepswinst) && <>{groepswinst.begrip} {kortbedrag(groepswinst)} niet in de grafiek: {groepswinst.toets.uitleg}</>}</p>
    {waterval.uitleg && <p>{waterval.uitleg}</p>}
    {mist && <p><strong>{mist.begrip} ontbreekt.</strong> {mist.reden}.</p>}
    {beloning}
  </div>;
}
type Staaf = { naam: string; van: number; tot: number; soort?: string; tekst: string; vak?: string; grens?: string; eind?: boolean };

/** Per jaar: de operationele kasstroom, kas na leases en rente en de groepswinst, vanaf één nullijn. */
function Kasjaren({ reeks, p: { reeksen, eenheid }, wijs }: { reeks: Kasjaar[]; p: Kaskaart; wijs: Wijs }) {
  const naam = (veld: string) => klein(reeksen[veld]?.begrip ?? "");
  // De schaal volgt de vergelijking van de analyse; zonder vergelijkbaar jaar het nieuwste jaar met bedragen.
  const valuta = eenheid ?? reeks.findLast(({ cijfers: { operationeel: c } }) => c?.periode.start && c.eenheid)?.cijfers.operationeel?.eenheid;
  const getal = (c?: Uitkomstcijfer) => open(c) ? undefined : Number(c!.waarde);
  // Een andere valuta past niet op dezelfde schaal; haar bekende bedragen staan apart. De winst telt alleen
  // in de vergelijkbare jaren van de analyse.
  const kolommen = reeks.map(({ jaar, rij, conclusie, cijfers }) => {
    const { operationeel, vrij, groepswinst } = cijfers;
    const schaal = operationeel?.eenheid === valuta;
    return { jaar, rij, conclusie: conclusie?.kort ? conclusie : undefined, op: schaal ? getal(operationeel) : undefined, vrij: schaal ? getal(vrij) : undefined, kas: vrij!,
      grens: schaal ? vrij!.grens : undefined, winst: groepswinst!.toets || !schaal ? undefined : getal(groepswinst), groepswinst: groepswinst!,
      buiten: !schaal && !!operationeel?.periode.start && cijfers };
  });
  const waarden = kolommen.flatMap(k => [k.op, k.vrij, k.winst]).filter((w): w is number => w != null);
  const [svg, breed] = useBreedte(520);
  const hoog = Math.max(0, ...waarden);
  const laag = Math.min(0, ...waarden);
  const kolom = breed / kolommen.length;
  // Beide bedragen staan boven de kolom, zodat geen bedrag wegvalt; in een smalle kolom staan ze verticaal.
  const staand = kolom < 84;
  const [kop, plot] = [staand ? 70 : 40, 150];
  // Een groepsverlies krijgt zijn bedrag onder de streep.
  const jaarregel = kop + plot + (kolommen.some(k => (k.winst ?? 0) < 0) ? 39 : 23);
  // Onder het jaartal het oordeel; past "minder kas" niet in de kolom, dan staat ook dat verticaal.
  const metOordeel = kolommen.some(k => k.conclusie);
  const oordeelStaand = kolom < 68;
  const hoogte = jaarregel + 7 + (!metOordeel ? 0 : oordeelStaand ? 68 : 17);
  const y = (w: number) => kop + (hoog - w) / (hoog - laag || 1) * plot;
  const bedrag = (w?: number) => w == null ? "—" : miljoen(w);
  const zin = (veld: string, c?: Uitkomstcijfer, munt = false) => `${naam(veld)} ${open(c) ? "ontbreekt" : `${grenswoord(c!)}${munt ? kortbedrag(c!) : miljoen(c!.waarde)}`}`;
  // Een bekende groepswinst buiten de vergelijking is iets anders dan een ontbrekende.
  const winstzin = ({ groepswinst: c }: typeof kolommen[number]) => open(c) || !c.toets ? zin("groepswinst", c)
    : `${zin("groepswinst", c, true)}, ${c.toets.woorden} (${c.toets.uitleg})`;
  const buiten = (k: typeof kolommen[number], voluit: boolean) => k.buiten && [...(["operationeel", "vrij"] as const).map(veld => {
    const c = (k.buiten as Kasjaar["cijfers"])[veld]!, bij = bijschrift(c, k.rij);
    return zin(veld, c, true) + (voluit && bij ? ` (${bij})` : "");
  }), zin("groepswinst", k.groepswinst, true)].join(", ");
  // De uitgesloten winst van de getoonde kasjaren, per reden met elk bekend bedrag in zijn eigen valuta.
  const nietGetoond = (jaren: string, reden: string) => {
    const bekend = kolommen.filter(k => !k.buiten && !open(k.groepswinst) && k.groepswinst.toets?.uitleg === reden);
    return `${jaren} · ${reeksen.groepswinst!.begrip} niet in de grafiek · ${reden}${bekend.length ? ` · ${bekend.map(k =>
      `${k.jaar}: ${kortbedrag(k.groepswinst)}`).join(", ")}` : ""}`;
  };
  // Tooltip en schermlezer: elk voorbehoud en het oordeel voluit.
  const bij = (k: typeof kolommen[number]) => [...k.kas.kort ?? [], k.conclusie && oordeel(k.conclusie).toLowerCase(), bijschrift(k.kas, k.rij)].filter(Boolean).join(" · ");
  const perJaar = kolommen.map(k => k.buiten
    ? `${k.jaar}: buiten de schaal, in ${k.buiten.operationeel!.eenheid}: ${buiten(k, true)}`
    : `${k.jaar}: ${zin("operationeel", reeks.find(r => r.jaar === k.jaar)!.cijfers.operationeel)}, ${zin("vrij", k.kas)}${bij(k) ? ` (${bij(k)})` : ""}, ${winstzin(k)}`);

  return <div id="kasjaren">
    <h3>Kas en {naam("groepswinst")} per jaar {valuta && <small className="muted">miljoenen {valuta}</small>}</h3>
    {waarden.length > 0 && <>
      <AlleenScherm><p className={styles.legenda}>
        <span><i className={styles.kasstroom}/>{reeksen.operationeel!.begrip}</span>
        <span><i className={styles.vrijekas}/><strong>{reeksen.vrij!.begrip}</strong></span>
        {kolommen.some(k => (k.vrij ?? 0) < 0) && <span><i className={styles.investering}/>Negatieve {naam("vrij")}</span>}
        {kolommen.some(k => k.grens) && <span><i className={styles.kasgrens}/>≤ hoogstens: alleen een bovengrens bekend</span>}
        {kolommen.some(k => k.winst != null) && <span><i className={styles.winstmerk}/>{reeksen.groepswinst!.begrip}{kolommen.some(k => (k.winst ?? 0) < 0) && " · onder de nullijn is verlies"}</span>}
      </p></AlleenScherm>
      <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.kasjaren} role="img"
        aria-label={`Kas en ${naam("groepswinst")} per jaar in miljoenen ${valuta}. ${perJaar.join(". ")}.`}>
        <defs><pattern id="kas-negatief" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
        </pattern></defs>
        {kolommen.map(({ jaar, op, vrij, kas, grens, winst, conclusie, buiten: anders }, i) => {
          const midden = (i + 0.5) * kolom;
          const nieuwste = i === kolommen.length - 1;
          const [breedOp, breedVrij] = [kolom * 0.6, kolom * 0.3];
          return <g key={jaar}>
            <title>{perJaar[i]}</title>
            {nieuwste && <rect x={i * kolom} y={0} width={kolom} height={hoogte} rx={8} className={styles.nieuwstejaar}/>}
            {anders ? <text x={midden} y={30} textAnchor="middle">{anders.operationeel!.eenheid}</text> : staand ? <>
              <text transform={`translate(${midden - 3} ${kop - 8}) rotate(-90)`}>{bedrag(op)}</text>
              <text transform={`translate(${midden + 11} ${kop - 8}) rotate(-90)`} className={styles.vet}>{grens && "≤ "}{ongeveer(kas)}{bedrag(vrij)}</text>
            </> : <>
              <text x={midden} y={14} textAnchor="middle">{bedrag(op)}</text>
              <text x={midden} y={30} textAnchor="middle" className={styles.vet}>{grens && "≤ "}{ongeveer(kas)}{bedrag(vrij)}</text>
            </>}
            {op != null && <rect x={midden - breedOp / 2} y={y(Math.max(0, op))} width={breedOp}
              height={Math.max(1, Math.abs(y(op) - y(0)))} className={styles.kas_op}/>}
            {vrij != null && <rect x={midden - breedVrij / 2} y={y(Math.max(0, vrij))} width={breedVrij}
              height={Math.max(1, Math.abs(y(vrij) - y(0)))} className={`${vrij < 0 ? styles.kas_negatief : styles.kas_vrij} ${grens ? styles.kas_grens : ""}`}/>}
            {winst != null && <>
              <line x1={midden - kolom * 0.42} x2={midden + kolom * 0.42} y1={y(winst)} y2={y(winst)} className={styles.winstrand}/>
              <line x1={midden - kolom * 0.42} x2={midden + kolom * 0.42} y1={y(winst)} y2={y(winst)} className={styles.winstlijn}/>
              {winst < 0 && <text x={midden} y={y(winst) + 16} textAnchor="middle" className={styles.vet}>{bedrag(winst)}</text>}
            </>}
            <text x={midden} y={jaarregel} textAnchor="middle" className={nieuwste ? styles.vet : undefined}>{kolom < 34 && i > 0 && !nieuwste ? String(jaar).slice(2) : jaar}</text>
            {metOordeel && (oordeelStaand && conclusie
              ? <text transform={`translate(${midden + 4} ${jaarregel + 7}) rotate(-90)`} textAnchor="end" className={styles.oordeel} {...wijs(CONCLUSIE, jaar)}>{conclusie.kort![0]}</text>
              : <text x={midden} y={jaarregel + 17} textAnchor="middle" className={styles.oordeel} {...wijs(CONCLUSIE, jaar)}>{conclusie?.kort![0] ?? "—"}</text>)}
          </g>;
        })}
        <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
      </svg>
    </>}
    {kolommen.filter(k => k.buiten).map(k => <p key={k.jaar}>{k.jaar} · Buiten de schaal, andere valuta dan {valuta} · {buiten(k, false)}
      {k.groepswinst.toets && ` · ${groot(k.groepswinst.toets.woorden)} · ${k.groepswinst.toets.uitleg}`}</p>)}
    {perTekst(kolommen.flatMap(({ jaar, buiten, groepswinst: { toets } }) => toets && !buiten ? [[String(jaar), toets.uitleg ?? ""] as [string, string]] : []))
      .map(([jaren, reden]) => <p key={reden}>{nietGetoond(jaren, reden)}</p>)}
  </div>;
}

/** De som over de periode als één balk van 100: van de operationele kasstroom via de uitgaven naar de eindstand. */
function Periode({ p, wijs }: { p: Kaskaart; wijs: Wijs }) {
  const { reeksen, totalen, verdeling, verhouding } = p;
  if (!totalen) return null;
  const naam = (veld: string) => klein(reeksen[veld]?.begrip ?? "");
  const { operationeel, vrij, investeringen, saldo_rente: saldo } = totalen;
  const winst = verdeling && Number(verdeling.groepswinst!.waarde);
  const binnen = winst != null && winst >= 0 && winst <= 100;
  const opgeteld = isOpgeteld("saldo_rente", totalen);
  const deel = (veld: string) => Number(verdeling?.[veld]?.waarde ?? 0);
  const posten = DELEN.filter(veld => veld !== "groepswinst");
  const delen = posten.filter(veld => deel(veld) > 0 && !isOpgeteld(veld, totalen));
  return <div className={styles.periodebalk}>
    <h3>Waar ging de {naam("operationeel")} heen? <small className="muted">{jarenreeks(verhouding.periode.jaren ?? [])} · {miljoen(operationeel!.waarde)} miljoen {operationeel!.eenheid}
      {opgeteld && ` plus ${miljoen(saldo!.waarde)} ${naam("saldo_rente")}`}</small></h3>
    {verdeling ? <>
      <AlleenScherm><div className={styles.somvak}>
        {opgeteld && deel("saldo_rente") > 0 && <div className={styles.som} role="img"
          aria-label={`${reeksen.operationeel!.begrip} plus ${naam("saldo_rente")} ${percentage(verdeling.saldo_rente!, 0)}`}>
          <i className={styles.kasstroom} style={{ width: `${100 - deel("saldo_rente")}%` }}/>
          <i className={styles.optelling} style={{ width: `${verdeling.saldo_rente!.waarde}%` }}/>
        </div>}
        <div className={styles.som} role="img" aria-label={`Van de ${naam("operationeel")}: ${delen.map(veld => {
          const c = verdeling[veld]!;
          return `${klein(c.begrip)} ${grenswoord(c)}${punt(c.waarde!, 0)}%${c.geschat ? ` (${c.geschat})` : ""}`;
        }).join(", ")}`}>
          {delen.map(veld => <i key={veld} className={SOORTEN[veld]} style={{ width: `${verdeling[veld]!.waarde}%` }}/>)}
        </div>
        {binnen && <i className={styles.somwinst} style={{ left: `${winst}%` }}/>}
      </div></AlleenScherm>
      <ul className={styles.somlegenda}>
        {posten.map(veld => {
          const c = verdeling[veld]!;
          return <li key={veld} {...wijs(`${DEEL}.${veld}`)}><i className={`${styles.blokje} ${open(c) ? styles.leeg : isOpgeteld(veld, totalen) ? styles.optelling : SOORTEN[veld]}`}/> {c.begrip} {deeltekst(veld, c, totalen)}</li>;
        })}
        <li {...wijs(`${DEEL}.groepswinst`)}><i className={`${styles.legendastreep} ${styles.rechtop}`}/> {verdeling.groepswinst!.begrip} {percentage(verdeling.groepswinst!, 0)}{!binnen && ", buiten de balk"}</li>
      </ul>
    </> : <p>{grenswoord(vrij!)}{ongeveer(vrij)}{miljoen(vrij!.waarde)} {naam("vrij")} na {grenswoord(investeringen!)}{miljoen(investeringen!.waarde)}
      {" "}{naam("investeringen")}, {(["leases", "saldo_rente"] as const).map(veld => {
        const c = totalen[veld]!, kort = c.kort?.join(", ");
        return open(c) ? `${naam(veld)} ${c.woorden ?? kort ?? "ontbreekt"}` : `${ongeveer(c)}${miljoen(c.waarde)} ${naam(veld)}${kort ? ` (${kort})` : ""}`;
      }).join(" en ")}. Geen balk: {p.geen_verdeling}</p>}
    {vrij!.grens && vrij!.reden && <p>{vrij!.reden}</p>}
  </div>;
}
