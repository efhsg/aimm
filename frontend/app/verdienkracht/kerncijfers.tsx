import Link from "next/link";
import type { ReactNode } from "react";
import type { Gemiddelde, Jaar, Periodecijfers, Uitkomst } from "./model";
import { kasPerWinstnaam, kasnamen, maatnaam, type Kasnamen } from "./namen";
import { bereik, groot, jarenreeks, klein, lengtetekst, metTeken, miljoen, opsomming, percentage, perTekst, punt, samenOfPerJaar } from "./notatie";
import { afleiding, begrenzing, circa, conclusie, geschat, openReden, perJaar, periodeontvangsten } from "./kasmaat";
import { Minigrafiek, heeftVerloop, type Minijaar } from "./minigrafiek";
import { Melding } from "../melding";
import { BEWIJS, cijfer } from "../cijferkenmerk";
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

/** Bovenaan: per kerncijfer het getal, zijn verloop, één vergelijking, één statusregel en de kaart met het verloop.
    `children`: de tegels die een andere kaart samenvatten. */
export function Kerncijfers({ analyse, cijfers, voorbehoud, children }: Uitkomst & { children?: ReactNode; cijfers: Periodecijfers;
  /** Of de kaart van het rendement een voorbehoud toont. */
  voorbehoud: boolean;
}) {
  const { marge, rendement } = cijfers;
  const { jaren: reeks } = analyse;
  const namen = kasnamen(analyse);
  const alsTekst = useTekstvorm();
  const [eerste, laatste] = cijfers.jaren;
  return <>{cijfers.ontbrekend.map(m => <Melding key={m.invoer} soort="info" kop="Ontbreekt.">{m.tekst}</Melding>)}
  <div className={styles.tegelvak}><ul className={`${styles.kerncijfers} ${styles.brede}`} id="kerncijfers" aria-label={`Kerncijfers ${eerste}–${laatste}`}>
    <Kengetal naam={maatnaam(analyse, "marge")} cijfer={marge} waarden={cijfers.ontleding.maten.marge.waarden} reeks={reeks}
      link={["#marge", "Marge per jaar"]}
      bij={marge.voorbehoud && `voorbehoud ${jarenreeks(marge.voorbehoud.jaren)}: ${marge.voorbehoud.tekst}`}/>
    <Kengetal naam={maatnaam(analyse, "rendement")} cijfer={rendement} waarden={cijfers.ontleding.maten.rendement.waarden} reeks={reeks}
      link={["#rendement", "Rendement per jaar"]} bij={voorbehoud && `voorbehoud, zie ${alsTekst ? "‘Let op’ hieronder" : "de kaart"}`}/>
    <KasPerWinst kas={cijfers.kas_per_winst} reeks={reeks} namen={namen}/>
    <KasNaLeases vrij={cijfers.kas_na_leases} reeks={reeks} naam={namen.vrij}/>
    {children}
  </ul></div></>;
}

export function Tegel({ naam, periode, getal, beeld, vergelijking, status, link, kenmerk }: Tegelinhoud & {
  naam: string; beeld?: ReactNode;
  /** Alleen bij een tegel met één getal dat nergens anders bij zijn herkomst staat. */ kenmerk?: ReturnType<typeof cijfer>;
}) {
  const regel = groot(status.filter(Boolean).join(" · "));
  const voorbehoud = kenmerk?.["data-voorbehoud"];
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
function Kengetal({ naam, cijfer: c, waarden, reeks, link, bij }: {
  naam: string; cijfer: Gemiddelde; waarden: Record<string, string | null>; reeks: Jaar[]; link: [string, string]; bij?: string | false;
}) {
  const jaren: Minijaar[] = reeks.map(({ jaar }) => ({ jaar, waarde: getal(waarden[jaar]), sluitAan: true }));
  const soort = Object.fromEntries(c.invloed?.map(i => [i.jaar, i.soort]) ?? []);
  return <Tegel naam={naam} periode={c.jaar} link={link}
    getal={kengetal(c.waarde)}
    beeld={heeftVerloop(jaren) && <Minigrafiek jaren={jaren} gemiddeld={getal(c.gemiddeld)} uitschieters={c.invloed?.map(i => i.jaar)}
      label={`${naam} per jaar. ${jaren.map(({ jaar, waarde }) =>
        `${jaar}: ${waarde == null ? "ontbreekt" : `${punt(waarde)}%`}${soort[jaar] ? `, ${soort[jaar]}` : ""}`).join(". ")}.${
        c.gemiddeld ? ` Gemiddeld ${punt(c.gemiddeld)}% over ${jarenreeks(c.gemiddeld_jaren ?? [])}.` : ""}`}/>}
    vergelijking={vergelijking(c)}
    status={[
      afgeleid(waarden, reeks),
      // Ontbreekt het nieuwste jaar, dan staat dat al bij het getal.
      ontbrekend(Object.keys(c.ontbreekt).map(Number).filter(j => c.waarde || j !== c.jaar)),
      c.beperkt.length > 0 && `beperkt vergelijkbaar: ${opsomming.format(c.beperkt.map(b => `${b.van}–${b.tot}`))}`,
      bij,
    ]}/>;
}

const kengetal = (waarde?: string) => waarde ? <strong>{punt(waarde)}%</strong> : ontbreekt;

/** Rust maar een deel van het verloop op een afgeleid bedrijfsresultaat, dan staan die jaren erbij. */
function afgeleid(waarden: Record<string, string | null>, reeks: Jaar[]) {
  const bekend = reeks.filter(r => waarden[r.jaar] != null);
  return samenOfPerJaar(bekend.map(r => [r.jaar, r.onderbouwing?.resultaat?.opbouw]));
}

/** Marge of rendement zonder beeld en zonder kaart eronder: het gemiddelde als getal en elke reden voluit.
    `kaartvoorbehoud` is de tekst waarnaar de tegel met ‘zie de kaart’ verwijst. */
export function kengetalVoluit(cijfers: Periodecijfers, maat: "marge" | "rendement", reeks: Jaar[], kaartvoorbehoud?: string): Tegelinhoud & { gemiddeld?: Tegelinhoud } {
  const c = cijfers[maat];
  const meldingen = cijfers.ontbrekend.filter(m => m.maten.includes(maat));
  const gemeld = new Set(meldingen.flatMap(m => m.jaren));
  return {
    periode: c.jaar, getal: kengetal(c.waarde),
    gemiddeld: c.gemiddeld ? { getal: kengetal(c.gemiddeld), periode: `gemiddeld ${jarenreeks(c.gemiddeld_jaren ?? [])}`, status: [] } : undefined,
    vergelijking: [c.reden, c.vergelijking_reden].filter(Boolean).join(" "),
    status: [
      afgeleid(cijfers.ontleding.maten[maat].waarden, reeks),
      ...meldingen.map(m => m.tekst),
      ...perTekst(Object.entries(c.ontbreekt).filter(([j]) => !gemeld.has(Number(j)) && (c.waarde || Number(j) !== c.jaar)))
        .map(([jaren, reden]) => `${jaren} ontbreekt: ${reden}`),
      ...c.beperkt.map(b => `beperkt vergelijkbaar: ${b.van}–${b.tot}. ${reeks.find(r => r.jaar === b.tot)?.kapitaal?.[maat].breuk?.uitleg ?? ""}`),
      maat === "marge" && c.voorbehoud && `voorbehoud ${jarenreeks(c.voorbehoud.jaren)}: ${c.voorbehoud.tekst}`,
      kaartvoorbehoud && `voorbehoud: ${kaartvoorbehoud}`,
    ],
  };
}

/** De kas tegenover de groepswinst over de vergelijkbare jaren, met per jaar beide bedragen. */
function KasPerWinst({ kas, reeks, namen }: { kas: Periodecijfers["kas_per_winst"]; reeks: Jaar[]; namen: Kasnamen }) {
  const naam = kasPerWinstnaam(namen);
  // Als tekst staan de jaren bij ‘Kas en groepswinst per jaar’ en is er geen punt om te duiden.
  const { mee, jaren, verloop, perJaarTekst, inhoud } = kasPerWinst(kas, reeks, namen, useTekstvorm() ? "tekst" : "tegel");
  return <Tegel naam={naam} {...inhoud}
    kenmerk={cijfer(naam, bereik(mee), { uit: mee.map(j => ["kas", namen.vrij, j]), status: kas.status ?? "open",
      geschat: geschat(kas.kasmaat?.markeringen),
      uitleg: [`Som van de kas gedeeld door de som van de ${klein(namen.groepswinst)} over de jaren die meetellen${
        kas.totalen ? `: ${circa(kas.bedragmarkeringen?.vrij)}${miljoen(kas.totalen.vrij)} tegenover ${miljoen(kas.totalen.groepswinst)} miljoen ${kas.valuta}` : ""}.`,
        perJaarTekst].filter(Boolean).join(" "), voorbehoud: periodeontvangsten(kas.kasmaat, kas.valuta, jarenreeks(mee)) })}
    beeld={verloop && <AlleenScherm>
      <Minigrafiek jaren={jaren} label={perJaarTekst}/>
      <small className="muted" data-naam="">punt is kas, streep is winst</small>
    </AlleenScherm>}/>;
}

/** `voluit` noemt, zonder beeld en zonder kaart eronder, ook de redenen die anders alleen op de kaart staan. */
export function kasPerWinst(kas: Periodecijfers["kas_per_winst"], reeks: Jaar[], namen: Kasnamen, vorm: "tegel" | "tekst" | "voluit") {
  const { jaren: mee = [], kasmaat } = kas;
  const voluit = vorm === "voluit";
  const markeringen = kasmaat?.markeringen;
  // Een jaar met alleen een grens telt soms mee in de som, maar heeft geen eigen punt.
  const jaren = reeks.map(({ jaar, kas: k }) => {
    const telt = mee.includes(jaar) && k?.bedragen?.vrij != null;
    return { jaar, waarde: telt ? getal(k.bedragen?.vrij) : undefined, winst: telt ? getal(k.bedragen?.groepswinst) : undefined,
      open: k?.kasmaat?.conclusie === "open", bij: geschat(k?.kasmaat?.markeringen) };
  });
  const punten = jaren.filter(j => j.waarde != null);
  // Over alle jaren die meetellen, ook een jaar met alleen een grens en dus zonder punt.
  const open = jaren.filter(j => j.open && mee.includes(j.jaar)).map(j => j.jaar);
  const verloop = heeftVerloop(jaren);
  const oordeel = [kas.reden, conclusie(kasmaat)].filter(Boolean).join(" ");
  const grensreden = kasmaat?.reden === "grens";
  // Zonder enig bedrag valt er per jaar niets te beschrijven, ook geen valuta.
  const perJaarTekst = punten.length === 0 ? "" : `${namen.vrij} tegenover ${klein(namen.groepswinst)} per jaar in miljoenen ${kas.valuta}. ${jaren.map(j =>
    `${j.jaar}: ${j.waarde == null ? "niet in beeld" : `kas ${miljoen(j.waarde)}${j.bij ? " (geschat)" : ""}, winst ${miljoen(j.winst)}${
      j.open ? ", conclusie open" : ""}`}`).join(". ")}.`;
  // Per reden de jaren waarvan het oordeel open is; de reden voor de hele periode staat er al.
  const openRedenen = () => perTekst(reeks.filter(r => open.includes(r.jaar)).map(r => {
    const reden = openReden(r.kas?.kasmaat, r.kas?.valuta);
    return [String(r.jaar), reden && reden !== openReden(kasmaat, kas.valuta) ? `: ${reden}` : ""];
  }));
  const inhoud: Tegelinhoud = { periode: bereik(mee), link: ["#kas", "Van winst naar kas"],
    getal: kas.verhouding ? <strong>{kas.grens && <small>{kas.grens.soort} </small>}{circa(markeringen)}{punt(kas.verhouding)}%</strong> : ontbreekt,
    vergelijking: kas.per_jaar ? <>{oordeel && <>{oordeel}<br/></>}<b>Per jaar:</b> {perJaar(kas.per_jaar)}</> : oordeel,
    status: [
      schatting([geschat(markeringen) && "≈"], markeringen),
      // Zonder vergelijkbare jaren zegt de reden bij het getal dat al.
      ...voluit ? perTekst(Object.entries(kas.uitgesloten ?? {})).map(([welke, reden]) => `telt niet mee: ${welke} · ${reden}`)
        : [mee.length > 0 && Object.keys(kas.uitgesloten ?? {}).length > 0 && `telt niet mee: ${jarenreeks(Object.keys(kas.uitgesloten!))}`],
      ...voluit ? perTekst(Object.entries(kas.grensjaren ?? {})).map(([welke, reden]) => `alleen een bovengrens bekend, niet meegeteld: ${welke} · ${reden}`)
        : [kas.grensjaren && `alleen een bovengrens bekend, niet meegeteld: ${jarenreeks(Object.keys(kas.grensjaren))}`],
      kas.grens && !grensreden && `alleen een bovengrens bekend in ${jarenreeks(kas.grens.jaren)}`,
      ...begrenzing(kasmaat, kas.valuta, Object.fromEntries((kasmaat?.voor ?? []).map(n => [n, kasmaat?.voor_jaren?.[n] ?? mee])),
        mee.length, kas.grens?.jaren),
      ...voluit && kas.grens ? perTekst(reeks.flatMap(r => kas.grens!.jaren.includes(r.jaar) && r.kas?.grenzen?.vrij ? [[String(r.jaar), klein(r.kas.grenzen.vrij.reden)] as [string, string]] : []))
        .map(([welke, reden]) => `hoogstens in ${welke}: ${reden}`) : [],
      voluit && periodeontvangsten(kasmaat, kas.valuta, jarenreeks(mee)),
      // Is de conclusie over de hele periode en over elk jaar open, dan staat dat er al.
      kasmaat && open.length > 0 && !(kasmaat.conclusie === "open" && open.length === mee.length)
        && (voluit ? openRedenen().map(([welke, reden]) => `conclusie open in ${welke}${reden}`).join(" · ")
          : `${vorm === "tekst" || !verloop || !punten.some(j => j.open) ? "" : "open punt: "}conclusie open in ${jarenreeks(open)}`),
    ] };
  return { mee, jaren, verloop, perJaarTekst, inhoud };
}

/** Het nieuwste jaar tegenover het jaar ervoor, met elk jaar in dezelfde valuta. */
function KasNaLeases({ vrij, reeks, naam }: { vrij: Periodecijfers["kas_na_leases"]; reeks: Jaar[]; naam: string }) {
  const alsTekst = useTekstvorm();
  const metBedrag = reeks.filter(r => r.kas?.bedragen?.vrij != null);
  const lijn = vrij.verloop;
  const inBeeld = metBedrag.filter(r => lijn?.jaren.includes(r.jaar));
  const bij = (r: Jaar) => r.kas?.kasmaat?.markeringen;
  const jaren = reeks.map(r => ({ jaar: r.jaar, waarde: inBeeld.includes(r) ? getal(r.kas?.bedragen?.vrij) : undefined,
    open: geschat(bij(r)), voor: r.kas?.kasmaat?.voor ?? [], sluitAan: lijn?.verbonden.includes(r.jaar) }));
  const verloop = heeftVerloop(jaren);
  const getoond = reeks.filter(r => inBeeld.includes(r) || (vrij.bedrag != null && r.jaar === vrij.jaar));
  const perBetaling: Record<string, number[]> = {};
  for (const r of getoond) for (const betaling of r.kas?.kasmaat?.voor ?? []) (perBetaling[betaling] ??= []).push(r.jaar);
  const markeringen = [...new Set([...vrij.kasmaat?.markeringen ?? [], ...vrij.verschil_markeringen ?? [], ...verloop ? inBeeld.flatMap(r => bij(r) ?? []) : []])];
  const elders = (rijen: Jaar[]) => rijen.filter(r => r.jaar !== vrij.jaar).map(r => r.jaar);
  const grens = elders(reeks.filter(r => !metBedrag.includes(r) && r.kas?.grenzen?.vrij));
  const deel = circa(vrij.verschil_markeringen);
  const verandering = vrij.bedrag == null ? vrij.reden : vrij.verschil != null
    ? <>{deel}{metTeken(Number(vrij.verschil), miljoen(Math.abs(Number(vrij.verschil))))}
      {vrij.groei != null && ` (${deel}${metTeken(Number(vrij.groei), percentage(Math.abs(Number(vrij.groei)), 0))}%)`}
      {" "}ten opzichte van {vrij.vorig_jaar}{vrij.verschil_bekend && ", alleen de bekende posten"}</>
    : vrij.verschil_reden && `Verandering ten opzichte van ${vrij.vorig_jaar} niet vast te stellen: ${vrij.verschil_reden}`;
  // Het oordeel over dit jaar; blijft het open, dan staat de reden in de statusregel.
  const oordeel = conclusie(vrij.kasmaat);
  return <Tegel naam={naam} periode={vrij.jaar} link={["#kasjaren", "Kas per jaar"]}
    getal={vrij.bedrag != null ? <strong>{vrij.grens && <small>{vrij.grens} </small>}{circa(vrij.kasmaat?.markeringen)}{miljoen(vrij.bedrag)}
      {" "}<small>miljoen {vrij.valuta}</small></strong> : ontbreekt}
    beeld={verloop && <AlleenScherm><Minigrafiek allePunten jaren={jaren} label={`${naam} per jaar in miljoenen ${lijn?.valuta}. ${jaren.map(j =>
      `${j.jaar}: ${j.waarde == null ? "niet in beeld" : `${miljoen(j.waarde)}${j.open ? " (geschat)" : ""}${
        j.voor.length ? `, vóór ${opsomming.format(j.voor)}` : ""}`}`).join(". ")}.`}/></AlleenScherm>}
    vergelijking={oordeel ? <>{verandering}{verandering && " · "}{oordeel}</> : verandering}
    status={[
      schatting([(geschat(vrij.kasmaat?.markeringen) || geschat(vrij.verschil_markeringen)) && "≈", !alsTekst && verloop && jaren.some(j => j.open && j.waarde != null) && "open punt"], markeringen),
      ontbrekend(elders(reeks.filter(r => !metBedrag.includes(r) && !r.kas?.grenzen?.vrij))),
      grens.length > 0 && `alleen een bovengrens bekend in ${jarenreeks(grens)}`,
      !!lijn?.andere_valuta.length && `andere valuta, niet in beeld: ${jarenreeks(lijn.andere_valuta)}`,
      !!lijn?.andere_activiteiten.length && `andere activiteiten in ${jarenreeks(lijn.andere_activiteiten)}`,
      ...begrenzing(vrij.kasmaat, vrij.valuta, perBetaling, getoond.length),
      vrij.lengte && `beperkt vergelijkbaar: ${lengtetekst(vrij.vorig_jaar!, vrij.jaar, vrij.lengte)}`,
      vrij.grens_reden,
      vrij.groei_reden && `groeipercentage niet te berekenen: ${vrij.groei_reden}`,
    ]}/>;
}

const getal = (w?: string | null) => w == null ? undefined : Number(w);

const ontbrekend = (jaren: number[]) =>
  jaren.length > 0 && `${jarenreeks(jaren)} ${jaren.length === 1 ? "ontbreekt" : "ontbreken"}`;

/** Wat `≈` en een open punt in deze tegel betekenen en waar het bedrag vandaan komt. */
function schatting(tekens: (string | false)[], markeringen?: string[]) {
  const getoond = tekens.filter(Boolean).join(" en ");
  return [getoond && `${getoond}: geschat`, afleiding(markeringen)].filter(Boolean).join(", ");
}

/** Het nieuwste jaar tegenover het gemiddelde, dat als getal bij zijn streeplijn staat; zonder vergelijking de reden. */
function vergelijking(c: Gemiddelde) {
  if (c.verschil == null || !c.gemiddeld) return c.vergelijking_reden ?? c.reden;
  const gemiddeld = `het gemiddelde over ${jarenreeks(c.gemiddeld_jaren ?? [])}`;
  return c.plaats === "gelijk" ? `Gelijk aan ${gemiddeld}`
    : `${percentage(Math.abs(Number(c.verschil)))} procentpunt ${c.plaats} ${gemiddeld}`;
}
