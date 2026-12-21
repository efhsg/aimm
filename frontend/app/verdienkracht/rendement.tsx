import type { Jaar, Kaart, Maat, Periodecijfers, Post, Uitkomst } from "./model";
import { MIN, bedragNotatie, opsomming, perTekst, percentage } from "./notatie";
import { Bedragen, Breuken, Bronpost, type Kolom } from "./bronverantwoording";
import { Herkomst } from "./herkomst";
import { Staven, useBreedte } from "./grafieken";
import styles from "../verdienkracht.module.css";

export function Rendement({ analyse, kaart, ontleding }: Uitkomst & { kaart: Kaart; ontleding?: Periodecijfers["ontleding"] }) {
  const reeks = analyse.jaren;
  const basisnaam = kaart.basis;
  const posten: [Post, string][] = "posten" in kaart ? kaart.posten :
    [[kaart.resultaat, kaart.teller], [kaart.baten, kaart.inkomsten]];
  const bedrag = bedragNotatie(reeks.flatMap(r => [
    ...posten.map(([veld]) => r[veld]), r.kapitaal?.gemiddeld,
    ...Object.values(r.begin?.kwartaal?.bronposten ?? {}),
    ...[r.begin, r.eind].flatMap(s => [s?.segmentactiva?.afgestoten, s?.voortgezet?.afgestoten.activa, s?.voortgezet?.afgestoten.kortlopend]),
    ...[r.begin, r.eind, r.omloopbasis?.begin, r.omloopbasis?.eind].flatMap(s => (s?.opgaven ?? [s]).flatMap(bron =>
      Object.values(bron?.bronposten ?? {}).filter(v => Number.isFinite(Number(v))))),
  ]));
  function balans(r: Jaar, kant: "begin" | "eind", omloop = false) {
    const stand = omloop ? r.omloopbasis?.[kant] : r[kant];
    const cijfers = omloop ? r.kapitaal?.omloopbasis : r.kapitaal;
    // Ook een volledig ontbrekende stand toont de reden uit de analyse.
    if (!stand) return <>—<Herkomst rij={r} pad={omloop ? ["kapitaal", "omloopbasis", kant] : ["kapitaal", kant]}
      naam={`${kant === "begin" ? "Beginstand" : "Eindstand"} ${basisnaam}`}/></>;
    const deel = stand.voortgezet;
    const segment = stand.segmentactiva;
    const plaats = omloop ? ["omloopbasis", kant] : [kant];
    const eenheid = `miljoenen ${stand.valuta ?? r.valuta ?? ""}`;
    // `veld` mag een afgeleide stand noemen, zoals "voortgezet.activa".
    const post = (veld: string, naam: string) => <Herkomst rij={r} pad={[...plaats, ...veld.split(".")]} naam={naam} eenheid={eenheid}/>;
    return <>
      <strong>{omloop && "Omloop · "}{bedrag(cijfers?.[kant])} {stand.valuta}</strong>
      <Herkomst rij={r} pad={omloop ? ["kapitaal", "omloopbasis", kant] : ["kapitaal", kant]}
        naam={`${kant === "begin" ? "Beginstand" : "Eindstand"} ${basisnaam}`} eenheid={eenheid}/>
      <small className={styles.herkomst}>{stand.datum}</small>
      {stand.vermogen != null && <><small className={styles.herkomst}>Eigen vermogen {bedrag(stand.vermogen)}</small>
        {post("vermogen", "Eigen vermogen")}</>}
      {deel ? <small className={styles.herkomst}>
        Voortgezette activiteiten · groep min afgestoten activiteiten
        <br/>Activa {bedrag(stand.activa)} − {bedrag(deel.afgestoten.activa)} = {bedrag(deel.activa)}
        {post("voortgezet.activa", "Activa voortgezette activiteiten")}
        Kortlopende verplichtingen {bedrag(stand.kortlopend)} − {bedrag(deel.afgestoten.kortlopend)} = {bedrag(deel.kortlopend)}
        {post("voortgezet.kortlopend", "Kortlopende verplichtingen voortgezette activiteiten")}
        {deel.via_segment ? "SegmentDiscontinuedOperationsMember" : "Uitsplitsing"} · {deel.referentie}
      </small> : segment ? <small className={styles.herkomst}>
        Activa voortgezette activiteiten · {segment.valuta}
        <br/>Groep − afgestoten activiteiten
        <br/>{bedrag(segment.groep)} − {bedrag(segment.afgestoten)} = {bedrag(segment.voortgezet)}
        {post("segmentactiva.voortgezet", "Activa voortgezette activiteiten")}
        Kortlopende verplichtingen onbekend
        <br/>us-gaap:Assets · SegmentDiscontinuedOperationsMember
        <br/>{segment.referentie}
      </small> : deel === null ? <small className={styles.herkomst}>Geen bevestigde uitsplitsing voor de voortgezette activiteiten</small> : <>
        {stand.activa != null && <><small className={styles.herkomst}>Totale activa {bedrag(stand.activa)}</small>
          {post("activa", "Totale activa")}</>}
        {stand.kortlopend != null && <><small className={styles.herkomst}>Kortlopende verplichtingen {bedrag(stand.kortlopend)}
          {stand.afgeleid?.["ifrs-full:CurrentLiabilities"] && " · inclusief de afzonderlijk vermelde verplichtingen van onderdelen die te koop staan"}
        </small>{post("kortlopend", "Kortlopende verplichtingen")}</>}
      </>}
      {stand.leaseverschil && <small className={styles.herkomst}>Leasegrondslag wijkt af · buiten het gemiddelde</small>}
      {stand.kwartaal && <small className={styles.herkomst}>
        Groepsbalans aan het einde van het eerste kwartaal · {stand.kwartaal.datum} · {stand.valuta}
        <br/>{stand.kwartaal.referentie} · {stand.kwartaal.publicatie}
        {Object.entries(stand.kwartaal.bronposten).map(([naam, waarde]) =>
          <span key={naam}><br/>{naam} {bedrag(waarde)}
            <Herkomst rij={r} bron={stand.kwartaal?.herkomst?.[naam]} naam={naam} eenheid={eenheid}/></span>)}
      </small>}
      {(stand.opgaven ?? [stand]).map(bron => <div key={`${bron.referentie}-${bron.valuta}`}>
        <small className={styles.herkomst}>{bron.valuta} · {bron.referentie} {bron.publicatie ??
          (bron.bekend_op && `bekend op ${bron.bekend_op}`)}</small>
        {Object.entries(bron.bronposten).map(([naam, waarde]) => <div key={naam}>
          <small className={styles.herkomst}>{naam} {Number.isFinite(Number(waarde)) ? bedrag(waarde) : waarde}</small>
          <Herkomst rij={r} bron={bron.herkomst?.[naam]} naam={naam} eenheid={`miljoenen ${bron.valuta ?? ""}`}/></div>)}
      </div>)}
    </>;
  }
  const kolommen: Kolom[] = posten.map(([veld, naam]) =>
    [naam, r => <>{bedrag(r[veld])}<Bronpost rij={r} veld={veld} naam={naam}/></>]);
  kolommen.push(
    ["Beginstand", r => <>{balans(r, "begin")}{r.omloopbasis && balans(r, "begin", true)}</>],
    ["Eindstand", r => <>{balans(r, "eind")}{r.omloopbasis && balans(r, "eind", true)}</>],
    ["Gemiddelde", r => <>{bedrag(r.kapitaal?.gemiddeld)} {r.valuta}
      <Herkomst rij={r} pad={["kapitaal", "gemiddeld"]} naam={`Gemiddeld ${basisnaam}`} eenheid={`miljoenen ${r.valuta ?? ""}`}/>
      {r.omloopbasis && <div>Omloop · {bedrag(r.kapitaal?.omloopbasis?.gemiddeld)} {r.omloopbasis.valuta}
        <Herkomst rij={r} pad={["kapitaal", "omloopbasis", "gemiddeld"]} naam={`Gemiddeld ${basisnaam} voor de omloop`}
          eenheid={`miljoenen ${r.omloopbasis.valuta}`}/></div>}</>],
  );
  for (const [veld, naam, eenheid] of kaart.maten) {
    kolommen.push([naam, r => {
      const waarde = r.kapitaal?.[veld].waarde;
      // De reden staat per maat en jaar al één keer boven de tabel; de cel verwijst ernaar.
      return <>{waarde != null ? <strong>{percentage(Number(waarde), 2)}{eenheid}</strong>
        : r.kapitaal?.[veld].reden ? <><span className={styles.ontbreekt}>Ontbreekt</span><small>reden hierboven</small></> : "—"}
        <Herkomst rij={r} pad={["kapitaal", veld]} naam={naam} eenheid={eenheid || "per 100"}/></>;
    }]);
  }
  return <div className="card">
    <div className="card-h"><h2>{"titel" in kaart ? kaart.titel : `Rendement op ${kaart.basis} vóór belasting`}</h2></div>
    <div className="card-b">
      <p>{kaart.toelichting} {!("posten" in kaart) && "Rendement op kapitaal en rendement op eigen vermogen van banken zijn niet onderling vergelijkbaar."}</p>
      {kaart.voorbehoud && <p><strong>Let op:</strong> {kaart.voorbehoud}</p>}
      {ontleding ? <Index ontleding={ontleding} kaart={kaart}/> : kaart.maten.map(([veld, naam, eenheid]) => {
        const staven = reeks.map((r, i) => {
          const waarde = r.kapitaal?.[veld].waarde;
          return { jaar: r.jaar, waarde, breuk: i > 0 && !!r.kapitaal?.[veld].breuk, tekst: waarde == null ? undefined : percentage(Number(waarde)) + eenheid };
        });
        const redenen = perTekst(reeks.flatMap(r => {
          const reden = r.kapitaal?.[veld].reden;
          return reden ? [[String(r.jaar), reden] as [string, string]] : [];
        }));
        return <div key={veld}>
          <h3>{naam}</h3>
          {staven.some(s => s.waarde != null) && <Staven staven={staven}/>}
          <Breuken reeks={reeks.map(r => ({ jaar: r.jaar, breuk: r.kapitaal?.[veld].breuk }))}/>
          {redenen.map(([jaren, tekst]) => <p key={tekst}>{jaren} · {tekst}</p>)}
        </div>;
      })}
    </div>
    <Bedragen analyse={analyse} reeks={reeks} kolommen={kolommen}
      uitleg={"posten" in kaart ? kaart.uitleg : `Gemiddeld ${kaart.basis} = (beginstand + eindstand) / 2. Rendement = 100 × ${kaart.teller.toLowerCase()} / gemiddeld ${kaart.basis}. Beide factoren geven het bedrag per 100.`}/>
  </div>;
}

const LIJNEN: Record<Maat, { naam: string; streep?: string; eenheid: string }> = {
  rendement: { naam: "Rendement", eenheid: "%" },
  omloop: { naam: "Omloop", streep: "7 4", eenheid: "" },
  marge: { naam: "Marge", streep: "1.5 4", eenheid: "%" },
};

function Lijnvoorbeeld({ maat, streep }: { maat: Maat; streep?: string }) {
  return <svg width="28" height="10" aria-hidden="true" className={styles[`lijn_${maat}`]}>
    <line x1="1" y1="5" x2="27" y2="5" strokeDasharray={streep}/>
  </svg>;
}

/** Rendement, marge en omloop als index op één gemeenschappelijk basisjaar, met de ontleding van de verandering. */
function Index({ ontleding, kaart }: { ontleding: Periodecijfers["ontleding"]; kaart: Kaart }) {
  const { maten, eerste_jaar: beginjaar, basisjaar, jaar: eindjaar, bijdrage } = ontleding;
  const jaren = Array.from({ length: eindjaar - beginjaar + 1 }, (_, i) => beginjaar + i);
  const volgorde: Maat[] = ["rendement", "omloop", "marge"];
  const waarden = volgorde.flatMap(m => Object.values(maten[m].index ?? {}).flatMap(w => w == null ? [] : [Number(w)]));
  const [svg, breed] = useBreedte(640);
  // De schaal omvat 100 en alle waarden, ook negatieve; nul alleen als een waarde eronder komt.
  const hoog = Math.max(100, ...waarden);
  const laag = Math.min(100, ...waarden);
  const rand = (hoog - laag) * 0.08 || 10;
  const [hoogte, links, rechts, boven, onder] = [240, 40, breed < 520 ? 110 : 150, 12, 28];
  const x = (j: number) => links + (jaren.length > 1 ? (j - beginjaar) / (jaren.length - 1) : 0.5) * (breed - links - rechts);
  const [top, bodem] = [hoog + rand, laag - rand];
  const y = (w: number) => boven + (top - w) / (top - bodem) * (hoogte - boven - onder);
  // Een schaalgetal dat te dicht bij een ander staat, vervalt; 100 en de hoogste waarde gaan voor.
  const stappen = [100, hoog, ...(bodem < 0 && top > 0 ? [0] : []), laag]
    .reduce<number[]>((gekozen, w) => gekozen.some(g => Math.abs(y(g) - y(w)) < 14) ? gekozen : [...gekozen, w], []);
  const waarschuwingen = volgorde.flatMap(m => maten[m].waarschuwingen.map(w => ({ ...w, maat: m })));
  const eindpunten = volgorde.flatMap(m => {
    const w = maten[m].index?.[eindjaar];
    return w == null ? [] : [{ maat: m, w: Number(w) }];
  }).sort((a, b) => b.w - a.w);
  // Labels rechts naast het eindpunt schuiven uit elkaar als ze elkaar raken.
  const labelY: Partial<Record<Maat, number>> = {};
  let vorige = -Infinity;
  for (const { maat, w } of eindpunten) vorige = labelY[maat] = Math.max(y(w), vorige + 14);
  // Op een smal scherm krijgt niet elk jaar een label; het eerste en het nieuwste jaar blijven.
  const stap = Math.ceil(36 / ((breed - links - rechts) / Math.max(1, jaren.length - 1)));
  const toonJaar = (j: number) => j === eindjaar || ((j - beginjaar) % stap === 0 && eindjaar - j >= stap);
  const naam = (m: Maat) => kaart.maten.find(([v]) => v === m)?.[1] ?? LIJNEN[m].naam;
  const waarde = (m: Maat, w: string | null) => w == null ? "—"
    : percentage(Number(w)).replace(/^-/, MIN) + LIJNEN[m].eenheid;
  // Alleen met alle drie de lijnen beantwoordt de grafiek haar vraag; anders noemt de titel wat overblijft.
  const getekend = volgorde.filter(m => maten[m].index);
  const volledig = getekend.length === volgorde.length;
  const getoond = opsomming.format(getekend.map(m => naam(m).toLowerCase()));
  // Eén lijn hoeft zich niet van een andere te onderscheiden.
  const streep = (m: Maat) => getekend.length > 1 ? LIJNEN[m].streep : undefined;
  // Elke legendaregel noemt het eerste en laatste jaar met een waarde, ook als dat binnen de periode valt.
  const bekend = (m: Maat) => Object.entries(maten[m].waarden).filter(([, w]) => w != null) as [string, string][];
  // Een beperking die voor meer maten in dezelfde jaren geldt, staat één keer.
  const beperkingen = new Map<string, Maat[]>();
  for (const m of volgorde) {
    const regels = perTekst(Object.entries(maten[m].ontbreekt)).map(([j, t]) => `${j} · ${t}`);
    for (const regel of regels) beperkingen.set(regel, [...beperkingen.get(regel) ?? [], m]);
  }
  const namen = (ms: Maat[]) => { const t = opsomming.format(ms.map(m => naam(m).toLowerCase())); return t.charAt(0).toUpperCase() + t.slice(1); };

  return <>
    {volledig
      ? <h3>Welke factor draagt het rendement? <small className="muted">rendement = marge × omloop · index, {basisjaar} = 100</small></h3>
      : <h3>{getekend.length ? getoond.charAt(0).toUpperCase() + getoond.slice(1) : "Rendement, marge en omloop"}
        <small className="muted">{getekend.length > 0 ? ` index, ${basisjaar} = 100`
          : " · geen jaar waarin elke bekende maat positief is, dus geen index maar de waarden zelf"}</small></h3>}
    {volledig && <p>{zin(ontleding)}</p>}
    {getekend.length > 0 && <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.index} role="img"
      aria-label={`Index van ${opsomming.format(getekend.map(m => LIJNEN[m].naam.toLowerCase()))}, ${basisjaar} = 100`}>
      {stappen.map(w => <g key={w}>
        <line x1={links} x2={breed - rechts} y1={y(w)} y2={y(w)}
          className={w === 100 ? styles.referentie : styles.raster}/>
        <text x={links - 6} y={y(w) + 4} textAnchor="end">{Math.round(w)}</text>
      </g>)}
      {waarschuwingen.map(({ jaar, maat }) => <line key={`${maat}-${jaar}`} x1={x(jaar - 0.5)} x2={x(jaar - 0.5)}
        y1={boven} y2={hoogte - onder} className={styles.waarschuwing}/>)}
      {jaren.filter(toonJaar).map(j => <text key={j} x={x(j)} y={hoogte - 8} textAnchor="middle"
        fontWeight={j === eindjaar ? 700 : 400}>{j}</text>)}
      {volgorde.map(m => {
        const index = maten[m].index;
        if (!index) return null;
        // Een ontbrekend jaar onderbreekt de lijn.
        const segmenten: [number, number][][] = [[]];
        for (const j of jaren) {
          const w = index[j];
          if (w == null) segmenten.push([]);
          else segmenten.at(-1)!.push([x(j), y(Number(w))]);
        }
        return <g key={m} className={styles[`lijn_${m}`]}>
          {segmenten.filter(d => d.length > 1).map((d, i) =>
            <polyline key={i} points={d.map(p => p.join(",")).join(" ")} strokeDasharray={streep(m)}/>)}
          {segmenten.filter(d => d.length === 1).map((d, i) => <circle key={i} cx={d[0]![0]} cy={d[0]![1]} r={3}/>)}
          {labelY[m] != null && <text x={breed - rechts + 6} y={labelY[m]! + 4}>
            {LIJNEN[m].naam.toLowerCase()} {Math.round(Number(index[eindjaar]))}</text>}
        </g>;
      })}
    </svg>}
    {/* Zonder gemeenschappelijk basisjaar blijven alle bekende waarden zichtbaar, ook nul en verlies. */}
    {!getekend.length && volgorde.filter(m => bekend(m).length).map(m => <div key={m}>
      <h4>{naam(m)}</h4>
      <Staven staven={jaren.map(j => {
        const w = maten[m].waarden[j];
        return { jaar: j, waarde: w, tekst: w == null ? undefined : waarde(m, w),
          breuk: maten[m].waarschuwingen.some(b => b.jaar === j) };
      })}/>
    </div>)}
    <ul className={styles.indexlegenda}>{getekend.map(m => {
      const reeks = bekend(m);
      const [[van, begin], [tot, eind]] = [reeks[0]!, reeks.at(-1)!];
      return <li key={m}><Lijnvoorbeeld maat={m} streep={streep(m)}/> <strong>{naam(m)}</strong>{" "}
        {van} {waarde(m, begin)}{tot !== van && <> → {tot} {waarde(m, eind)}</>}
      </li>;
    })}</ul>
    {[...beperkingen].map(([regel, ms]) => <p key={regel}>{namen(ms)} · {regel}</p>)}
    {waarschuwingen.map(({ maat, van, tot, uitleg }) =>
      <p key={`${maat}-${tot}`} className={styles.breukuitleg}><strong>{naam(maat)} · {van}–{tot}</strong> · {uitleg}</p>)}
    {bijdrage.reden == null && <p className="muted">Dit verklaart de cijfers, niet de oorzaken.</p>}
  </>;
}

/** De verdeling van de rendementsverandering in één zin, met de beperkingen erbij. */
function zin({ maten, bijdrage, eerste_jaar: beginjaar, jaar, beperkte_overgangen: beperkt }: Periodecijfers["ontleding"]) {
  const { begin, eind } = maten.rendement;
  const verloop = begin && eind
    ? `Het rendement ging van ${percentage(Number(begin))}% in ${beginjaar} naar ${percentage(Number(eind))}% in ${jaar}. ` : "";
  // Per jaarovergang één voorbehoud, met de concrete beperking uit de analyse.
  const voorbehoud = beperkt.map(({ van, tot, maten, uitleg }) =>
    ` Let op: ${van}–${tot} beperkt de vergelijking van ${opsomming.format(maten)}. ${uitleg.join(" ")}`).join("")
    + (beperkt.length ? " Dat deel van de verandering komt niet zonder meer uit de bedrijfsvoering." : "");
  if (bijdrage.reden || !bijdrage.richting) return verloop + (bijdrage.reden ?? "") + voorbehoud;
  const richting = bijdrage.richting;
  const namen = { omloop: "omloop", marge: "marge" } as const;
  const gelijk = (["omloop", "marge"] as const).filter(m => richting[m] === "gelijk");
  const delen = (["omloop", "marge"] as const).filter(m => richting[m] !== "gelijk")
    .map(m => ({ m, aandeel: Number(bijdrage[m]) }))
    .sort((a, b) => Math.abs(b.aandeel) - Math.abs(a.aandeel))
    .map(({ m, aandeel }) => `${percentage(100 * aandeel).replace(/^-/, MIN)}% uit de ${richting[m]}e ${namen[m]}`);
  const tegen = (["omloop", "marge"] as const).some(m => Number(bijdrage[m]) < 0)
    ? " Een negatief aandeel betekent dat die factor de andere kant op werkte." : "";
  const stil = gelijk.map(m => ` De ${namen[m]} bleef gelijk.`).join("");
  return `${verloop}Van de ${bijdrage.rendement} komt ${delen.join(" en ")}.${stil}${tegen}${voorbehoud}`;
}
