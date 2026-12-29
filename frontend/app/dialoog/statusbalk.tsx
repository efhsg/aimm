import { useEffect, useId, useState, type CSSProperties, type ReactNode } from "react";
import { Melding } from "../melding";
import { reden, useRust, vraag, type Context } from "./gegevens";
import { modelnaam, type Limiet, type Modelkeuze } from "./modelkeuze";
import styles from "./dialoog.module.css";

const DAG = 24 * 60;
/** De duur van een limiet in gewone woorden. */
const duurnaam = (minuten: number) => minuten === 7 * DAG ? "Week" : minuten % DAG === 0 ? minuten === DAG ? "Dag" : `${minuten / DAG} dagen`
  : minuten % 60 === 0 ? `${minuten / 60} uur` : `${minuten} min`;
const moment = (seconden: number) => new Intl.DateTimeFormat("nl-NL", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }).format(new Date(seconden * 1000));

const Meter = ({ deel }: { deel?: number | null }) => deel == null ? null
  : <span className={styles.meter} aria-hidden="true"><span style={{ "--deel": `${Math.min(100, deel)}%` } as CSSProperties}/></span>;
/** Wanneer een gemeten percentage vervalt; meldt de dienst geen herstart, dan na de eigen duur van de limiet. Net als in `verbruik.py`. */
const verval = ({ opnieuw, gemeten, duur }: Limiet) => opnieuw ?? gemeten + 60 * duur;
/** De limieten van deze diensten zoals zij nu gelden, ook als verversen mislukt: zodra een limiet opnieuw begint, is haar percentage onbekend. */
function useGeldend(diensten: Modelkeuze["diensten"]) {
  const [nu, zet] = useState(() => Date.now() / 1000);
  const volgend = Math.min(...diensten.flatMap(d => d.verbruik).filter(l => l.gebruikt !== null).map(verval).filter(moment => moment > nu));
  useEffect(() => {
    if (!Number.isFinite(volgend)) return;
    // Een timer kan geen maand vooruit; na een dag kijkt hij opnieuw.
    const timer = setTimeout(() => zet(Date.now() / 1000), Math.min(Math.max(0, volgend * 1000 - Date.now()), DAG * 60_000));
    return () => clearTimeout(timer);
  }, [volgend, nu]);
  return diensten.map(d => {
    const geldig = d.verbruik.filter(l => l.gebruikt === null || verval(l) > nu);
    return { ...d, verbruik: geldig.length ? geldig : d.verbruik.map(l => ({ ...l, gebruikt: null })) };
  });
}
const deeltekst = (deel?: number | null) => deel == null ? "onbekend" : `${deel}%`;

/** Bovenaan het gesprek: met welke dienst, welk model en welke denktijd mijn volgende vraag gaat, en wat de dienst over verbruik en geheugen
    meldde. Een klik opent de keuze. Verbruik houdt versturen nooit tegen. */
export function Statusbalk({ keuze: { dienst, diensten: gemeld, model, denktijd, modellen, denktijden, onthoud, weg }, kiesDienst, context, nieuw, open, zetOpen, children }: {
  keuze: Modelkeuze; kiesDienst: (dienst: string) => void; /** Na de laatste beurt van dit gesprek. */ context?: Context | null; /** Er is nog geen beurt om te meten. */ nieuw: boolean;
  open: boolean; zetOpen: (open: boolean) => void; children: ReactNode;
}) {
  const id = useId(), diensten = useGeldend(gemeld), verst = diensten.find(d => d.dienst === dienst)?.verbruik[0];
  return <>
    <button type="button" className={styles.statusbalk} aria-expanded={open} aria-controls={id} onClick={() => zetOpen(!open)}>
      <span className={styles.gekozenDienst}><strong>{dienst ?? "Diensten laden…"}</strong>{dienst && <><span> · {model ?? "standaardmodel"}</span> · {denktijd}</>}</span>
      <span className={styles.verbruik}>{verst ? duurnaam(verst.duur) : "Week"} <Meter deel={verst?.gebruikt}/>{deeltekst(verst?.gebruikt)}</span>
      <span className={styles.verbruik}>Context <Meter deel={context?.deel}/>{deeltekst(context?.deel)}</span>
      <Pijl/>
    </button>
    <div id={id} className={styles.balkdeel} hidden={!open} data-laag="balk">
      <fieldset className={styles.diensten}><legend>Dienst</legend>
        {diensten.map(d => <label key={d.dienst}>
          <input type="radio" name={`${id}-dienst`} checked={d.dienst === dienst} onChange={() => kiesDienst(d.dienst)}/>
          <span><strong>{d.dienst}</strong>{d.verbruik.length ? d.verbruik.map(l => <Limietregel key={l.duur} limiet={l}/>)
            : <small>Nog geen meting. AIMM leest het verbruik zodra {d.dienst} het meldt.</small>}</span>
        </label>)}
        {!diensten.length && <p className={styles.klein} role="status">Diensten laden…</p>}
      </fieldset>
      <label className={styles.keuzeregel}><span>Model</span>
        <select value={model ?? ""} onChange={event => onthoud({ model: event.target.value })}>
          {(!modellen || weg || model === null) && <option value={model ?? ""} disabled={!!modellen}>{modelnaam(model, dienst)}{weg && " (niet beschikbaar)"}</option>}
          {modellen?.map(m => <option key={m.model} value={m.model}>{m.model}{m.standaard && " (standaard)"}</option>)}
        </select></label>
      <fieldset className={styles.keuzeregel}><legend>Denktijd</legend>
        <span className={styles.denktijden}>{denktijden.map(d => <label key={d}>
          <input type="radio" name={`${id}-denktijd`} checked={d === denktijd} onChange={() => onthoud({ denktijd: d })}/><span>{d}</span></label>)}</span></fieldset>
      <p className={styles.klein}><strong>Context</strong> · {context ? `${context.deel}% na de laatste vraag: ${context.gebruikt.toLocaleString("nl-NL")} van ${context.ruimte.toLocaleString("nl-NL")} tokens van het geheugen van dit gesprek.`
        : nieuw ? "Nog geen meting: dit gesprek begint met je eerste vraag." : "Onbekend: de dienst meldde haar bij de laatste vraag niet."}</p>
      {children}
    </div>
  </>;
}

const Limietregel = ({ limiet: { duur, gebruikt, opnieuw, gemeten } }: { limiet: Limiet }) => <small>
  {duurnaam(duur)} <Meter deel={gebruikt}/><b>{deeltekst(gebruikt)}</b> · {gebruikt === null
    ? `${opnieuw ? `opnieuw begonnen ${moment(opnieuw)}` : "inmiddels opnieuw begonnen"}, sindsdien niet gemeten`
    : `${opnieuw ? `opnieuw vanaf ${moment(opnieuw)}` : "begin van de volgende periode niet gemeld"} · gemeten ${moment(gemeten)}`}</small>;

/** De pijl van alles wat hier open- en dichtgaat; de stijl draait haar als de knop openstaat. */
export const Pijl = () => <svg className={styles.pijl} width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>;

/** Eerst wat meegaat in het kort; daaronder precies de tekst die de server bij versturen vastlegt. */
export function Voorvertoning({ url, body, pakket, vraag: geschreven, feiten }: {
  url: string; body: unknown; pakket?: string; feiten: [string, ReactNode][];
  /** De vraag zoals ik haar schreef, zolang de server haar nog niet heeft omgezet. */ vraag: ReactNode;
}) {
  const [opdracht, zet] = useState<{ body: unknown; tekst: string; vraag: string }>();
  const [fout, meld] = useState("");
  const rustig = useRust(body, 400);
  useEffect(() => {
    if (!rustig) return;
    const controller = new AbortController();
    vraag<{ tekst: string; vraag: string }>(url, rustig, controller.signal).then(nieuw => {
      zet({ body: rustig, ...nieuw });
      meld("");
    }, f => { if (!controller.signal.aborted) meld(reden(f)); });
    return () => controller.abort();
  }, [url, rustig]);
  return <div className={styles.voorvertoning}>
    <dl><div><dt>Vraag</dt><dd className={opdracht?.body === body && body ? styles.letterlijk : undefined}>{opdracht?.body === body && body ? opdracht!.vraag : geschreven}</dd></div>
      {feiten.map(([naam, tekst]) => <div key={naam}><dt>{naam}</dt><dd>{tekst}</dd></div>)}</dl>
    {fout ? <Melding soort="fout" kop="De opdracht is niet op te stellen.">{fout}</Melding>
      : <details>
        <summary>{body ? "Volledige opdracht" : "Cijferpakket dat meegaat"}</summary>
        {!body ? <><p className="muted">Met een vraag en een specialist zie je hier de volledige opdracht.</p>
          <textarea readOnly value={pakket ?? ""} aria-label="Cijferpakket dat meegaat"/></>
          : opdracht?.body === body ? <textarea readOnly value={opdracht.tekst} aria-label="Volledige opdracht"/>
            : <p role="status" className="muted">Opdracht opstellen…</p>}
      </details>}
  </div>;
}
