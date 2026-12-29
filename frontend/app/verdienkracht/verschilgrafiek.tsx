import { afgerond, metTeken, miljoen, ongeveer } from "./notatie";
import { raaktLijn, rondeStap, useBreedte, vrijePlek, type Punt, type Vak } from "./grafieken";
import type { Reeks, Uitkomstcijfer } from "../cijfer";
import { AlleenScherm } from "../tekstvorm";
import styles from "../verdienkracht.module.css";

/** De cijfers van de kaart in hun vaste volgorde. */
export const VELDEN = ["investeringen", "vervanging", "verschil"] as const;
export type Veld = typeof VELDEN[number];
type Lijn = Exclude<Veld, "verschil">;
/** De getallen waarmee het beeld meet; wat het erbij schrijft, staat in `cijfers`. */
type Verschiljaar = { jaar: number; cijfers: Record<Veld, Uitkomstcijfer> } & Partial<Record<Veld, number>>;

const REEKSEN = ["investeringen", "vervanging"] as const;
/** Ruimte tussen punt en verschil, hoogte van een regel op een smal scherm. */
const [AF, RIJ] = [10, 52];
/** Het korte teken voor een grens waar geen woord past. */
const GRENSTEKEN: Record<string, string> = { hoogstens: "≤", minstens: "≥" };
const grensteken = (grens: string) => GRENSTEKEN[grens] ?? grens;

/** Een verschil krijgt een teken; bij een grens staat het woord ervoor en houdt alleen een tekort zijn minteken. */
export const verschiltekst = ({ waarde, grens }: Uitkomstcijfer) => grens ? miljoen(waarde) : metTeken(Number(waarde), afgerond(waarde));

const grensVan = (k: Verschiljaar, veld: Veld) => k[veld] == null ? undefined : k.cijfers[veld].grens;
const punttekst = (k: Verschiljaar, r: Lijn) => ongeveer(k.cijfers[r]) + miljoen(k[r]!);
const bandtekst = (k: Verschiljaar) => ongeveer(k.cijfers.verschil) + verschiltekst(k.cijfers.verschil);

/** Twee lijnen op dezelfde jaren met de band ertussen als verschil. Te smal voor kolommen: elk jaar op een eigen regel. */
export function Verschilgrafiek({ jaren, reeksen, label }: {
  jaren: { jaar: number; cijfers: Record<Veld, Uitkomstcijfer> }[]; reeksen: Record<Veld, Reeks>; label: string;
}) {
  const kolommen: Verschiljaar[] = jaren.map(({ jaar, cijfers }) => ({ jaar, cijfers,
    ...Object.fromEntries(VELDEN.flatMap(veld => cijfers[veld].waarde == null ? [] : [[veld, Number(cijfers[veld].waarde)]])) }));
  /** De breedte van de namen rechts; een lange status krijgt meer. */
  const NAAM = Math.max(190, ...REEKSEN.map(r => (reeksen[r].status?.length ?? 0) * 6.7));
  const [svg, breed] = useBreedte(760);
  const laatste = kolommen.length - 1;
  const waarden = kolommen.flatMap(k => REEKSEN.flatMap(r => k[r] ?? []));
  const [laag, hoog] = [Math.min(...waarden), Math.max(...waarden)];
  // Eén waarde heeft geen verloop om uit te vergroten; dan begint de schaal op nul. De stap volgt het getoonde bereik.
  const begin = hoog === laag ? Math.min(0, laag) : laag;
  const stap = rondeStap((hoog - begin) / 3);
  const bodem = Math.floor(begin / stap) * stap;
  const bereik = hoog - bodem || 1;
  const metGrens = kolommen.some(k => REEKSEN.some(r => grensVan(k, r)));
  const cijfers = (tekst: string[], breedte: number) => Math.max(0, ...tekst.map(t => t.length)) * breedte;
  const asbreed = cijfers(waarden.map(miljoen), 7.3);
  const bedragbreed = cijfers(kolommen.flatMap(k => REEKSEN.flatMap(r => k[r] == null ? [] : punttekst(k, r))), 7.3);
  const verschilbreed = cijfers(kolommen.flatMap(k => k.verschil == null ? [] : bandtekst(k)), 8.5);
  const woord = kolommen.some(k => grensVan(k, "verschil")) ? 56 : 0;
  const volledig = (k?: Verschiljaar) => k?.investeringen != null && k.vervanging != null;
  /** Of het volgende jaar aansluit; over een ontbrekend boekjaar loopt geen lijn. */
  const sluitAan = (i: number) => kolommen[i + 1]?.jaar === kolommen[i]!.jaar + 1;
  const buren = (i: number) => [i > 0 && sluitAan(i - 1) && volledig(kolommen[i - 1]), sluitAan(i) && volledig(kolommen[i + 1])] as const;

  /** Welk deel van de afstand tussen twee jaren nog bij het eerste hoort: tot de lijnen kruisen, anders tot halverwege. */
  const omslag = (a: Verschiljaar, b: Verschiljaar) => {
    const [da, db] = [a.investeringen! - a.vervanging!, b.investeringen! - b.vervanging!];
    return a.cijfers.verschil.betekenis === b.cijfers.verschil.betekenis ? 1 : (da >= 0) !== (db >= 0) ? da / (da - db) : 0.5;
  };
  /** Of een verschil bij zijn eigen jaar blijft en niet in een band met een andere betekenis komt.
      `d` is de verschuiving langs de jaren en `half` de halve maat van de tekst, als deel van de afstand tussen twee jaren. */
  const bijEigenJaar = (i: number, d: number, half: number) => {
    const [vorige, volgende] = buren(i);
    const [voor, na] = [vorige ? omslag(kolommen[i]!, kolommen[i - 1]!) : 1, volgende ? omslag(kolommen[i]!, kolommen[i + 1]!) : 1];
    return Math.abs(d) < 0.5 && (na === 1 || d + half <= na) && (voor === 1 || half - d <= voor);
  };

  /** De getekende lijnstukken van beide reeksen, met de plaats van een waarde volgens `op`. */
  const lijnstukken = (op: (i: number, w: number) => Punt): Punt[][] => REEKSEN.flatMap(r => kolommen.slice(0, -1).flatMap((k, i) => {
    const volgend = kolommen[i + 1]![r];
    return k[r] == null || volgend == null || !sluitAan(i) ? [] : [[op(i, k[r]), op(i + 1, volgend)]];
  }));
  /** Waar het midden van de band ligt op `d` jaren van jaar `i`. */
  const bandmidden = (i: number, d: number) => {
    const [vorige, volgende] = buren(i);
    const k = kolommen[i]!;
    const buur = volgende && d > 0 ? kolommen[i + 1]! : vorige && d < 0 ? kolommen[i - 1]! : k;
    return midden(k) + Math.abs(d) * (midden(buur) - midden(k));
  };

  // Staand: jaren naast elkaar. Passen de bedragen dan niet, dan liggend: jaren onder elkaar.
  const labelbreed = Math.max(bedragbreed, metGrens ? 58 : 0);
  const staandVerschil = Math.max(verschilbreed, woord);
  const plot = 210;
  /** Het nieuwste jaar staat staand alleen in het eindlabel, onder de naam van de reeks. */
  const eindwaarde = (r: Lijn) => {
    const k = kolommen[laatste];
    return k?.[r] == null ? undefined : `${grensVan(k, r) ? `${grensVan(k, r)} ` : ""}${punttekst(k, r)}`;
  };
  // Het eerste punt houdt afstand tot de as, zodat zijn bedrag niet als aslabel leest.
  const [staandLinks, staandRechts] = [asbreed + 34 + labelbreed / 2, Math.max(labelbreed, staandVerschil) / 2 + AF + NAAM];
  const ruimte = (i: number, lengte: number) => volledig(kolommen[i])
    ? Math.abs(kolommen[i]!.investeringen! - kolommen[i]!.vervanging!) / bereik * lengte : Infinity;
  const kolom = (breed - staandLinks - staandRechts) / Math.max(1, laatste);
  const tekstbreed = (k: Verschiljaar, gestapeld: boolean) => {
    const cijferbreed = cijfers([bandtekst(k)], 8.5);
    return !grensVan(k, "verschil") ? cijferbreed : gestapeld ? Math.max(cijferbreed, woord) : cijferbreed + woord + 6;
  };
  const midden = (k: Verschiljaar) => (k.investeringen! + k.vervanging!) / 2;
  /** Het bedrag staat aan de buitenkant van de band: bij een tekort wisselen de lijnen van kant. */
  const buitenkant = (k: Verschiljaar, r: Lijn) => {
    const ander = k[r === "investeringen" ? "vervanging" : "investeringen"];
    return ander == null || ander === k[r] ? r === "investeringen" : k[r]! > ander;
  };
  const bedragen = staandeBedragen();
  const plaatsen = staandePlaatsen();
  const liggend = !plaatsen;

  const liggendLabel = bedragbreed + (metGrens ? 16 : 0) + AF;
  const [boven, links] = liggend ? [20, 38 + liggendLabel] : [Math.max(metGrens ? 42 : 28, ...bedragen.map(v => v.h / 2 - v.y + 4)), staandLinks];
  const diep = Math.max(0, ...bedragen.map(v => v.y + v.h / 2 - plot - (metGrens ? 42 : 28)));
  const lengte = liggend ? breed - links - liggendLabel : plot;
  const afstand = liggend ? RIJ : kolom;
  const hoogte = liggend ? boven + laatste * RIJ + (bodem === 0 ? 34 : 44) : boven + plot + (metGrens ? 62 : 48) + diep;
  const schaal = (w: number) => liggend ? links + (w - bodem) / bereik * lengte : boven + (hoog - w) / bereik * lengte;
  /** De plaats van een waarde; `i` mag tussen twee jaren liggen. */
  const plek = (i: number, w: number) => liggend ? [schaal(w), boven + i * RIJ] as const : [links + i * kolom, schaal(w)] as const;

  const lijn = (r: Lijn) => {
    const delen: string[][] = [[]];
    kolommen.forEach((k, i) => {
      if (k[r] != null) delen.at(-1)!.push(plek(i, k[r]).join(","));
      if (k[r] == null || !sluitAan(i)) delen.push([]);
    });
    return delen.filter(d => d.length > 1).map(d => <polyline key={d[0]} points={d.join(" ")}/>);
  };

  // De band per paar jaren, geknipt bij de omslag.
  const banden = { band: "", tekort: "" };
  const vlak = (soort: keyof typeof banden, van: number, tot: number, w: (t: number, r: Lijn) => number) => {
    banden[soort] += `M${[plek(van, w(van, "investeringen")), plek(tot, w(tot, "investeringen")),
      plek(tot, w(tot, "vervanging")), plek(van, w(van, "vervanging"))].map(p => p.join(",")).join("L")}Z`;
  };
  kolommen.forEach((a, i) => {
    if (!volledig(a)) return;
    // Alleen een bewezen tekort krijgt arcering.
    const soort = (k: Verschiljaar) => k.cijfers.verschil.betekenis === "tekort" ? "tekort" : "band";
    const [vorige, volgende] = buren(i);
    if (volgende) {
      const b = kolommen[i + 1]!;
      const knip = omslag(a, b);
      const w = (t: number, r: Lijn) => a[r]! + (t - i) * (b[r]! - a[r]!);
      vlak(soort(a), i, i + knip, w);
      if (knip < 1) vlak(soort(b), i + knip, i + 1, w);
    } else if (!vorige) vlak(soort(a), i - 8 / afstand, i + 8 / afstand, (_, r) => a[r]!);
  });

  /** Staand: elk bedrag buiten de band, vrij van lijnen, punten en andere bedragen; gelijke bedragen krijgen één label. */
  function staandeBedragen() {
    const y = (w: number) => (hoog - w) / bereik * plot;
    const lijnen = lijnstukken((i, w) => [i * kolom, y(w)]);
    const bezet: Vak[] = kolommen.flatMap((k, i) => REEKSEN.flatMap(r => k[r] == null ? [] : [{ x: i * kolom, y: y(k[r]), b: 10, h: 10 }]));
    return kolommen.slice(0, -1).flatMap((k, i) => REEKSEN.flatMap(r => {
      if (k[r] == null) return [];
      const gelijk = volledig(k) && !grensVan(k, "investeringen") && !grensVan(k, "vervanging") && punttekst(k, "investeringen") === punttekst(k, "vervanging");
      if (gelijk && r === "vervanging") return [];
      const [afstand, b, h] = grensVan(k, r) ? [21, 58, 26] : [14, punttekst(k, r).length * 7.3, 13];
      const kant = buitenkant(k, r) ? -1 : 1;
      const vak = vrijePlek({ i, r, x: i * kolom, y: y(k[r]) + kant * afstand, b, h }, kant, lijnen, bezet);
      bezet.push(vak);
      return [vak];
    }));
  }

  /** Per jaar hoe ver het verschil van zijn punten af staat: ertussen, of ernaast in de band als het daar niet past.
      Niets als er voor een verschil geen plek is; dan gaat de grafiek liggen. */
  function staandePlaatsen() {
    if (kolom < Math.max(labelbreed + 4, 40)) return undefined;
    const y = (w: number) => (hoog - w) / bereik * plot;
    const lijnen = lijnstukken((i, w) => [i * kolom, y(w)]);
    const bezet: Vak[] = [...bedragen];
    const plaats: number[] = [];
    // Wie tussen zijn punten past, gaat voor; de rest zoekt een vrije plek ernaast.
    for (const i of [...kolommen.keys()].filter(i => volledig(kolommen[i])).toSorted((a, b) => ruimte(b, plot) - ruimte(a, plot))) {
      const k = kolommen[i]!;
      const [vorige, volgende] = buren(i);
      const breedte = tekstbreed(k, true);
      const regels = grensVan(k, "verschil") ? 28 : 14;
      const naast = [AF + breedte / 2, labelbreed / 2 + 4 + breedte / 2];
      const kanten = [...volgende ? [1] : [], ...vorige ? [-1] : [], ...!volgende && !vorige ? [i < laatste ? 1 : -1] : []];
      const keuze = [...ruimte(i, plot) >= regels + 20 ? [0] : [], ...kanten.flatMap(kant => naast.map(d => kant * d))].find(d => {
        if (!bijEigenJaar(i, d / kolom, breedte / 2 / kolom)) return false;
        const vak = { x: i * kolom + d, y: y(bandmidden(i, d / kolom)), b: breedte, h: regels };
        if (raaktLijn(vak, lijnen) || bezet.some(v => Math.abs(v.x - vak.x) < (v.b + vak.b) / 2 && Math.abs(v.y - vak.y) < (v.h + vak.h) / 2)) return false;
        bezet.push(vak);
        return true;
      });
      if (keuze == null) return undefined;
      plaats[i] = keuze / kolom;
    }
    return plaats;
  }

  /** Liggend staat het verschil tussen de punten of tussen twee regels. Past dat niet of loopt er een lijn door,
      dan is er geen plek in de band. */
  function liggendePlaats(i: number) {
    const breedte = tekstbreed(kolommen[i]!, false);
    const [vorige, volgende] = buren(i);
    const lijnen = lijnstukken(plek);
    const naast = [...volgende || (!vorige && i < laatste) ? [17 / RIJ] : [], ...vorige || i === laatste ? [-17 / RIJ] : []];
    return [...ruimte(i, lengte) >= breedte + 20 ? [0] : [], ...naast]
      .find(d => {
        const [x, y] = plek(i + d, bandmidden(i, d));
        return bijEigenJaar(i, d, 7 / RIJ) && !raaktLijn({ x, y, b: breedte, h: 14 }, lijnen);
      });
  }

  function verschil(k: Verschiljaar, i: number) {
    if (k.verschil == null || !volledig(k)) return null;
    const grens = grensVan(k, "verschil");
    const deel = plaatsen ? plaatsen[i] : liggendePlaats(i);
    const tekst = bandtekst(k);
    // Zonder plek in de band staat het verschil onder zijn eigen jaartal, links van de schaal.
    if (deel == null) return <text key={k.jaar} x={0} y={boven + i * RIJ + 19} className={styles.verschilbedrag}>
      {grens && <tspan className={styles.grenswoord}>{grens} </tspan>}<tspan x={0} dy={grens ? 13 : 0}>{tekst}</tspan></text>;
    const [x, y] = plek(i + deel, bandmidden(i, deel));
    return <text key={k.jaar} textAnchor="middle" x={x} y={y + 5} className={styles.verschilbedrag}>
      {grens && !liggend ? <><tspan x={x} y={y - 4} className={styles.grenswoord}>{grens} </tspan><tspan x={x} y={y + 11}>{tekst}</tspan></>
        : <>{grens && <tspan className={styles.grenswoord}>{grens} </tspan>}{tekst}</>}</text>;
  }

  function bedrag(k: Verschiljaar, i: number, r: Lijn) {
    const w = k[r];
    if (w == null) return null;
    const grens = grensVan(k, r);
    if (liggend) {
      const hoogste = buitenkant(k, r);
      const [x, y] = plek(i, w);
      return <text x={hoogste ? x + AF : x - AF} y={y + 4} textAnchor={hoogste ? "start" : "end"}
        className={`${styles.puntbedrag} ${i === laatste ? styles.nu : ""}`}>
        {grens && `${grensteken(grens)} `}{punttekst(k, r)}</text>;
    }
    const vak = bedragen.find(v => v.i === i && v.r === r);
    if (!vak) return null;
    const [x, y] = [links + vak.x, boven + vak.y];
    return <text x={x} textAnchor="middle" className={styles.puntbedrag}>
      {grens && <tspan x={x} y={y - 3} className={styles.grenswoord}>{grens} </tspan>}<tspan x={x} y={grens ? y + 10 : y + 4}>{punttekst(k, r)}</tspan></text>;
  }

  // De namen staan op de hoogte van het laatste bekende punt en schuiven uit elkaar als ze elkaar raken.
  const getoond = REEKSEN.filter(r => kolommen.some(k => k[r] != null));
  const metBand = kolommen.some(k => k.verschil != null);
  const naamx = breed - NAAM;
  const eind = getoond.map(r => ({ r, y: schaal(kolommen.findLast(k => k[r] != null)![r]!) })).toSorted((a, b) => a.y - b.y);
  if (eind[1]) {
    // Drie regels per reeks en daartussen de naam van de band, binnen de hoogte van de grafiek.
    const nodig = metBand ? 62 : 46;
    const tekort = Math.max(0, nodig - (eind[1].y - eind[0]!.y));
    eind[0]!.y = Math.min(Math.max(12, eind[0]!.y - tekort / 2), hoogte - 54 - nodig);
    eind[1].y = Math.min(Math.max(eind[0]!.y + nodig, eind[1].y), hoogte - 54);
  }

  return <>
    {liggend && <AlleenScherm><ul className={styles.indexlegenda}>
      {getoond.map(r => <li key={r}><svg width="28" height="12" aria-hidden="true" className={styles[`lijn_${r}`]}>
        <polyline points="1,6 27,6"/><circle cx="14" cy="6" r="4"/></svg> {reeksen[r].begrip} <small className="muted">{reeksen[r].status}</small></li>)}
      {metBand && <li><i className={`${styles.blokje} ${styles.bandkleur}`}/> {reeksen.verschil.begrip}</li>}
      {[...new Set(kolommen.flatMap(k => REEKSEN.flatMap(r => grensVan(k, r) ?? [])))].toSorted().map(g => <li key={g}>{grensteken(g)} {g}</li>)}
    </ul></AlleenScherm>}
    <svg ref={svg} viewBox={`0 0 ${breed} ${hoogte}`} className={styles.verschilgrafiek} role="img" aria-label={label}
      style={{ maxWidth: Math.max(520, staandLinks + staandRechts + laatste * 140) }}>
      <defs><pattern id="herinvestering-tekort" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="6" height="6" className={styles.band}/><rect width="2" height="6" className={styles.tekortstreep}/>
      </pattern></defs>
      {liggend ? <line x1={schaal(bodem)} x2={schaal(bodem)} y1={4} y2={boven + laatste * RIJ + 18} className={styles.nullijn}/>
        : Array.from({ length: Math.floor((hoog - bodem) / stap) + 1 }, (_, n) => bodem + n * stap).map(w => <g key={w}>
          <line x1={asbreed + 10} x2={naamx - AF} y1={schaal(w)} y2={schaal(w)} className={w === bodem ? styles.nullijn : styles.raster}/>
          <text x={asbreed + 2} y={schaal(w) + 4} textAnchor="end">{miljoen(w)}</text>
        </g>)}
      {bodem !== 0 && <text x={liggend ? schaal(bodem) : naamx} y={hoogte - 6}>schaal begint bij {miljoen(bodem)}</text>}
      <path d={banden.band} className={styles.band}/>
      <path d={banden.tekort} fill="url(#herinvestering-tekort)"/>
      {REEKSEN.toReversed().map(r => <g key={r} className={styles[`lijn_${r}`]}>
        {lijn(r)}
        {kolommen.map((k, i) => {
          if (k[r] == null) return null;
          const [x, y] = plek(i, k[r]);
          return <circle key={k.jaar} cx={x} cy={y} r={4.5}/>;
        })}
      </g>)}
      {kolommen.map((k, i) => <g key={k.jaar}>
        {REEKSEN.map(r => <g key={r}>{bedrag(k, i, r)}</g>)}
        <text x={liggend ? 0 : links + i * kolom} y={liggend ? boven + i * RIJ + 4 : hoogte - 6}
          textAnchor={liggend ? "start" : "middle"} className={i === laatste ? styles.nu : undefined}>{k.jaar}</text>
      </g>)}
      {kolommen.map(verschil)}
      {!liggend && eind.map(({ r, y }) => <text key={r} x={naamx} y={y + 1}>
        <tspan className={styles.reeksnaam}>{reeksen[r].begrip} </tspan>{eindwaarde(r) && <tspan x={naamx} y={y + 15} className={styles.nu}>{eindwaarde(r)} </tspan>}
        <tspan x={naamx} y={y + (eindwaarde(r) ? 29 : 15)}>{reeksen[r].status}</tspan></text>)}
      {!liggend && metBand && eind[1] && <text x={naamx} y={(eind[0]!.y + eind[1].y) / 2 + 15}>{reeksen.verschil.begrip.toLowerCase()}</text>}
    </svg>
  </>;
}
