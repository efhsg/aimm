import { useRouter } from "next/navigation";
import { useEffect, useId, type ReactNode, type RefObject } from "react";
import { adres } from "./aandeel";
import { Aandeelrij, Aandeelvlak, standVan, type Standen } from "./aandelenstand";
import styles from "./aandelen.module.css";
import { Kiesknop } from "./kiesknop";
import { aandelen, KOLOMMEN, plekId, type Aandeel, type Kolom, type Overzicht } from "./overzicht";
import { opsomming } from "./verdienkracht/notatie";

type Veld = RefObject<HTMLInputElement | null>;

/** De rij of het vlak op een plek, waar de pagina heen schuift. */
const rijId = (plek: string) => `aandeel-${plek}`;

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
      else if (key === "Enter" && treffer) router.push(adres("verdienkracht", treffer.aandeel.id));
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
      aria-label="Zoek op naam of ticker" aria-keyshortcuts="/" aria-describedby={hint} placeholder="Naam of ticker"/>
    {!smal && toetshint && <kbd aria-hidden="true">{toetshint}</kbd>}
    <span id={hint} role="status" className="visually-hidden">{treffer && `Enter opent ${treffer.aandeel.naam}${treffer.in ? ` in ${treffer.in}` : ""}.`}</span>
  </div>;
}

/** De volgorde van de lijst waar de koppen van de kolommen ontbreken. */
function Volgorde({ o }: { o: Overzicht }) {
  return <select aria-label="Sorteer op" value={`${o.kolom} ${+o.omgekeerd}`} onChange={event => {
    const [kolom, omgekeerd] = event.target.value.split(" ");
    o.zetBeeld({ kolom: kolom as Kolom, omgekeerd: omgekeerd === "1" });
  }}>
    {Object.entries(KOLOMMEN).flatMap(([naam, { kop, volgorde }]) => volgorde.map((richting, i) =>
      <option key={naam + i} value={`${naam} ${i}`}>{kop}, {richting}</option>))}
  </select>;
}

/** De titel en alles waarmee de belegger kiest wat er staat: op een breed scherm één regel. */
export function Bovenrand({ o, veld, geladen, beheer, toevoegen }: {
  o: Overzicht; veld: Veld; /** Of de aandelen zijn gelezen. */ geladen: boolean; beheer: () => void; toevoegen: ReactNode;
}) {
  const titel = <h1>Mijn aandelen</h1>;
  if (!geladen) return <div className="page-head">{titel}{toevoegen}</div>;
  const sorteer = o.smal && o.weergave === "lijst";
  return <div className={`${styles.bovenrand} ${sorteer ? styles.metVolgorde : ""}`}>
    {titel}
    <div className={styles.stand}>
      <p role="status">{o.beperkt ? `${o.aantal} van ${aandelen(o.alle.length)}` : aandelen(o.aantal)}</p>
      {/* Bij nul treffers staat de knop in de melding. */}
      {o.gefilterd && (o.aantal > 0 || !o.alle.length) && <button type="button" onClick={() => { o.wisFilters(); veld.current?.focus(); }}>Filters wissen</button>}
    </div>
    <Zoekveld o={o} veld={veld}/>
    {sorteer && <Volgorde o={o}/>}
    <Kiesknop naam="Persoonlijke lijst" keuzes={o.lijstkeuzes} keuze={o.lijstkeuze} kies={lijst => o.zetZoek({ lijst })} beheer={["Lijsten beheren", beheer]}/>
    <Kiesknop naam="Positie" keuzes={o.positiekeuzes} keuze={o.positie} kies={positie => o.zetZoek({ positie })}/>
    <Kiesknop naam="Sector of industrie" keuzes={o.keuzes} keuze={o.keuze} kies={keuze => o.zetZoek({ keuze })}/>
    <div role="group" aria-label="Weergave" className={styles.schakelaar}>
      {([["sector", "Per sector"], ["groep", "Per groep"], ["lijst", "Lijst"]] as const).map(([weergave, naam]) => <button key={weergave} type="button"
        aria-pressed={o.weergave === weergave} className={o.weergave === weergave ? "btn-primary" : undefined} onClick={() => o.zetBeeld({ weergave })}>{naam}</button>)}
    </div>
    {toevoegen}
  </div>;
}

/** Waar een selectie op bezit van afhangt: de rekeningen die de belegger bijhoudt, en registraties die niet te lezen zijn. */
function Dekking({ o: { onzeker, positie } }: { o: Overzicht }) {
  const niet = positie.sleutel === "niet";
  if (!onzeker.length && !niet) return null;
  return <p role="status" className={styles.dekking}>
    {onzeker.length > 0 && <span className={styles.let}>Selectie op positie onvolledig: van {opsomming.format(onzeker.map(a => a.naam))} is de positie onbekend. </span>}
    {niet && "Je ziet aandelen zonder open positie op de rekeningen die je hier bijhoudt."}
  </p>;
}

/** Waarom er niets staat, en hoe het verder kan. */
function GeenTreffer({ o, veld, voegToe }: { o: Overzicht; veld: Veld; voegToe: (tekst: string) => void }) {
  const term = o.term.trim();
  // De gekozen knop verdwijnt, dus de cursor gaat naar het zoekveld.
  const daarna = (doe: () => void) => () => { doe(); veld.current?.focus(); };
  return <div role="status" className={`card card-b ${styles.leeg}`}>
    <h2>{o.elders ? "Geen aandelen binnen deze filters." : `Geen aandeel met “${term}” in Mijn aandelen.`}</h2>
    {o.gefilterd && <p>{o.lijstkeuze.naam} · {o.positie.knop ?? o.positie.naam} · {o.keuze.naam}{term && ` · “${term}”`}</p>}
    <p className="muted">{!o.elders ? `Gezocht in naam en ticker van ${aandelen(o.alle.length)}.`
      : o.verkocht && !o.gefilterd ? "Een verkocht aandeel dat je niet meer volgt, staat bij Eerder in portefeuille."
      : term ? "Buiten deze filters is er wel een treffer." : "Kies andere filters of wijzig de indeling via ⋮ bij een aandeel."}</p>
    <div>
      {o.verkocht && <button type="button" onClick={daarna(() => o.zetZoek({ keuze: "", lijst: "", positie: "eerder" }))}>Eerder in portefeuille</button>}
      {o.gefilterd && <button type="button" onClick={daarna(o.wisFilters)}>Filters wissen</button>}
      {term && <button type="button" onClick={daarna(() => o.zetZoek({ term: "" }))}>Zoekterm wissen</button>}
      {!o.elders && <button type="button" onClick={() => voegToe(term)}>“{term}” zoeken om toe te voegen</button>}
    </div>
  </div>;
}

type Inhoud = { o: Overzicht; standen?: Standen; mislukt: boolean; /** De knop ⋮ op een `plek`. `lijst`: de naam van de lijst waarin die staat. */ menu: (a: Aandeel, plek: string, lijst?: string) => ReactNode;
  /** De positie van een aandeel, die zijn transacties opent. */ positie: (a: Aandeel) => ReactNode };

/** Blokken met een vlak per aandeel: per sector en per groep, en op een smal scherm ook de lijst. */
function Blokken({ o, standen, mislukt, menu, positie }: Inhoud) {
  const lijst = o.weergave === "lijst";
  return <div className={lijst ? styles.onderelkaar : styles.blokken}>{o.blokken.map(blok => <section key={blok.lijst ?? blok.kop ?? ""} className={styles.blok}>
    {blok.kop && <div className={styles.kop}><h2>{blok.kop}{o.weergave === "groep" && <> <small aria-label={aandelen(blok.rijen.length)}>{blok.rijen.length}</small></>}{blok.automatisch && <span className={styles.automatisch}> Automatisch</span>}</h2>
      {!lijst && <span>Gem. rendement</span>}</div>}
    <ul>{blok.rijen.map(a => {
      const plek = plekId(blok, a);
      return <li key={plek} id={rijId(plek)} className={plek === o.treffer?.id ? styles.treffer : undefined}>
        <div className={styles.vlak}><Aandeelvlak aandeel={a} stand={standVan(standen, a)} mislukt={mislukt} lijst={lijst}/>{positie(a)}</div>
        {menu(a, plek, blok.lijst && blok.kop)}
      </li>;
    })}</ul>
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
function Tabel({ o, standen, mislukt, menu, positie }: Inhoud) {
  return <div className={styles.lijst}><table>
    <colgroup><col/><col/><col/><col/><col/><col/><col/><col/><col/></colgroup>
    <thead><tr>
      <Kolomkop o={o} kolom="naam"/><th scope="col">Positie</th><Kolomkop o={o} kolom="industrie"/>
      <Kolomkop o={o} kolom="rendement" breed={2}/><Kolomkop o={o} kolom="koerswinst" breed={2}/><Kolomkop o={o} kolom="beslissing"/><th scope="col"><span className="visually-hidden">Details en beheer</span></th>
    </tr></thead>
    {o.blokken.map(blok => <tbody key={blok.kop ?? ""}>
      {blok.kop && <tr className={styles.tussenkop}><th scope="rowgroup" colSpan={9}>{blok.kop}</th></tr>}
      {blok.rijen.map(a => {
        const plek = plekId(blok, a);
        return <Aandeelrij key={plek} rijId={rijId(plek)} aandeel={a} stand={standVan(standen, a)} mislukt={mislukt} treffer={plek === o.treffer?.id} positie={positie(a)}>{menu(a, plek)}</Aandeelrij>;
      })}
    </tbody>)}
  </table></div>;
}

/** De aandelen in de gekozen weergave en volgorde. */
export function Aandelenlijst({ veld, voegToe, ...inhoud }: Inhoud & { veld: Veld; voegToe: (tekst: string) => void }) {
  const { o } = inhoud;
  const { treffer, plek } = o, id = treffer && rijId(treffer.id);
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
  return <>
    <Dekking o={o}/>
    {!o.aantal ? <GeenTreffer o={o} veld={veld} voegToe={voegToe}/> : o.tabel ? <Tabel {...inhoud}/> : <Blokken {...inhoud}/>}
  </>;
}
