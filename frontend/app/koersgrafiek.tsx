import { Fragment, useMemo } from "react";
import { Bronnen } from "./bronnen";
import { bedragregels, bijzin, splitsingenIn, vakkenIn, type Bedragregel, type Venster, type Verloop, type Zin } from "./koerscijfers";
import { Drieluik, Koerswinsttekst, Leeszin, Toelichting } from "./koerswinst";
import { Winstbron, type Feit } from "./prijstabel";
import { Grenzen } from "./verdienkracht/bronverantwoording";
import { dag, klein, opsomming, perAandeel, verschil } from "./verdienkracht/notatie";
import { Bespreek } from "./dialoog/kaarten";
import { useTekstvorm } from "./tekstvorm";
import { plaats } from "./cijferkenmerk";
import styles from "./verdienkracht.module.css";

const KEUZES = [["alles", "Alles"], ["10", "10 jaar"], ["5", "5 jaar"], ["3", "3 jaar"], ["1", "1 jaar"]] as const;

/** De gekozen periode van de grafiek. De pagina bewaart haar, zodat een gesprek dezelfde grafiek kent als het scherm. */
export type Koerskeuze = [keuze: string, kies: (keuze: string) => void];
export const KOERSBEGIN = "1";

const Zinnen = ({ zinnen }: { zinnen: Zin[] }) => zinnen.map(({ kop, tekst }) => <p key={tekst}>{kop && <><strong>{kop}</strong> </>}{tekst}</p>);
const Dividendopen = ({ venster: { cijfers: { met_dividend: met } } }: { venster: Venster }) =>
  met?.reden && <p><strong>{met.begrip} open.</strong> {met.reden}</p>;

/** Koers, jaarwinst per aandeel en koers / winst over de gekozen periode, met elke verandering uit de analyse. `twaalf`: de tegel koers / winst
    toont ook een winst over twaalf maanden. `vereist`: de kaart over de vereiste groei staat op de pagina. */
export function Koersgrafiek({ periode: [keuze, kies] = [KOERSBEGIN, () => {}], verloop, twaalf = false, vereist = false }: {
  periode?: Koerskeuze; verloop: Verloop; twaalf?: boolean; vereist?: boolean;
}) {
  const venster = verloop.perioden[keuze]!;
  const punten = useMemo(() => verloop.koers.punten.slice(venster.vanaf.koers), [verloop, venster]);
  const { slotkoers_eind: laatste } = venster.cijfers;
  const koers = perAandeel(laatste.waarde!, laatste.eenheid!), koersdag = `${verloop.koers.voluit} ${dag(laatste.peildatum!)}`;

  // Als tekst staan alle perioden onder elkaar, met één keer de uitleg die voor de hele reeks geldt.
  if (useTekstvorm()) return <>
    <h2>Volgde de koers de winst?</h2>
    <p>Laatste koers: {koers}, {koersdag}</p>
    <ul>{KEUZES.map(([naam, tekst]) => <li key={naam}><Verandering kop={`${tekst} · `} venster={verloop.perioden[naam]!}/>
      <Koerswinsttekst verloop={verloop} venster={verloop.perioden[naam]!}/>
      {verloop.perioden[naam]!.korter && <div>{verloop.perioden[naam]!.korter}</div>}
      <Voorbehouden verloop={verloop} venster={verloop.perioden[naam]!}/></li>)}</ul>
    <Zinnen zinnen={verloop.toelichting}/>
    <Toelichting venster={verloop.perioden.alles!} twaalf={twaalf} vereist={vereist}/>
    <Grenzen regels={winstgrenzen(verloop, verloop.perioden.alles!)}/>
  </>;

  return <div className="card" id="koers">
    <div className="card-h"><h2>Volgde de koers de winst?</h2>
      <p className={styles.nieuwste}><strong>{koers}</strong>{" "}
        <span className="muted">{koersdag}</span></p><Bespreek kaart="koers" keuze={keuze} toevoeging={KEUZES.find(([naam]) => naam === keuze)![1]}/></div>
    <div className="card-b">
      <div className={styles.koerskop}>
        <div className={`${styles.periode} ${styles.koersperiode}`} role="group" aria-label="Periode van de drie grafieken">
          {KEUZES.map(([naam, tekst]) => <button key={naam} aria-pressed={keuze === naam}
            className={keuze === naam ? "btn-primary" : undefined} onClick={() => kies(naam)}>{tekst}</button>)}
        </div>
        <Leeszin venster={venster}/>
      </div>
      <Drieluik key={keuze} verloop={verloop} venster={venster} punten={punten} twaalf={twaalf}/>
      <Dividendopen venster={venster}/>
      <Zinnen zinnen={venster.toelichting}/>
      <Grenzen regels={winstgrenzen(verloop, venster)}/>
      <Toelichting venster={venster} twaalf={twaalf} vereist={vereist}/>
    </div>
    <details className={styles.bedragen}><summary>Bekijk bedragen<span className="visually-hidden"> van koers, jaarwinst en koers / winst</span></summary>
      <div className="table-box"><table className={`table ${styles.tabel} ${styles.prijstabel}`}>
        <caption>Van begin naar einde: koers, winst per aandeel en koers / winst</caption>
        <tbody><Bedragen verloop={verloop} venster={venster}/></tbody>
      </table></div>
    </details>
  </div>;
}

/** De tabel van begin naar einde. Na de beginkoers staan de splitsingen, want zij rekenen oudere koersen om. */
function Bedragen({ verloop, venster }: { verloop: Verloop; venster: Venster }) {
  const [begin, ...rest] = bedragregels(verloop, venster);
  return <>
    <Rij regel={begin!}/>
    {splitsingenIn(verloop, venster).map(s => <tr key={s.peildatum}>
      <th scope="row">{s.begrip} <small className={`muted ${styles.herkomst}`}>{dag(s.peildatum)}{s.reden && <><br/>{s.reden}</>}</small></th>
      <td className={styles.waarde}><strong>{s.woorden}</strong><Stappen regels={s.herkomst?.stappen ?? []}/></td>
    </tr>)}
    {rest.map(regel => <Rij key={regel.id} regel={regel}/>)}
  </>;
}

const Stappen = ({ regels }: { regels: string[] }) => regels.map(tekst => <small key={tekst} className={styles.herkomst}>{tekst}</small>);

function Rij({ regel: { id, naam, bij, bedrag, regels, cijfer, bronnen, over = naam, redenBoven } }: { regel: Bedragregel }) {
  const feiten = cijfer.herkomst?.feiten as Feit[] | undefined;
  const bron = [...bronnen?.herkomst?.bronnen ?? [], ...cijfer.herkomst?.bronnen ?? []].filter(b => b.regels.length > 0);
  const bijBedrag = <><Stappen regels={redenBoven ? regels.filter(r => r !== cijfer.reden) : regels}/>
    {(bron.length > 0 || feiten) && <details className={styles.uitklap}><summary>Herkomst<span className="visually-hidden"> van {over}</span></summary>
      <div className={styles.herkomstblok}><Bronnen bronnen={bron}/>{feiten?.map(f => <Winstbron key={f.begrip + f.referentie} feit={f}/>)}</div></details>}</>;
  return <tr {...plaats(id, bedrag ?? "open")}>
    <th scope="row">{naam} {bij.length > 0 && <small className={`muted ${styles.herkomst}`}>{bij.map((deel, i) => <Fragment key={deel}>{i > 0 && <br/>}{deel}</Fragment>)}</small>}</th>
    {/* Op een smal scherm zet het blok alles onder elkaar. De twee koersveranderingen staan er zonder. */}
    <td className={styles.waarde}>{bronnen ? <><strong>{bedrag ?? "—"}</strong>{bijBedrag}</> : <div>{bedrag ? <strong>{bedrag}</strong> : "—"}{bijBedrag}</div>}</td>
  </tr>;
}

/** De verandering over één periode als tekst, zonder en met dividend, met haar begin en einde. */
function Verandering({ kop, venster }: { kop: string; venster: Venster }) {
  const { koersverandering: c, slotkoers_begin: begin, slotkoers_eind: eind } = venster.cijfers, dividend = bijzin.dividend(venster);
  const op = ({ waarde, eenheid, peildatum }: typeof begin) => `${perAandeel(waarde!, eenheid!)} op ${dag(peildatum!)}`;
  return <><p>{kop}<strong>{c.waarde == null ? "Verandering open" : verschil(c.waarde)}</strong>
    {" "}{c.basis} · {dividend && `${dividend} · `}van {op(begin)} tot {op(eind)}{c.reden && `. ${c.reden}`}</p>
    <Dividendopen venster={venster}/></>;
}

/** Wat bij de jaarwinsten in de grafiek is voorbehouden. Zegt de toelichting het al voor meer jaren samen, dan staat het er niet nog eens. */
function winstgrenzen(verloop: Verloop, venster: Venster) {
  const gezegd = venster.winsttoelichting?.map(({ tekst }) => klein(tekst)) ?? [];
  return vakkenIn(verloop, venster).flatMap(({ telt, gemeld }) => [...new Set([...telt.voorbehoud ?? [], ...gemeld?.voorbehoud ?? []])].flatMap((zin): [number, string][] => {
    const jaar = telt.periode?.jaar;
    return jaar == null || gezegd.some(tekst => tekst.includes(klein(zin.replace(`Winst ${jaar}: `, "").replace(/\.$/, "")))) ? [] : [[jaar, zin]];
  }));
}

/** Wat het scherm alleen bij de bedragen zegt, met de namen van de cijfers waarvoor het geldt. */
function Voorbehouden({ verloop, venster }: { verloop: Verloop; venster: Venster }) {
  const naam = (veld: Venster["voorbehouden"][number]["bij"][number]) => {
    const c = veld === "jaareinden" ? verloop.jaareinden : venster.cijfers[veld]!;
    return c.voluit ?? c.begrip;
  };
  return venster.voorbehouden.map(({ tekst, bij }) => <div key={tekst}>Voorbehoud bij {opsomming.format(bij.map(naam))}: {tekst}</div>);
}
