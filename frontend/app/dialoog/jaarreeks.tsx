import type { CSSProperties } from "react";
import { jarenreeks, perTekst } from "../verdienkracht/notatie";
import { isGeschat, waardetekst, type Gegeven } from "./cijfers";
import styles from "./jaarreeks.module.css";

/** Eén boekjaar van een reeks. Zonder `waarde` is het jaar open, of niet als één getal te tekenen. */
type Punt = { jaar: number; /** Wat bij het jaar staat; de eenheid alleen als zij niet voor de hele reeks geldt. */ toon: string; waarde?: number; open: boolean; geschat: boolean };
/** Dezelfde naam op dezelfde kaart, per boekjaar, zoals bij de beurt is vastgelegd. Rapportage rekent er niets bij. */
export type Reeks = {
  sleutel: string; naam: string; kaart: string; eenheid?: string; punten: Punt[];
  /** De nullijn en het bereik; ontbreekt als de waarden niet op één schaal passen. */ schaal?: { laag: number; hoog: number };
  /** Hoe de jaren zijn vastgesteld. */ status: string; /** Welke jaren beperkt of niet vergelijkbaar zijn, of openblijven, en waarom. */ grenzen: (readonly [jaren: string, tekst: string])[];
};

const VOORBEHOUD = "Voorbehoud · ";
/** Een waarde als één getal met wat erachter staat. Een bereik van twee bedragen is geen getal. */
const WAARDE = /^((?:[≈≤≥]|hoogstens|minstens)?\s*([+\-−]?)(\d[\d.]*(?:,\d+)?))\s*([^\d]*(?:per 100[^\d]*)?)$/;

function lees(tekst: string) {
  const [, toon, teken, getal, rest = ""] = WAARDE.exec(tekst) ?? [];
  if (toon === undefined) return undefined;
  const [eenheid = "", ...bij] = rest.split(", ");
  return { waarde: Number(getal!.replaceAll(".", "").replace(",", ".")) * (teken && teken !== "+" ? -1 : 1), eenheid: eenheid.trim(), toon: [toon, ...bij].join(", ") };
}

/** De jaarreeks waar dit gegeven in staat. Er is er geen bij een periode of dag, bij één jaar, of als een jaar twee waarden heeft. */
export function jaarreeks(gegevens: Map<string, Gegeven>, { kaart, cijfer: { begrip, jaar, kaart: kaartnaam } }: Gegeven): Reeks | undefined {
  const isJaar = (j: string) => /^\d{4}$/.test(j);
  if (!isJaar(jaar)) return undefined;
  const jaren = [...gegevens.values()].filter(g => g.kaart === kaart && g.cijfer.begrip === begrip && isJaar(g.cijfer.jaar)).map(g => g.cijfer)
    .sort((a, b) => Number(a.jaar) - Number(b.jaar));
  const [eerste, laatste] = [Number(jaren[0]?.jaar), Number(jaren.at(-1)?.jaar)];
  if (jaren.length < 2 || new Set(jaren.map(c => c.jaar)).size < jaren.length) return undefined;
  const gelezen = new Map(jaren.map(c => [Number(c.jaar), { cijfer: c, tekst: waardetekst(c), ...lees(waardetekst(c)) }]));
  const isOpen = (tekst: string) => !/\d/.test(tekst);
  const bekend = [...gelezen.values()].filter(g => !isOpen(g.tekst)), eenheden = new Set(bekend.map(g => g.eenheid));
  const samen = eenheden.size === 1 && bekend.every(g => g.waarde !== undefined), waarden = bekend.map(g => g.waarde!);
  const punten = Array.from({ length: laatste - eerste + 1 }, (_, i): Punt => {
    const g = gelezen.get(eerste + i);
    if (!g) return { jaar: eerste + i, toon: "niet op de kaart", open: true, geschat: false };
    const open = isOpen(g.tekst);
    return { jaar: eerste + i, toon: samen && !open ? g.toon! : g.tekst, waarde: samen && !open ? g.waarde : undefined, open, geschat: !open && isGeschat(g.cijfer) };
  });
  const regels = (kies: (c: Gegeven["cijfer"], tekst: string) => string[]) => perTekst([...gelezen.values()].flatMap(({ cijfer: c, tekst }) => kies(c, tekst).map((t): [string, string] => [c.jaar, t])));
  const status = regels((c, tekst) => isOpen(tekst) ? [] : [c.tekst.split(" · ").slice(1).join(" · ")].filter(Boolean));
  return {
    sleutel: `${kaart}|${begrip}`, naam: begrip, kaart: kaartnaam, eenheid: samen ? [...eenheden][0] || undefined : undefined, punten,
    schaal: samen ? { laag: Math.min(0, ...waarden), hoog: Math.max(0, ...waarden) } : undefined,
    status: status.length === 1 && status[0]![0] === jarenreeks(bekend.map(g => g.cijfer.jaar)) ? status[0]![1] : status.map(([j, t]) => `${j}: ${t}`).join("; "),
    grenzen: [...regels((c, tekst) => isOpen(tekst) ? c.toelichting.filter(t => !t.startsWith(VOORBEHOUD)).slice(0, 1) : []).map(([j, t]) => [j, `open: ${t.replace(/^Open · /, "")}`] as const),
      ...regels(c => c.toelichting.filter(t => t.startsWith(VOORBEHOUD)).map(t => t.slice(VOORBEHOUD.length)))],
  };
}

/** Waar een staaf begint en hoe lang zij is, in procenten van het bereik; de nullijn ligt voor alle jaren gelijk. */
function plek(waarde: number, { laag, hoog }: NonNullable<Reeks["schaal"]>) {
  const deel = (w: number) => (w - laag) / (hoog - laag || 1) * 100;
  return { "--van": `${deel(Math.min(0, waarde))}%`, "--lengte": `${Math.abs(waarde) / (hoog - laag || 1) * 100}%` } as CSSProperties;
}
const nullijn = ({ laag, hoog }: NonNullable<Reeks["schaal"]>) => ({ "--nul": `${-laag / (hoog - laag || 1) * 100}%` }) as CSSProperties;

/** De hele reeks met elk bedrag voluit. `gekozen` is het jaar waar ik op klikte. */
export function Jaarreeks({ reeks: { naam, kaart, eenheid, punten, schaal, status, grenzen }, gekozen }: { reeks: Reeks; gekozen?: string }) {
  // Elk jaar krijgt de breedte van het langste bedrag. Passen ze niet naast elkaar, dan lopen de jaren door op een volgende rij met dezelfde schaal.
  const breedte = { "--breedte": `${Math.max(5, ...punten.filter(p => !p.open).map(p => p.toon.length)) + 1}ch` } as CSSProperties;
  return <figure className={styles.reeks} data-reeks="">
    <figcaption><strong>{naam}</strong> · {punten[0]!.jaar}–{punten.at(-1)!.jaar}{eenheid && ` · ${eenheid}`}<small> · {kaart}</small></figcaption>
    <ul className={styles.jaren} data-vorm={schaal ? undefined : "rijen"} style={schaal && { ...nullijn(schaal), ...breedte }}>
      {punten.map(p => <li key={p.jaar} data-gekozen={String(p.jaar) === gekozen ? "" : undefined} data-open={p.open ? "" : undefined}>
        <span className={styles.jaar}>{p.jaar}</span>
        <span className={styles.bedrag}>{p.toon}</span>
        {schaal && <span className={styles.spoor} aria-hidden="true">{p.waarde !== undefined
          && <i data-verlies={p.waarde < 0 ? "" : undefined} data-geschat={p.geschat ? "" : undefined} style={plek(p.waarde, schaal)}/>}</span>}
      </li>)}</ul>
    {status && <p className={styles.status}>{status}</p>}
    {grenzen.map(([jaren, tekst]) => <p key={`${jaren} ${tekst}`} className={styles.grens}><strong>{jaren}</strong> · {tekst}</p>)}
  </figure>;
}

/** Een klein beeld van de reeks in een tabelrij; de bedragen staan in de rij en achter een klik. */
export function Minireeks({ reeks: { punten, schaal }, jaren }: { reeks: Reeks; jaren: string[] }) {
  if (!schaal) return null;
  return <span className={styles.mini} aria-hidden="true" data-toevoeging="" style={nullijn(schaal)}>{punten.map(p =>
    <span key={p.jaar} data-open={p.open ? "" : undefined}>{p.waarde !== undefined
      && <i data-gekozen={jaren.includes(String(p.jaar)) ? "" : undefined} data-verlies={p.waarde < 0 ? "" : undefined} style={plek(p.waarde, schaal)}/>}</span>)}</span>;
}
