import { useRouter } from "next/navigation";
import { useEffect, useId, useState, type ReactNode, type RefObject } from "react";
import { adres } from "./aandeel";
import { Aandeelrij, Aandeelvlak, standVan, type Standen } from "./aandelenstand";
import styles from "./aandelen.module.css";
import { KOLOMMEN, type Aandeel, type Kolom, type Overzicht } from "./overzicht";

const aandelen = (n: number) => `${n} ${n === 1 ? "aandeel" : "aandelen"}`;
type Veld = RefObject<HTMLInputElement | null>;

/** De rij of het vlak van een aandeel, waar de pagina heen schuift. */
const rijId = (a: Aandeel) => `aandeel-${a.id}`;

/** Filtert bij elke toets. “/” zet de cursor hier. Enter, Escape en de pijltjes omhoog en omlaag werken in het veld, en ook zolang
    niets anders de focus heeft, zoals na terugkeer met een zoekterm. */
function Zoekveld({ o: { term, zetZoek, treffer, verplaats, wis, smal }, veld }: { o: Overzicht; veld: Veld }) {
  const router = useRouter();
  const hint = useId();
  const toetshint = treffer ? "Enter" : !term && "/";
  useEffect(() => {
    const toets = (event: KeyboardEvent) => {
      const { key, target } = event;
      // Een open venster heeft zijn eigen toetsen.
      if (event.defaultPrevented || event.isComposing || event.ctrlKey || event.metaKey || event.altKey
        || document.querySelector("dialog:modal, :popover-open")) return;
      if (key === "/" && !(target as Element).matches("input, select, textarea")) {
        veld.current?.focus();
        veld.current?.select();
      } else if (target !== veld.current && target !== document.body) return;
      else if (key === "Escape" && (term || treffer)) wis();
      else if (key === "Enter" && treffer) router.push(adres("verdienkracht", treffer.id));
      // Zonder markering schuift een pijltje buiten het veld de pagina. Met Shift selecteert het tekst.
      else if ((key === "ArrowDown" || key === "ArrowUp") && !event.shiftKey && (treffer || target === veld.current)) {
        verplaats(key === "ArrowDown" ? 1 : -1);
      } else return;
      event.preventDefault();
    };
    document.addEventListener("keydown", toets);
    return () => document.removeEventListener("keydown", toets);
  });
  return <div className={styles.zoeken}>
    <input ref={veld} type="search" className={treffer && styles.metEnter} value={term} onChange={event => zetZoek({ term: event.target.value })} autoComplete="off"
      aria-label="Zoek op naam of ticker" aria-keyshortcuts="/" aria-describedby={hint} placeholder="Zoek op naam of ticker"/>
    {!smal && toetshint && <kbd aria-hidden="true">{toetshint}</kbd>}
    <span id={hint} role="status" className="visually-hidden">{treffer && `Enter opent ${treffer.naam}.`}</span>
  </div>;
}

function Sectorkeuze({ o: { keuzes, keuze, zetZoek }, id }: { o: Overzicht; id?: string }) {
  return <select id={id} aria-label={id ? undefined : "Sector of industrie"} value={keuze.sleutel} onChange={event => zetZoek({ keuze: event.target.value })}>
    {keuzes.map(k => <option key={k.sleutel} value={k.sleutel}>{k.industrie && "\u00a0\u00a0\u00a0\u00a0"}{k.naam}</option>)}
  </select>;
}

/** Op een smal scherm staan de keuzelijst en de volgorde achter één knop. */
function Filterpaneel({ o }: { o: Overzicht }) {
  const id = useId();
  return <div className={styles.paneel}>
    <label htmlFor={`${id}-keuze`}>Sector of industrie</label><Sectorkeuze o={o} id={`${id}-keuze`}/>
    <label htmlFor={`${id}-volgorde`}>Sorteer op</label>
    <select id={`${id}-volgorde`} value={`${o.kolom} ${+o.omgekeerd}`} onChange={event => {
      const [kolom, omgekeerd] = event.target.value.split(" ");
      o.zetBeeld({ kolom: kolom as Kolom, omgekeerd: omgekeerd === "1" });
    }}>
      {Object.entries(KOLOMMEN).flatMap(([naam, { kop, volgorde }]) => volgorde.map((richting, i) =>
        <option key={naam + i} value={`${naam} ${i}`}>{kop}, {richting}</option>))}
    </select>
  </div>;
}

/** De titel en alles waarmee de belegger kiest wat er staat: op een breed scherm één regel. */
export function Bovenrand({ o, veld, toevoegen }: { o: Overzicht; veld: Veld; toevoegen: ReactNode }) {
  const [open, zetOpen] = useState(false);
  const titel = <h1>Mijn aandelen</h1>;
  if (!o.alle.length) return <div className="page-head">{titel}{toevoegen}</div>;

  const lijst = o.weergave === "lijst";
  const { op, volgorde } = KOLOMMEN[o.kolom];
  const teller = <p role="status" className={styles.teller}>
    {o.beperkt ? `${o.aantal} van ${o.alle.length}` : aandelen(o.alle.length)}
    {o.smal && lijst && ` · ${o.keuze.sleutel ? o.keuze.naam : "alle sectoren"} · ${op}${o.omgekeerd ? `, ${volgorde[1]}` : ""}`}
  </p>;
  const schakelaar = <div role="group" aria-label="Weergave" className={styles.schakelaar}>
    {([["sector", "Per sector"], ["lijst", "Lijst"]] as const).map(([weergave, naam]) => <button key={weergave} type="button"
      aria-pressed={o.weergave === weergave} className={o.weergave === weergave ? "btn-primary" : undefined} onClick={() => o.zetBeeld({ weergave })}>{naam}</button>)}
  </div>;
  if (!o.smal) return <div className={`page-head ${styles.bovenrand}`}>
    {titel}<Zoekveld o={o} veld={veld}/>{lijst && <Sectorkeuze o={o}/>}{teller}{schakelaar}{toevoegen}
  </div>;
  return <>
    <div className="page-head">{titel}{toevoegen}</div>
    <div className={styles.smal}>
      <Zoekveld o={o} veld={veld}/>
      <div className={styles.knoppen}>
        {lijst && <button type="button" aria-expanded={open} onClick={() => zetOpen(!open)}>Filter en sorteer <span aria-hidden="true">{open ? "▴" : "▾"}</span></button>}
        {schakelaar}
      </div>
      {lijst && open && <Filterpaneel o={o}/>}
      {teller}
    </div>
  </>;
}

/** Waarom er niets staat, en hoe het verder kan. */
function GeenTreffer({ o, veld, voegToe }: { o: Overzicht; veld: Veld; voegToe: (tekst: string) => void }) {
  const term = o.term.trim();
  // De gekozen knop verdwijnt, dus de cursor gaat naar het zoekveld.
  const zoek = (deel: Parameters<Overzicht["zetZoek"]>[0]) => { o.zetZoek(deel); veld.current?.focus(); };
  const wis = <button type="button" onClick={() => zoek({ term: "" })}>Zoekterm wissen</button>;
  return <div role="status" className={`card card-b ${styles.leeg}`}>
    {o.elders ? <>
      <h2>Geen aandeel met “{term}” in {o.keuze.naam}.</h2>
      <p className="muted">Buiten deze keuze is er wel een treffer.</p>
      <div><button type="button" onClick={() => zoek({ keuze: "" })}>Zoek “{term}” in Alle sectoren</button>{wis}</div>
    </> : <>
      <h2>Geen aandeel met “{term}” in Mijn aandelen.</h2>
      <p className="muted">Gezocht in naam en ticker van {aandelen(o.alle.length)}.</p>
      <div>{wis}<button type="button" onClick={() => voegToe(term)}>“{term}” zoeken om toe te voegen</button></div>
    </>}
  </div>;
}

type Inhoud = { o: Overzicht; standen?: Standen; mislukt: boolean; menu: (a: Aandeel) => ReactNode };

/** Blokken met een vlak per aandeel: de weergave per sector, en op een smal scherm ook de lijst. */
function Blokken({ o, standen, mislukt, menu }: Inhoud) {
  const lijst = o.weergave === "lijst";
  return <div className={lijst ? styles.onderelkaar : styles.blokken}>{o.blokken.map(({ kop, rijen }) => <section key={kop ?? ""} className={styles.blok}>
    {kop && <div className={styles.kop}><h2>{kop}</h2>{!lijst && <span>Gem. rendement</span>}</div>}
    <ul>{rijen.map(a => <li key={a.id} id={rijId(a)} className={a === o.treffer ? styles.treffer : undefined}>
      <div className={styles.vlak}><Aandeelvlak aandeel={a} stand={standVan(standen, a)} mislukt={mislukt} lijst={lijst}/></div>
      {menu(a)}
    </li>)}</ul>
  </section>)}</div>;
}

function Kolomkop({ o, kolom, breed }: { o: Overzicht; kolom: Kolom; breed?: number }) {
  const { kop, aflopend } = KOLOMMEN[kolom], gekozen = o.kolom === kolom;
  const neer = aflopend !== o.omgekeerd;
  return <th scope="col" colSpan={breed} aria-sort={gekozen ? neer ? "descending" : "ascending" : undefined}>
    <button type="button" onClick={() => o.zetBeeld({ kolom, omgekeerd: gekozen && !o.omgekeerd })}>{kop} <span aria-hidden="true">{gekozen ? neer ? "↓" : "↑" : "↕"}</span></button>
  </th>;
}

/** Eén regel per aandeel. Een kop boven een blok hoort bij de regels eronder. */
function Tabel({ o, standen, mislukt, menu }: Inhoud) {
  return <div className={styles.lijst}><table>
    <colgroup><col/><col/><col/><col/><col/><col/><col/><col/></colgroup>
    <thead><tr>
      <Kolomkop o={o} kolom="naam"/><Kolomkop o={o} kolom="industrie"/>
      <Kolomkop o={o} kolom="rendement" breed={2}/><Kolomkop o={o} kolom="koerswinst" breed={2}/><Kolomkop o={o} kolom="beslissing"/><th scope="col"><span className="visually-hidden">Details en beheer</span></th>
    </tr></thead>
    {o.blokken.map(({ kop, rijen }) => <tbody key={kop ?? ""}>
      {kop && <tr className={styles.tussenkop}><th scope="rowgroup" colSpan={8}>{kop}</th></tr>}
      {rijen.map(a => <Aandeelrij key={a.id} rijId={rijId(a)} aandeel={a} stand={standVan(standen, a)} mislukt={mislukt} treffer={a === o.treffer}>{menu(a)}</Aandeelrij>)}
    </tbody>)}
  </table></div>;
}

/** De aandelen in de gekozen weergave en volgorde. */
export function Aandelenlijst({ veld, voegToe, ...inhoud }: Inhoud & { veld: Veld; voegToe: (tekst: string) => void }) {
  const { o } = inhoud;
  const { treffer, plek } = o, id = treffer && rijId(treffer);
  // Elke markering komt in beeld zodra zij verschijnt of verplaatst, ook na terugkeer. Zelf wegschuiven mag.
  useEffect(() => {
    if (id) document.getElementById(id)?.scrollIntoView({ block: "nearest", behavior: "instant" });
  }, [id, plek]);
  // Met een term is er na terugkeer weer een markering. De browser zou daarna de oude schuifstand terugzetten, met de markering buiten beeld.
  const zelf = !!o.term && !!id;
  useEffect(() => {
    if (!zelf) return;
    history.scrollRestoration = "manual";
    return () => { history.scrollRestoration = "auto"; };
  }, [zelf]);
  if (!o.aantal) return <GeenTreffer o={o} veld={veld} voegToe={voegToe}/>;
  return o.tabel ? <Tabel {...inhoud}/> : <Blokken {...inhoud}/>;
}
