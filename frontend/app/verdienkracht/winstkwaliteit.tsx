import type { Jaar, Kasvergelijking, Periodecijfers, Uitkomst } from "./model";
import { MIN, bedragNotatie, bereik, groot, jarenreeks, klein, miljoen, opsomming, perTekst, punt } from "./notatie";
import { afleiding, circa, conclusie, geschat, kasbedrag, kasgrens, markering, ontbrekendeBetalingen, ontvangsten, openReden,
  perJaar as jarenPerOordeel, periodeontvangsten, poststand, voorbehoud, winstvaluta } from "./kasmaat";
import { useBreedte } from "./grafieken";
import { Opbouwzinnen, kasopbouw, Herkomst, Status } from "./herkomst";
import { formuleVan, kasnamen, kasPerWinstnaam, type Kasnamen } from "./namen";
import { Sluiting, bedragsom, procentsom, type Optelsom } from "./optelsom";
import { AlleenScherm, useTekstvorm } from "../tekstvorm";
import { Bespreek } from "../dialoog/kaarten";
import { cijfer, voorbehoudregels, jaargrens } from "../cijferkenmerk";
import { Grenzen } from "./bronverantwoording";
import styles from "../verdienkracht.module.css";

export function Winstkwaliteit({ analyse, periode }: Uitkomst & { periode: number }) {
  const tabel = analyse.winstkwaliteit;
  const selectie = tabel?.perioden[periode];
  if (!tabel || !selectie) return null;
  const { regels } = tabel;
  const namen = kasnamen(analyse);
  const naam = (veld: string) => klein(namen[veld] ?? veld);
  const reeks = analyse.jaren;
  const bedrag = bedragNotatie([...reeks.flatMap(r => [...Object.values(r.kas?.bedragen ?? {}),
    ...Object.values(r.kas?.grenzen ?? {}).map(g => g.bedrag)]),
    ...Object.values(selectie.totalen ?? {})]);
  const dekking = analyse.kerncijfers?.perioden[periode]?.kas_per_winst;
  const nieuwste = reeks.at(-1);
  // De formules van de uitkomst zelf; zonder berekend jaar de opbouw van de maat.
  const formules = ["vrij", "na_investeringen", "saldo_rente"].flatMap(veld => {
    const formule = formuleVan(reeks, ["kas", veld]);
    return formule ? [`${namen[veld]} = ${klein(formule)}.`] : [];
  });
  const opbouw = formuleVan(reeks, ["kas", "vrij"]) ? formules.join(" ")
    : `${namen.vrij} = ${naam("operationeel")} − ${naam("investeringen")} − ${naam("leases")} − ${naam("rente")} + ${naam("rente_ontvangen")} + ${naam("dividend_ontvangen")}.`;
  const getoond = reeks.filter(r => jaaroordeel(r, selectie.operationeel));
  // De vraag staat er alleen als minstens één getoond jaar haar beantwoordt.
  const beantwoord = !!dekking && getoond.some(r => r.kas?.kasmaat?.conclusie !== "open");
  return <div className="card" id="kas">
    <div className="card-h"><h2>{beantwoord ? "Wordt de winst ook kas?" : "Van winst naar kas"}</h2><Bespreek kaart="kas"/></div>
    <div className="card-b">
      {dekking && <><Kerncijfer dekking={dekking} naam={kasPerWinstnaam(namen)}/>
      {nieuwste && <div className={styles.kaskaart}>
        <Waterval rij={nieuwste} winst={!!selectie.operationeel?.jaren.includes(nieuwste.jaar)}
          uitgesloten={selectie.operationeel?.uitgesloten[nieuwste.jaar]} namen={namen}/>
        <Kasjaren reeks={reeks} vergelijking={selectie.operationeel ?? {}} namen={namen}/>
      </div>}
      <Periode dekking={dekking} namen={namen}/>
      <Sluiting sommen={[...nieuwste ? watervalsommen(nieuwste.kas) : [], ...periodesommen(dekking)]}/>
      <Begrenzing reeks={reeks} getoond={getoond} dekking={dekking} namen={namen}/></>}
      <Grenzen regels={[...reeks.flatMap(r => kaszinnen(r).filter(zin => !selectie.grensjaren?.[r.jaar] || zin !== grenszin(r)).map((zin): [number, string] => [r.jaar, zin])),
        ...voorbehoudregels(analyse, reeks.map(r => r.jaar), regels.map(([veld]) => `kas.${veld}`))]}/>
      {/* Bij een jaar met een kasbedrag geeft de analyse deze reden al als grens van dat bedrag. */}
      {perTekst(Object.entries(selectie.uitgesloten).filter(([jaar]) => !analyse.grenzen || kasbedrag(reeks.find(r => r.jaar === Number(jaar))?.kas, "vrij") == null)).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Telt niet mee in de som · {reden}</p>)}
      {perTekst(Object.entries(selectie.grensjaren ?? {})).map(([jaar, reden]) =>
        <p key={reden}>{jaar} · Apart, telt niet mee in de som · {reden}.</p>)}
      {selectie.tussenstand_uitleg && <p>{selectie.tussenstand_uitleg}</p>}
      <Opbouwzinnen reeks={reeks} posten={regels} opbouw={kasopbouw}/>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen</summary>
    <div className="card-b">
      <p className="muted">{opbouw} Wat al in de {naam("operationeel")} zit, telt niet opnieuw mee. Ontbreekt
        een betaling, dan is het getal de som van de bekende posten, vóór die betaling. {namen.overige_ontvangsten} tellen
        niet mee; ze bepalen alleen of een conclusie standhoudt. Desinvesteringen en financiële beleggingen tellen niet mee.
        {namen.beloning} kan het verschil met de {naam("groepswinst")} deels verklaren en wordt niet opnieuw afgetrokken. De cijfers
        laten niet zien welk deel van de investeringen voor groei is.</p>
      {dekking?.totalen && <p>Opgeteld over {jarenreeks(dekking.jaren ?? [])}, in miljoenen {dekking.valuta}: {regels
        .filter(([veld]) => dekking.totalen?.[veld] != null).map(([veld, naam]) => {
          const bij = markering(dekking.bedragmarkeringen?.[veld]);
          const grens = dekking.grens?.velden[veld];
          return `${klein(naam)} ${grens ? `${grens} ` : ""}${bedrag(dekking.totalen?.[veld]).replace(/^-/, MIN)}${bij ? ` (${bij})` : ""}`;
        }).join(" · ")}.</p>}
    </div>
    <div className="table-box">
      <table className={`table ${styles.kas}`}>
        <caption>Bedragen in miljoenen · Uitgaven positief weergegeven</caption>
        <thead><tr><th scope="col">Boekjaar</th>
          {reeks.map(({ jaar, kas }) => <th className="num" scope="col" key={jaar}>{jaar} {kas?.valuta}</th>)}
        </tr></thead>
        <tbody>{regels.map(([veld, naam]) => <tr key={veld} className={veld === "vrij" ? styles.vrij : undefined}>
          <th scope="row">{naam}</th>
          {reeks.map(r => <td className="num" key={r.jaar} {...cijfer(naam, r.jaar, { status: vaststelling(r.kas, veld), geschat: geschat(markeringen(r.kas, veld)),
            uitleg: veld === "vrij" && Number(r.kas?.kasmaat?.ontvangsten ?? 0) > 0 && `Niet in te delen ontvangsten: ${ontvangsten(r.kas!.kasmaat!, r.kas?.valuta)}.`,
            voorbehoud: [...veld === "vrij" ? kaszinnen(r) : [], jaargrens(analyse, `kas.${veld}`, r.jaar)].filter(Boolean).join("\n") })}>{kasgrens(r.kas, veld) && <><small>{kasgrens(r.kas, veld)}</small><br/></>}{bedrag(kasbedrag(r.kas, veld))}
            {r.kas?.verwerkt?.includes(veld) && <small className="muted"> al in {klein(namen.operationeel)}</small>}
            {veld === "groepswinst" && winstvaluta(r.kas) !== r.kas?.valuta && ` ${winstvaluta(r.kas)}`}
            <Status tekst={vaststelling(r.kas, veld)}/>
            {r.kas && <Herkomst rij={r} pad={["kas", veld]} naam={`${naam} ${r.jaar}`} uitkomst={vastgesteld(r.kas, veld)} geschat={geschat(markeringen(r.kas, veld))}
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
              {<Herkomst rij={rij} pad={["kas", veld]} naam={`${naam} ${jaar}`} uitkomst={vastgesteld(kas, veld)} geschat={geschat(markeringen(kas, veld))}
                eenheid={`miljoenen ${bron ? bron.valuta : kas.valuta}`}/>}
            </li>;
          })}</ul>
        </section>)}</div>
    </details>
  </div>;
}

const grenszin = ({ kas }: Jaar) => kas?.grenzen?.vrij && `Alleen een bovengrens bekend. ${groot(kas.grenzen.vrij.reden)}.`;
/** Wat de kas na leases en rente van één jaar begrenst, elk als eigen zin. */
function kaszinnen(r: Jaar) {
  const maat = r.kas?.kasmaat;
  return [maat?.voor.length && `Vóór ${opsomming.format(maat.voor)}: niet bekend en niet afgetrokken.`, ...maat?.onzeker.map(t => `${groot(t)}.`) ?? [],
    Number(maat?.ontvangsten ?? 0) > 0 && "Een deel van de ontvangsten is niet in te delen.", grenszin(r)].filter((t): t is string => !!t);
}

/** Hoe een post of het saldo volgens de uitkomst is vastgesteld. */
const markeringen = (kas: Jaar["kas"], veld: string) => kas?.bedragmarkeringen?.[veld];
const vaststelling = (kas: Jaar["kas"], veld: string) => markering(markeringen(kas, veld));
/** Het verschil van de bronposten staat bij een bedrag dat uit meer posten is geschat. */
const vastgesteld = (kas: Jaar["kas"], veld: string) => kas?.markeringen?.[veld] ? kas.bedragen?.[veld] : undefined;

const OORDEEL = { meer: "meer kas", minder: "minder kas", gelijk: "gelijk", open: "open" } as const;
/** Het oordeel van een jaar waarvan winst en kas in de vergelijking staan. */
const jaaroordeel = ({ jaar, kas }: Jaar, vergelijking?: Partial<Kasvergelijking>) =>
  vergelijking?.jaren?.includes(jaar) && kas?.kasmaat?.conclusie ? OORDEEL[kas.kasmaat.conclusie] : undefined;

/** Bovenaan zoals in een tegel: het getal, het oordeel en de twee bedragen. */
function Kerncijfer({ dekking, naam }: { dekking: Periodecijfers["kas_per_winst"]; naam: string }) {
  const { totalen, kasmaat, jaren = [], verliesjaren, grens } = dekking;
  const teken = circa(kasmaat?.markeringen);
  const oordeel = conclusie(kasmaat) ?? (kasmaat?.conclusie && "Conclusie open");
  return <div className={styles.kerncijfer}>
    <div className="muted">{[naam, bereik(jaren)].filter(Boolean).join(" · ")}</div>
    <div>{dekking.verhouding ? <strong>{grens && <small>{grens.soort} </small>}{teken}{punt(dekking.verhouding)}%</strong>
      : <span className={styles.ontbreekt}>Ontbreekt</span>}{oordeel && ` ${oordeel}`}</div>
    {dekking.reden && <div>{dekking.reden}</div>}
    {dekking.per_jaar && <div><b>Per jaar:</b> {jarenPerOordeel(dekking.per_jaar, true)}</div>}
    {totalen && <div className="muted">{[`${grens ? `${grens.soort} ` : ""}${circa(dekking.bedragmarkeringen?.vrij)}${miljoen(totalen.vrij)} tegenover ${miljoen(totalen.groepswinst)} miljoen ${dekking.valuta}`,
      ontbrekendeBetalingen(kasmaat, jaren.length),
      verliesjaren?.length && `met het groepsverlies van ${jarenreeks(verliesjaren)}`].filter(Boolean).join(" · ")}</div>}
  </div>;
}

/** Onder de beelden, elk feit één keer: wat `≈` betekent, waarom een conclusie open is en welke betalingen ontbreken. */
function Begrenzing({ reeks, getoond, dekking, namen }: {
  reeks: Jaar[]; getoond: Jaar[]; dekking: Periodecijfers["kas_per_winst"]; namen: Kasnamen;
}) {
  const { kasmaat, valuta, jaren = [] } = dekking;
  const metMaat = reeks.filter(r => r.kas?.kasmaat);
  const perJaar = (regels: (r: Jaar) => string[]) => perTekst(metMaat.flatMap(r => regels(r).map(t => [String(r.jaar), t] as [string, string])));
  const posten = (zeker: boolean) => perJaar(r => Object.entries(r.kas?.markeringen ?? {}).filter(([, m]) => geschat(m) !== zeker)
    .map(([veld, m]) => [klein(namen[veld] ?? veld), afleiding(m)].filter(Boolean).join(", ")));
  const schatting = posten(false);
  // Per reden de jaren; het bedrag aan ontvangsten verschilt per jaar en staat erachter.
  const reden = (maat: NonNullable<typeof kasmaat>) => maat.reden === "ontvangsten" ? "ontvangsten zijn niet in te delen" : openReden(maat) ?? "";
  const open = new Map<string, Jaar[]>();
  for (const r of getoond) {
    const maat = r.kas?.kasmaat;
    if (maat?.conclusie === "open") open.set(reden(maat), [...open.get(reden(maat)) ?? [], r]);
  }
  const som = kasmaat?.conclusie === "open" ? reden(kasmaat) : undefined;
  if (som != null && !open.has(som)) open.set(som, []);
  const periode = jarenreeks(jaren);
  const opgetelde = periodeontvangsten(kasmaat, valuta, periode);
  const opgeteld = !!kasmaat && Number(kasmaat.ontvangsten ?? 0) > 0 && `${ontvangsten(kasmaat, valuta)}`;
  return <>
    {schatting.length > 0 && <p>≈ is geschat: {opsomming.format(schatting.map(([bij, tekst]) => `${tekst} (${bij})`))}. Dat geldt ook
      voor {klein(namen.vrij)} en voor elke uitkomst die daarop rust.</p>}
    {posten(true).map(([bij, tekst]) => <p key={tekst}>{groot(tekst)} ({bij}).</p>)}
    {[...open].map(([tekst, rijen]) => {
      const bedragen = [...rijen.filter(r => r.kas?.kasmaat?.reden === "ontvangsten").map(r => `${ontvangsten(r.kas!.kasmaat!, r.kas?.valuta)} in ${r.jaar}`),
        ...som === tekst && kasmaat?.reden === "ontvangsten" && opgeteld ? [rijen.length ? `${opgeteld} over ${periode} opgeteld` : opgeteld] : []];
      return <p key={tekst}>Conclusie open {[rijen.length > 0 && `voor ${jarenreeks(rijen.map(r => r.jaar))}`,
        som === tekst && `over ${periode} opgeteld`].filter(Boolean).join(" en ")}: {tekst}{bedragen.length > 0 && ` (${opsomming.format(bedragen)})`}.</p>;
    })}
    {opgetelde && <p>{opgetelde}</p>}
  </>;
}

/** De bedragen in de waterval. Een grens staat er als bedrag, met "minstens" of "hoogstens" onder de naam. */
const watervalbedragen = (kas: Jaar["kas"]): Record<string, string> =>
  ({ ...Object.fromEntries(Object.entries(kas?.grenzen ?? {}).map(([veld, g]) => [veld, g.bedrag])), ...kas?.bedragen });

/** De sommen in de waterval: tot de vrije kasstroom of tussenstand, en vandaar tot kas na leases en rente. */
function watervalsommen(kas: Jaar["kas"]): Optelsom[] {
  const stand = kas?.na_aankopen;
  if (!stand || stand.status === "onbekend") return [];
  const b = watervalbedragen(kas);
  return [bedragsom(kas.valuta, b[stand.saldo]!, [b.operationeel!, -Number(b[stand.uitgave])]),
    ...stand.status !== "tussenstand" && b.vrij != null
      ? [bedragsom(kas.valuta, b.vrij, [b.na_investeringen!, -Number(b.leases ?? 0), b.saldo_rente ?? 0])] : []];
}

/** De som over de periode: de delen van de balk van 100, of zonder balk de bedragen in de zin. */
function periodesommen({ totalen: t, verdeling: v, valuta }: Periodecijfers["kas_per_winst"]): Optelsom[] {
  if (!t) return [];
  return v ? [{ ...procentsom(100, [v.vrij, v.investeringen, v.leases ?? 0, v.saldo_rente ?? 0], 0), samen: true }]
    : [bedragsom(valuta, t.vrij!, [t.operationeel!, -Number(t.investeringen), -Number(t.leases ?? 0), t.saldo_rente ?? 0])];
}

type Staaf = { naam: string; van: number; tot: number; soort?: string; tekst: string; vak?: string; grens?: string };

/** Van operationele kasstroom via investeringen, leases en het saldo van rente en dividend naar de eindstand van het nieuwste jaar:
    elke stap op een eigen regel met een liggende staaf vanaf één nullijn. */
function Waterval({ rij, winst: vergelijkbaar, uitgesloten, namen }: {
  rij: Jaar; winst: boolean; uitgesloten?: string; namen: Kasnamen;
}) {
  const alsTekst = useTekstvorm();
  const kas = rij.kas;
  const b = watervalbedragen(kas);
  const teken = (veld: string) => circa(markeringen(kas, veld));
  const stand = kas?.na_aankopen;
  const maat = kas?.kasmaat;
  const beloning = b.beloning != null && <p className={styles.beloning}>
    <strong>{namen.beloning} {miljoen(b.beloning)} miljoen {kas?.valuta}</strong>
    {" "}drukt de winst zonder dezelfde kasuitgave. Dit bedrag is niet opnieuw afgetrokken.</p>;
  if (!stand) return null;
  if (stand.status === "onbekend") return <div>
    <h3>{stand.titel} {rij.jaar}</h3>
    <p>Geen waterval voor {rij.jaar}: {stand.uitleg}.</p>
    {beloning}
  </div>;
  const aftrek = (w?: string) => `${MIN}${miljoen(w).replace(MIN, "")}`;
  // De grens hoort bij de uitgave zelf: "minstens −52" keert haar in losse tekst om. Daar staat de aftrek dus in de naam.
  const uitgave = (naam: string, veld: string) => alsTekst ? { naam: `Af: ${klein(naam)}`, tekst: teken(veld) + miljoen(b[veld]) }
    : { naam, tekst: teken(veld) + aftrek(b[veld]) };
  const staven: Staaf[] = [
    { naam: namen.operationeel, van: 0, tot: Number(b.operationeel), soort: styles.kasstroom, tekst: miljoen(b.operationeel) },
    { ...uitgave(stand.aftrek, stand.uitgave), van: Number(b[stand.saldo]), tot: Number(b.operationeel), soort: styles.investering, grens: kasgrens(kas, stand.uitgave) },
    { naam: stand.naam, van: 0, tot: Number(b[stand.saldo]), soort: styles.vrijekas, tekst: teken(stand.saldo) + miljoen(b[stand.saldo]), grens: kasgrens(kas, stand.saldo) },
  ];
  const volledig = stand.status !== "tussenstand" && b.vrij != null;
  if (volledig) {
    // Na de vrije kasstroom de leasebetalingen en het saldo; een ontbrekende of al verwerkte post is een vak zonder hoogte.
    let na = Number(b.na_investeringen);
    if (b.leases != null) {
      staven.push({ ...uitgave(namen.leases, "leases"), van: na - Number(b.leases), tot: na, soort: styles.lease });
      na -= Number(b.leases);
    } else staven.push({ naam: namen.leases, van: na, tot: na, tekst: "", vak: "Ontbreekt" });
    if (maat?.posten?.saldo_rente === "verwerkt") staven.push({ naam: namen.saldo_rente, van: na, tot: na, tekst: "", vak: "Al verwerkt" });
    else if (b.saldo_rente == null) staven.push({ naam: namen.saldo_rente, van: na, tot: na, tekst: "", vak: "Ontbreekt" });
    else {
      const saldo = Number(b.saldo_rente);
      staven.push({ naam: namen.saldo_rente, van: Math.min(na, na + saldo), tot: Math.max(na, na + saldo),
        soort: saldo < 0 ? styles.rentesaldo : styles.optelling, tekst: saldo < 0 ? aftrek(b.saldo_rente) : saldo > 0 ? `+${miljoen(b.saldo_rente)}` : miljoen(0) });
    }
    staven.push({ naam: namen.vrij, van: 0, tot: Number(b.vrij), soort: styles.vrijekas, tekst: teken("vrij") + miljoen(b.vrij), grens: kasgrens(kas, "vrij") });
  }
  const winst = vergelijkbaar && b.groepswinst != null ? Number(b.groepswinst) : undefined;
  const getallen = staven.flatMap(({ van, tot }) => [van, tot]).concat(winst ?? []);
  const hoog = Math.max(0, ...getallen);
  const laag = Math.min(0, ...getallen);
  const x = (w: number) => (w - laag) / (hoog - laag || 1) * 100;
  return <div>
    <h3>{volledig ? `Wat blijft over in ${rij.jaar}?` : `${stand.titel} ${rij.jaar}`} <small className="muted">miljoenen {kas?.valuta}</small></h3>
    <ol className={styles.waterval}>
      {staven.map(({ naam, van, tot, soort, tekst, vak, grens }, i) => {
        const eind = volledig && i === staven.length - 1 ? styles.weind : "";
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
    <p>{winst != null ? <><i className={`${styles.legendastreep} ${styles.rechtop}`}/> {namen.groepswinst} <strong>{miljoen(winst)}</strong> miljoen {kas?.valuta}</>
      : b.groepswinst != null && uitgesloten && <>{namen.groepswinst} {miljoen(b.groepswinst)} miljoen {winstvaluta(kas)} niet in de grafiek: {uitgesloten}</>}</p>
    {stand.uitleg && <p>{stand.uitleg}{stand.status === "grens" && "."}</p>}
    {stand.status === "grens" && !volledig && <p><strong>{namen.vrij} ontbreekt.</strong> {kas?.herkomst?.vrij?.reden}.</p>}
    {beloning}
  </div>;
}

/** Per jaar: de operationele kasstroom, kas na leases en rente en de groepswinst, vanaf één nullijn. */
function Kasjaren({ reeks, vergelijking, namen }: { reeks: Jaar[]; vergelijking: Partial<Kasvergelijking>; namen: Kasnamen }) {
  const naam = (veld: string) => klein(namen[veld] ?? veld);
  const mee = new Set(vergelijking.jaren ?? []);
  const uitgesloten = vergelijking.uitgesloten ?? {};
  // De schaal volgt de vergelijking van de analyse; zonder vergelijkbaar jaar het nieuwste jaar met bedragen.
  const valuta = vergelijking.valuta ?? reeks.findLast(r => r.kas?.bedragen && r.kas.valuta)?.kas?.valuta;
  const getal = (w?: string) => w == null ? undefined : Number(w);
  // Een andere valuta past niet op dezelfde schaal; haar bekende bedragen staan apart. De winst telt alleen
  // in de vergelijkbare jaren van de analyse.
  const kolommen = reeks.map(r => {
    const { jaar, kas } = r;
    const bekend: Record<string, string> = kas?.bedragen ?? {};
    const schaal = kas?.valuta === valuta;
    const b = schaal ? bekend : {};
    return { jaar, oordeel: jaaroordeel(r, vergelijking), op: getal(b.operationeel), vrij: schaal ? getal(kasbedrag(kas, "vrij")) : undefined,
      grens: schaal && kasgrens(kas, "vrij") ? kas?.grenzen?.vrij : undefined, winst: mee.has(jaar) ? getal(b.groepswinst) : undefined,
      groepswinst: getal(bekend.groepswinst), winstvaluta: winstvaluta(kas) ?? "onbekende valuta", maat: schaal ? kas?.kasmaat : undefined,
      buiten: !schaal && Object.keys(bekend).length > 0 ? { valuta: kas?.valuta ?? "onbekende valuta", bekend, kas } : undefined };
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
  const metOordeel = kolommen.some(k => k.oordeel);
  const oordeelStaand = kolom < 68;
  const hoogte = jaarregel + 7 + (!metOordeel ? 0 : oordeelStaand ? 68 : 17);
  const y = (w: number) => kop + (hoog - w) / (hoog - laag || 1) * plot;
  const bedrag = (w?: number) => w == null ? "—" : miljoen(w);
  const zin = (naam: string, w?: number, munt = "") => w == null ? `${naam} ontbreekt` : `${naam} ${miljoen(w)}${munt}`;
  // Een bekende groepswinst buiten de vergelijking is iets anders dan een ontbrekende.
  const winstbedrag = (k: typeof kolommen[number]) => zin(naam("groepswinst"), k.groepswinst, ` miljoen ${k.winstvaluta}`);
  const winstzin = (k: typeof kolommen[number]) => k.winst != null || k.groepswinst == null ? zin(naam("groepswinst"), k.winst)
    : `${winstbedrag(k)}, niet in de vergelijking (${uitgesloten[k.jaar] ?? "niet vergelijkbaar"})`;
  const buiten = (k: typeof kolommen[number], voluit: boolean) => k.buiten && [
    ...(["operationeel", "vrij"] as const)
      .map(veld => {
        const bij = markeringen(k.buiten!.kas, veld);
        return zin(voluit ? naam(veld) : `${naam(veld)} ${circa(bij)}`.trim(), getal(k.buiten!.bekend[veld]), ` miljoen ${k.buiten!.valuta}`)
          + (voluit && bij ? ` (${markering(bij)})` : "");
      }),
    winstbedrag(k)].join(", ");
  // De uitgesloten winst van de getoonde kasjaren, per reden met elk bekend bedrag in zijn eigen valuta.
  const nietGetoond = (jaren: string, reden: string) => {
    const bekend = kolommen.filter(k => !k.buiten && k.groepswinst != null && uitgesloten[k.jaar] === reden);
    return `${jaren} · ${namen.groepswinst} niet in de grafiek · ${reden}${bekend.length ? ` · ${bekend.map(k =>
      `${k.jaar}: ${miljoen(k.groepswinst)} miljoen ${k.winstvaluta}`).join(", ")}` : ""}`;
  };
  // Tooltip en schermlezer: elk voorbehoud en het oordeel voluit.
  const bij = (k: typeof kolommen[number]) => [...voorbehoud(k.maat, valuta),
    k.oordeel && (conclusie(k.maat)?.toLowerCase() ?? "conclusie open"), markering(k.maat?.markeringen)].filter(Boolean).join(" · ");
  const perJaar = kolommen.map(k => k.buiten
    ? `${k.jaar}: buiten de schaal, in ${k.buiten.valuta}: ${buiten(k, true)}`
    : `${k.jaar}: ${zin(naam("operationeel"), k.op)}, ${zin(`${naam("vrij")}${k.grens ? ` ${k.grens.soort}` : ""}`, k.vrij)}${bij(k) ? ` (${bij(k)})` : ""}, ${winstzin(k)}`);

  return <div id="kasjaren">
    <h3>Kas en {naam("groepswinst")} per jaar {valuta && <small className="muted">miljoenen {valuta}</small>}</h3>
    {waarden.length > 0 && <>
      <AlleenScherm><p className={styles.legenda}>
        <span><i className={styles.kasstroom}/>{namen.operationeel}</span>
        <span><i className={styles.vrijekas}/><strong>{namen.vrij}</strong></span>
        {kolommen.some(k => (k.vrij ?? 0) < 0) && <span><i className={styles.investering}/>Negatieve {naam("vrij")}</span>}
        {kolommen.some(k => k.grens) && <span><i className={styles.kasgrens}/>≤ hoogstens: alleen een bovengrens bekend</span>}
        {kolommen.some(k => k.winst != null) && <span><i className={styles.winstmerk}/>{namen.groepswinst}{kolommen.some(k => (k.winst ?? 0) < 0) && " · onder de nullijn is verlies"}</span>}
      </p></AlleenScherm>
      <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.kasjaren} role="img"
        aria-label={`Kas en ${naam("groepswinst")} per jaar in miljoenen ${valuta}. ${perJaar.join(". ")}.`}>
        <defs><pattern id="kas-negatief" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
        </pattern></defs>
        {kolommen.map(({ jaar, op, vrij, grens, winst, maat, oordeel, buiten: anders }, i) => {
          const midden = (i + 0.5) * kolom;
          const nieuwste = i === kolommen.length - 1;
          const [breedOp, breedVrij] = [kolom * 0.6, kolom * 0.3];
          return <g key={jaar}>
            <title>{perJaar[i]}</title>
            {nieuwste && <rect x={i * kolom} y={0} width={kolom} height={hoogte} rx={8} className={styles.nieuwstejaar}/>}
            {anders ? <text x={midden} y={30} textAnchor="middle">{anders.valuta}</text> : staand ? <>
              <text transform={`translate(${midden - 3} ${kop - 8}) rotate(-90)`}>{bedrag(op)}</text>
              <text transform={`translate(${midden + 11} ${kop - 8}) rotate(-90)`} className={styles.vet}>{grens && "≤ "}{circa(maat?.markeringen)}{bedrag(vrij)}</text>
            </> : <>
              <text x={midden} y={14} textAnchor="middle">{bedrag(op)}</text>
              <text x={midden} y={30} textAnchor="middle" className={styles.vet}>{grens && "≤ "}{circa(maat?.markeringen)}{bedrag(vrij)}</text>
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
            {metOordeel && (oordeelStaand && oordeel
              ? <text transform={`translate(${midden + 4} ${jaarregel + 7}) rotate(-90)`} textAnchor="end" className={styles.oordeel}>{oordeel}</text>
              : <text x={midden} y={jaarregel + 17} textAnchor="middle" className={styles.oordeel}>{oordeel ?? "—"}</text>)}
          </g>;
        })}
        <line x1={0} x2={breed} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
      </svg>
    </>}
    {kolommen.filter(k => k.buiten).map(k => <p key={k.jaar}>{k.jaar} · Buiten de schaal, andere valuta dan {valuta} · {buiten(k, false)}
      {uitgesloten[k.jaar] && ` · Niet in de vergelijking · ${uitgesloten[k.jaar]}`}</p>)}
    {perTekst(kolommen.flatMap(({ jaar, buiten }) => uitgesloten[jaar] && !buiten ? [[String(jaar), uitgesloten[jaar]] as [string, string]] : []))
      .map(([jaren, reden]) => <p key={reden}>{nietGetoond(jaren, reden)}</p>)}
  </div>;
}

/** De som over de periode als één balk van 100: van de operationele kasstroom via de uitgaven naar de eindstand. */
function Periode({ dekking, namen }: { dekking: Periodecijfers["kas_per_winst"]; namen: Kasnamen }) {
  const { totalen, verdeling, valuta, jaren = [], kasmaat } = dekking;
  if (!totalen) return null;
  type Deel = keyof NonNullable<typeof verdeling>;
  // Tellen jaren met een bovengrens mee, dan zijn ook de totalen en hun aandelen een grens.
  const grens = (veld: string) => dekking.grens?.velden[veld] ? `${dekking.grens.velden[veld]} ` : "";
  const teken = (veld: string) => circa(dekking.bedragmarkeringen?.[veld]);
  const winst = verdeling && Number(verdeling.groepswinst);
  const binnen = winst != null && winst >= 0 && winst <= 100;
  const deel = (k: Deel) => Number(verdeling?.[k] ?? 0);
  const pct = (k: Deel) => `${punt(deel(k), 0)}%`;
  const saldo = Number(totalen.saldo_rente ?? 0);
  const naam = (k: string) => klein(namen[k] ?? k);
  const soorten: [Deel, string | undefined][] = [["vrij", styles.vrijekas], ["investeringen", styles.investering], ["leases", styles.lease],
    ["saldo_rente", styles.rentesaldo]];
  const delen = soorten.filter(([k]) => deel(k) > 0);
  // Elke post met zijn betekenis uit de analyse: een aandeel (ook nul), ontbrekend of al verwerkt.
  const legenda = soorten.map(([k, soort]) => {
    const stand = k === "leases" || k === "saldo_rente" ? poststand(kasmaat, k, namen).join(", ") : "";
    if (totalen[k] == null) return { k, soort: styles.leeg, tekst: `${naam(k)} ${stand || "ontbreekt"}` };
    const opgeteld = k === "saldo_rente" && saldo > 0;
    return { k, soort: opgeteld ? styles.optelling : soort,
      tekst: `${naam(k)} ${opgeteld ? `+${pct("optelling")} opgeteld` : `${grens(k)}${teken(k)}${pct(k)}`}${stand && ` (${stand})`}` };
  });
  return <div className={styles.periodebalk}>
    <h3>Waar ging de {naam("operationeel")} heen? <small className="muted">{jarenreeks(jaren)} · {miljoen(totalen.operationeel)} miljoen {valuta}
      {saldo > 0 && ` plus ${miljoen(saldo)} ${naam("saldo_rente")}`}</small></h3>
    {verdeling ? <>
      <AlleenScherm><div className={styles.somvak}>
        {deel("optelling") > 0 && <div className={styles.som} role="img"
          aria-label={`${namen.operationeel} plus ${naam("saldo_rente")} ${pct("optelling")}`}>
          <i className={styles.kasstroom} style={{ width: `${100 - deel("optelling")}%` }}/>
          <i className={styles.optelling} style={{ width: `${verdeling.optelling}%` }}/>
        </div>}
        <div className={styles.som} role="img" aria-label={`Van de ${naam("operationeel")}: ${delen.map(([k]) =>
          `${naam(k)} ${grens(k)}${pct(k)}${teken(k) && " (geschat)"}`).join(", ")}`}>
          {delen.map(([k, soort]) => <i key={k} className={soort} style={{ width: `${verdeling[k]}%` }}/>)}
        </div>
        {binnen && <i className={styles.somwinst} style={{ left: `${winst}%` }}/>}
      </div></AlleenScherm>
      <ul className={styles.somlegenda}>
        {legenda.map(({ k, soort, tekst }) => <li key={k}><i className={`${styles.blokje} ${soort}`}/> {groot(tekst)}</li>)}
        <li><i className={`${styles.legendastreep} ${styles.rechtop}`}/> {namen.groepswinst} {pct("groepswinst")}{!binnen && ", buiten de balk"}</li>
      </ul>
    </> : <p>{grens("vrij")}{teken("vrij")}{miljoen(totalen.vrij)} {naam("vrij")} na {grens("investeringen")}{miljoen(totalen.investeringen)}
      {" "}{naam("investeringen")}, {(["leases", "saldo_rente"] as const).map(k => {
        const stand = poststand(kasmaat, k, namen).join(", ");
        return totalen[k] == null ? `${naam(k)} ${stand || "ontbreekt"}` : `${teken(k)}${miljoen(totalen[k])} ${naam(k)}${stand && ` (${stand})`}`;
      }).join(" en ")}. Geen balk: {dekking.verdeling_reden}</p>}
    {dekking.grens && <p>Alleen een bovengrens bekend in {jarenreeks(dekking.grens.jaren)}. Daarom zijn de som en het percentage hoogstens.</p>}
  </div>;
}
