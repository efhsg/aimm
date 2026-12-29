import { Rij, Winstbron, miljoenbedrag, uitPosten, type Feit } from "./prijstabel";
import { useBreedte } from "./verdienkracht/grafieken";
import { Tegel } from "./verdienkracht/kerncijfers";
import { afleiding, circa, geschat, markering, ontbrekendeBetalingen, rendementteken, voorbehoud } from "./verdienkracht/kasmaat";
import type { Kasmaat } from "./verdienkracht/model";
import { dag, groot, jarenreeks, klein, metTeken, miljoen, miljoenen, opsomming, perAandeel, percentage, perTekst, punt, terugvalzin } from "./verdienkracht/notatie";
import { Sluiting, bedragsom, procentsom, sluitzin } from "./verdienkracht/optelsom";
import { Bespreek } from "./dialoog/kaarten";
import { AlleenScherm, AlleenTekst } from "./tekstvorm";
import styles from "./verdienkracht.module.css";

type Grens = "minstens" | "hoogstens";
/** Een uitkomst met zo nodig de kant waarnaar zij begrensd is, of waarom zij open is. */
type Uitkomst = { waarde?: string; grens?: Grens; grens_reden?: string; reden?: string };
type Kas = Uitkomst & { valuta?: string; kasmaat?: Kasmaat };
type Aandeel = Uitkomst & { niet_zinvol?: boolean };
/** Een betaald bedrag. `mogelijk`: posten waarin een niet gemelde betaling kan zitten. */
type Deel = Uitkomst & { feiten?: (Feit & { teken?: number })[]; bevestiging?: Feit[]; mogelijk?: Feit[]; uitleg?: string; verslag?: string };
type Jaar = {
  jaar: number; eind?: string; valuta?: string; dividend: Deel; inkoop: Deel; som: Uitkomst; kas: Kas;
  /** Kas min uitkering. Zonder `bewijst` staat geen overschot en geen tekort vast. */
  verschil: Uitkomst & { bewijst?: "overschot" | "tekort" }; van_de_kas: Aandeel;
};
export type Rekendag = { datum?: string; koers?: string; wisselkoers?: string | null; terugval?: string; beurswaarde?: string; koersvaluta?: string;
  /** Waarom de beurswaarde, en dus elk rendement erop, een schatting is. */
  geschat?: string };
export type Uitkering = { reden: string } | {
  reden?: undefined; jaren: Jaar[];
  rendement: Uitkomst & Rekendag & { dividend?: Uitkomst; inkoop?: Uitkomst };
  /** `apart`: jaren met alleen een bovengrens voor de kas, naast jaren met een bedrag. */
  periode: Aandeel & { jaren: number[]; apart: number[]; uitgesloten: Record<string, string>; kas?: Kas; som?: Uitkomst };
  /** De jaren waarin vaststaat dat de uitkering groter was dan de kas. */
  groter: number[];
};
type Kasrendement = { waarde?: string; geschat?: string; jaar?: number; grens?: string; kasmaat?: Kasmaat; gemiddeld?: { waarde?: string; kasmaat?: Kasmaat } };

const SOORTEN = ["dividend", "inkoop"] as const;
const GROEP = "Kas van de hele groep; dividend aan minderheidsaandeelhouders is er niet van afgetrokken";
const TEKEN = { minstens: "≥ ", hoogstens: "≤ " };
const met = (grens: string | undefined, tekst: string) => grens ? `${grens} ${tekst}` : tekst;
const kort = (u: Uitkomst, tekst: string) => u.grens ? TEKEN[u.grens] + tekst : tekst;
const kasgetal = (k: Kas) => `${circa(k.kasmaat?.markeringen)}${miljoen(k.waarde)}`;
const verschilgetal = (j: Jaar) => `${circa(j.kas.kasmaat?.markeringen)}${metTeken(Number(j.verschil.waarde), miljoen(j.verschil.waarde).replace(/^\u2212/, ""))}`;
export const vanDeKas = (a: Aandeel, kas: Kas) => met(a.grens, `${circa(kas.kasmaat?.markeringen)}${percentage(Number(a.waarde), 0)}%`);
/** Dividend en inkoop met hun grens, of dat zij open zijn; de eenheid staat één keer als beide bekend zijn. */
function delen(j: Jaar) {
  const beide = SOORTEN.every(s => j[s].waarde != null);
  return opsomming.format(SOORTEN.map(s => j[s].waarde == null ? `${s} open`
    : `${s} ${met(j[s].grens, miljoen(j[s].waarde))}${beide && s === "dividend" ? "" : ` miljoen ${j.valuta}`}`));
}

/** Wat het laatste boekjaar uitkeerde tegenover de beurswaarde, met het kasrendement op dezelfde schaal. */
export function Uitkeringsrendement({ u, kas: k, kasnaam, koersdag }: { u: Uitkering; kas: Kasrendement; kasnaam: string; koersdag?: string }) {
  if (u.reden !== undefined) return <Tegel naam="Uitkeringsrendement" getal={<Ontbreekt/>} vergelijking={u.reden} status={[]}/>;
  const { rendement: r } = u;
  const j = u.jaren.at(-1)!;
  const aandeel = j.van_de_kas;
  const maat = j.kas.kasmaat;
  const bedragen = SOORTEN.some(s => j[s].waarde != null) && delen(j);
  const tegenKas = aandeel.waarde != null ? `${vanDeKas(aandeel, j.kas)} van de ${klein(kasnaam)}`
    : aandeel.niet_zinvol && `${j.kas.grens ?? ""} ${kasgetal(j.kas)} miljoen ${j.kas.valuta} ${klein(kasnaam)}`.trim();
  const percentages = opsomming.format(SOORTEN.map(s => r[s]?.waarde == null ? `${s} open` : `${met(r[s].grens, punt(r[s].waarde))}% ${s}`));
  return <Tegel naam="Uitkeringsrendement" periode={`uitkering ${j.jaar}`}
    getal={r.waarde == null ? <Ontbreekt/>
      : <strong>{r.grens && <small>{r.grens} </small>}{r.geschat && "≈ "}{punt(r.waarde)}%</strong>}
    beeld={r.waarde != null && <Balk r={r} kas={k}/>}
    vergelijking={<>
      {r.waarde == null && r.reden && <>{r.reden}<br/></>}
      {[r.waarde == null ? bedragen : percentages, tegenKas].filter(Boolean).join(" · ")}</>}
    status={[
      r.waarde != null && r.terugval && terugvalzin(r.datum!, koersdag!),
      r.waarde != null && r.geschat && `≈: ${r.geschat}`,
      r.waarde != null && sluitzin([procentsom(r.waarde, SOORTEN.flatMap(s => r[s]?.waarde ?? []))]),
      ...deelredenen(j),
      ...tegenKas ? [geschat(maat?.markeringen) && "≈ van de kas: geschat", afleiding(maat?.markeringen), ...voorbehoud(maat, j.kas.valuta),
        j.kas.grens_reden && klein(j.kas.grens_reden), klein(GROEP)]
        // Is een deel van de uitkering open, dan staat die reden er al.
        : [aandeel.reden && aandeel.reden !== j.som.reden && `verhouding tot de kas open: ${klein(zonderEindpunt(aandeel.reden))}`]]}/>;
}

const Ontbreekt = () => <span className={styles.ontbreekt}>Ontbreekt</span>;
const zonderEindpunt = (tekst: string) => tekst.replace(/\.$/, "");
/** Waarom dividend of inkoop open of begrensd is; geldt voor beide dezelfde reden, dan één keer. */
const deelredenen = (j: Jaar) => j.dividend.reden && j.dividend.reden === j.inkoop.reden ? [deelreden("dividend en inkoop", j.dividend)]
  : SOORTEN.map(s => deelreden(s, j[s]));
const deelreden = (soort: string, d: Deel) => (d.grens_reden || d.reden)
  && `${soort} ${d.grens ?? "open"}: ${klein(zonderEindpunt((d.grens_reden ?? d.reden)!))}`;

const [BALK, HOOG] = [32, 22];
/** De breedte van een tekst in de balk, ruim geschat. */
const breedte = (tekst: string) => tekst.length * 6.8;

/** Dividend donker en inkoop licht vanaf nul; de streeplijnen zijn het kasrendement van het jaar en dat met de gemiddelde kas. */
function Balk({ r, kas: k }: { r: { dividend?: Uitkomst; inkoop?: Uitkomst; waarde?: string }; kas: Kasrendement }) {
  const [svg, breed] = useBreedte(380, 240);
  const vlakken = SOORTEN.flatMap(soort => Number(r[soort]?.waarde ?? 0) > 0 ? [{ soort, waarde: Number(r[soort]!.waarde), grens: r[soort]!.grens }] : []);
  // Een kasrendement onder nul staat in zijn eigen tegel; op deze schaal vanaf nul heeft het geen plek.
  const lijnen = [
    { naam: `kas ${k.jaar}`, waarde: k.waarde, grens: k.grens, maat: k.kasmaat, y: 14 },
    { naam: "gemiddelde kas", waarde: k.gemiddeld?.waarde, grens: k.gemiddeld?.kasmaat?.grens, maat: k.gemiddeld?.kasmaat, y: 82 },
  ].flatMap(l => Number(l.waarde ?? 0) > 0 ? [{ ...l, waarde: Number(l.waarde),
    tekst: `${l.naam} ${met(l.grens, `${rendementteken(k.geschat, l.maat)}${punt(l.waarde!)}%`)}` }] : []);
  const max = Math.max(...vlakken.map((_, i) => vlakken.slice(0, i + 1).reduce((s, v) => s + v.waarde, 0)), ...lijnen.map(l => l.waarde));
  if (!(max > 0)) return null;
  const x = (w: number) => 1 + w / max * (breed - 4);
  const plek = (l: { waarde: number; tekst: string }) => Math.max(0, Math.min(x(l.waarde) + 4, breed - breedte(l.tekst)));
  let begin = 0;
  return <svg ref={svg} viewBox={`0 0 ${breed} 88`} height={88} className={styles.index} role="img"
    aria-label={`Percentage van de beurswaarde vanaf nul. ${groot([...vlakken.map(v => `${v.soort} ${met(v.grens, punt(v.waarde))}%`), ...lijnen.map(l => l.tekst)].join(", "))}.`}>
    {vlakken.map(v => {
      const van = x(begin);
      const lang = x(begin += v.waarde) - van;
      const tekst = `${v.soort} ${v.grens ? TEKEN[v.grens] : ""}${punt(v.waarde)}%`;
      return <g key={v.soort}>
        <rect x={van} y={BALK} width={Math.max(1, lang - 1)} height={HOOG} className={`${v.soort === "dividend" ? styles.kas_vrij : styles.inkoop} ${v.grens ? styles.kas_grens : ""}`}/>
        {lang > breedte(tekst) + 10 && <text x={van + 6} y={BALK + 15} className={v.soort === "dividend" && !v.grens ? styles.opdonker : styles.oplicht}>{tekst}</text>}
      </g>;
    })}
    {lijnen.map(l => <g key={l.naam}>
      <line x1={x(l.waarde)} x2={x(l.waarde)} y1={BALK - 12} y2={BALK + HOOG + 12} className={styles.minigemiddeld}/>
      <text x={plek(l)} y={l.y}>{l.tekst}</text>
    </g>)}
    {!lijnen.some(l => l.y === 82 && plek(l) < 28) && <text x={0} y={82}>0%</text>}
  </svg>;
}

/** Per boekjaar wat er van de kas overbleef na dividend en inkoop, en het deel van de kas over de hele periode. */
export function Uitkeringskaart({ u, naam, kasnaam }: { u: Uitkering; naam: string; kasnaam: string }) {
  return <div className="card">
    <div className="card-h"><h2>Draagt de kas de uitkering?</h2>
      {u.reden === undefined && <span className="muted">{kasnaam} min dividend en inkoop{valutaVan(u.jaren) && ` · miljoenen ${valutaVan(u.jaren)}`}</span>}<Bespreek kaart="uitkering"/></div>
    {u.reden !== undefined ? <div className="card-b"><p><strong>Open.</strong> {u.reden}</p></div> : <Kaartinhoud u={u} naam={naam} kasnaam={kasnaam}/>}
  </div>;
}

const valutaVan = (jaren: Jaar[]) => jaren.findLast(j => j.verschil.waarde != null)?.valuta;

function Kaartinhoud({ u: { jaren, periode: p, groter }, naam, kasnaam }: { u: Exclude<Uitkering, { reden: string }>; naam: string; kasnaam: string }) {
  const valuta = valutaVan(jaren);
  const maat = p.kas?.kasmaat ?? jaren.findLast(j => j.verschil.waarde != null)?.kas.kasmaat;
  const kasreden = (j: Jaar) => j.kas.reden && `kas open: ${klein(zonderEindpunt(j.kas.reden))}`;
  const regels = perTekst(jaren.flatMap(j => [kasreden(j), ...deelredenen(j),
    // De kas en de uitkering zijn er wel, maar hun grenzen werken elkaar tegen.
    j.verschil.reden && !j.kas.reden && !j.som.reden && `verschil open: ${klein(zonderEindpunt(j.verschil.reden))}`]
    .flatMap(tekst => tekst ? [[String(j.jaar), tekst] as [string, string]] : [])));
  const apart = jaren.filter(j => p.apart.includes(j.jaar));
  const buiten = Object.entries(p.uitgesloten).filter(([jaar, reden]) => {
    const j = jaren.find(rij => String(rij.jaar) === jaar);
    return reden !== j?.kas.reden && reden !== j?.som.reden;
  });
  const stil = Object.keys(p.uitgesloten).filter(jaar => !buiten.some(([b]) => b === jaar));
  const afgeleid = SOORTEN.flatMap(s => {
    const welke = jaren.filter(j => uitPosten(j[s].feiten)).map(j => j.jaar);
    return welke.length ? [`${s} (${jarenreeks(welke)})`] : [];
  });
  const kasregels = maat ? [geschat(maat.markeringen) && "≈: de kas is geschat", afleiding(maat.markeringen),
    p.kas ? ontbrekendeBetalingen(maat, p.jaren.length) : ontbrekendeBetalingen(maat, 1), ...voorbehoud({ ...maat, voor: [] }, valuta)].filter(Boolean) : [];
  return <>
    <div className="card-b">
      {valuta ? <>
        <AlleenScherm><p className={styles.legenda}>
          {jaren.some(j => j.verschil.bewijst === "overschot") && <span><i className={styles.vrijekas}/>Overschot</span>}
          {jaren.some(j => j.verschil.bewijst === "tekort") && <span><i className={styles.investering}/>Tekort</span>}
          {jaren.some(j => j.verschil.grens && !j.verschil.bewijst) && <span><i className={styles.kasgrens}/>Geen bewezen overschot of tekort</span>}
          {jaren.some(j => j.verschil.grens) && <span>{opsomming.format([...new Set(jaren.flatMap(j => j.verschil.grens ?
            [`${TEKEN[j.verschil.grens]}${j.verschil.grens}`] : []))])}: alleen een grens bekend</span>}
        </p></AlleenScherm>
        <Verschilstaven jaren={jaren} valuta={valuta}/>
        <Sluiting sommen={jaren.flatMap(j => j.verschil.waarde == null ? [] : [bedragsom(j.valuta, j.verschil.waarde,
          [j.kas.waarde!, ...uitgekeerd(j).map(d => -Number(d.waarde))])])}/>
        <p>{p.waarde != null ? `Over ${jarenreeks(p.jaren)} keerde ${naam} ${vanDeKas(p, p.kas!)} van de kas uit: ${
          met(p.som!.grens, miljoen(p.som!.waarde))} van ${met(p.kas!.grens, kasgetal(p.kas!))}.` : <><strong>Verhouding over de periode open.</strong> {p.reden}
          {p.som?.waarde != null && ` Over ${jarenreeks(p.jaren)}: ${met(p.som.grens, miljoen(p.som.waarde))} uitgekeerd tegenover ${
            met(p.kas!.grens, kasgetal(p.kas!))} kas.`}</>}
          {groter.length > 0 && ` In ${jarenreeks(groter)} was de uitkering groter dan de kas.`}</p>
      </> : <>
        <p><strong>Open.</strong> Voor geen enkel jaar staat het verschil of een grens daarvan vast.</p>
        {jaren.map(j => <p key={j.jaar}><strong>{j.jaar}</strong> · {[j.kas.waarde != null ? `kas ${met(j.kas.grens, kasgetal(j.kas))} miljoen ${j.kas.valuta}` : "kas open",
          delen(j)].join(" · ")}</p>)}
      </>}
      {apart.map(j => <p key={j.jaar}><strong>{j.jaar} staat apart</strong> · kas {met(j.kas.grens, kasgetal(j.kas))} miljoen {j.kas.valuta} en {
        met(j.som.grens, miljoen(j.som.waarde))} uitgekeerd{j.kas.grens_reden && `: ${klein(zonderEindpunt(j.kas.grens_reden))}`}. De som telt dit jaar niet mee.</p>)}
      {valuta && stil.length > 0 && p.jaren.length > 0 && <p><strong>{jarenreeks(stil)}</strong> · {stil.length > 1 ? "tellen" : "telt"} niet mee in de som.</p>}
      {perTekst(buiten).map(([welke, reden]) => <p key={reden}><strong>{welke}</strong> · telt niet mee in de som: {klein(reden)}</p>)}
      {regels.map(([welke, reden]) => <p key={reden} className="muted"><strong>{welke}</strong> · {reden}</p>)}
      {afgeleid.length > 0 && <AlleenTekst><p>Afgeleid uit meerdere posten van het verslag: {afgeleid.join("; ")}.</p></AlleenTekst>}
      <p className="muted">{[...kasregels.map(t => groot(t as string)), GROEP, "AIMM meldt het verschil, niet waar het vandaan kwam"].join(". ")}.</p>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van kas en uitkering per jaar</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>{kasnaam} min dividend en inkoop per boekjaar</caption>
        <tbody>{jaren.toReversed().map(j => <Jaarrijen key={j.jaar} j={j} kasnaam={kasnaam} compleet/>)}</tbody>
      </table></div>
    </details>
  </>;
}

/** Dicht of gearceerd is bewezen, licht niet; een gestreepte rand is een grens. */
const staafstijl = ({ bewijst, grens }: Jaar["verschil"]) => [bewijst === "tekort" ? styles.uitkeringstekort : styles.kas_vrij,
  grens && (bewijst ? styles.gestreept : styles.kas_grens)].filter(Boolean).join(" ");

const [PLOT, RIJ] = [130, 74];

/** Of de uitkering als één som in beeld staat. Heeft ook de kas een bovengrens, dan telt in het verschil alleen het deel dat vaststaat;
    daarvoor staan de delen apart. */
const inSom = (j: Jaar) => j.som.waarde != null && !SOORTEN.some(s => j[s].reden) && !(j.kas.grens && j.som.grens);
/** De getoonde bedragen die in kas min uitkering meetellen. */
const uitgekeerd = (j: Jaar) => inSom(j) ? [j.som] : SOORTEN.map(s => j[s]).filter(d => d.waarde != null && !d.grens);

/** Staand een staaf per jaar vanaf de nullijn; liggend, met een regel per jaar, zodra kas en uitkering niet onder een staaf passen. */
function Verschilstaven({ jaren, valuta }: { jaren: Jaar[]; valuta: string }) {
  const [svg, breed] = useBreedte(640);
  const ligt = breed / jaren.length < 150;
  const rijen = jaren.map(j => {
    const past = j.verschil.waarde != null && j.valuta === valuta;
    const eenheid = j.valuta && j.valuta !== valuta ? ` ${j.valuta}` : "";
    return { j, waarde: past ? Number(j.verschil.waarde) : undefined, regels: [
      j.kas.waarde == null ? "kas open" : `kas ${kort(j.kas, kasgetal(j.kas))}${eenheid}`,
      ...inSom(j) ? [`uitgekeerd ${kort(j.som, miljoen(j.som.waarde))}${eenheid}`]
        : SOORTEN.map(s => j[s].waarde == null ? `${s} open` : `${s} ${kort(j[s], miljoen(j[s].waarde))}${eenheid}`)] };
  });
  const waarden = rijen.flatMap(r => r.waarde ?? []);
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  const bereik = hoog - laag || 1;
  // Het verschil staat voorbij het einde van de staaf; daarvoor blijft aan beide kanten ruimte vrij.
  const [voor, na] = ligt ? [laag < 0 ? 118 : 44, hoog > 0 ? 82 : 8] : [22, laag < 0 ? 22 : 6];
  const lengte = (ligt ? breed : voor + PLOT + na) - voor - na;
  const op = (w: number) => ligt ? voor + (w - laag) / bereik * lengte : voor + (hoog - w) / bereik * lengte;
  const kolom = breed / rijen.length;
  const onder = voor + PLOT + na;
  const meeste = Math.max(...rijen.map(r => r.regels.length));
  const hoogte = ligt ? rijen.length * RIJ : onder + 32 + meeste * 16;
  const zin = ({ j, regels }: typeof rijen[number]) => `${j.jaar}: ${j.verschil.waarde == null ? "verschil open"
    : `${met(j.verschil.grens, verschilgetal(j))}${j.verschil.bewijst ? `, ${j.verschil.bewijst}` : ""}`}, ${regels.join(", ")}`;
  return <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} height={hoogte} className={styles.index} role="img"
    aria-label={`Kas min uitkering per boekjaar in miljoenen ${valuta}. ${rijen.map(zin).join(". ")}.`}>
    <defs><pattern id="uitkering-tekort" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="6" height="6" className={styles.arcering_grond}/><rect width="3" height="6" className={styles.arcering}/>
    </pattern></defs>
    {rijen.map(({ j, waarde, regels }, i) => {
      const nieuwste = i === rijen.length - 1;
      const midden = ligt ? i * RIJ + 20 : (i + 0.5) * kolom;
      const min = waarde != null && waarde < 0;
      const eind = waarde == null ? 0 : op(waarde);
      const lang = Math.max(3, Math.abs(eind - op(0)));
      const staaf = ligt ? { x: min ? op(0) - lang : op(0), y: midden - 11, width: lang, height: 22 }
        : { x: midden - Math.min(90, kolom * 0.45) / 2, y: min ? op(0) : op(0) - lang, width: Math.min(90, kolom * 0.45), height: lang };
      return <g key={j.jaar}>
        {nieuwste && <rect {...ligt ? { x: 0, y: i * RIJ, width: breed, height: RIJ } : { x: i * kolom, y: 0, width: kolom, height: hoogte }} rx={8} className={styles.nieuwstejaar}/>}
        {waarde == null ? <>
          <rect className={styles.ontbreekvlak} {...ligt ? { x: 44, y: midden - 11, width: breed - 48, height: 22 } : { x: midden - kolom * 0.35, y: voor, width: kolom * 0.7, height: PLOT - na }}/>
          <text x={ligt ? (44 + breed) / 2 : midden} y={ligt ? midden + 4 : voor + PLOT / 2} textAnchor="middle" className={styles.ontbreektekst}>
            {j.verschil.waarde == null ? "open" : `${kort(j.verschil, verschilgetal(j))} ${j.valuta}`}</text>
        </> : <>
          <rect {...staaf} className={staafstijl(j.verschil)}/>
          <text x={ligt ? eind + (min ? -6 : 6) : midden} y={ligt ? midden + 4 : min ? eind + 15 : eind - 7} textAnchor={!ligt ? "middle" : min ? "end" : "start"}
            className={styles.vet}>{kort(j.verschil, verschilgetal(j))}</text>
        </>}
        <text x={ligt ? 6 : midden} y={ligt ? midden + 4 : onder + 18} textAnchor={ligt ? "start" : "middle"} className={nieuwste ? styles.vet : styles.naam}>{j.jaar}</text>
        {(ligt ? [regels.slice(0, 1).concat(regels.length < 3 ? regels.slice(1) : []).join(" · "), ...regels.length > 2 ? [regels.slice(1).join(" · ")] : []] : regels)
          .map((regel, n) => <text key={regel} x={ligt ? 6 : midden} y={ligt ? midden + 28 + n * 15 : onder + 36 + n * 16} textAnchor={ligt ? "start" : "middle"}>{regel}</text>)}
      </g>;
    })}
    {/* Liggend alleen ter hoogte van de staven: de regels eronder lopen over de volle breedte. */}
    {ligt ? rijen.map(({ j, waarde }, i) => waarde != null && <line key={j.jaar} x1={op(0)} x2={op(0)} y1={i * RIJ + 4} y2={i * RIJ + 36} className={styles.nullijn}/>)
      : <line x1={0} x2={breed} y1={op(0)} y2={op(0)} className={styles.nullijn}/>}
  </svg>;
}

/** Dividend, inkoop en hun som van één boekjaar met de herkomst; `compleet` ook de kas en het verschil. */
const deelnaam = (soort: typeof SOORTEN[number], jaar: number) => `${soort === "dividend" ? "Betaald dividend" : "Betaalde inkoop van eigen aandelen"} ${jaar}`;

export function Jaarrijen({ j, kasnaam, compleet }: { j: Jaar; kasnaam: string; compleet?: boolean }) {
  const bedrag = (u: Uitkomst, valuta = j.valuta) => u.waarde != null && met(u.grens, `${miljoenbedrag(u.waarde)} ${valuta}`);
  const [uitgekeerd, kas] = [`Uitgekeerd ${j.jaar}`, `${kasnaam} ${j.jaar}`];
  return <>
    {SOORTEN.map(s => <Deelrij key={s} naam={deelnaam(s, j.jaar)} d={j[s]} bedrag={bedrag(j[s])}
      bij={s === "dividend" ? "aan aandeelhouders van de moedermaatschappij" : "vóór verrekening van uitgifte"}/>)}
    <Rij status="berekend" naam={uitgekeerd} uit={SOORTEN.map(s => ["uitkering", deelnaam(s, j.jaar)])} bij="dividend + inkoop" bedrag={bedrag(j.som)} reden={j.som.waarde == null ? "Geen bruikbare som: zie dividend en inkoop." : undefined}/>
    {compleet && <>
      <Rij status="berekend" naam={kas} uit={[["kas", kasnaam, j.jaar]]} bij={markering(j.kas.kasmaat?.markeringen)} geschat={geschat(j.kas.kasmaat?.markeringen)} bedrag={bedrag(j.kas, j.kas.valuta)} reden={j.kas.reden}
        stappen={[...voorbehoud(j.kas.kasmaat, j.kas.valuta), j.kas.grens_reden]}/>
      <Rij status="berekend" naam={`Kas min uitkering ${j.jaar}`} uit={[["uitkering", kas], ["uitkering", uitgekeerd]]} bedrag={bedrag(j.verschil)} reden={j.verschil.waarde == null ? "Open: zie de bedragen hierboven." : undefined}
        stappen={[j.kas.grens && j.som.grens === "hoogstens" && j.verschil.waarde != null && "Bovengrens van de kas min alleen het deel van de uitkering dat vaststaat."]}/>
    </>}
    <Rij status="berekend" naam={`Uitgekeerd deel van de kas ${j.jaar}`} uit={[["uitkering", uitgekeerd], ["uitkering", kas]]} reden={j.van_de_kas.reden} geschat={geschat(j.kas.kasmaat?.markeringen)}
      bedrag={j.van_de_kas.waarde && met(j.van_de_kas.grens, `${circa(j.kas.kasmaat?.markeringen)}${punt(j.van_de_kas.waarde, 2)}%`)}/>
  </>;
}

function Deelrij({ naam, bij, d, bedrag }: { naam: string; bij: string; d: Deel; bedrag: string | false }) {
  const bronnen = [["", d.feiten], ["Bevestigd door", d.bevestiging], ["Kan deze betaling bevatten", d.mogelijk]] as const;
  return <Rij status={uitPosten(d.feiten) ? "afgeleid uit meerdere posten" : "gerapporteerd"} naam={naam} bij={bij} bedrag={bedrag} reden={d.reden} stappen={[d.grens_reden, d.uitleg]}>
    {(d.verslag || bronnen.some(([, feiten]) => feiten?.length)) && <>
      {d.verslag && <p>Volgens {d.verslag}.</p>}
      {bronnen.flatMap(([kop, feiten]) => (feiten ?? []).map((f, i) => <div key={kop + f.begrip + f.referentie + i}>
        {kop && <p><strong>{kop}</strong></p>}{"teken" in f && f.teken === -1 && <p><strong>Afgetrokken</strong></p>}<Winstbron feit={f}/></div>))}
    </>}
  </Rij>;
}

/** De beurswaarde onder beide rendementen, op hun rekendag. */
export const BEURSWAARDE = ["prijsmaatstaven", "Beurswaarde voor het kas- en uitkeringsrendement"] as const;

/** De rijen van de tegel in de tabel van Prijs. */
export function Uitkeringsrijen({ u, kasnaam }: { u: Uitkering; kasnaam: string }) {
  if (u.reden !== undefined) return <Rij naam="Uitkeringsrendement" reden={u.reden}/>;
  const { rendement: r } = u;
  const tekst = (d: Uitkomst) => d.waarde == null ? "open" : met(d.grens, `${punt(d.waarde, 2)}%`);
  return <>
    <Jaarrijen j={u.jaren.at(-1)!} kasnaam={kasnaam}/>
    <Rij status="berekend" uit={[["uitkering", `Uitgekeerd ${u.jaren.at(-1)!.jaar}`], BEURSWAARDE]} naam="Uitkeringsrendement" geschat={!!r.geschat} reden={r.waarde == null ? r.reden : undefined} bij={r.terugval && `berekend op ${dag(r.datum!)}`}
      bedrag={r.waarde && met(r.grens, `${r.geschat ? "≈ " : ""}${punt(r.waarde, 2)}%`)} stappen={[...r.dividend && r.inkoop ? [`dividend ${tekst(r.dividend)}`, `inkoop ${tekst(r.inkoop)}`] : [],
        r.waarde && r.geschat && `≈: ${r.geschat}`]}>
      {r.waarde && <p>Uitgekeerd{r.wisselkoers && " ÷ wisselkoers"} ÷ beurswaarde × 100%, met onafgeronde bedragen.</p>}
    </Rij>
  </>;
}

/** De beurswaarde waartegen kasrendement en uitkeringsrendement zijn berekend. */
export function Rekendagrij({ r, valuta }: { r: Rekendag; valuta?: string }) {
  return r.beurswaarde && <Rij grondslag status="berekend" naam={BEURSWAARDE[1]} bij={`slotkoers en rekendatum ${dag(r.datum!)}`}
    bedrag={`${miljoenbedrag(r.beurswaarde)} ${r.koersvaluta}`} stappen={[
      `slotkoers ${perAandeel(r.koers!, r.koersvaluta!, 8)}`,
      r.wisselkoers && `wisselkoers ${miljoenen.format(Number(r.wisselkoers))} ${valuta} per ${r.koersvaluta}`]}/>;
}
