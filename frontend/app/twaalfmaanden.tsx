import { type Splitsing } from "./prijshistorie";
import { dag, groot, klein, MIN, ophaaldatum, perAandeel } from "./verdienkracht/notatie";
import styles from "./verdienkracht.module.css";

type Term<Feit> = { start: string; eind: string; waarde?: string | null; feit?: Feit };
type Verslagbewijs = { begrip: string; per_aandeel: boolean; jaar: number; valuta: string; esef: string; sec: string };
/** De winst per aandeel sinds het jaarverslag, uit het laatste tussentijdse bericht bij de SEC. */
export type Twaalfmaanden<Feit = unknown> = {
  gezocht_op?: string; bericht?: { soort: string; referentie: string; eind: string; bekend_op: string };
  /** Het SEC-jaarverslag waarmee de onderneming uit ESEF is herkend. */
  koppeling?: { soort: string; jaar: number; referentie?: string; bekend_op?: string; link?: string | null; link_reden?: string | null;
    bedragen?: Verslagbewijs[] };
  eind?: string; valuta?: string; termen?: { lopend?: Term<Feit>; vorig?: Term<Feit> };
  /** De som, met de jaarwinst op de aandelenbasis van het bericht. */
  waarde?: string; jaarwinst?: string; splitsingen?: Splitsing[]; leeftijd?: number;
  koers_winst?: { waarde?: string; reden?: string; niet_zinvol?: boolean; datum?: string; koers?: string; wisselkoers?: string | null;
    splitsingen?: Splitsing[] };
  /** Waarom de som ontbreekt. */
  reden?: string;
  /** Opnieuw ophalen van de jaarcijfers kan de reden wegnemen. */
  ophalen?: boolean;
};

const DAG = 86_400_000;
const getal = (w: string) => perAandeel(w, "").trim();

/** De verslagperiode vanaf het begin van het boekjaar. Een kwartaal van een wekenjaar kan een week afwijken. */
function periodenaam({ start, eind }: Term<unknown>) {
  const dagen = (Date.parse(eind) - Date.parse(start)) / DAG + 1;
  const [, naam] = ([[91, "kwartaal"], [182, "halfjaar"], [274, "negen maanden"]] as const).find(([n]) => Math.abs(n - dagen) <= 8) ?? [];
  return `eerste ${naam ?? `${Math.round(dagen / 7)} weken`}`;
}

/** "12 maanden t/m september 2026" */
export const twaalfTot = (eind: string) => `12 maanden t/m ${
  new Intl.DateTimeFormat("nl-NL", { month: "long", year: "numeric", timeZone: "UTC" }).format(new Date(`${eind}T00:00:00Z`))}`;

/** Het lopende boekjaar tot en met het laatste bericht en dezelfde periode een jaar eerder, als beide bekend zijn. */
export function tussentijds<Feit>(t: Twaalfmaanden<Feit> | null | undefined, boekjaar?: number) {
  const { lopend, vorig } = t?.termen ?? {};
  if (lopend?.waarde == null || vorig?.waarde == null || boekjaar == null) return undefined;
  return { naam: periodenaam(lopend), lopend: { ...lopend, waarde: lopend.waarde, jaar: boekjaar + 1 },
    vorig: { ...vorig, waarde: vorig.waarde, jaar: boekjaar }, valuta: t!.valuta! };
}
type Tussentijds = NonNullable<ReturnType<typeof tussentijds>>;

export const tussenregel = ({ naam, lopend, vorig, valuta }: Tussentijds) =>
  `${naam} ${lopend.jaar}: ${getal(lopend.waarde)} tegen ${perAandeel(vorig.waarde, valuta)}`;

/** Wat de tegel koers / winst over de laatste twaalf maanden zegt. `bekend`: een reden die er al staat. */
export function twaalfregels(t?: Twaalfmaanden | null, bekend?: string) {
  if (!t) return [];
  const { koers_winst: kw } = t;
  return [
    kw?.waarde ? "≈: geschat, som van drie gemelde perioden"
      : t.waarde != null ? `${twaalfTot(t.eind!)}: ≈ ${perAandeel(t.waarde, t.valuta!)} per aandeel${
        kw?.niet_zinvol ? ", koers / winst is dan niet zinvol" : kw?.reden && kw.reden !== bekend ? `; ${klein(kw.reden).replace(/\.$/, "")}` : ""}`
        : `${t.eind ? `${twaalfTot(t.eind)} open: ` : ""}${t.reden!.replace(/\.$/, "")}`,
    t.gezocht_op && zoekdatum(t.gezocht_op),
  ];
}
export const zoekdatum = (moment: string) => `SEC doorzocht op ${ophaaldatum(moment)}`;

const [HOOG, TOP, BREED, STAAF] = [66, 18, 132, 40];

/** Twee staven in een eigen vlak: een deel van een jaar staat zo niet naast een heel boekjaar. */
export function Tussenwinst({ winst }: { winst: Tussentijds }) {
  const { naam, lopend, vorig, valuta } = winst;
  const staven = [{ ...vorig, soort: styles.kas_op }, { ...lopend, soort: styles.kas_vrij }];
  const waarden = staven.map(s => Number(s.waarde));
  const [laag, hoog] = [Math.min(0, ...waarden), Math.max(0, ...waarden)];
  const y = (w: number) => TOP + (hoog - w) / (hoog - laag || 1) * HOOG;
  // Een waarde onder de nullijn heeft daar ook haar getal; het jaartal schuift dan op.
  const onder = TOP + HOOG + (laag < 0 ? 16 : 0) + 16;
  return <figure className={styles.tussenwinst}>
    <figcaption>{groot(naam)}</figcaption>
    <svg viewBox={`0 0 ${BREED} ${onder + 5}`} width={BREED} height={onder + 5} className={styles.index} role="img"
      aria-label={`Verwaterde winst per aandeel, ${naam}. ${staven.map(s => `${s.jaar}: ${perAandeel(s.waarde, valuta)}`).join("; ")}.`}>
      <defs><pattern id="tussenwinst-verlies" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="3" height="6" className={styles.kas_vrij}/></pattern></defs>
      {staven.map((s, i) => {
        const [w, midden] = [waarden[i]!, BREED * (i + 0.5) / 2];
        return <g key={s.jaar} textAnchor="middle">
          <rect x={midden - STAAF / 2} width={STAAF} y={Math.min(y(0), y(w))} height={Math.abs(y(w) - y(0))}
            className={w < 0 ? undefined : s.soort} fill={w < 0 ? "url(#tussenwinst-verlies)" : undefined}/>
          <text x={midden} y={w < 0 ? y(w) + 14 : y(w) - 5} className={styles.waardelabel}>{getal(s.waarde).replace("-", MIN)}</text>
          <text x={midden} y={onder}>{s.jaar}</text>
        </g>;
      })}
      <line x1={0} x2={BREED} y1={y(0)} y2={y(0)} className={styles.nullijn}/>
    </svg>
  </figure>;
}

/** Waarmee vaststaat dat de onderneming bij de SEC dezelfde is als die in ESEF. */
export function Koppelbewijs({ koppeling: k }: { koppeling: NonNullable<Twaalfmaanden["koppeling"]> }) {
  const bedrag = (b: Verslagbewijs, waarde: string) => b.per_aandeel ? perAandeel(waarde, b.valuta)
    : `${Math.round(Number(waarde) / 1e6).toLocaleString("nl-NL").replace("-", MIN)} miljoen ${b.valuta}`;
  return <>
    {k.bedragen && <p>Het {k.soort} over {k.jaar} bij de SEC en het jaarverslag in ESEF melden dezelfde bedragen:</p>}
    {k.bedragen?.map(b => <p key={`${b.begrip} ${b.jaar}`}><code>{b.begrip}</code>
      <br/>{b.jaar} · ESEF {bedrag(b, b.esef)} · SEC {bedrag(b, b.sec)}</p>)}
    {k.referentie && <p>SEC-jaarverslag {k.referentie}{k.bekend_op && ` · bekend op ${dag(k.bekend_op)}`}
      {k.link && <><br/><a href={k.link} target="_blank" rel="noopener noreferrer">Open de publicatie</a></>}
      {k.link_reden && <><br/>{k.link_reden}</>}</p>}
  </>;
}
