import { useEffect, useId, useImperativeHandle, useMemo, useRef, useState, type Ref } from "react";
import styles from "./dialoog.module.css";

export type Keuze = { sleutel: string; naam: string; bij?: string; /** Waarop de lijst zoekt, of eerst zoekt als er een zoekveld is; anders naam en toelichting. */ zoek?: string; /** Waarom deze keuze nu niet kan. */ dicht?: string; /** Dit is mijn huidige keuze. */ gekozen?: boolean; kies: () => void };
/** Handelt een toets af die elders is ingedrukt, zoals in het schrijfvlak. */
export type Toetsen = { toets: (event: Pick<KeyboardEvent, "key">) => boolean };

const HOOGSTENS = 60;

/** Eén lijst om uit te kiezen, onder het schrijfvlak. Pijlen lopen door de lijst, Enter kiest, Escape sluit. Getypt in de tekst blijft de
    cursor daar en komt `zoek` van de aanroeper; anders krijgt de lijst of haar zoekveld de focus. */
export function Keuzelijst({ titel, keuzes, zoek: getypt, zoekveld, begin = "", leeg, sluit, ref }: {
  titel: string; keuzes: Keuze[]; zoek?: string; zoekveld?: string; begin?: string; leeg: string; sluit: () => void; ref: Ref<Toetsen>;
}) {
  const id = useId();
  const [eigen, zetEigen] = useState(begin);
  const [actief, zetActief] = useState(0);
  const lijst = useRef<HTMLUListElement>(null);
  const zoek = getypt ?? eigen;
  const gevonden = useMemo(() => {
    const woorden = gelijkvormig(zoek).split(" ").filter(Boolean);
    const past = (tekst: string) => woorden.every(w => gelijkvormig(tekst).includes(w));
    const alles = (k: Keuze) => past(`${k.naam} ${k.bij ?? ""}`);
    const eerst = keuzes.filter(k => k.zoek === undefined ? alles(k) : past(k.zoek));
    // Wie op een waarde zoekt, vindt haar ook, na de treffers op kaart, begrip en jaar.
    return zoekveld ? [...eerst, ...keuzes.filter(k => !eerst.includes(k) && alles(k))] : eerst;
  }, [keuzes, zoek, zoekveld]);
  const getoond = gevonden.slice(0, HOOGSTENS);
  const nu = Math.min(actief, getoond.length - 1);
  useEffect(() => zetActief(0), [zoek]);
  useEffect(() => { lijst.current?.children[nu]?.scrollIntoView({ block: "nearest" }); }, [nu]);
  useEffect(() => { if (getypt === undefined && !zoekveld) lijst.current?.focus(); }, [getypt, zoekveld, titel]);

  const kies = (keuze?: Keuze) => { if (keuze && !keuze.dicht) keuze.kies(); };
  const toets = ({ key }: Pick<KeyboardEvent, "key">) => {
    if (key === "Escape") sluit();
    // Zonder treffer is een getypt teken gewone tekst.
    else if (!getoond.length) return false;
    else if (key === "ArrowDown") zetActief((nu + 1) % getoond.length);
    else if (key === "ArrowUp") zetActief((nu + getoond.length - 1) % getoond.length);
    else if (key === "Enter") kies(getoond[nu]);
    else return false;
    return true;
  };
  useImperativeHandle(ref, () => ({ toets }));

  if (getypt !== undefined && !getoond.length) return null;
  const bediening = {
    "aria-activedescendant": getoond[nu] && `${id}-${nu}`,
    onKeyDown: (event: React.KeyboardEvent) => {
      if (event.nativeEvent.isComposing || !toets(event)) return;
      event.preventDefault();
      event.stopPropagation();
    },
  };
  return <div className={styles.keuzelijst} role="group" aria-label={titel}>
    <div className={styles.keuzekop}><strong>{titel}</strong><button type="button" className={styles.weg} aria-label="Keuzelijst sluiten" onClick={sluit}>×</button></div>
    {zoekveld && getypt === undefined && <input autoFocus type="search" value={eigen} placeholder={zoekveld} aria-label={zoekveld} role="combobox" aria-expanded
      aria-controls={id} onChange={event => zetEigen(event.target.value)} {...bediening}/>}
    <ul id={id} ref={lijst} role="listbox" aria-label={titel} tabIndex={getypt === undefined && !zoekveld ? 0 : -1} {...bediening}>
      {getoond.map((k, i) => <li key={k.sleutel} id={`${id}-${i}`} role="option" aria-selected={i === nu} aria-disabled={!!k.dicht}
        // De cursor en de selectie blijven staan waar zij stonden.
        onMouseDown={event => event.preventDefault()} onMouseMove={() => zetActief(i)} onClick={() => kies(k)}>
        <span>{k.naam}{k.gekozen && <b> <span aria-hidden="true">✓</span><span className="visually-hidden">gekozen</span></b>}</span>{(k.dicht ?? k.bij) && <small>{k.dicht ?? k.bij}</small>}</li>)}
    </ul>
    {!getoond.length ? <p role="status" className={styles.klein}>{leeg}</p>
      : gevonden.length > HOOGSTENS && <p className={styles.klein}>Nog {gevonden.length - HOOGSTENS} andere. Zoek verder op kaart, begrip of jaar.</p>}
    {getypt !== undefined && <span className="visually-hidden" role="status">{getoond[nu]!.naam}, {nu + 1} van {getoond.length}. Enter kiest.</span>}
  </div>;
}

/** Tekst om op te zoeken: hoofdletters, accenten en streepjes maken geen verschil. */
export const gelijkvormig = (tekst: string) => tekst.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[\s-]+/g, " ").trim();
