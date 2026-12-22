import type { Jaar, Kasvergelijking, Periodecijfers, Uitkomst } from "./model";
import { MIN, bedragNotatie, bereik, jarenreeks, miljoen, opsomming, perTekst, punt } from "./notatie";
import { conclusie, kasbedrag, kasgrens, markering, poststand, voorbehoud, winstvaluta } from "./kasmaat";
import { useBreedte } from "./grafieken";
import { Herkomst, Status } from "./herkomst";
import styles from "../verdienkracht.module.css";

export function Winstkwaliteit({ analyse, periode }: Uitkomst & { periode: number }) {
  const tabel = analyse.winstkwaliteit;
  const selectie = tabel?.perioden[periode];
  if (!tabel || !selectie) return null;
  const { regels } = tabel;
  const namen = Object.fromEntries(regels);
  const reeks = analyse.jaren;
  const bedrag = bedragNotatie([...reeks.flatMap(r => [...Object.values(r.kas?.bedragen ?? {}),
    ...Object.values(r.kas?.grenzen ?? {}).map(g => g.bedrag)]),
    ...Object.values(selectie.totalen ?? {})]);
  const dekking = analyse.kerncijfers?.perioden[periode]?.kas_per_winst;
  const nieuwste = reeks.at(-1);
  const hoogstens = dekking?.grens && <small>{dekking.grens.soort} </small>;
  return <div className="card" id="kas">
    <div className="card-h"><h2>Van winst naar kas</h2>
      {dekking && <p className={styles.nieuwste}>
        <span className="muted">{namen.vrij} / groepswinst {bereik(dekking.jaren)}</span>{" "}
        {dekking.verhouding ? <strong>{hoogstens}{punt(dekking.verhouding)}%</strong>
          : <span className={styles.ontbreekt}>Ontbreekt</span>}
        {dekking.totalen ? <><br/><small>{[`${dekking.grens ? `${dekking.grens.soort} ` : ""}${miljoen(dekking.totalen.vrij)} tegenover ${miljoen(dekking.totalen.groepswinst)} miljoen ${dekking.valuta}`,
          ...voorbehoud(dekking.kasmaat, dekking.valuta, dekking.jaren), conclusie(dekking.kasmaat, dekking.valuta),
          markering(dekking.kasmaat?.markeringen)]
          .filter(Boolean).join(" · ")}</small></>
          : dekking.reden && <><br/><small>{dekking.reden}</small></>}
      </p>}
    </div>
    {dekking && nieuwste && <div className={`card-b ${styles.kaskaart}`}>
      <Waterval rij={nieuwste} winst={!!selectie.operationeel?.jaren.includes(nieuwste.jaar)}
        uitgesloten={selectie.operationeel?.uitgesloten[nieuwste.jaar]} namen={namen}/>
      <Kasjaren reeks={reeks} vergelijking={selectie.operationeel ?? {}}/>
    </div>}
    <div className="card-b">
      {dekking && <Periode dekking={dekking} namen={namen}/>}
      {perTekst(Object.entries(selectie.uitgesloten)).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Telt niet mee in de som · {reden}</p>)}
      {perTekst(Object.entries(selectie.grensjaren ?? {})).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Apart, telt niet mee in de som · {reden}.</p>)}
      {selectie.tussenstand_uitleg && <p>{selectie.tussenstand_uitleg}</p>}
      <p className="muted">Kas na leases en rente = operationele kasstroom − bruto investeringen − leasebetalingen − betaalde
        rente + ontvangen rente + ontvangen dividend. Wat al in de operationele kasstroom zit, telt niet opnieuw mee. Ontbreekt
        een betaling, dan is het getal de som van de bekende posten, vóór die betaling. Niet in te delen ontvangsten tellen
        niet mee; ze bepalen alleen of een conclusie standhoudt. Desinvesteringen en financiële beleggingen tellen niet mee.
        Aandelenbeloning kan het verschil met de groepswinst deels verklaren en wordt niet opnieuw afgetrokken. De cijfers
        laten niet zien welk deel van de investeringen voor groei is.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="table-box">
      <table className={`table ${styles.kas}`}>
        <caption>Bedragen in miljoenen · Uitgaven positief weergegeven</caption>
        <thead><tr><th scope="col">Boekjaar</th>
          {reeks.map(({ jaar, kas }) => <th className="num" scope="col" key={jaar}>{jaar} {kas?.valuta}</th>)}
        </tr></thead>
        <tbody>{regels.map(([veld, naam]) => <tr key={veld} className={veld === "vrij" ? styles.vrij : undefined}>
          <th scope="row">{naam}</th>
          {reeks.map(r => <td className="num" key={r.jaar}>{kasgrens(r.kas, veld) && <><small>{kasgrens(r.kas, veld)}</small><br/></>}{bedrag(kasbedrag(r.kas, veld))}
            {r.kas?.verwerkt?.includes(veld) && <small className="muted"> al in operationele kasstroom</small>}
            {veld === "groepswinst" && winstvaluta(r.kas) !== r.kas?.valuta && ` ${winstvaluta(r.kas)}`}
            <Status tekst={vaststelling(r.kas, veld)}/>
            {r.kas && <Herkomst rij={r} pad={["kas", veld]} naam={`${naam} ${r.jaar}`} uitkomst={vastgesteld(r.kas, veld)}
              eenheid={`miljoenen ${(veld === "groepswinst" ? winstvaluta(r.kas) : r.kas.valuta) ?? r.valuta ?? ""}`}/>}
          </td>)}
        </tr>)}</tbody>
      </table>
    </div>
      <div className="card-b">{reeks.toReversed().map(rij => [rij, rij.jaar, rij.kas] as const).map(([rij, jaar, kas]) => kas?.bedragen &&
        <section key={jaar} className={styles.kasbron}>
          <h3>{jaar} · {kas.basis} · {kas.valuta} · {kas.start} t/m {kas.datum}</h3>
          <p>{analyse.bron} · {analyse.grondslag ?? "grondslag open"} · {kas.publicatie} · {kas.referentie}</p>
          <ul>{regels.map(([veld, naam]) => {
            const bron = veld === "groepswinst" && kas.winstbron;
            const posten = kas.bronnen?.[veld];
            const reden = kas.ontbreekt?.[veld];
            if (!posten && !reden && !kas.uitleg?.[veld]) return null;
            return <li key={veld}>{naam}{veld === "groepswinst" && ` (${kas.winstbasis})`} · {kasgrens(kas, veld) && `${kasgrens(kas, veld)} ${bedrag(kasbedrag(kas, veld))} miljoen ${kas.valuta}. `}{reden && `${reden}. `}
              {bron && <span>{bron.publicatie} · {bron.referentie} · {bron.start} t/m {bron.datum} · </span>}
              {Object.entries(posten ?? {}).map(([tag, waarde]) =>
                <span key={tag}>{tag} · {bedrag(waarde)} miljoen {bron ? bron.valuta : kas.valuta} </span>)}
              {kas.markeringen?.[veld] && `${bedrag(kas.bedragen?.[veld])} miljoen ${kas.valuta} · ${vaststelling(kas, veld)}. `}
              {kas.uitleg?.[veld]}
              {<Herkomst rij={rij} pad={["kas", veld]} naam={`${naam} ${jaar}`} uitkomst={vastgesteld(kas, veld)}
                eenheid={`miljoenen ${bron ? bron.valuta : kas.valuta}`}/>}
            </li>;
          })}</ul>
        </section>)}</div>
    </details>
  </div>;
}

/** Hoe een post of het saldo is vastgesteld: van de post zelf, of van de uitkomst die erop rust. */
const vaststelling = (kas: Jaar["kas"], veld: string) =>
  markering(veld === "vrij" ? kas?.kasmaat?.markeringen : kas?.markeringen?.[veld]);
/** Het verschil van de bronposten staat bij een bedrag dat uit meer posten is geschat. */
const vastgesteld = (kas: Jaar["kas"], veld: string) => kas?.markeringen?.[veld] ? kas.bedragen?.[veld] : undefined;

type Staaf = { naam: string; van: number; tot: number; soort?: string; tekst: string; vak?: string; status?: string };

/** Van operationele kasstroom via investeringen, leases en het saldo van rente en dividend naar de eindstand van het nieuwste jaar. */
function Waterval({ rij, winst: vergelijkbaar, uitgesloten, namen }: {
  rij: Jaar; winst: boolean; uitgesloten?: string; namen: Record<string, string>;
}) {
  const [vlak, breed] = useBreedte<HTMLDivElement>(600);
  const kas = rij.kas;
  // Een grens staat als bedrag in de grafiek, met "minstens" of "hoogstens" onder de naam.
  const b: Record<string, string> = { ...Object.fromEntries(Object.entries(kas?.grenzen ?? {}).map(([veld, g]) => [veld, g.bedrag])), ...kas?.bedragen };
  const bijpost = (veld: string) => [kasgrens(kas, veld), vaststelling(kas, veld)].filter(Boolean).join(" · ") || undefined;
  const stand = kas?.na_aankopen;
  const maat = kas?.kasmaat;
  const beloning = b.beloning != null && <p className={styles.beloning}>
    <strong>Aandelenbeloning {miljoen(b.beloning)} miljoen {kas?.valuta}</strong>
    {" "}drukt de winst zonder dezelfde kasuitgave. Dit bedrag is niet opnieuw afgetrokken.</p>;
  if (!stand) return null;
  if (stand.status === "onbekend") return <div>
    <h3>{stand.titel} {rij.jaar}</h3>
    <p>Geen waterval voor {rij.jaar}: {stand.uitleg}.</p>
    {beloning}
  </div>;
  const aftrek = (w?: string) => `${MIN}${miljoen(w).replace(MIN, "")}`;
  const staven: Staaf[] = [
    { naam: "Operationele kasstroom", van: 0, tot: Number(b.operationeel), soort: styles.kasstroom, tekst: miljoen(b.operationeel) },
    { naam: stand.aftrek, van: Number(b[stand.saldo]), tot: Number(b.operationeel), soort: styles.investering, tekst: aftrek(b[stand.uitgave]), status: bijpost(stand.uitgave) },
    { naam: stand.naam, van: 0, tot: Number(b[stand.saldo]), soort: styles.vrijekas, tekst: miljoen(b[stand.saldo]), status: bijpost(stand.saldo) },
  ];
  const volledig = stand.status !== "tussenstand" && b.vrij != null;
  if (volledig) {
    // Na de vrije kasstroom de leasebetalingen en het saldo; een ontbrekende of al verwerkte post is een vak zonder hoogte.
    let na = Number(b.na_investeringen);
    if (b.leases != null) {
      staven.push({ naam: "Leases", van: na - Number(b.leases), tot: na, soort: styles.lease, tekst: aftrek(b.leases), status: vaststelling(kas, "leases") });
      na -= Number(b.leases);
    } else staven.push({ naam: "Leases", van: na, tot: na, tekst: "", vak: "Ontbreekt" });
    if (maat?.posten?.saldo_rente === "verwerkt") staven.push({ naam: "Rente en dividend", van: na, tot: na, tekst: "", vak: "Al verwerkt" });
    else if (b.saldo_rente == null) staven.push({ naam: "Rente en dividend", van: na, tot: na, tekst: "", vak: "Ontbreekt" });
    else {
      const saldo = Number(b.saldo_rente);
      staven.push({ naam: "Rente en dividend", van: Math.min(na, na + saldo), tot: Math.max(na, na + saldo),
        soort: saldo < 0 ? styles.rentesaldo : styles.optelling, tekst: saldo < 0 ? aftrek(b.saldo_rente) : saldo > 0 ? `+${miljoen(b.saldo_rente)}` : miljoen(0) });
    }
    staven.push({ naam: namen.vrij ?? "Kas na leases en rente", van: 0, tot: Number(b.vrij), soort: styles.vrijekas, tekst: miljoen(b.vrij), status: bijpost("vrij") });
  }
  const winst = vergelijkbaar && b.groepswinst != null ? Number(b.groepswinst) : undefined;
  const getallen = staven.flatMap(({ van, tot }) => [van, tot]).concat(winst ?? []);
  const hoog = Math.max(0, ...getallen);
  const laag = Math.min(0, ...getallen);
  // Een staande stap heeft 92 pixels nodig: het langste woord ("investeringen", 88) en een vak "Ontbreekt"
  // op 76% van de kolom. Is het vlak smaller, dan staat elke stap op een eigen regel met een liggende staaf.
  const liggend = breed / staven.length < 92;
  const x = (w: number) => (w - laag) / (hoog - laag || 1) * 100;
  const hoogte = 140;
  const schaal = (w: number) => (hoog - w) / (hoog - laag || 1) * hoogte;
  // Een bedrag (18 pixels) staat boven zijn staaf en wijkt uit voor de winststreep (2,5 pixels met een rand);
  // de kop groeit mee, zodat ook een uitgeweken bedrag binnen de grafiek blijft.
  const LABEL = 18;
  const lijn = winst == null ? undefined : schaal(winst);
  const plaats = staven.map(({ van, tot }) => {
    const onder = schaal(Math.max(van, tot)) - 2;
    return lijn != null && onder - LABEL < lijn + 3 && onder > lijn - 3 ? Math.min(onder, lijn - 4) - LABEL : onder - LABEL;
  });
  const kop = Math.max(24, 4 - Math.min(...plaats));
  const y = (w: number) => kop + schaal(w);
  // Een vak zonder bedrag zweeft midden in de grootste ruimte tussen rand, nullijn en winststreep:
  // zonder hoogte die met een staaf te vergelijken is en zonder dat de streep erdoor loopt.
  const grenzen = [kop, y(0), kop + hoogte, ...(winst != null ? [y(winst)] : [])].toSorted((a, c) => a - c);
  const ruimte = grenzen.slice(1).map((g, i) => [g - grenzen[i]!, (g + grenzen[i]!) / 2] as const);
  const midden = ruimte.reduce((a, c) => c[0] > a[0] ? c : a)[1];
  const eind = volledig ? [...voorbehoud(maat, kas?.valuta), maat?.in_operationeel.length
    ? `${opsomming.format(maat.in_operationeel)} al in de operationele kasstroom` : undefined].filter(Boolean) : [];
  const bij = markering(maat?.markeringen);
  const oordeel = volledig && conclusie(maat, kas?.valuta);
  return <div ref={vlak}>
    <h3>{volledig ? "Wat blijft over na investeringen, leases en rente?" : stand.titel} {rij.jaar} <small className="muted">miljoenen {kas?.valuta}</small></h3>
    {liggend ? <ol className={styles.liggend}>
      {staven.map(({ naam, van, tot, soort, tekst, vak, status }, i) => {
        const eind = volledig && i === staven.length - 1 ? styles.weind : "";
        return <li key={naam}>
          <span className={`${styles.wnaam} ${eind}`}>{naam}<Status tekst={status}/></span>
          {vak ? <span className={styles.onbekend}>{vak}</span> : <span className={`${styles.wbedrag} ${eind}`}>{tekst}</span>}
          <span className={styles.spoor}>
            {!vak && <i className={soort} style={{ left: `${x(Math.min(van, tot))}%`, width: `max(1px, ${x(Math.max(van, tot)) - x(Math.min(van, tot))}%)` }}/>}
            <i className={styles.nul} style={{ left: `${x(0)}%` }}/>
            {winst != null && <i className={styles.wwinst} style={{ left: `${x(winst)}%` }}/>}
          </span>
        </li>;
      })}
    </ol> : <ol className={styles.waterval}>
      {staven.map(({ naam, van, tot, soort, tekst, vak, status }, i) => {
        const boven = y(Math.max(van, tot));
        const laatste = volledig && i === staven.length - 1;
        // De naam staat in de gewone tekstloop onder de grafiek, zodat de lijst meegroeit met lange namen.
        return <li key={naam} style={{ paddingTop: kop + hoogte + 6 }}>
          {vak ? <span className={styles.onbekend} style={{ top: midden }}>{vak}</span> : <>
            <span className={`${styles.wbedrag} ${laatste ? styles.weind : ""}`} style={{ top: kop + plaats[i]! }}>{tekst}</span>
            <i className={soort} style={{ top: boven, height: Math.max(1, Math.abs(y(van) - y(tot))) }}/>
          </>}
          <i className={styles.nul} style={{ top: y(0) }}/>
          <span className={`${styles.wnaam} ${laatste ? styles.weind : ""}`}>{naam}<Status tekst={status}/></span>
        </li>;
      })}
      {winst != null && <i className={styles.wwinst} style={{ top: y(winst) - 1, right: 0 }}/>}
    </ol>}
    <p>{winst != null ? <><i className={`${styles.legendastreep} ${liggend ? styles.rechtop : ""}`}/> Groepswinst <strong>{miljoen(winst)}</strong> miljoen {kas?.valuta}</>
      : b.groepswinst != null && uitgesloten && <>Groepswinst {miljoen(b.groepswinst)} miljoen {winstvaluta(kas)} niet in de grafiek: {uitgesloten}</>}</p>
    {volledig && <p><strong>{namen.vrij} {kasgrens(kas, "vrij") && `${kasgrens(kas, "vrij")} `}{miljoen(b.vrij)} miljoen {kas?.valuta}</strong>
      {eind.length > 0 && `, ${eind.join(" · ")}`}{oordeel && <>. <strong>{oordeel}</strong></>}.
      {bij && <> Bedrag{oordeel && " en oordeel"}: {bij}.</>}</p>}
    {stand.uitleg && <p>{stand.uitleg}{stand.status === "grens" && "."}</p>}
    {stand.status === "grens" && !volledig && <p><strong>{namen.vrij} ontbreekt.</strong> {kas?.herkomst?.vrij?.reden}.</p>}
    {beloning}
  </div>;
}

/** Per jaar: de operationele kasstroom, kas na leases en rente en de groepswinst, vanaf één nullijn. */
function Kasjaren({ reeks, vergelijking }: { reeks: Jaar[]; vergelijking: Partial<Kasvergelijking> }) {
  const mee = new Set(vergelijking.jaren ?? []);
  const uitgesloten = vergelijking.uitgesloten ?? {};
  // De schaal volgt de vergelijking van de analyse; zonder vergelijkbaar jaar het nieuwste jaar met bedragen.
  const valuta = vergelijking.valuta ?? reeks.findLast(r => r.kas?.bedragen && r.kas.valuta)?.kas?.valuta;
  const getal = (w?: string) => w == null ? undefined : Number(w);
  // Een andere valuta past niet op dezelfde schaal; haar bekende bedragen staan apart. De winst telt alleen
  // in de vergelijkbare jaren van de analyse.
  const kolommen = reeks.map(({ jaar, kas }) => {
    const bekend: Record<string, string> = kas?.bedragen ?? {};
    const schaal = kas?.valuta === valuta;
    const b = schaal ? bekend : {};
    return { jaar, op: getal(b.operationeel), vrij: schaal ? getal(kasbedrag(kas, "vrij")) : undefined,
      grens: schaal && kasgrens(kas, "vrij") ? kas?.grenzen?.vrij : undefined, winst: mee.has(jaar) ? getal(b.groepswinst) : undefined,
      groepswinst: getal(bekend.groepswinst), winstvaluta: winstvaluta(kas) ?? "onbekende valuta", maat: schaal ? kas?.kasmaat : undefined,
      buiten: !schaal && Object.keys(bekend).length > 0 ? { valuta: kas?.valuta ?? "onbekende valuta", bekend, bij: vaststelling(kas, "vrij") } : undefined };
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
  const hoogte = kop + plot + (kolommen.some(k => (k.winst ?? 0) < 0) ? 46 : 30);
  const y = (w: number) => kop + (hoog - w) / (hoog - laag || 1) * plot;
  const bedrag = (w?: number) => w == null ? "—" : miljoen(w);
  const zin = (naam: string, w?: number, munt = "") => w == null ? `${naam} ontbreekt` : `${naam} ${miljoen(w)}${munt}`;
  // Een bekende groepswinst buiten de vergelijking is iets anders dan een ontbrekende.
  const winstbedrag = (k: typeof kolommen[number]) => zin("groepswinst", k.groepswinst, ` miljoen ${k.winstvaluta}`);
  const winstzin = (k: typeof kolommen[number]) => k.winst != null || k.groepswinst == null ? zin("groepswinst", k.winst)
    : `${winstbedrag(k)}, niet in de vergelijking (${uitgesloten[k.jaar] ?? "niet vergelijkbaar"})`;
  const buiten = (k: typeof kolommen[number]) => k.buiten && [
    ...([["operationele kasstroom", "operationeel"], ["kas na leases en rente", "vrij"]] as const)
      .map(([naam, veld]) => zin(naam, getal(k.buiten!.bekend[veld]), ` miljoen ${k.buiten!.valuta}`)
        + (veld === "vrij" && k.buiten!.bij ? ` (${k.buiten!.bij})` : "")),
    winstbedrag(k)].join(", ");
  // De uitgesloten winst van de getoonde kasjaren, per reden met elk bekend bedrag in zijn eigen valuta.
  const nietGetoond = (jaren: string, reden: string) => {
    const bekend = kolommen.filter(k => !k.buiten && k.groepswinst != null && uitgesloten[k.jaar] === reden);
    return `${jaren} · Groepswinst niet in de grafiek · ${reden}${bekend.length ? ` · ${bekend.map(k =>
      `${k.jaar}: ${miljoen(k.groepswinst)} miljoen ${k.winstvaluta}`).join(", ")}` : ""}`;
  };
  // Per jaar hetzelfde voorbehoud als bij de tegels; alleen een conclusie die standhoudt.
  const vast = (k: typeof kolommen[number]) =>
    k.winst != null && k.maat?.conclusie !== "open" ? conclusie(k.maat)?.toLowerCase() : undefined;
  const oordeel = (k: typeof kolommen[number]) => [k.grens && `${k.grens.soort}: ${k.grens.reden.charAt(0).toLowerCase()}${k.grens.reden.slice(1)}`, k.maat?.voor.length ? `vóór ${opsomming.format(k.maat.voor)}` : undefined,
    ...(k.maat?.onzeker ?? []).map(t => t.charAt(0).toLowerCase() + t.slice(1)), vast(k), markering(k.maat?.markeringen)].filter(Boolean).join(" · ");
  // Tooltip en schermlezer: elk voorbehoud één keer, met het bedrag dat niet is in te delen.
  const bij = (k: typeof kolommen[number]) => [...voorbehoud(k.maat, valuta), vast(k), markering(k.maat?.markeringen)].filter(Boolean).join(" · ");
  const perJaar = kolommen.map(k => k.buiten
    ? `${k.jaar}: buiten de schaal, in ${k.buiten.valuta}: ${buiten(k)}`
    : `${k.jaar}: ${zin("operationele kasstroom", k.op)}, ${zin(`kas na leases en rente${k.grens ? ` ${k.grens.soort}` : ""}`, k.vrij)}${bij(k) ? ` (${bij(k)})` : ""}, ${winstzin(k)}`);

  return <div id="kasjaren">
    <h3>Kas en groepswinst per jaar {valuta && <small className="muted">miljoenen {valuta}</small>}</h3>
    {waarden.length > 0 && <>
      <p className={styles.legenda}>
        <span><i className={styles.kasstroom}/>Operationele kasstroom</span>
        <span><i className={styles.vrijekas}/><strong>Kas na leases en rente</strong></span>
        {kolommen.some(k => (k.vrij ?? 0) < 0) && <span><i className={styles.investering}/>Negatieve kas na leases en rente</span>}
        {kolommen.some(k => k.grens) && <span><i className={styles.kasgrens}/>≤ hoogstens: alleen een bovengrens bekend</span>}
        {kolommen.some(k => k.winst != null) && <span><i className={styles.winstmerk}/>Groepswinst{kolommen.some(k => (k.winst ?? 0) < 0) && " · onder de nullijn is verlies"}</span>}
      </p>
      <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.kasjaren} role="img"
        aria-label={`Kas en groepswinst per jaar in miljoenen ${valuta}. ${perJaar.join(". ")}.`}>
        <defs><pattern id="kas-negatief" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
        </pattern></defs>
        {kolommen.map(({ jaar, op, vrij, grens, winst, buiten: anders }, i) => {
          const midden = (i + 0.5) * kolom;
          const nieuwste = i === kolommen.length - 1;
          const [breedOp, breedVrij] = [kolom * 0.6, kolom * 0.3];
          return <g key={jaar}>
            <title>{perJaar[i]}</title>
            {nieuwste && <rect x={i * kolom} y={0} width={kolom} height={hoogte} rx={8} className={styles.nieuwstejaar}/>}
            {anders ? <text x={midden} y={30} textAnchor="middle">{anders.valuta}</text> : staand ? <>
              <text transform={`translate(${midden - 3} ${kop - 8}) rotate(-90)`}>{bedrag(op)}</text>
              <text transform={`translate(${midden + 11} ${kop - 8}) rotate(-90)`} className={styles.vet}>{grens && "≤ "}{bedrag(vrij)}</text>
            </> : <>
              <text x={midden} y={14} textAnchor="middle">{bedrag(op)}</text>
              <text x={midden} y={30} textAnchor="middle" className={styles.vet}>{grens && "≤ "}{bedrag(vrij)}</text>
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
            <text x={midden} y={hoogte - 7} textAnchor="middle" className={nieuwste ? styles.vet : undefined}>{jaar}</text>
          </g>;
        })}
        <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
      </svg>
    </>}
    {perTekst(kolommen.flatMap(k => k.vrij != null && oordeel(k) ? [[String(k.jaar), oordeel(k)] as [string, string]] : []))
      .map(([jaren, tekst]) => <p key={tekst}>{jaren} · {tekst.charAt(0).toUpperCase() + tekst.slice(1)}</p>)}
    {kolommen.filter(k => k.buiten).map(k => <p key={k.jaar}>{k.jaar} · Buiten de schaal, andere valuta dan {valuta} · {buiten(k)}
      {uitgesloten[k.jaar] && ` · Niet in de vergelijking · ${uitgesloten[k.jaar]}`}</p>)}
    {perTekst(kolommen.flatMap(({ jaar, buiten }) => uitgesloten[jaar] && !buiten ? [[String(jaar), uitgesloten[jaar]] as [string, string]] : []))
      .map(([jaren, reden]) => <p key={reden}>{nietGetoond(jaren, reden)}</p>)}
  </div>;
}

const AANTAL = ["nul", "Eén", "Twee", "Drie", "Vier", "Vijf", "Zes", "Zeven", "Acht", "Negen", "Tien"];

/** De som over de periode als één balk van 100: van de operationele kasstroom via de uitgaven naar de eindstand. */
function Periode({ dekking, namen }: { dekking: Periodecijfers["kas_per_winst"]; namen: Record<string, string> }) {
  const { totalen, verdeling, valuta, jaren = [], kasmaat } = dekking;
  if (!totalen) return null;
  const n = jaren.length;
  // Tellen jaren met een bovengrens mee, dan zijn ook de totalen en hun aandelen een grens.
  const grens = (veld: string) => dekking.grens?.velden[veld] ? `${dekking.grens.velden[veld]} ` : "";
  const winst = verdeling && Number(verdeling.groepswinst);
  const binnen = winst != null && winst >= 0 && winst <= 100;
  const deel = (k: keyof NonNullable<typeof verdeling>) => Number(verdeling?.[k] ?? 0);
  const delen: [string, string | undefined][] = verdeling ? ([
    ["vrij", styles.vrijekas], ["investeringen", styles.investering], ["leases", styles.lease], ["saldo_rente", styles.rentesaldo],
  ] as [keyof typeof verdeling, string | undefined][]).filter(([k]) => deel(k) > 0) : [];
  // Elke post met zijn betekenis uit de analyse: een bekend bedrag (ook nul), ontbrekend of al verwerkt.
  const saldo = totalen.saldo_rente != null ? Number(totalen.saldo_rente) : undefined;
  const status = (post: "leases" | "saldo_rente") => poststand(kasmaat, post);
  const pct = (k: keyof NonNullable<typeof verdeling>) => verdeling ? ` · ${grens(k)}${punt(verdeling[k] ?? "0", 0)}%` : "";
  const bij = markering(kasmaat?.markeringen);
  const leases = totalen.leases != null
    ? [`${namen.leases} ${miljoen(totalen.leases)}${pct("leases")}`, ...status("leases"), ...(bij ? [bij] : [])]
    : [`${namen.leases} ontbreekt, niet afgetrokken`];
  const rente = saldo == null ? [`Saldo van rente en dividend ${status("saldo_rente").join(", ")}`]
    : [saldo > 0 ? `Saldo van rente en dividend +${miljoen(saldo)} · opgeteld bij de operationele kasstroom`
      // Een saldo is netto: het teken toont de richting, ook naast uitgaven zonder teken.
      : `Saldo van rente en dividend ${miljoen(saldo)}${pct("saldo_rente")}`, ...status("saldo_rente")];
  const blokje = (post: "leases" | "saldo_rente", soort?: string) =>
    totalen[post] == null ? styles.leeg : post === "saldo_rente" && (saldo ?? 0) > 0 ? styles.optelling : soort;
  const eind = [...voorbehoud(kasmaat, valuta, jaren), ...(bij ? [bij] : [])];
  return <div className={styles.periodebalk}>
    <h3>{AANTAL[n] ?? n} jaar opgeteld <small className="muted">{jarenreeks(jaren)} · miljoenen {valuta}</small></h3>
    {verdeling ? <>
      <div className={styles.somvak}>
        {Number(verdeling.optelling) > 0 && <div className={styles.som} role="img"
          aria-label={`Operationele kasstroom plus saldo van rente en dividend ${punt(verdeling.optelling ?? 0, 0)}%`}>
          <i className={styles.kasstroom} style={{ width: `${100 - Number(verdeling.optelling)}%` }}/>
          <i className={styles.optelling} style={{ width: `${verdeling.optelling}%` }}/>
        </div>}
        <div className={styles.som} role="img" aria-label={`Van de operationele kasstroom: ${delen.map(([k]) =>
          `${k === "saldo_rente" ? "Saldo van rente en dividend" : namen[k]} ${grens(k)}${punt(deel(k as keyof typeof verdeling), 0)}%`).join(", ")}`}>
          {delen.map(([k, soort]) => <i key={k} className={soort} style={{ width: `${verdeling[k as keyof typeof verdeling]}%` }}/>)}
        </div>
        {binnen && <i className={styles.somwinst} style={{ left: `${winst}%` }}/>}
      </div>
      <ul className={styles.indexlegenda}>
        <li><i className={`${styles.blokje} ${styles.vrijekas}`}/> {namen.vrij} <strong>{grens("vrij")}{miljoen(totalen.vrij)}</strong>
          {pct("vrij")}{eind.length > 0 && `, ${eind.join(" · ")}`}</li>
        <li><i className={`${styles.blokje} ${styles.investering}`}/> {namen.investeringen} {grens("investeringen")}{miljoen(totalen.investeringen)}{pct("investeringen")}</li>
        <li><i className={`${styles.blokje} ${blokje("leases", styles.lease)}`}/> {leases.join(", ")}</li>
        <li><i className={`${styles.blokje} ${blokje("saldo_rente", styles.rentesaldo)}`}/> {rente.join(", ")}</li>
        <li>Operationele kasstroom {miljoen(totalen.operationeel)}{(saldo ?? 0) > 0 && ` + saldo van rente en dividend ${miljoen(saldo)}`} = 100%</li>
      </ul>
    </> : <p>{grens("vrij")}{miljoen(totalen.vrij)} {namen.vrij?.toLowerCase()}{eind.length > 0 && ` (${eind.join(" · ")})`} na
      {" "}{grens("investeringen")}{miljoen(totalen.investeringen)} bruto investeringen, {[...leases, ...rente].map(t => t.replace(/^./, c => c.toLowerCase())).join("; ")}, uit {miljoen(totalen.operationeel)} operationele kasstroom.
      {" "}Geen balk: {dekking.verdeling_reden}</p>}
    <p><i className={styles.legendastreep}/> Groepswinst <strong>{miljoen(totalen.groepswinst)}</strong>
      {dekking.verliesjaren?.length ? ` · met het groepsverlies van ${jarenreeks(dekking.verliesjaren)}` : ""}
      {dekking.verhouding && ` · ${namen.vrij?.toLowerCase()} is ${grens("vrij")}${punt(dekking.verhouding)}% daarvan${bij ? ` (${bij})` : ""}`}
      {verdeling && !binnen && " · buiten de balk van de operationele kasstroom"}</p>
    {dekking.grens && <p>Alleen een bovengrens bekend in {jarenreeks(dekking.grens.jaren)}. Daarom zijn de som en het percentage hoogstens.</p>}
  </div>;
}
