import type { Jaar, Jaarveld, Kaart, Maat, Periodecijfers, Post, Uitkomst, ZonderKas } from "./model";
import { bedragNotatie, groot, jarenreeks, metTeken, opsomming, perTekst, percentage, punt } from "./notatie";
import { Bedragen, Bronpost, Grenzen, kolompaden, postkolom, type Kolom } from "./bronverantwoording";
import { Herkomst, Status, herkomstVan, vind } from "./herkomst";
import { GRENSTEKEN, grenswoord, isOpen } from "../cijfer";
import { getalnotatie, jaarcijferlijst, plaatsVan, type Jaarkaart } from "./jaarkaart";
import { ONBENOEMD, invoernaam, maatnaam, maatregel } from "./namen";
import { Sluiting, procentsom } from "./optelsom";
import { Staven, rondeStap, useBreedte, vrijePlek, type Punt, type Vak } from "./grafieken";
import { AlleenScherm, AlleenTekst, openTekst, reeksregel, useTekstvorm } from "../tekstvorm";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { Bespreek, KAARTEN } from "../dialoog/kaarten";
import { BEWIJS, plaats, voorbehoudregels } from "../cijferkenmerk";
import { Staaf } from "./kasbrug";
import brug from "../kasbrug.module.css";
import styles from "../verdienkracht.module.css";

const MATEN = { rendement: "kapitaal.rendement", marge: "kapitaal.marge", omloop: "kapitaal.omloop" } as const;
const STANDEN = ["kapitaal.begin", "kapitaal.eind", "kapitaal.gemiddeld"] as const;
const OMLOOPSTANDEN = ["kapitaal.omloopbasis.begin", "kapitaal.omloopbasis.eind", "kapitaal.omloopbasis.gemiddeld"] as const;
const ZONDER = "kapitaal.zonder_kas.rendement";
/** Het rendement zonder kas en waaruit het volgt. Alleen de uitkomst van een onderneming heeft deze velden. */
const ZONDER_KAS = ["kapitaal.zonder_kas.kas_begin", "kapitaal.zonder_kas.kas_eind", "kapitaal.zonder_kas.gemiddeld", ZONDER] as const;
/** De bedragen en maten van het rendement, met de posten die het rekenmodel van de uitkomst gebruikt. */
export const rendementkaart = (kaart: Kaart): Jaarkaart => ({ kaart: "rendement",
  velden: [..."posten" in kaart ? kaart.posten.map(([veld]) => veld) : [kaart.resultaat, kaart.baten], ...STANDEN, ...OMLOOPSTANDEN, ...kaart.maten.map(([veld]) => MATEN[veld]), ...ZONDER_KAS] });

const CONCLUSIE = "rendement|kapitaal.zonder_kas.conclusie|";
/** De cijfers van de kaart in woorden, met de conclusie over extra kapitaal vooraan. */
export function rendementcijfers(analyse: Uitkomst["analyse"], kaart: Kaart): Lijstcijfer[] {
  const c = analyse.zonder_kas?.conclusie;
  return [...c ? [{ id: CONCLUSIE, kaart: KAARTEN.rendement[1], begrip: c.begrip, jaar: `${c.periode.van!.jaar}–${c.periode.tot!.jaar}`, tekst: c.woorden ?? "open",
    vooraan: c.reden ? [c.reden] : undefined, toelichting: c.betekenis ? [c.betekenis] : [] }] : [], ...jaarcijferlijst(analyse, rendementkaart(kaart))];
}

export function Rendement({ analyse, kaart, ontleding, voorbehoud }: Uitkomst & { kaart: Kaart; ontleding?: Periodecijfers["ontleding"]; voorbehoud?: string }) {
  const reeks = analyse.jaren, basisnaam = kaart.basis;
  const deze = rendementkaart(kaart), nu = reeks.at(-1)?.cijfers ?? {};
  const naamVan = (veld: Jaarveld) => nu[veld]?.begrip ?? ONBENOEMD;
  const posten = deze.velden.filter((veld): veld is Post => !veld.includes("."));
  const notatie = getalnotatie(reeks, deze.velden), plek = plaatsVan(deze, reeks);
  const bedrag = bedragNotatie(reeks.flatMap(r => [...posten.map(veld => r[veld]), ...STANDEN.map(veld => r.cijfers?.[veld]?.waarde)]));
  const standnaam = { begin: naamVan("kapitaal.begin"), eind: naamVan("kapitaal.eind") }, gemiddeldnaam = naamVan("kapitaal.gemiddeld");
  // Hoe de uitkomst de posten van een stand noemt in haar eigen berekening.
  const [activa, kortlopend, vermogen] = ([["activa", "Totale activa"], ["kortlopend", "Kortlopende verplichtingen"], ["vermogen", "Eigen vermogen"]] as const)
    .map(([veld, anders]) => invoernaam(reeks, ["kapitaal", "eind"], veld, anders)) as [string, string, string];
  function balans(r: Jaar, kant: "begin" | "eind", omloop = false) {
    const stand = omloop ? r.omloopbasis?.[kant] : r[kant];
    const veld: Jaarveld = omloop ? `kapitaal.omloopbasis.${kant}` : `kapitaal.${kant}`;
    const cijfers = omloop ? r.kapitaal?.omloopbasis : r.kapitaal;
    // Ook een volledig ontbrekende stand toont de reden uit de analyse.
    if (!stand) return <>—<Herkomst rij={r} pad={omloop ? ["kapitaal", "omloopbasis", kant] : ["kapitaal", kant]}
      naam={`${standnaam[kant]} ${basisnaam}`}/></>;
    const deel = stand.voortgezet;
    const segment = stand.segmentactiva;
    const toelichting = cijfers?.toelichting?.[kant];
    const plaats = omloop ? ["omloopbasis", kant] : [kant];
    const eenheid = `miljoenen ${stand.valuta ?? r.valuta ?? ""}`;
    // `veld` mag een afgeleide stand noemen, zoals "voortgezet.activa".
    const post = (veld: string, naam: string) => <Herkomst rij={r} pad={[...plaats, ...veld.split(".")]} naam={naam} eenheid={eenheid}/>;
    return <>
      <strong>{omloop && "Omloop · "}{bedrag(cijfers?.[kant])} {stand.valuta}</strong>
      <Herkomst rij={r} pad={omloop ? ["kapitaal", "omloopbasis", kant] : ["kapitaal", kant]}
        naam={`${standnaam[kant]} ${basisnaam}`} eenheid={eenheid}/>
      <small className={styles.herkomst}>{stand.datum}</small>
      {stand.vermogen != null && <><small className={styles.herkomst}>{vermogen} {bedrag(stand.vermogen)}</small>
        {post("vermogen", vermogen)}</>}
      {deel ? <small className={styles.herkomst}>
        Voortgezette activiteiten · groep min afgestoten activiteiten
        <br/>Activa {bedrag(stand.activa)} − {bedrag(deel.afgestoten.activa)} = {bedrag(deel.activa)}
        {post("voortgezet.activa", "Activa voortgezette activiteiten")}
        {kortlopend} {bedrag(stand.kortlopend)} − {bedrag(deel.afgestoten.kortlopend)} = {bedrag(deel.kortlopend)}
        {post("voortgezet.kortlopend", `${kortlopend} voortgezette activiteiten`)}
        {toelichting?.uitsplitsing} · {deel.referentie}
      </small> : segment ? <small className={styles.herkomst}>
        Activa voortgezette activiteiten · {segment.valuta}
        <br/>Groep − afgestoten activiteiten
        <br/>{bedrag(segment.groep)} − {bedrag(segment.afgestoten)} = {bedrag(segment.voortgezet)}
        {post("segmentactiva.voortgezet", "Activa voortgezette activiteiten")}
        {kortlopend} onbekend
        <br/>{toelichting?.uitsplitsing}
        <br/>{segment.referentie}
      </small> : deel === null ? <small className={styles.herkomst}>Geen bevestigde uitsplitsing voor de voortgezette activiteiten</small> : <>
        {stand.activa != null && <><small className={styles.herkomst}>{activa} {bedrag(stand.activa)}</small>
          {post("activa", activa)}</>}
        {stand.kortlopend != null && <><small className={styles.herkomst}>{kortlopend} {bedrag(stand.kortlopend)}
          {toelichting?.kortlopend && ` · ${toelichting.kortlopend}`}
        </small>{post("kortlopend", kortlopend)}</>}
      </>}
      {r.cijfers?.[veld]?.voorbehoud?.map(zin => <small key={zin} className={styles.herkomst}>{zin}</small>)}
      {stand.kwartaal && <small className={styles.herkomst}>
        Groepsbalans aan het einde van het eerste kwartaal · {stand.kwartaal.datum} · {stand.valuta}
        <br/>{stand.kwartaal.referentie} · {stand.kwartaal.publicatie}
        {Object.entries(stand.kwartaal.bronposten).map(([naam, waarde]) =>
          <span key={naam}><br/>{naam} {bedrag(waarde)}
            <Herkomst rij={r} bron={stand.kwartaal?.herkomst?.[naam]} verslag="kwartaalbericht" naam={naam} eenheid={eenheid}/></span>)}
      </small>}
      {(stand.opgaven ?? [stand]).map(bron => <div key={`${bron.referentie}-${bron.valuta}`} {...BEWIJS}>
        <small className={styles.herkomst}>{bron.valuta} · {bron.referentie} {bron.publicatie ??
          (bron.bekend_op && `bekend op ${bron.bekend_op}`)}</small>
        {Object.entries(bron.bronposten).map(([naam, waarde]) => <div key={naam}>
          <small className={styles.herkomst}>{naam} {Number.isFinite(Number(waarde)) ? bedrag(waarde) : waarde}</small>
          <Herkomst rij={r} bron={bron.herkomst?.[naam]} naam={naam} eenheid={`miljoenen ${bron.valuta ?? ""}`}/></div>)}
      </div>)}
    </>;
  }
  // Met een ontleding staan deze bedragen al per jaar bij de marge.
  const kolommen: Kolom[] = posten.map(veld => {
    const [kop, , tekst] = postkolom(veld, naamVan(veld), bedrag);
    const cel = (r: Jaar) => <>{bedrag(r.cijfers?.[veld]?.waarde)}<Bronpost rij={r} veld={veld} naam={kop}/></>;
    return [kop, cel, ontleding ? undefined : tekst, veld, r => plek(veld, r)];
  });
  const gemiddeld = (r: Jaar, veld: "kapitaal.gemiddeld" | "kapitaal.omloopbasis.gemiddeld") => {
    const c = r.cijfers?.[veld];
    return c && <>{notatie(c) ?? "Open"} {c.waarde && c.eenheid}<Herkomst rij={r} bron={herkomstVan(c)} naam={c.begrip} eenheid={`miljoenen ${c.eenheid ?? ""}`}/></>;
  };
  // Elke stand heeft een eigen plek; de stand voor de omloop staat eronder als haar valuta of periode afwijkt.
  const stand = (kant: "begin" | "eind"): Kolom => [standnaam[kant], r => <>{balans(r, kant)}
    {r.omloopbasis && <div {...plek(`kapitaal.omloopbasis.${kant}`, r)}>{balans(r, kant, true)}</div>}</>, undefined, undefined, r => plek(`kapitaal.${kant}`, r)];
  kolommen.push(stand("begin"), stand("eind"), [gemiddeldnaam, r => <>{gemiddeld(r, "kapitaal.gemiddeld")}
    {r.omloopbasis && <div {...plek("kapitaal.omloopbasis.gemiddeld", r)}>Omloop · {gemiddeld(r, "kapitaal.omloopbasis.gemiddeld")}</div>}</>,
    undefined, undefined, r => plek("kapitaal.gemiddeld", r)]);
  for (const [maat] of kaart.maten) {
    const veld = MATEN[maat];
    kolommen.push([naamVan(veld), r => {
      const c = r.cijfers?.[veld];
      // De reden staat per maat en jaar al één keer boven de tabel; de cel verwijst ernaar.
      return c && <>{isOpen(c) ? <><span className={styles.ontbreekt}>Ontbreekt</span><small>reden hierboven</small></> : <strong>{notatie(c)}{c.eenheid === "%" && "%"}</strong>}
        {c.voorbehoud && <Status tekst="met voorbehoud, zie hierboven"/>}
        <Herkomst rij={r} bron={herkomstVan(c)} naam={c.begrip} eenheid={c.eenheid}/></>;
    }, undefined, veld, r => plek(veld, r)]);
  }
  for (const veld of ZONDER_KAS) if (nu[veld]) kolommen.push([naamVan(veld), r => {
    const c = r.cijfers?.[veld];
    return c && <>{isOpen(c) ? <><span className={styles.ontbreekt}>Ontbreekt</span><small>{c.reden}</small></>
      : <strong>{grenswoord(c)}{notatie(c)}{c.eenheid === "%" ? "%" : ` ${c.eenheid}`}</strong>}
      {c.peildatum && <small className={styles.herkomst}>{c.peildatum}</small>}
      <Herkomst rij={r} bron={herkomstVan(c)} naam={c.begrip} eenheid={c.eenheid === "%" ? "%" : `miljoenen ${c.eenheid ?? ""}`}/></>;
  }, undefined, veld === ZONDER ? veld : undefined, r => plek(veld, r)]);
  const valuta = reeks.findLast(r => r.valuta)?.valuta;
  return <div className="card" id="rendement">
    <div className="card-h"><h2>{ontleding ? `Wat verdient het bedrijf op elke 100 ${valuta ?? ""} kapitaal?`.replace("  ", " ")
      : "titel" in kaart ? kaart.titel : maatnaam(analyse, "rendement")}</h2><Bespreek kaart="rendement"/></div>
    <div className="card-b">
      {ontleding ? <Verloop reeks={reeks} ontleding={ontleding} kaart={kaart} valuta={valuta} voorbehoud={voorbehoud} zonder={analyse.zonder_kas}/> : <>
      <p>{kaart.toelichting} {!("posten" in kaart) && "Rendement op kapitaal en rendement op eigen vermogen van banken zijn niet onderling vergelijkbaar."}</p>
      {kaart.maten.map(([veld, naam, eenheid]) => {
        const staven = reeks.map((r, i) => {
          const waarde = r.kapitaal?.[veld].waarde;
          return { jaar: r.jaar, waarde, breuk: i > 0 && !!r.kapitaal?.[veld].breuk, tekst: waarde == null ? undefined : percentage(Number(waarde)) + eenheid };
        });
        const redenen = perTekst(reeks.flatMap(r => {
          const reden = r.cijfers?.[MATEN[veld]]?.reden;
          return reden ? [[String(r.jaar), reden] as [string, string]] : [];
        }));
        return <div key={veld}>
          <h3>{naam}</h3>
          {staven.some(s => s.waarde != null) && <Staven staven={staven}/>}
          {redenen.map(([jaren, tekst]) => <p key={tekst}>{jaren} · {tekst}</p>)}
        </div>;
      })}</>}
      <Grenzen regels={voorbehoudregels(analyse, reeks.map(r => r.jaar), kolompaden(kolommen))} genoemd={[voorbehoud, ontleding?.voorbehoud?.tekst]}/>
    </div>
    <Bedragen analyse={analyse} reeks={reeks} kolommen={kolommen}
      uitleg={"posten" in kaart ? kaart.uitleg : [...([[gemiddeldnaam, "gemiddeld"], [maatnaam(analyse, "rendement"), "rendement"]] as const).flatMap(([naam, veld]) => {
        const berekening = reeks.map(r => vind(r, ["kapitaal", veld])?.formule).findLast(f => f);
        return berekening ? `${naam} = ${berekening}.` : [];
      }), "Beide factoren geven het bedrag per 100."].join(" ")}/>
  </div>;
}

/** De korte aanduiding in de grafiek; de volledige naam en de eenheid komen uit de uitkomst. */
const KORT = { rendement: "Rendement", marge: "Marge", omloop: "Omloop", zonder: "Zonder kas" } as const;
/** De lijnen van de kaart. `zonder`: het rendement zonder kas, dat de uitkomst per boekjaar als cijfer levert. */
type Lijn = Maat | "zonder";
const VET: Lijn[] = ["rendement", "zonder"];

/** Rendement, met en zonder kas, en marge in procenten op één as, de omloop eronder op dezelfde jaren, en wat elk aan de verandering bijdroeg. */
function Verloop({ reeks, ontleding, kaart, valuta, voorbehoud, zonder }: {
  reeks: Jaar[]; ontleding: Periodecijfers["ontleding"]; kaart: Kaart; valuta?: string; voorbehoud?: string; zonder?: ZonderKas;
}) {
  const { maten, eerste_jaar: beginjaar, jaar: eindjaar, bijdrage } = ontleding;
  const jaren = Array.from({ length: eindjaar - beginjaar + 1 }, (_, i) => beginjaar + i);
  const zonderkas = new Map(reeks.map(r => [r.jaar, r.cijfers?.[ZONDER]]));
  const getal = (m: Lijn, j: number) => { const w = m === "zonder" ? zonderkas.get(j)?.waarde : maten[m].waarden[j]; return w == null ? undefined : Number(w); };
  const [svg, breed] = useBreedte(640);
  const smal = breed < 520;
  const [links, rechts] = [smal ? 8 : 44, smal ? 8 : zonder ? 150 : 124];
  const kolom = (breed - links - rechts) / jaren.length;
  const x = (j: number) => links + (j - beginjaar + 0.5) * kolom;
  const klein = kolom < 46;
  // Hoofdgrafiek: beide rendementen en de marge op één as vanaf nul; omloop op een eigen as rond 100.
  const heeftZonder = jaren.some(j => getal("zonder", j) != null);
  const lijnen: Lijn[] = heeftZonder ? ["rendement", "zonder", "marge"] : ["rendement", "marge"];
  const procenten = lijnen.flatMap(m => jaren.flatMap(j => getal(m, j) ?? []));
  const [hoog, laag] = [Math.max(0, ...procenten), Math.min(0, ...procenten)];
  const stap = rondeStap((hoog - laag) / 4);
  const raster = Array.from({ length: Math.floor(hoog / stap) - Math.ceil(laag / stap) + 1 },
    (_, i) => (Math.ceil(laag / stap) + i) * stap);
  const open = (m: Maat) => jaren.filter(j => getal(m, j) == null);
  const vlakken = jarenblokken(open("rendement"));
  const [plot, oPlot] = [190, 70];
  const hoofd = (w: number) => (hoog - w) / (hoog - laag || 1) * plot;
  const omlopen = jaren.flatMap(j => getal("omloop", j) ?? []);
  const [oHoog, oLaag] = [Math.max(100, ...omlopen), Math.min(100, ...omlopen)];
  const oRand = (oHoog - oLaag) * 0.15 || 10;
  const omloop = (w: number) => (oHoog + oRand - w) / (oHoog - oLaag + 2 * oRand) * oPlot;
  const naam = (m: Lijn) => m === "zonder" ? [...zonderkas.values()].find(c => c)?.begrip ?? ONBENOEMD : maatregel(kaart, m)[1];
  const eenheid = (m: Lijn, j: number) => m === "zonder" ? zonderkas.get(j)?.eenheid ?? "" : maatregel(kaart, m)[2];
  const grens = (m: Lijn, j: number): { grens?: string } => m === "zonder" ? zonderkas.get(j) ?? {} : {};
  const grensteken = (m: Lijn, j: number) => GRENSTEKEN[grens(m, j).grens ?? ""] ?? "";
  const waarde = (m: Lijn, j: number, teken = grensteken) => { const w = getal(m, j); return w == null ? undefined : teken(m, j) + punt(w) + eenheid(m, j); };
  const voluit = (m: Lijn, j: number) => waarde(m, j, () => grenswoord(grens(m, j)));
  const waarschuwingen = (["rendement", "marge", "omloop"] as const).flatMap(m => maten[m].waarschuwingen.map(w => ({ ...w, maat: m })));
  // Een beperking die voor meer maten in dezelfde jaren geldt, staat één keer.
  const beperkingen = new Map<string, Lijn[]>();
  // Bij het rendement zonder kas ook waarom een jaar alleen een grens heeft.
  const zonderRedenen = Object.fromEntries([...zonderkas].flatMap(([j, c]) => c?.reden ? [[j, c.reden]] : []));
  for (const m of ["rendement", "marge", "omloop", "zonder"] as const) {
    for (const [j, t] of perTekst(Object.entries(m === "zonder" ? zonderRedenen : maten[m].ontbreekt))) {
      const regel = `${j} · ${t}`;
      beperkingen.set(regel, [...beperkingen.get(regel) ?? [], m]);
    }
  }
  const namen = (ms: Lijn[]) => { const t = opsomming.format(ms.map(m => naam(m).toLowerCase())); return t.charAt(0).toUpperCase() + t.slice(1); };
  const eind = getal("rendement", eindjaar);

  function segmenten(m: Lijn, schaal: (w: number) => number) {
    // Een ontbrekend jaar onderbreekt de lijn.
    const delen: Punt[][] = [[]];
    for (const j of jaren) {
      const w = getal(m, j);
      if (w == null) delen.push([]);
      else delen.at(-1)!.push([x(j), schaal(w)]);
    }
    return delen.filter(d => d.length > 1);
  }
  const lijn = (m: Lijn, schaal: (w: number) => number) => segmenten(m, schaal).map((d, i) =>
    <polyline key={i} points={d.map(p => p.join(",")).join(" ")}/>);
  const punten = (m: Lijn, schaal: (w: number) => number) => jaren.map(j => {
    const w = getal(m, j);
    if (w == null) return null;
    const [px, py] = [x(j), schaal(w)];
    return m === "marge" ? <rect key={j} x={px - 3} y={py - 3} width={6} height={6}/>
      : m === "zonder" ? <path key={j} d={ruit(px, py, 5.5)}/>
      : <circle key={j} cx={px} cy={py} r={m === "rendement" ? 4 : 3}/>;
  });

  /** De waarden bij de punten van één grafiek: `kanten` geeft per jaar de labels met hun kant (-1 boven, 1 onder) in de volgorde van plaatsen, en
      elk label wijkt uit voor lijnen, punten en labels. Het nieuwste jaar staat in het eindlabel; op een smal scherm is daar geen plaats voor. */
  function waardelabels(maten: Lijn[], schaal: (w: number) => number, nullijn: number, kanten: (j: number) => (readonly [Lijn, -1 | 1])[]) {
    const lijnen: Punt[][] = [...maten.flatMap(m => segmenten(m, schaal)), [[links, nullijn], [breed - rechts, nullijn]]];
    const bezet: Vak[] = maten.flatMap(m => jaren.flatMap(j => {
      const w = getal(m, j);
      return w == null ? [] : [{ x: x(j), y: schaal(w), b: 8, h: 8 }];
    }));
    return jaren.filter(j => smal || j !== eindjaar).flatMap(j => kanten(j).map(([m, kant]) => {
      const w = getal(m, j)!;
      // In een smalle kolom past geen procentteken; de as en de legenda noemen de eenheid.
      const tekst = klein ? grensteken(m, j).trim() + punt(w) : waarde(m, j)!;
      const vak = vrijePlek({ m, j, tekst, x: x(j), y: schaal(w) + kant * 13, b: tekst.length * (klein ? 6.2 : 7.6), h: 12 }, kant, lijnen, bezet);
      bezet.push(vak);
      return vak;
    }));
  }
  const teksten = (labels: ReturnType<typeof waardelabels>, top: number) => labels.map(l => <text key={`${l.m}${l.j}`} x={l.x}
    y={top + l.y + 4} textAnchor="middle" className={`${styles.waardelabel} ${VET.includes(l.m) ? styles.vet : ""}`}>{l.tekst}</text>);
  // De hoogste waarde staat boven en de laagste onder het punt. Een waarde ertussen gaat naar de ruimste kant en krijgt als eerste haar plek, zodat
  // de labels van een jaar in de volgorde van hun punten staan. Gelijke waarden krijgen één label, tenzij een ervan een grens is.
  const hoofdlabels = waardelabels(lijnen, hoofd, hoofd(0), j => {
    const tekst = (m: Lijn) => grensteken(m, j) + punt(getal(m, j)!);
    const hier = lijnen.filter((m, i) => getal(m, j) != null && !lijnen.slice(0, i).some(a => getal(a, j) != null && tekst(a) === tekst(m)))
      .toSorted((a, b) => getal(b, j)! - getal(a, j)!);
    const [hoogste, midden, laagste] = hier.length > 2 ? hier : [hier[0], undefined, hier[1]];
    return [...midden ? [[midden, getal(hoogste!, j)! - getal(midden, j)! > getal(midden, j)! - getal(laagste!, j)! ? -1 : 1] as const] : [],
      ...hoogste ? [[hoogste, -1] as const] : [], ...laagste ? [[laagste, 1] as const] : []];
  });
  const omlooplabels = waardelabels(["omloop"], omloop, omloop(100), j => { const w = getal("omloop", j); return w == null ? [] : [["omloop", w >= 100 ? -1 : 1]]; });
  const uitstek = (labels: Vak[]) => Math.max(0, ...labels.map(l => l.h / 2 - l.y));
  const diepste = (labels: Vak[], onder: number) => Math.max(0, ...labels.map(l => l.y + l.h / 2 - onder));
  // De grafiek groeit mee met uitgeweken labels; de naam van een ontbrekend vlak houdt bovenaan een eigen regel.
  const boven = Math.max(24, uitstek(hoofdlabels) + 4) + (vlakken.length ? 18 : 0);
  const jaarregel = boven + plot + 26 + Math.max(0, diepste(hoofdlabels, plot) - 12);
  const omloopkop = jaarregel + 32;
  const oBoven = omloopkop + 14 + Math.max(0, uitstek(omlooplabels) - 8);
  const hoogte = oBoven + oPlot + Math.max(22, diepste(omlooplabels, oPlot) + 6);
  const y = (w: number) => boven + hoofd(w);
  const oy = (w: number) => oBoven + omloop(w);

  // De labels rechts naast het nieuwste jaar schuiven uit elkaar als ze elkaar raken.
  const eindlabels = lijnen.flatMap(m => {
    const w = getal(m, eindjaar);
    return w == null ? [] : [{ m, ly: y(w) }];
  }).sort((a, b) => a.ly - b.ly);
  eindlabels.forEach((l, i) => { if (i > 0) l.ly = Math.max(l.ly, eindlabels[i - 1]!.ly + 15); });
  const vlaknaam = opsomming.format((["rendement", "omloop"] as const)
    .filter(m => vlakken.length && open(m).length && vlakken.every(([van, tot]) => open(m).includes(van) && open(m).includes(tot)))
    .map(m => KORT[m].toLowerCase()));

  const zinnen = zonder?.zinnen, conclusieplek = zonder && plaats(CONCLUSIE, zonder.conclusie.woorden ?? "open");
  const samen: Lijn[] = zonder ? ["zonder", "rendement", "marge", "omloop"] : ["rendement", "marge", "omloop"];

  return <>
    {zinnen?.kop && <div className={styles.conclusie} {...conclusieplek}><p><strong>{zinnen.kop}</strong></p><p>{zinnen.tekst}</p></div>}
    {/* De marge staat per jaar al bij de omzet. Een open jaar noemt de reden van dat jaar zelf. */}
    <AlleenTekst><ul>{([...zonder ? ["zonder"] as const : [], "rendement", "omloop"] as const).map(m => <li key={m}>{naam(m)} · {reeksregel(jaren.map(j =>
      [j, voluit(m, j) ?? openTekst(m === "zonder" ? zonderkas.get(j)?.reden : reeks.find(r => r.jaar === j)?.kapitaal?.[m].reden)]))}</li>)}</ul></AlleenTekst>
    <AlleenScherm><ul className={styles.indexlegenda}>
      {heeftZonder && <li><Lijnvoorbeeld maat="zonder"/> <strong>{naam("zonder")}</strong></li>}
      <li><Lijnvoorbeeld maat="rendement"/> <strong>{naam("rendement")}</strong></li>
      <li><Lijnvoorbeeld maat="marge"/> {naam("marge")}</li>
      {[...new Set(jaren.flatMap(j => grens("zonder", j).grens ?? []))].map(g => <li key={g}>{GRENSTEKEN[g]}{g}</li>)}
    </ul>
    <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={`${styles.index}${klein ? ` ${styles.klein}` : ""}`} role="img"
      aria-label={`${zonder ? "Rendement zonder kas, rendement" : "Rendement"} en marge per jaar in procenten, omloop per 100 ${valuta ?? ""} kapitaal. ${jaren.map(j =>
        `${j}: ${samen.map(m => `${m === "zonder" ? "rendement zonder kas" : KORT[m].toLowerCase()} ${voluit(m, j) ?? "ontbreekt"}`).join(", ")}`).join(". ")}.`}>
      {vlakken.map(([van, tot], i) => <g key={van}>
        <rect x={x(van) - kolom / 2} width={(tot - van + 1) * kolom} y={0} height={hoogte} className={styles.ontbreekvlak}/>
        <text x={x(van) - kolom / 2 + 6} y={13} className={styles.ontbreektekst}>
          {/* De volledige naam alleen als zij het volgende vlak en de rand niet raakt. */}
          {(vlakken[i + 1] ? x(vlakken[i + 1]![0]) - x(van) : breed - x(van) + kolom / 2) < 190 ? "Ontbreekt" : `${vlaknaam.charAt(0).toUpperCase() + vlaknaam.slice(1)} ${vlaknaam.includes(" en ") ? "ontbreken" : "ontbreekt"}`}</text>
      </g>)}
      {raster.map(w => <g key={w}>
        <line x1={links} x2={breed - rechts} y1={y(w)} y2={y(w)} className={w === 0 ? styles.nullijn : styles.raster}/>
        {!smal && <text x={links - 6} y={y(w) + 4} textAnchor="end">{punt(w, stap < 1 ? 1 : 0)}%</text>}
      </g>)}
      {waarschuwingen.map(({ jaar, maat }) => <line key={`${maat}-${jaar}`} x1={x(jaar) - kolom / 2} x2={x(jaar) - kolom / 2}
        y1={boven} y2={hoogte - 20} className={styles.waarschuwing}/>)}
      <g className={styles.lijn_marge}>{lijn("marge", y)}{punten("marge", y)}</g>
      <g className={styles.lijn_rendement}>{lijn("rendement", y)}{punten("rendement", y)}</g>
      {heeftZonder && <g className={styles.lijn_zonder}>{lijn("zonder", y)}{punten("zonder", y)}</g>}
      {teksten(hoofdlabels, boven)}
      {!smal && eindlabels.map(({ m, ly }) => <text key={m} x={breed - rechts + 14} y={ly + 4}
        className={styles.vet}>{KORT[m]} {waarde(m, eindjaar)}</text>)}
      {jaren.map(j => <text key={j} x={x(j)} y={jaarregel} textAnchor="middle"
        className={j === eindjaar ? styles.vet : undefined}>{klein && j !== eindjaar && j !== beginjaar ? String(j).slice(2) : j}</text>)}
      <text x={links} y={omloopkop} className={styles.vet}>Omloop <tspan className={styles.dun}>· {naam("omloop").toLowerCase()}{valuta && ` · ${valuta}`}</tspan></text>
      <line x1={links} x2={breed - rechts} y1={oy(100)} y2={oy(100)} className={styles.referentie}/>
      {!smal && <text x={links - 6} y={oy(100) + 4} textAnchor="end">100</text>}
      <g className={styles.lijn_omloop}>{lijn("omloop", oy)}{punten("omloop", oy)}</g>
      {teksten(omlooplabels, oBoven)}
      {!smal && getal("omloop", eindjaar) != null && <text x={breed - rechts + 14} y={oy(getal("omloop", eindjaar)!) + 4}
        className={styles.vet}>Omloop {waarde("omloop", eindjaar)}</text>}
    </svg></AlleenScherm>
    {smal && <p className="muted">Nieuwste jaar {eindjaar}: {samen.map(m =>
      `${m === "zonder" ? "rendement zonder kas" : KORT[m].toLowerCase()} ${voluit(m, eindjaar) ?? "ontbreekt"}`).join(" · ")}. {klein && "Rendement en marge in procenten. "}Gestippelde lijn bij de omloop: 100.</p>}
    {zinnen?.onder && <p {...conclusieplek}>{zinnen.onder}</p>}
    {zinnen?.let_op && <p><strong>Let op:</strong> {zinnen.let_op}</p>}
    {zinnen && <p className="muted">{zinnen.uitleg}</p>}
    <p>Rendement = marge × omloop / 100.</p>
    {[...beperkingen].map(([regel, ms]) => <p key={regel}>{namen(ms)} · {regel}</p>)}
    {ontleding.voorbehoud && <p><strong>Voorbehoud bij marge en omloop</strong> · {jarenreeks(ontleding.voorbehoud.jaren)} · {ontleding.voorbehoud.tekst}.</p>}
    <Bijdrage ontleding={ontleding}/>
    <p><strong>Zonder maatstaf.</strong> Er is nog geen kapitaalkostenvoet om
      {" "}{eind == null ? "het rendement" : `${punt(eind)}%`} tegen af te zetten.</p>
    {voorbehoud && <p><strong>Let op.</strong> {voorbehoud}</p>}
    <p className="muted">{kaart.toelichting}</p>
  </>;
}

/** Wat marge en omloop elk aan de verandering van het rendement bijdroegen, in procentpunt op één schaal, met de som eronder. */
function Bijdrage({ ontleding }: { ontleding: Periodecijfers["ontleding"] }) {
  const alsTekst = useTekstvorm();
  const { maten, bijdrage, eerste_jaar: beginjaar, jaar, beperkte_overgangen: beperkt } = ontleding;
  const let_op = voorbehoud(beperkt);
  const { richting, procentpunt } = bijdrage;
  if (!richting || !procentpunt) return <div className={styles.bijdrage}>
    <h3>Waar komt de verandering sinds {beginjaar} vandaan?</h3>
    <p><strong>Niet vast te stellen.</strong> {bijdrage.reden ?? "Deze eerder vastgelegde uitkomst bevat de bijdrage niet in procentpunt."}{let_op}</p>
  </div>;
  const [begin, eind, verandering] = [maten.rendement.begin, maten.rendement.eind, bijdrage.verandering].map(Number) as [number, number, number];
  const delen = (["marge", "omloop"] as const).map(m => ({ naam: `${groot(richting[m])}e ${m}`, waarde: Number(procentpunt[m]) }));
  const rijen = [...delen, { naam: "Verandering van het rendement", waarde: verandering }];
  const getal = (w: number) => metTeken(w, percentage(Math.abs(w)));
  const laag = Math.min(0, ...rijen.map(r => r.waarde));
  const bereik = Math.max(0, ...rijen.map(r => r.waarde)) - laag;
  const x = (w: number) => (w - laag) / bereik * 100;
  return <div className={styles.bijdrage}>
    <h3>Waar komt de {bijdrage.rendement} van {punt(begin)}% in {beginjaar} naar {punt(eind)}% in {jaar} vandaan?</h3>
    {alsTekst ? <ul>{rijen.map(r => <li key={r.naam}>{r.naam}: {getal(r.waarde)} procentpunt</li>)}</ul> : <>
      <div className="muted">procentpunt</div>
      <ol className={`${brug.waterval} ${brug.vergelijk}`}>{rijen.map(({ naam, waarde }, i) => {
        const som = i === delen.length;
        return <li key={naam} className={som ? brug.eind : undefined}>
          <span className={brug.wnaam}>{naam}</span><span className={brug.wbedrag}>{getal(waarde)}</span>
          <span className={brug.spoor}><i className={brug.nul} style={{ left: `${x(0)}%` }}/>
            {waarde !== 0 && <Staaf van={x(0)} tot={x(waarde)} soort={waarde < 0 ? som ? brug.netmin : brug.min : som ? brug.netplus : brug.plus}/>}</span>
        </li>;
      })}</ol></>}
    {/* De som van de getoonde bijdragen, en het verschil tussen de getoonde percentages in de kop. */}
    <Sluiting sommen={[procentsom(verandering, delen.map(d => d.waarde)), procentsom(eind, [begin, verandering])]}/>
    {let_op && <p>{let_op.trim()}</p>}
    <p className="muted">Dit verklaart de cijfers, niet de oorzaken.</p>
  </div>;
}

/** Een ruit om dit punt. */
const ruit = (x: number, y: number, r: number) => `M${x} ${y - r}L${x + r} ${y}L${x} ${y + r}L${x - r} ${y}Z`;

function Lijnvoorbeeld({ maat }: { maat: "rendement" | "marge" | "zonder" }) {
  return <svg width="28" height="10" aria-hidden="true" className={styles[`lijn_${maat}`]}>
    <line x1="1" y1="5" x2="27" y2="5"/>
    {maat === "marge" ? <rect x="11" y="2" width="6" height="6"/> : maat === "zonder" ? <path d={ruit(14, 5, 4.5)}/> : <circle cx="14" cy="5" r="3.5"/>}
  </svg>;
}

/** Opeenvolgende jaren als blokken [van, tot]. */
function jarenblokken(jaren: number[]) {
  const blokken: [number, number][] = [];
  for (const j of jaren) {
    const laatste = blokken.at(-1);
    if (laatste && laatste[1] === j - 1) laatste[1] = j;
    else blokken.push([j, j]);
  }
  return blokken;
}

/** Per jaarovergang één voorbehoud, met de concrete beperking uit de analyse. */
function voorbehoud(beperkt: Periodecijfers["ontleding"]["beperkte_overgangen"]) {
  return beperkt.map(({ van, tot, maten, uitleg }) =>
    ` Let op: ${van}–${tot} beperkt de vergelijking van ${opsomming.format(maten)}. ${uitleg.join(" ")}`).join("")
    + (beperkt.length ? " Dat deel van de verandering komt niet zonder meer uit de bedrijfsvoering." : "");
}
