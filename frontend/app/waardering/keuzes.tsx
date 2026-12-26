import { useState, type ReactNode } from "react";
import { perAandeel } from "../verdienkracht/notatie";
import { Keuze, Veldje } from "./invoer";
import { PADNAMEN, VERKOOP, naarVeld, type Basis, type Kredietbewijs, type Krediettoets, type Kredietvoorwaarde, type Moment, type Persoonlijk, type Prijsgrenzen, type Sleutel, type Verkoopaanname, type Verkoopprijs } from "./model";
import { momentNu, type Zet } from "./prijsgrenzen";
import { Uitklap } from "./uitkomst";
import styles from "./waardering.module.css";

/** Eerst wat voor alle paden geldt; een afwijking per pad staat ingeklapt tot zij er is. */
function PerPad({ wat, eigen, vak }: { wat: string; eigen: (s: Sleutel) => boolean; vak: (s: Sleutel, naam: string) => ReactNode }) {
  const [open] = useState(() => PADNAMEN.some(([pad]) => eigen(pad)));
  return <>{vak("alle", "Alle paden")}
    <details className={styles.pad} open={open}><summary><strong>{wat} per pad</strong> <span className="muted">{PADNAMEN.filter(([pad]) => eigen(pad)).length} van 4 wijken af van alle paden</span></summary>
      {PADNAMEN.map(([pad, naam]) => vak(pad, naam))}</details></>;
}
const Vak = ({ naam, children }: { naam: string; children: ReactNode }) => <fieldset className={styles.keuzevak}><legend>{naam}</legend>{children}</fieldset>;

/** De persoonlijke keuzes. Elke aanname onthoudt bij welke horizon en paden de belegger haar vastlegde. */
export function Keuzeformulier({ p, g, basis, zet, begin }: { p: Persoonlijk; g: Prijsgrenzen; basis: Basis; zet: Zet; begin: boolean }) {
  const { standaard } = g.normen;
  /** Alleen wat nog leeg was, geldt vanzelf voor het pad en de horizon van nu. Wie een verouderde aanname bewerkt, bevestigt haar daarna zelf. */
  const bij = (oud: Moment, s: Sleutel, ...inhoud: string[]): Moment => {
    const nu = momentNu(g, s);
    return inhoud.every(t => !t.trim()) || oud?.versie === nu?.versie && oud?.horizon === nu?.horizon ? nu : null;
  };
  const gewicht = (deel: Partial<Persoonlijk["gewichten"]>) => zet(v => { const o = v.gewichten; return { ...v, gewichten: { ...o, ...deel, bij: bij(o.bij, "alle", o.motivering, ...Object.values(o.waarden)) } }; });
  // Een keuze wordt vastgelegd als zij voor het eerst wordt gemaakt; wie terugwisselt, vindt haar met haar eigen vastlegging terug.
  const kiesVerkoop = (s: Sleutel, wijze: Verkoopaanname["wijze"]) => zet(v => { const o = v.verkoop[s];
    return { ...v, verkoop: { ...v.verkoop, [s]: { wijze, keuzes: wijze ? { [wijze]: { prijs: "", motivering: "", bij: momentNu(g, s) }, ...o.keuzes } : o.keuzes } } }; });
  const verkoop = (s: Sleutel, deel: Partial<Verkoopprijs>) => zet(v => { const o = v.verkoop[s], k = o.wijze && o.keuzes[o.wijze];
    return k ? { ...v, verkoop: { ...v.verkoop, [s]: { ...o, keuzes: { ...o.keuzes, [o.wijze]: { ...k, ...deel, bij: bij(k.bij, s, k.prijs, k.motivering) } } } } } : v; });
  const kiesKrediet = (s: Sleutel, stand: Krediettoets["stand"]) => zet(v => { const o = v.krediet[s];
    return { ...v, krediet: { ...v.krediet, [s]: { stand, keuzes: stand ? { [stand]: { voorwaarden: stand === "getoetst" ? [LEEG] : [], motivering: "", bij: momentNu(g, s) }, ...o.keuzes } : o.keuzes } } }; });
  const krediet = (s: Sleutel, doe: (k: Kredietbewijs) => Partial<Kredietbewijs>) => zet(v => { const o = v.krediet[s], k = o.stand && o.keuzes[o.stand];
    return k ? { ...v, krediet: { ...v.krediet, [s]: { ...o, keuzes: { ...o.keuzes, [o.stand]: { ...k, ...doe(k),
      bij: bij(k.bij, s, k.motivering, ...k.voorwaarden.flatMap(w => [w.definitie, w.moment, w.grens, w.uitkomst])) } } } } } : v; });
  const voorwaarde = (s: Sleutel, n: number, deel: Partial<Kredietvoorwaarde>) => krediet(s, k => ({ voorwaarden: k.voorwaarden.map((v, m) => m === n ? { ...v, ...deel } : v) }));
  return <>
    <Uitklap titel="Invoer: horizon, normen en gewichten" open={begin}>
      <div className={styles.velden}>
        <Veldje naam="Horizon" soort="getal" waarde={p.horizon} plaats={g.horizon ? String(g.horizon) : "5"} zet={horizon => zet(v => ({ ...v, horizon }))} uitleg="hele jaren tot je verkoop, binnen de prognose; leeg: vijf, of de hele kortere prognose"/>
        <Veldje naam="Koopnorm" soort="getal" waarde={p.koopnorm} plaats={naarVeld(standaard.koop)} zet={koopnorm => zet(v => ({ ...v, koopnorm }))} uitleg={`% per jaar; leeg: de standaard van ${naarVeld(standaard.koop)}%`}/>
        <Keuze naam="Houdnorm gebruiken" waarde={p.houdnorm_uit ? "uit" : "aan"} zet={w => zet(v => ({ ...v, houdnorm_uit: w === "uit" }))} opties={[["aan", "Ja"], ["uit", "Nee, zet de houdnorm uit"]]}/>
        {!p.houdnorm_uit && <Veldje naam="Houdnorm" soort="getal" waarde={p.houdnorm} plaats={naarVeld(standaard.houd)} zet={houdnorm => zet(v => ({ ...v, houdnorm }))} uitleg={`% per jaar, van 0 tot en met je koopnorm; leeg: de standaard van ${naarVeld(standaard.houd)}%`}/>}
      </div>
      {g.normen.wijkt_af && <Veldje naam="Waarom wijk je van de standaard af?" lang waarde={p.normmotivering} zet={normmotivering => zet(v => ({ ...v, normmotivering }))}/>}
      <h4>Gewicht per pad</h4>
      <div className={styles.velden}>{PADNAMEN.map(([pad, naam]) => <Veldje key={pad} naam={naam} soort="getal" waarde={p.gewichten.waarden[pad]} zet={w => gewicht({ waarden: { ...p.gewichten.waarden, [pad]: w } })} uitleg="0 telt niet mee"/>)}</div>
      <Veldje naam="Waarom deze kansen, en waarom in deze verhouding?" lang waarde={p.gewichten.motivering} zet={motivering => gewicht({ motivering })} uitleg="AIMM kent geen kansen; jij kiest ze bij de beschreven paden"/>
    </Uitklap>
    <Uitklap titel="Invoer: uitkering en verkoop" open={begin}>
      <Veldje naam="Waarom gebruik je de uitkeerbare ruimte als ontvangst?" lang waarde={p.ontvangst.motivering} zet={motivering => zet(v => ({ ...v, ontvangst: { motivering, bij: bij(v.ontvangst.bij, "alle", v.ontvangst.motivering) } }))}
        uitleg="en wat betekent een ander dividendbeleid voor je ontvangsten en de verkoopprijs?"/>
      <h4>Verkoop aan het eind van jaar {g.horizon ?? "…"}</h4>
      <p>Een leeg pad volgt <strong>Alle paden</strong>. Een eigen prijs geldt alleen voor de horizon waarbij je haar invult.</p>
      <PerPad wat="Verkoop" eigen={s => !!p.verkoop[s].wijze} vak={(s, naam) => { const { wijze, keuzes } = p.verkoop[s], v = wijze && keuzes[wijze], uit = s === "alle" ? undefined : g.paden?.[s]; return <Vak key={s} naam={naam}>
        <Keuze naam="Verkoopaanname" waarde={wijze} zet={w => kiesVerkoop(s, w)} opties={[["", s === "alle" ? "Nog geen keuze" : "Volgt alle paden"], ...Object.entries(VERKOOP) as [keyof typeof VERKOOP, string][]]}
          uitleg={uit?.vervolgwaarde ? `vervolgwaarde ${perAandeel(uit.vervolgwaarde, basis.rekenvaluta)}${uit.bij_verhouding ? `; bij de huidige verhouding ${perAandeel(uit.bij_verhouding, basis.rekenvaluta)}` : ""}` : undefined}/>
        {v && wijze === "eigen" && <Veldje naam="Verkoopprijs" soort="getal" waarde={v.prijs} zet={prijs => verkoop(s, { prijs })} uitleg={`${basis.rekenvaluta} per aandeel${v.bij ? `, eind jaar ${v.bij.horizon}` : ""}`}/>}
        {v && <Veldje naam="Waarom betaalt een koper dit dan?" lang waarde={v.motivering} zet={motivering => verkoop(s, { motivering })}/>}</Vak>; }}/>
      <div className={styles.velden}><Veldje naam="Realisatie om te vergelijken" soort="getal" waarde={p.realisatie} zet={realisatie => zet(v => ({ ...v, realisatie }))} uitleg="% van elke verkoopprijs, in alle vier paden; leeg: niet vergelijken"/></div>
    </Uitklap>
    <Uitklap titel="Invoer: kredietvoorwaarden" open={begin}>
      <p>Blijft het bedrijf in elk pad binnen de voorwaarden van zijn leningen? Zonder onderbouwing blijft dat onbekend. Een leeg pad volgt <strong>Alle paden</strong>.</p>
      <PerPad wat="Kredietvoorwaarden" eigen={s => !!p.krediet[s].stand} vak={(s, naam) => { const { stand, keuzes } = p.krediet[s], k = stand && keuzes[stand]; return <Vak key={s} naam={naam}>
        <Keuze naam="Toets" waarde={stand} zet={w => kiesKrediet(s, w)}
          opties={[["", s === "alle" ? "Onbekend" : "Volgt alle paden"], ["geen", "Geen beperkende voorwaarden"], ["getoetst", "Voorwaarden getoetst"]]}/>
        {k && <Veldje naam="Onderbouwing" lang waarde={k.motivering} zet={motivering => krediet(s, () => ({ motivering }))} uitleg="welk contract of welke bron, en waarom is dit volledig?"/>}
        {k && stand === "getoetst" && <>{k.voorwaarden.map((v, n) => <div key={n} className={styles.voorwaarde}>
          <Veldje naam="Voorwaarde volgens het contract" waarde={v.definitie} zet={definitie => voorwaarde(s, n, { definitie })}/>
          <Veldje naam="Moment" waarde={v.moment} zet={moment => voorwaarde(s, n, { moment })} uitleg="zoals eind jaar 1"/>
          <Keuze naam="Grens is" waarde={v.soort} zet={soort => voorwaarde(s, n, { soort })} opties={[["hoogstens", "hoogstens"], ["minstens", "minstens"]]}/>
          <Veldje naam="Grens" soort="getal" waarde={v.grens} zet={grens => voorwaarde(s, n, { grens })}/>
          <Veldje naam="Uitkomst in dit pad" soort="getal" waarde={v.uitkomst} zet={uitkomst => voorwaarde(s, n, { uitkomst })}/>
          <button type="button" onClick={() => krediet(s, () => ({ voorwaarden: k.voorwaarden.filter((_, m) => m !== n) }))}>Verwijder<span className="visually-hidden"> voorwaarde {n + 1} bij {naam}</span></button></div>)}
          {k.voorwaarden.length < 20 && <button type="button" onClick={() => krediet(s, () => ({ voorwaarden: [...k.voorwaarden, LEEG] }))}>Voorwaarde toevoegen<span className="visually-hidden"> bij {naam}</span></button>}</>}</Vak>; }}/>
    </Uitklap>
  </>;
}
const LEEG: Kredietvoorwaarde = { definitie: "", soort: "hoogstens", grens: "", uitkomst: "", moment: "" };
