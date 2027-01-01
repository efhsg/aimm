import Link from "next/link";
import type { ReactNode } from "react";
import type { Gemiddelde, Jaar, Kerntegel, Periodecijfers, Tegelregel, Uitkomst } from "./model";
import { bereik, groot, jarenreeks, miljoen, ongeveer, punt } from "./notatie";
import { Minigrafiek, heeftVerloop, type Minijaar } from "./minigrafiek";
import { Melding } from "../melding";
import { grenswoord, isOpen, metStatus, type Uitkomstcijfer } from "../cijfer";
import { voorbehoudregel } from "../cijferregel";
import { BEWIJS, plaats } from "../cijferkenmerk";
import type { Lijstcijfer } from "../dialoog/cijfers";
import { KAARTEN } from "../dialoog/kaarten";
import { AlleenScherm, useTekstvorm } from "../tekstvorm";
import styles from "../verdienkracht.module.css";

type Delen = (string | false | 0 | undefined | null)[];
export const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;

/** Wat een tegel zegt, los van haar vorm. De vergelijking van twee aandelen toont dezelfde inhoud in een tabelcel. */
export type Tegelinhoud = {
  periode?: ReactNode; getal: ReactNode; vergelijking?: ReactNode;
  /** Alleen wat het getal, de vergelijking of het oordeel begrenst, elk feit één keer. */
  status: Delen; link?: [string, string];
};

/** De regels van een tegel. Alleen naast een grafiek geldt de vorm die daarnaar verwijst. */
const regels = (status: Tegelregel[], metBeeld = false) => status.map(r => metBeeld ? r.beeld ?? r.tekst : r.tekst);

/** Bovenaan: per kerncijfer het getal, zijn verloop, één vergelijking, één statusregel en de kaart met het verloop.
    `children`: de tegels die een andere kaart samenvatten. */
export function Kerncijfers({ analyse: { jaren: reeks }, cijfers, voorbehoud, children }: Uitkomst & { children?: ReactNode; cijfers: Periodecijfers;
  /** Of de kaart van het rendement een voorbehoud toont. */
  voorbehoud: boolean;
}) {
  const alsTekst = useTekstvorm();
  const [eerste, laatste] = cijfers.jaren;
  return <>{cijfers.ontbrekend.map(m => <Melding key={m.invoer} soort="info" kop="Ontbreekt.">{m.tekst}</Melding>)}
  <div className={styles.tegelvak}><ul className={`${styles.kerncijfers} ${styles.brede}`} id="kerncijfers" aria-label={`Kerncijfers ${eerste}–${laatste}`}>
    <Kengetal tegel={cijfers.tegels.marge} gemiddelde={cijfers.marge} waarden={cijfers.ontleding.maten.marge.waarden} reeks={reeks} link={["#marge", "Marge per jaar"]}/>
    <Kengetal tegel={cijfers.tegels.rendement} gemiddelde={cijfers.rendement} waarden={cijfers.ontleding.maten.rendement.waarden} reeks={reeks}
      link={["#rendement", "Rendement per jaar"]} bij={voorbehoud && `voorbehoud, zie ${alsTekst ? "‘Let op’ hieronder" : "de kaart"}`}/>
    <KasPerWinst tegel={cijfers.tegels.kas_per_winst}/>
    <KasNaLeases tegel={cijfers.tegels.kas_na_leases}/>
    {children}
  </ul></div></>;
}

export function Tegel({ naam, periode, getal, beeld, vergelijking, status, link, kenmerk, voorbehoud }: Tegelinhoud & {
  naam: string; beeld?: ReactNode;
  /** Alleen bij een tegel met één getal dat nergens anders bij zijn herkomst staat. */ kenmerk?: object; /** Wat het getal begrenst, voluit. */ voorbehoud?: string;
}) {
  const regel = groot(status.filter(Boolean).join(" · "));
  if (useTekstvorm()) return <li>
    <div>{naam}{periode && <> · {periode}</>}: {getal}</div>
    {vergelijking && <div>{vergelijking}</div>}
    {regel && <div>{regel}</div>}
    {beeld}
  </li>;
  return <li className="card" {...kenmerk}>
    <span className={`muted ${styles.tegelkop}`} data-naam=""><span>{naam}</span><span>{periode}</span></span>
    {getal}
    {beeld && <div className={styles.tegelbeeld}>{beeld}</div>}
    {vergelijking && <span className={styles.tegelzin}>{vergelijking}</span>}
    {(regel || voorbehoud) && <div className={`muted ${styles.tegelstatus}`}>
      {regel && <small>{regel}</small>}
      {/* Een eigen element, zodat het voorbehoud geen deel wordt van de uitgelezen waarde. */}
      {voorbehoud && <small {...BEWIJS}>{voorbehoud}</small>}
    </div>}
    {/* Via Next, anders werkt de terugknop van de browser niet meer tussen de tabbladen. */}
    {link && <Link className={styles.tegellink} href={link[0]}>{link[1]} ›</Link>}
  </li>;
}

/** Marge of rendement: het nieuwste jaar tegenover het gemiddelde. */
function Kengetal({ tegel: { cijfer: c, vergelijking, verandering, status, gemiddelde: midden }, gemiddelde: { invloed = [] }, waarden, reeks, link, bij }: {
  tegel: Kerntegel; gemiddelde: Gemiddelde; waarden: Record<string, string | null>; reeks: Jaar[]; link: [string, string]; bij?: string | false;
}) {
  const jaren: Minijaar[] = reeks.map(({ jaar }) => ({ jaar, waarde: getal(waarden[jaar]), sluitAan: true }));
  const soort = Object.fromEntries(invloed.map(i => [i.jaar, i.soort]));
  return <Tegel naam={c.begrip} periode={c.periode.jaar} link={link} getal={kengetal(c)} vergelijking={metVerandering(vergelijking, verandering)} status={[...regels(status), bij]}
    beeld={heeftVerloop(jaren) && <Minigrafiek jaren={jaren} gemiddeld={getal(midden?.waarde)} uitschieters={invloed.map(i => i.jaar)}
      label={`${c.begrip} per jaar. ${jaren.map(({ jaar, waarde }) =>
        `${jaar}: ${waarde == null ? "ontbreekt" : `${punt(waarde)}%`}${soort[jaar] ? `, ${soort[jaar]}` : ""}`).join(". ")}.${
        midden ? ` Gemiddeld ${punt(midden.waarde!)}% over ${jarenreeks(midden.periode.jaren ?? [])}.` : ""}`}/>}/>;
}

const kengetal = (c: Uitkomstcijfer) => isOpen(c) ? ontbreekt : <strong>{c.grens && <small>{c.grens} </small>}{ongeveer(c)}{punt(c.waarde!)}%</strong>;

/** Een tegel zonder beeld en zonder kaart eronder: elke reden voluit en bij marge en rendement het gemiddelde als getal.
    `kaartvoorbehoud` is de tekst waarnaar de tegel met ‘zie de kaart’ verwijst. */
export function tegelVoluit(cijfers: Periodecijfers, welke: "marge" | "rendement" | "kas_per_winst", kaartvoorbehoud?: string): Tegelinhoud & { gemiddeld?: Tegelinhoud } {
  const { cijfer: c, gemiddelde, voluit, ...tegel } = cijfers.tegels[welke];
  return { periode: c.periode.jaar ?? bereik(c.periode.jaren), getal: kengetal(c), vergelijking: metVerandering(voluit?.vergelijking ?? metPerJaar(tegel), tegel.verandering),
    gemiddeld: gemiddelde && { getal: kengetal(gemiddelde), periode: `gemiddeld ${jarenreeks(gemiddelde.periode.jaren ?? [])}`, status: [] },
    status: [...regels(voluit?.status ?? tegel.status), kaartvoorbehoud && `voorbehoud: ${kaartvoorbehoud}`] };
}

const metVerandering = (vergelijking: ReactNode, verandering?: string) => verandering ? <>{vergelijking && <>{vergelijking}<br/></>}{verandering}</> : vergelijking;
const metPerJaar = ({ vergelijking, per_jaar }: Pick<Kerntegel, "vergelijking" | "per_jaar">) => per_jaar ? <>{vergelijking && <>{vergelijking}<br/></>}<b>Per jaar:</b> {per_jaar}</> : vergelijking;

const VERHOUDING = "verhouding";
/** Het cijfer dat alleen op deze kaart in deze vorm staat, voor het gesprek: de kas tegenover de winst, met de vergelijking en wat haar begrenst.
    De andere tegels vatten een cijfer samen dat met zijn herkomst op zijn eigen kaart staat. */
export function kerncijferlijst(cijfers: Periodecijfers): Lijstcijfer[] {
  const { cijfer: c, vergelijking, per_jaar, status, uitleg = [], beschrijving } = cijfers.tegels.kas_per_winst, mee = c.periode.jaren ?? [], open = isOpen(c);
  const jaar = bereik(mee);
  return [{ id: `kerncijfers|${VERHOUDING}|${jaar}`, kaart: KAARTEN.kerncijfers[1], begrip: c.begrip, jaar, geschat: !!c.geschat, uit: mee.map(j => ["kas", "vrij", j] as const),
    tekst: open ? "open" : metStatus([`${grenswoord(c)}${ongeveer(c)}${punt(c.waarde!)}%`, vergelijking, per_jaar && `Per jaar: ${per_jaar}`, ...regels(status)].filter(Boolean).join(" · "), c),
    vooraan: open && c.reden ? [c.reden] : [], toelichting: [...uitleg, ...beschrijving ? [beschrijving] : [], ...voorbehoudregel(c.voorbehoud)] }];
}

/** De kas tegenover de groepswinst over de vergelijkbare jaren, met per jaar beide bedragen. */
function KasPerWinst({ tegel }: { tegel: Kerntegel }) {
  const { cijfer: c, punten = [], beschrijving = "" } = tegel, periode = bereik(c.periode.jaren);
  const jaren: Minijaar[] = punten.map(p => ({ jaar: p.jaar, waarde: getal(p.waarde), winst: getal(p.winst), open: p.open }));
  // Als tekst staan de jaren bij ‘Kas en groepswinst per jaar’ en is er geen punt om te duiden.
  const verloop = heeftVerloop(jaren), metBeeld = !useTekstvorm() && verloop;
  return <Tegel naam={c.begrip} periode={periode} link={["#kas", "Van winst naar kas"]} getal={kengetal(c)} vergelijking={metPerJaar(tegel)} status={regels(tegel.status, metBeeld)}
    voorbehoud={c.voorbehoud?.join(" ")} kenmerk={plaats(`kerncijfers|${VERHOUDING}|${periode}`, isOpen(c) ? "open" : `${grenswoord(c)}${ongeveer(c)}${punt(c.waarde!)}%`)}
    beeld={verloop && <AlleenScherm>
      <Minigrafiek jaren={jaren} label={beschrijving}/>
      <small className="muted" data-naam="">punt is kas, streep is winst</small>
    </AlleenScherm>}/>;
}

/** Het nieuwste jaar tegenover het jaar ervoor, met elk jaar in dezelfde valuta. */
function KasNaLeases({ tegel: { cijfer: c, vergelijking, punten = [], beschrijving = "", status } }: { tegel: Kerntegel }) {
  const jaren: Minijaar[] = punten.map(p => ({ jaar: p.jaar, waarde: getal(p.waarde), open: p.open, sluitAan: p.sluitAan }));
  const verloop = heeftVerloop(jaren), metBeeld = !useTekstvorm() && verloop;
  return <Tegel naam={c.begrip} periode={c.periode.jaar} link={["#kasjaren", "Kas per jaar"]} vergelijking={vergelijking} status={regels(status, metBeeld)}
    getal={isOpen(c) ? ontbreekt : <strong>{c.grens && <small>{c.grens} </small>}{ongeveer(c)}{miljoen(c.waarde)}{" "}<small>miljoen {c.eenheid}</small></strong>}
    beeld={verloop && <AlleenScherm><Minigrafiek allePunten jaren={jaren} label={beschrijving}/></AlleenScherm>}/>;
}

const getal = (w?: string | null) => w == null ? undefined : Number(w);
