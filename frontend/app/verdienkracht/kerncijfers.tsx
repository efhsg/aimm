import Link from "next/link";
import type { ReactNode } from "react";
import type { Gemiddelde, Periodecijfers } from "./model";
import { bereik, jarenreeks, metTeken, miljoen, opsomming, percentage, punt } from "./notatie";
import { conclusie, markering, voorbehoud } from "./kasmaat";
import { Melding } from "../melding";
import { Status } from "./herkomst";
import styles from "../verdienkracht.module.css";

/** Bovenaan: per kerncijfer het getal, één vergelijking, één statusregel en de kaart met het verloop. */
export function Kerncijfers({ cijfers }: { cijfers: Periodecijfers }) {
  const { marge, rendement, kas_per_winst: kas, kas_na_leases: vrij } = cijfers;
  const [eerste, laatste] = cijfers.jaren;
  const ontbreekt = <span className={styles.ontbreekt}>Ontbreekt</span>;
  const kasstatus = [
    kas.totalen && `${kas.grens ? `${kas.grens.soort} ` : ""}${miljoen(kas.totalen.vrij)} tegenover ${miljoen(kas.totalen.groepswinst)} miljoen ${kas.valuta}`,
    ...voorbehoud(kas.kasmaat, kas.valuta, kas.jaren),
    kas.verliesjaren?.length && `met het groepsverlies van ${jarenreeks(kas.verliesjaren)}`,
    kas.grens && `alleen een bovengrens bekend in ${jarenreeks(kas.grens.jaren)}`,
    kas.grensjaren && `alleen een bovengrens bekend, niet meegeteld: ${jarenreeks(Object.keys(kas.grensjaren))}`,
    kas.uitgesloten && Object.keys(kas.uitgesloten).length > 0 && `telt niet mee: ${jarenreeks(Object.keys(kas.uitgesloten))}`,
  ];
  return <>{cijfers.ontbrekend.map(m => <Melding key={m.invoer} soort="info" kop="Ontbreekt.">{m.tekst}</Melding>)}
  <ul className={styles.kerncijfers} aria-label={`Kerncijfers ${eerste}–${laatste}`}>
    <Tegel naam="Operationele marge" periode={marge.jaar} link={["#marge", "Marge per jaar"]}
      getal={marge.waarde ? <strong>{punt(marge.waarde)}%</strong> : ontbreekt}
      vergelijking={vergelijking(marge)} status={status(marge)}
      voorbehoud={marge.voorbehoud && `${jarenreeks(marge.voorbehoud.jaren)}: ${marge.voorbehoud.tekst}`}/>
    <Tegel naam="Rendement op aangewend kapitaal" periode={rendement.jaar} link={["#rendement", "Rendement per jaar"]}
      getal={rendement.waarde ? <strong>{punt(rendement.waarde)}%</strong> : ontbreekt}
      vergelijking={vergelijking(rendement)} status={status(rendement)}/>
    <Tegel naam="Kas na leases en rente / groepswinst" periode={bereik(kas.jaren)} link={["#kas", "Van winst naar kas"]}
      getal={kas.verhouding ? <strong>{kas.grens && <small>{kas.grens.soort} </small>}{punt(kas.verhouding)}%</strong> : ontbreekt}
      vergelijking={conclusie(kas.kasmaat, kas.valuta) ?? kas.reden} status={zin(kasstatus)}
      vaststelling={markering(kas.kasmaat?.markeringen)} geldt={kas.kasmaat?.conclusie ? "Verhouding en oordeel" : "Verhouding"}/>
    <Tegel naam="Kas na leases en rente" periode={vrij.jaar} link={["#kasjaren", "Kas per jaar"]}
      getal={vrij.bedrag != null ? <strong>{vrij.grens && <small>{vrij.grens} </small>}{miljoen(vrij.bedrag)} <small>miljoen {vrij.valuta}</small></strong> : ontbreekt}
      vergelijking={vrij.verschil != null
        ? <>{metTeken(Number(vrij.verschil), miljoen(Math.abs(Number(vrij.verschil))))}
          {vrij.groei != null && ` (${metTeken(Number(vrij.groei), percentage(Math.abs(Number(vrij.groei)), 0))}%)`}
          {" "}ten opzichte van {vrij.vorig_jaar}{vrij.verschil_bekend && ", alleen de bekende posten"}</>
        : vrij.verschil_reden && `Verandering ten opzichte van ${vrij.vorig_jaar} niet vast te stellen: ${vrij.verschil_reden}`}
      status={zin([...voorbehoud(vrij.kasmaat, vrij.valuta), conclusie(vrij.kasmaat, vrij.valuta), vrij.reden, vrij.grens_reden,
        vrij.groei_reden && `Groeipercentage niet te berekenen: ${vrij.groei_reden}`])}
      vaststelling={markering(vrij.kasmaat?.markeringen ?? vrij.verschil_markeringen)}
      geldt={opsomming.format([vrij.kasmaat?.markeringen && "bedrag", vrij.verschil_markeringen && "verandering",
        vrij.kasmaat?.markeringen && vrij.kasmaat.conclusie && "oordeel"].filter((t): t is string => !!t)).replace(/^./, c => c.toUpperCase())}/>
  </ul></>;
}

function Tegel({ naam, periode, getal, vergelijking, status, link, vaststelling, geldt, voorbehoud }: {
  naam: string; periode: string | number; getal: ReactNode; vergelijking?: ReactNode;
  status?: string; link: [string, string];
  /** Hoe de uitkomsten in deze tegel zijn vastgesteld, en voor welke dat geldt. */
  vaststelling?: string; geldt?: string; voorbehoud?: string;
}) {
  return <li className="card">
    <span className={`muted ${styles.tegelkop}`}><span>{naam}</span><span>{periode}</span></span>
    {getal}
    {vergelijking && <span>{vergelijking}</span>}
    {vaststelling && <Status tekst={`${geldt}: ${vaststelling}`}/>}
    {status && <small className="muted">{status}</small>}
    {voorbehoud && <small>Voorbehoud · {voorbehoud}.</small>}
    {/* Via Next, anders werkt de terugknop van de browser niet meer tussen de tabbladen. */}
    <Link className={styles.tegellink} href={link[0]}>{link[1]} ›</Link>
  </li>;
}

/** Het nieuwste jaar tegenover het gemiddelde; zonder vergelijking de reden uit de analyse. */
function vergelijking(c: Gemiddelde) {
  if (c.verschil == null || !c.gemiddeld) return c.vergelijking_reden ?? c.reden;
  const gemiddeld = `het gemiddelde van ${punt(c.gemiddeld)}% over ${jarenreeks(c.gemiddeld_jaren ?? [])}`;
  return c.plaats === "gelijk" ? `Gelijk aan ${gemiddeld}`
    : `${percentage(Math.abs(Number(c.verschil)))} procentpunt ${c.plaats} ${gemiddeld}`;
}

/** Wat ontbreekt, welke jaren het gemiddelde sterk beïnvloeden en welke overgangen beperkt vergelijkbaar zijn. */
function status(c: Gemiddelde) {
  const open = Object.keys(c.ontbreekt);
  const invloed = c.invloed?.map(i => `${i.soort} in ${i.jaar} (${punt(i.waarde)}%)`) ?? [];
  return zin([
    open.length > 0 && `${jarenreeks(open)} ${open.length === 1 ? "ontbreekt" : "ontbreken"}`,
    invloed.length > 0 && opsomming.format(invloed),
    c.beperkt.length > 0 && `beperkt vergelijkbaar: ${opsomming.format(c.beperkt.map(b => `${b.van}–${b.tot}`))}`,
  ]);
}

function zin(delen: (string | false | 0 | undefined | null)[]) {
  const tekst = delen.filter(Boolean).join(" · ");
  return tekst ? tekst.charAt(0).toUpperCase() + tekst.slice(1) : undefined;
}
