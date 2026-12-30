import { useId, type ReactNode } from "react";
import { jarenreeks, punt } from "../verdienkracht/notatie";
import { circa } from "../verdienkracht/kasmaat";
import { DAGVELDEN, KAPITAAL, KERN, ONDERBOUWING, OVERIG, PADNAMEN, START, reeksUitVeld, uitVeld, type Basis, type Invoer, type Kapitaalveld, type Pad, type Veld } from "./model";
import { Uitklap } from "./uitkomst";
import styles from "./waardering.module.css";

type Doe = (doe: (i: Invoer) => Invoer) => void;

/** Eén veld met zijn naam, uitleg en melding. `verborgen`: de naam staat al in de tabel eromheen. */
export function Veldje({ naam, uitleg, verborgen, waarde, zet, soort = "tekst", lang, plaats, fout: geweigerd }: {
  naam: string; uitleg?: ReactNode; verborgen?: boolean; waarde: string; zet: (w: string) => void; soort?: "tekst" | "getal" | "reeks" | "datum"; lang?: boolean; plaats?: string;
  /** Waarom de analyse deze leesbare waarde niet gebruikt. */ fout?: string;
}) {
  const id = useId();
  const onleesbaar = soort === "getal" ? uitVeld(waarde) === undefined : soort === "reeks" && reeksUitVeld(waarde).includes(undefined);
  const fout = onleesbaar ? "Niet te lezen. Schrijf bijvoorbeeld 1.234,5" : geweigerd;
  const eigen = { id, value: waarde, onChange: (e: { target: { value: string } }) => zet(e.target.value), "aria-describedby": fout || uitleg ? `${id}u` : undefined, "aria-invalid": !!fout || undefined, placeholder: plaats };
  return <div className={styles.veld}>
    <label htmlFor={id} className={verborgen ? "visually-hidden" : undefined}>{naam}</label>
    {lang ? <textarea rows={2} maxLength={2000} {...eigen}/> : <input type={soort === "datum" ? "date" : "text"} inputMode={soort === "getal" ? "decimal" : undefined} autoComplete="off" {...eigen}/>}
    {(fout || uitleg) && <small id={`${id}u`} className={fout ? styles.fout : "muted"}>{fout ?? uitleg}</small>}
  </div>;
}

export function Keuze<T extends string>({ naam, waarde, zet, opties, uitleg }: { naam: string; waarde: T; zet: (w: T) => void; opties: [T, string][]; uitleg?: ReactNode }) {
  const id = useId();
  return <div className={styles.veld}><label htmlFor={id}>{naam}</label>
    <select id={id} value={waarde} onChange={e => zet(e.target.value as T)} aria-describedby={uitleg ? `${id}u` : undefined}>{opties.map(([w, t]) => <option key={w} value={w}>{t}</option>)}</select>
    {uitleg && <small id={`${id}u`} className="muted">{uitleg}</small>}</div>;
}

/** Alle invoer van de belegger. Wat uit de opgeslagen cijfers komt, staat al ingevuld en blijft te wijzigen. */
export function Formulier({ i, basis, wijzig, begin }: { i: Invoer; basis: Basis; wijzig: Doe; begin: boolean }) {
  const laatste = basis.jaren.at(-1);
  const bekend = (w?: string | null, grens?: string) => w == null ? undefined : `laatst bekend: ${grens ? `${grens} ` : ""}${punt(Number(w) / 1e6, 0)} (${laatste!.jaar})`;
  const { totaal, kas } = laatste?.weerbaarheid ?? {}, kasbekend = bekend(kas?.waarde, kas?.grens);
  const start = (veld: keyof typeof START | "toelichting") => (w: string) => wijzig(v => ({ ...v, start: { ...v.start, [veld]: w } }));
  const uitleg: Partial<Record<keyof typeof START, string>> = {
    koers: basis.koersvaluta, koersdatum: "de dag van de toetskoers", wisselkoers: `${basis.rekenvaluta} per ${basis.koersvaluta}, op de koersdatum`, wisseldatum: "dezelfde dag als de toetskoers", aandelen: "miljoen, op de koersdatum",
    omzet: `miljoen ${basis.rekenvaluta} per jaar${bekend(laatste?.omzet) ? `; ${bekend(laatste?.omzet)}` : ""}`, kas: `miljoen ${basis.rekenvaluta}${kasbekend ? `; ${kasbekend}` : ""}`,
    schuld: `miljoen ${basis.rekenvaluta}${totaal && totaal.reden === undefined && (totaal.laag || totaal.hoog) ? `; in het verslag over ${laatste!.jaar}: ${[totaal.laag && `minstens ${punt(Number(totaal.laag) / 1e6, 0)}`, totaal.hoog && `hoogstens ${punt(Number(totaal.hoog) / 1e6, 0)}`].filter(Boolean).join(" en ")}${totaal.aanname ? `. ${totaal.aanname}` : ""}` : ""}` };
  return <>
    <Uitklap titel="Invoer: start en kapitaalkosten" open={begin}>
      <div className={styles.velden}>
        <Veldje naam="Naam van deze berekening" waarde={i.naam} zet={naam => wijzig(v => ({ ...v, naam: naam.slice(0, 100) }))}/>
        <Keuze naam="Soort" waarde={i.soort} zet={soort => wijzig(v => ({ ...v, soort }))} opties={[...(i.soort ? [] : [["", "Onbekend"] as ["", string]]), ["rekenproef", "Rekenproef"], ["eigen", "Eigen verwachting"]]} uitleg="een rekenproef draagt geen prijsoordeel"/>
        <Veldje naam="Aantal jaren" soort="getal" waarde={i.jaren} zet={jaren => wijzig(v => ({ ...v, jaren }))} uitleg="volle jaren vanaf de koersdatum, 1 tot en met 15"/>
        {(Object.keys(START) as (keyof typeof START)[]).filter(k => !k.startsWith("wissel") || basis.koersvaluta !== basis.rekenvaluta).map(k =>
          <Veldje key={k} naam={START[k]} soort={DAGVELDEN.includes(k) ? "datum" : "getal"} waarde={i.start[k]} zet={start(k)} uitleg={uitleg[k]}/>)}
        <Keuze naam="Andere aanspraken op de winst" waarde={i.aanspraken} zet={aanspraken => wijzig(v => ({ ...v, aanspraken }))} opties={[["", "Nog niet vastgesteld"], ["geen", "Geen van belang"], ["wel", "Ja"]]}
          uitleg={`zoals minderheden, preferente aandelen of opties${laatste?.winst_anderen && Number(laatste.winst_anderen) ? `; van de winst over ${laatste.jaar} was ${punt(Number(laatste.winst_anderen) / 1e6)} miljoen niet voor gewone aandeelhouders` : ""}`}/>
      </div>
      <Veldje naam="Toelichting bij de start" lang waarde={i.start.toelichting} zet={start("toelichting")} uitleg="waarom passen omzet, kas en schuld bij de koersdatum?"/>
      <h4>Kapitaalkosten</h4>
      {(Object.keys(KAPITAAL) as Kapitaalveld[]).map(k => {
        const zet = (deel: "waarde" | "bron" | "datum" | "motivering") => (w: string) => wijzig(v => ({ ...v, kapitaal: { ...v.kapitaal, [k]: { ...v.kapitaal[k], [deel]: w } } }));
        const [naam, eenheid] = KAPITAAL[k];
        return <fieldset key={k} className={styles.bronvelden}><legend>{naam}{eenheid && <span className="muted"> · {eenheid}</span>}</legend>
          <Veldje naam="Waarde" soort="getal" waarde={i.kapitaal[k].waarde} zet={zet("waarde")}/><Veldje naam="Bron" waarde={i.kapitaal[k].bron} zet={zet("bron")}/>
          <Veldje naam="Datum" waarde={i.kapitaal[k].datum} zet={zet("datum")}/><Veldje naam="Motivering" waarde={i.kapitaal[k].motivering} zet={zet("motivering")}/></fieldset>;
      })}
      <Veldje naam="Vergelijkingsgroep van de sectorbèta" lang waarde={i.vergelijkingsgroep} zet={vergelijkingsgroep => wijzig(v => ({ ...v, vergelijkingsgroep }))} uitleg="welke bedrijven, en waarom lijken zij op dit bedrijf?"/>
    </Uitklap>
    <Uitklap titel="Invoer: de vier paden" open={begin}>
      <p>Een leeg pad volgt <strong>Alle paden</strong>. Eén getal geldt voor elk jaar. Verschilt het per jaar, scheid de jaren dan met een puntkomma: 2; 2; 1,5; 1,5; 1.</p>
      {!!laatste && <p className="muted">Ter vergelijking: marge {basis.jaren.filter(j => j.marge != null).map(j => `${punt(j.marge!, 2)}% (${j.jaar})`).join(", ") || "open"}. De historie van {jarenreeks(basis.jaren.map(j => j.jaar))} is geen voorspelling.</p>}
      <Padtabel velden={KERN} i={i} wijzig={wijzig} valuta={basis.rekenvaluta}/>
      <details><summary><strong>Belasting, kas, schuld en aandelen</strong></summary>
        {laatste?.leasebetekenis && laatste.kas?.bedragen?.leases && <p className="muted">Leases over {laatste.jaar}: {circa(laatste.kas.markeringen?.leases)}{punt(Number(laatste.kas.bedragen.leases) / 1e6, 0)} miljoen {laatste.kas.valuta}. {laatste.leasebetekenis}</p>}
        <Padtabel velden={OVERIG} i={i} wijzig={wijzig} valuta={basis.rekenvaluta}/></details>
      <h4>Zoeken en vergelijken</h4>
      <div className={styles.velden}>
        <Veldje naam="Zoekinterval van" soort="getal" waarde={i.zoek.van} zet={van => wijzig(v => ({ ...v, zoek: { ...v.zoek, van } }))} uitleg="laagste marge in %"/>
        <Veldje naam="Zoekinterval tot" soort="getal" waarde={i.zoek.tot} zet={tot => wijzig(v => ({ ...v, zoek: { ...v.zoek, tot } }))} uitleg="hoogste marge in %"/>
        <Veldje naam="Andere schuld" soort="getal" waarde={i.variant.schuld} zet={schuld => wijzig(v => ({ ...v, variant: { ...v.variant, schuld } }))} uitleg={`miljoen ${basis.rekenvaluta}; leeg: niet vergelijken`}/>
        <Veldje naam="Andere financieringsverhouding" soort="getal" waarde={i.variant.verhouding} zet={verhouding => wijzig(v => ({ ...v, variant: { ...v.variant, verhouding } }))} uitleg="schuld ÷ eigen vermogen in %, passend bij de andere schuld"/>
      </div>
    </Uitklap>
    <Uitklap titel="Onderbouwing per pad" kort={`${PADNAMEN.filter(([pad]) => Object.values(i.onderbouwing[pad]).every(t => t.trim())).length} van 4 volledig`}>
      <p>Waarom kan dit pad gebeuren? Denk aan prijsdruk, concurrentie en kosten. Een marge of rendement uit het verleden is geen voorspelling.</p>
      {PADNAMEN.map(([pad, naam]) => <details key={pad} className={styles.pad}><summary><strong>{naam}</strong> <span className="muted">{Object.values(i.onderbouwing[pad]).filter(t => t.trim()).length} van 6 ingevuld</span></summary>
        {(Object.keys(ONDERBOUWING) as (keyof typeof ONDERBOUWING)[]).map(k => <Veldje key={k} naam={ONDERBOUWING[k][0]} uitleg={ONDERBOUWING[k][1]} lang waarde={i.onderbouwing[pad][k]}
          zet={w => wijzig(v => ({ ...v, onderbouwing: { ...v.onderbouwing, [pad]: { ...v.onderbouwing[pad], [k]: w } } }))}/>)}</details>)}
    </Uitklap>
  </>;
}

const KOLOMMEN: [Pad | "alle", string][] = [["alle", "Alle paden"], ...PADNAMEN];

function Padtabel({ velden, i, wijzig, valuta }: { velden: Veld[]; i: Invoer; wijzig: Doe; valuta: string }) {
  const eenheid = (v: Veld) => ({ "%": "%", bedrag: `miljoen ${valuta}`, aandelen: "miljoen aandelen", koers: valuta })[v.eenheid];
  return <div className={`table-box ${styles.padtabel}`}><table className="table">
    <thead><tr><th scope="col">Aanname</th>{KOLOMMEN.map(([pad, naam]) => <th key={pad} scope="col">{naam}</th>)}</tr></thead>
    <tbody>{velden.map(v => <tr key={v.veld}><th scope="row">{v.naam}<small className="muted">{[eenheid(v), v.uitleg].filter(Boolean).join("; ")}</small></th>
      {KOLOMMEN.map(([pad, naam]) => <td key={pad} data-kop={naam}><Veldje naam={`${v.naam}, ${naam}`} verborgen soort={v.eenmaal ? "getal" : "reeks"} waarde={i.paden[pad][v.veld] ?? ""}
        plaats={pad === "alle" ? undefined : i.paden.alle[v.veld] || undefined} zet={w => wijzig(oud => ({ ...oud, paden: { ...oud.paden, [pad]: { ...oud.paden[pad], [v.veld]: w } } }))}/></td>)}</tr>)}</tbody>
  </table></div>;
}
