import { Bewaarknop, berekeningstand } from ".";
import { dag, groot, klein, opsomming, perAandeel, punt } from "../verdienkracht/notatie";
import { Soort } from "./bewaard";
import type { Waarderingsstand } from "./gegevens";
import { Keuze, Veldje } from "./invoer";
import { KAPITAAL, KERN, OVERIG, PADEN, PADNAMEN, START, VERKOOP, naarVeld, uitVeld, type Basis, type Invoer, type Pad, type Positie, type Positiekeuze, type Stressmoment, type Uitkomst } from "./model";
import { Balken, Uitklap, aannames, pct } from "./uitkomst";
import styles from "./waardering.module.css";

type Eigen = { u: Uitkomst; s: Positie; i: Invoer; basis: Basis };
type Zet = (doe: (p: Positiekeuze) => Positiekeuze) => void;

/** Een ingevuld percentage precies zoals het telt; een berekend percentage op twee decimalen, zonder een klein bedrag nul te noemen. */
const precies = (w: string) => `${naarVeld(w)}%`;
const heelKlein = (w: string) => Number(w) !== 0 && Math.abs(Number(w)) < 0.005;
const deel = (w: string) => heelKlein(w) ? "minder dan 0,01%" : pct(w);
const verschil = (w: string) => `${heelKlein(w) ? "minder dan 0,01" : punt(Math.abs(Number(w)), 2)} procentpunt`;

/** Afgekapt, zodat het getoonde getal nooit boven het echte ligt. */
const kap = (w: string) => naarVeld(w.replace(/(\.\d{6})\d+$/, "$1"));
/** Of het getal zoals `punt` het toont boven het echte ligt. Vergelijkt de getoonde tekst zelf, cijfer voor cijfer: een tweede afronding kan anders uitvallen. */
const naarBoven = (w: string) => {
  const cijfers = (t: string) => { const [heel, rest = ""] = t.split(".") as [string, string?]; return BigInt(heel + rest.padEnd(120, "0")); };
  return !heelKlein(w) && cijfers(uitVeld(punt(w, 2))!) > cijfers(w);
};
/** Wat de belegger hoogstens mag gebruiken: een afronding naar boven staat erbij. */
const hoogstens = (w: string, tekst: string) => naarBoven(w) ? `${tekst} (naar boven afgerond van ${kap(w)})` : tekst;

/** Hoe groot het belang mag zijn als het gekozen stresspad uitkomt. Alle uitkomsten en statussen komen uit de analyse. De kaart hoort bij
    dezelfde berekening als de prijsgrenzen, maar verandert die niet. */
export function Positiekaart({ w }: { w: Waarderingsstand }) {
  const { concept: c, uitkomst: u } = w;
  if (!c || !u) return null;
  const { invoer: i, basis } = c, s = u.positie, eigen = { u, s, i, basis };
  const zet: Zet = doe => w.wijzig(v => ({ ...v, persoonlijk: { ...v.persoonlijk, positie: doe(v.persoonlijk.positie) } }));
  return <div className="card" id="positiegrootte">
    <div className="card-h"><h2>Hoe groot mag mijn belang zijn als het tegenzit?</h2><div className={styles.knoppen}><Bewaarknop w={w}/></div></div>
    <div className={`card-b ${styles.kaart}`}>
      <p><strong>Jouw maximale positie</strong> · <Soort soort={i.soort} rekenproef="Rekenproef met aannames, geen verwachting over dit aandeel"/>
        <br/><span role="status" className="muted">{berekeningstand(w)} · gebruikt de paden, horizon en verkoop <a href="#prijsgrenzen">hierboven</a> en verandert je prijsgrenzen niet</span></p>
      <div className={w.bijgewerkt ? undefined : styles.oud} aria-busy={w.rekent}>
        <Antwoord {...eigen}/>
        <Herbeoordeel {...eigen} zet={zet} actueel={w.bijgewerkt}/>
        {s.pad && s.horizon && <Verlies {...eigen} pad={s.pad}/>}
      </div>
    </div>
    <Positieformulier key={c.ronde} p={i.persoonlijk.positie} s={s} zet={zet}/>
  </div>;
}

const GRENS = { budget: "je verliesbudget", concentratie: "je concentratiegrens" } as const;

/** Ook te lezen bij een besluit dat op een bewaarde berekening rust. */
export function Antwoord({ s }: Pick<Eigen, "s">) {
  const { normen: { budget, concentratie, standaard, wijkt_af }, belang, maximum } = s;
  const dicht = s.stand === "geblokkeerd", bindend = s.bindend ?? [];
  const bepaalt = (g: keyof typeof GRENS) => bindend.includes(g) && <small>bepaalt je maximum</small>;
  const ruim = s.verliesgrens != null && Number(s.verliesgrens) > 100;
  return <section>
    <div className={styles.naast}>
      <div>
        <h3>Je belang naast je grenzen</h3>
        <Balken label="Huidig belang en beide grenzen, in procent van je portefeuille" streep={maximum == null ? undefined : Number(maximum)} rijen={[
          ...belang === null ? [] : [{ sleutel: "belang", naam: "Huidig belang", waarde: Number(belang), tekst: <strong>{precies(belang)}</strong> }],
          { sleutel: "budget", naam: <>Grens door verliesbudget<small className="muted">{budget === null ? "budget past niet" : `verlies hoogstens ${precies(budget)} van je portefeuille`}</small></>, aanname: true, nadruk: bindend.includes("budget"),
            waarde: s.verliesgrens == null || ruim ? undefined : Number(s.verliesgrens),
            tekst: <>{s.verliesgrens != null ? ruim ? "Meer dan 100%" : deel(s.verliesgrens) : dicht ? "Geblokkeerd" : s.verliesdeel !== undefined && Number(s.verliesdeel) === 0 ? "Geen verlies, geldt niet" : "Open"}{bepaalt("budget")}</> },
          { sleutel: "concentratie", naam: "Concentratiegrens", waarde: concentratie === null ? undefined : Number(concentratie), aanname: true, nadruk: bindend.includes("concentratie"),
            tekst: <>{concentratie === null ? "Open" : precies(concentratie)}{bepaalt("concentratie")}</> }]}/>
        <p className="muted">Alles in procent van je huidige portefeuille. {maximum != null && `Streeplijn: je maximale positie van ${deel(maximum)}. `}Dichte balk: je belang. Gestreepte balk: een grens.</p>
      </div>
      <div>
        <h3>Maximale positie: {maximum != null ? <strong>{deel(maximum)}</strong> : dicht ? "geblokkeerd" : "open"}{maximum != null && s.stand === "voorwaardelijk" && ", voorwaardelijk"}</h3>
        {Object.values(s.fout).map(t => <p key={t}><strong>Deze invoer telt niet mee.</strong> {t}</p>)}
        {dicht && <><p><strong>Geblokkeerd.</strong> Er is geen maximale positie zolang het bedrijf dit pad niet kan uitvoeren:</p><Lijst teksten={s.redenen}/></>}
        {s.stand === "open" && <><p><strong>Nog geen maximale positie.</strong></p><Lijst teksten={s.redenen}/></>}
        {maximum != null && <p>{opsomming.format(bindend.map(g => GRENS[g])).replace(/^j/, "J")} {bindend.length > 1 ? "bepalen allebei" : "bepaalt"} hoeveel je hoogstens in dit aandeel kunt hebben.
          {naarBoven(maximum) && ` ${deel(maximum)} is naar boven afgerond. Het rekenkundige maximum ligt iets lager: ${kap(maximum)}%.`}</p>}
        {belang !== null && s.plaats && <p>{s.plaats === "gelijk" ? <><strong>Geen ruimte.</strong> Je belang van {precies(belang)} ligt precies op je maximum.</>
          : s.plaats === "boven" ? <><strong>{groot(verschil(s.ruimte!))} te veel.</strong> Je belang van {precies(belang)} ligt boven je maximum.</>
            : <><strong>{groot(verschil(s.ruimte!))} ruimte{naarBoven(s.ruimte!) && ` (naar boven afgerond van ${kap(s.ruimte!)})`}.</strong> Je belang van {precies(belang)} ligt onder je maximum.</>}</p>}
        {belang !== null && s.boven_concentratie && <p><strong>Boven je concentratiegrens.</strong> Je belang ligt er {verschil(s.boven_concentratie)} boven{maximum == null && ", wat het stressverlies ook is"}.</p>}
        {belang !== null && s.portefeuilleverlies != null && <p>Op dit pad verlies je met dit belang <strong>{deel(s.portefeuilleverlies)} van je portefeuille</strong>
          {dicht ? ". Dat getal is technisch en niet bruikbaar" : s.boven_budget != null && `. Dat is ${Number(s.boven_budget) === 0 ? "precies" : `${verschil(s.boven_budget)} ${Number(s.boven_budget) > 0 ? "boven" : "onder"}`} je verliesbudget van ${precies(budget!)}`}.</p>}
        {belang === null && !s.fout.belang && <p className="muted">Vul je huidige belang in om het met je grenzen te vergelijken.</p>}
        {(s.voorbehouden?.length ?? 0) > 0 && <><p>{s.stand === "voorwaardelijk" ? <><strong>Voorwaardelijk.</strong> Dit staat nog open:</> : "Daarnaast staat nog open:"}</p><Lijst teksten={s.voorbehouden!}/></>}
      </div>
    </div>
    <p className="muted">Verliesbudget {budget === null ? "open" : precies(budget)} (standaard {precies(standaard.budget)}) · concentratiegrens {concentratie === null ? "open" : precies(concentratie)} (standaard {precies(standaard.concentratie)}).
      {wijkt_af && s.standaardmaximum && ` Bij de standaard is je maximale positie ${hoogstens(s.standaardmaximum, deel(s.standaardmaximum))}.`}</p>
    <Afwijking s={s}/>
  </section>;
}
const Lijst = ({ teksten }: { teksten: string[] }) => <ul>{teksten.map(t => <li key={t}>{t}</li>)}</ul>;
const Afwijking = ({ s }: { s: Positie }) => s.normen.wijkt_af ? <p><strong>Waarom je van de standaard afwijkt:</strong> {s.normmotivering || "nog niet onderbouwd."}</p> : null;

/** Naam en eenheid van elke aanname waarop een pad rust. */
const AANNAME: Record<string, [naam: string, eenheid: string]> = {
  ...Object.fromEntries([...KERN, ...OVERIG].map(v => [v.veld, [v.naam, v.eenheid]])),
  ...Object.fromEntries((["aandelen", "omzet", "kas", "schuld"] as const).map(k => [k, [`${START[k]} bij de start`, k === "aandelen" ? "aandelen" : "bedrag"]])),
  ...Object.fromEntries(Object.entries(KAPITAAL).map(([k, [naam]]) => [k, [naam, k === "beta" ? "" : "%"]])),
  jaren: ["Aantal jaren", "jaar"], aanspraken: ["Andere aanspraken op de winst", ""],
};
function aanname(veld: string, reeks: (string | null)[], valuta: string) {
  if (veld === "aanspraken") return { geen: "geen van belang", wel: "ja" }[reeks[0] ?? ""] ?? "niet vastgesteld";
  if (reeks.every(w => w === null)) return "leeg";
  const eenheid = AANNAME[veld]![1];
  return reeks.map(w => w === null ? "leeg" : naarVeld(w)).join("; ") + ({ "%": "%", bedrag: ` miljoen ${valuta}`, aandelen: " miljoen", koers: ` ${valuta}`, jaar: " jaar" }[eenheid] ?? "");
}

/** Wat er veranderde sinds de belegger dit stresspad koos. Alleen de belegger bevestigt, en alleen als de getoonde grondslag die van nu is. */
function Herbeoordeel({ s, basis, zet, actueel }: Eigen & { zet: Zet; actueel: boolean }) {
  if (!s.pad || !s.te_bevestigen) return null;
  const pad = s.pad;
  const bedrag = (w: string | null) => w === null ? "open" : perAandeel(w, basis.rekenvaluta);
  const verkoop = (m: Stressmoment) => `${m.wijze ? klein(VERKOOP[m.wijze]) : "geen keuze"}, ${bedrag(m.verkoop)}`;
  const regels = s.veranderd!.flatMap(({ wat, toen, nu, aannames = [] }): [string, string, string][] => wat === "horizon" ? [["Horizon", `${toen.horizon} jaar`, `${nu.horizon} jaar`]]
    : wat === "verkoop" ? [["Verkoop", verkoop(toen), verkoop(nu)]]
      : [...aannames.map(({ veld, toen: oud, nu: nieuw }): [string, string, string] => veld === "jaarcijfers" ? ["Opgeslagen jaarcijfers", "die van toen", "vernieuwd"]
          : [AANNAME[veld]![0], aanname(veld, oud, basis.rekenvaluta), aanname(veld, nieuw, basis.rekenvaluta)]),
        ...toen.uitkeringen === nu.uitkeringen ? [] : [["Uitkeringen tot je verkoop samen", bedrag(toen.uitkeringen), bedrag(nu.uitkeringen)] as [string, string, string]]]);
  return <section>
    <h3>Past {PADEN[pad]} nog als stress?</h3>
    {regels.length > 0 ? <><p>Sinds je keuze veranderde:</p>
      <ul>{regels.map(([naam, toen, nu]) => <li key={naam}><strong>{naam}:</strong> {toen} → {nu}</li>)}</ul></>
      : <p>Je keuze is nog niet vastgelegd bij deze paden, horizon en verkoop.</p>}
    <button type="button" disabled={!actueel} onClick={() => zet(p => p.keuzes[pad] ? { ...p, keuzes: { ...p.keuzes, [pad]: { ...p.keuzes[pad], bij: s.momenten[pad] ?? null } } } : p)}>Past nog als stress</button>
  </section>;
}

/** Van de ontvangsten per jaar naar het verlies per aandeel, met de grondslag van het pad en de verkoop. */
function Verlies({ u, s, i, basis, pad }: Eigen & { pad: Pad }) {
  const h = s.horizon!, o = s.onderbouwing!, { wisselkoers, wisseldatum, koersdatum } = i.start;
  const bedrag = (w?: string | null) => w == null ? "Open" : perAandeel(w, basis.rekenvaluta, 6);
  const rij = (naam: string, w: string, bij?: string, som?: boolean) => <tr key={naam} data-som={som || undefined}><th scope="row">{naam}{bij && <small className="muted">{bij}</small>}</th><td className="num">{w}</td></tr>;
  const datum = koersdatum ? `van ${dag(koersdatum)}` : "zonder datum";
  const { budget } = s.normen, dicht = s.stand === "geblokkeerd";
  return <section>
    <h3>Wat verlies ik per aandeel op het pad {PADEN[pad]}?</h3>
    <div className="table-box"><table className={`table ${styles.som}`}>
      <caption className="visually-hidden">Ontvangsten en verlies per aandeel in {basis.rekenvaluta} op het stresspad</caption>
      <tbody>{Array.from({ length: h }, (_, t) => rij(`Uitkering jaar ${t + 1}`, bedrag(s.ontvangsten?.[t])))}
        {rij(`Verkoop eind jaar ${h}`, bedrag(s.verkoop), `na de uitkering; ${s.wijze ? klein(VERKOOP[s.wijze]) : "nog niet gekozen"}`)}
        {rij("Totaal ontvangen", bedrag(s.totaal), undefined, true)}
        {rij("Toetskoers", bedrag(s.koers), u.koers.genoteerd && basis.koersvaluta !== basis.rekenvaluta
          ? `${perAandeel(u.koers.genoteerd, basis.koersvaluta)} ${datum}, tegen ${wisselkoers} ${basis.rekenvaluta} per ${basis.koersvaluta}${wisseldatum ? ` van ${dag(wisseldatum)}` : ""}` : datum)}
        {rij("Verlies per aandeel", bedrag(s.verlies), s.verliesdeel === undefined ? undefined : dicht ? `${deel(s.verliesdeel)} van de koers; technisch, niet bruikbaar` : `${deel(s.verliesdeel)} van de koers`, true)}</tbody></table></div>
    {s.verliesgrens != null && budget !== null && <p>Grens door verliesbudget: {precies(budget)} ÷ {deel(s.verliesdeel!)} verlies = {hoogstens(s.verliesgrens, deel(s.verliesgrens))}.
      {s.belang !== null && ` Verlies op je portefeuille: ${precies(s.belang)} belang × ${deel(s.verliesdeel!)} = ${deel(s.portefeuilleverlies!)}.`}</p>}
    {s.verliesdeel !== undefined && Number(s.verliesdeel) === 0 && !dicht && <p>Je ontvangt minstens de toetskoers terug. Dan begrenst alleen je concentratiegrens, ook bij een verliesbudget van nul.</p>}
    <p><strong>Waarom deze stress:</strong> {i.persoonlijk.positie.keuzes[pad]?.motivering.trim() || "nog niet onderbouwd."}</p>
    <ul>
      <li><strong>Het pad:</strong> {aannames(u, pad)}. {o.pad_mist.length ? `Nog zonder onderbouwing: ${opsomming.format(o.pad_mist)}.` : "Onderbouwd."} <a href="#waardering">Bekijk het pad</a>.</li>
      <li><strong>De verkoop:</strong> {o.verkoop || "nog niet onderbouwd."}{o.verkoop_verouderd && " Je legde deze verkoopkeuze vast bij een eerdere berekening."} <a href="#prijsgrenzen">Bekijk de verkoopkeuze</a>.</li>
    </ul>
    <p className="muted">Nominale bedragen in {basis.rekenvaluta}, zonder kansweging of omrekening naar een jaarpercentage. Dit is het verlies aan het eind van jaar {h}. Tussentijds kan de koers lager staan en het werkelijke verlies kan groter zijn.</p>
  </section>;
}

/** Het stresspad kiest de belegger altijd zelf. Elk pad houdt zijn eigen onderbouwing. */
function Positieformulier({ p, s, zet }: { p: Positiekeuze; s: Positie; zet: Zet }) {
  const { standaard, wijkt_af } = s.normen, pad = p.pad, keuze = pad && p.keuzes[pad];
  const kies = (nieuw: "" | Pad) => zet(v => ({ ...v, pad: nieuw, keuzes: nieuw ? { [nieuw]: { motivering: "", bij: s.momenten[nieuw] ?? null }, ...v.keuzes } : v.keuzes }));
  /** Schrijven bevestigt niets: een verouderde keuze blijft verouderd tot de belegger haar zelf bevestigt. */
  const motiveer = (motivering: string) => zet(v => { const oud = v.pad && v.keuzes[v.pad]; return oud ? { ...v, keuzes: { ...v.keuzes, [v.pad]: { ...oud, motivering } } } : v; });
  return <Uitklap titel="Invoer: stresspad, grenzen en huidig belang" open={!pad}>
    <div className={styles.velden}>
      <Keuze naam="Stresspad" waarde={pad} zet={kies} opties={[["", "Nog geen keuze"], ...PADNAMEN]} uitleg="telt ook bij gewicht nul"/>
      <Veldje naam="Verliesbudget" soort="getal" waarde={p.budget} plaats={naarVeld(standaard.budget)} zet={budget => zet(v => ({ ...v, budget }))} fout={s.fout.budget} uitleg={`% van je portefeuille; leeg: de standaard van ${precies(standaard.budget)}`}/>
      <Veldje naam="Concentratiegrens" soort="getal" waarde={p.concentratie} plaats={naarVeld(standaard.concentratie)} zet={concentratie => zet(v => ({ ...v, concentratie }))} fout={s.fout.concentratie} uitleg={`% van je portefeuille; leeg: de standaard van ${precies(standaard.concentratie)}`}/>
      <Veldje naam="Huidig belang" soort="getal" waarde={p.belang} zet={belang => zet(v => ({ ...v, belang }))} fout={s.fout.belang} uitleg="% van je portefeuille; leeg: niet vergelijken"/>
    </div>
    {keuze && <Veldje naam={`Waarom is ${PADEN[pad as Pad]} met deze verkoop een passende stress?`} lang waarde={keuze.motivering} zet={motiveer} uitleg="de bedrijfsontwikkeling en de verkoop op je horizon samen"/>}
    {wijkt_af && <Veldje naam="Waarom wijk je van de standaardgrenzen af?" lang waarde={p.normmotivering} zet={normmotivering => zet(v => ({ ...v, normmotivering }))}/>}
  </Uitklap>;
}
