import { grenswoord, metStatus, type Punt, type Reeks, type Uitkomstcijfer } from "./cijfer";
import { bronregels } from "./bronnen";
import type { Cijfer } from "./dialoog/cijfers";
import { KAARTEN } from "./dialoog/kaarten";
import { dag, gemeld, perAandeel, percentage, verschil } from "./verdienkracht/notatie";

/** Een dag met zijn waarde, zoals een reeks van duizenden dagen haar punten schrijft. */
export type Dagpunt = [datum: string, waarde: string];
type Van<P> = Reeks & { punten: P[] };
/** Een jaarwinst per aandeel vanaf de dag dat zij telt. `telt` staat op de aandelenbasis van de koers of is open met een reden; `gemeld`
    is het bedrag uit het verslag. */
export type Winstvak = { vanaf: string; bekend: string; leeftijd: number; telt: Uitkomstcijfer; gemeld?: Uitkomstcijfer; herziening?: string };
export type Zin = { kop?: string; tekst: string; /** Raakt geen bedrag. */ terzijde?: true };
/** Van begin tot einde van een periode. De verandering met dividend ontbreekt bij minder dan twee koersen, de winst in koersvaluta en de wisselkoers als
    koers en winst dezelfde valuta hebben en de koersfactor als koers / winst aan een kant open is; is zij daar niet zinvol, dan
    staat de koersfactor er open met dezelfde reden. */
type Los = "dividend" | "wisselkoers_begin" | "wisselkoers_eind" | "met_dividend" | "winst_begin_koersvaluta" | "winst_eind_koersvaluta" | "winst_in_koersvaluta" | "koersfactor";
type Bijwinst = "winst_begin" | "winst_eind" | "koers_winst_begin" | "koers_winst_eind" | "winst" | "koers_winst" | "leeszin";
export type Veld = "slotkoers_begin" | "slotkoers_eind" | "koersverandering" | Los | Bijwinst;
export type Venster = {
  periode: { start: string; eind: string };
  /** Per reeks het eerste punt dat in deze periode telt; elke periode loopt tot de laatste koersdag. */
  vanaf: { koers: number; dividend: number; splitsingen: number; winst: number };
  cijfers: Record<"slotkoers_begin" | "slotkoers_eind" | "koersverandering", Uitkomstcijfer> & Partial<Record<Los | Bijwinst, Uitkomstcijfer>>;
  /** Wat de koersverandering begrenst, in een paar woorden. */
  kort: string[]; korter?: string; leeftijd?: string; zonder_koers_winst?: string;
  toelichting: Zin[]; winsttoelichting?: Zin[];
  /** Wat de kaart alleen bij haar bedragen zegt, met de cijfers waarvoor het geldt. */
  voorbehouden: { tekst: string; bij: (Veld | "jaareinden")[] }[];
};
/** De uitkomst van de kaart Koers en jaarwinst; `backend/aimm/analyse/koerskaart.py` vult haar. Zonder koersen zijn er geen reeksen. */
export type Verloop = {
  koers: Van<Dagpunt>; dividend: Van<Uitkomstcijfer & { peildatum: string }> & { peildag: string }; splitsingen: (Uitkomstcijfer & { peildatum: string })[];
  winst: Van<Winstvak>;
  /** `zonder`: de dagen zonder verhouding, met waarom. */
  koers_winst: Van<Dagpunt> & { zonder: (Punt & { dagen: string[] })[] };
  /** Per winstvaluta de koers van elke dag waarop `koers_winst` een winst omrekent. */ wisselkoersen: Record<string, Van<Dagpunt>>;
  /** `eind`: het boekjaareinde; de peildatum van een cijfer is de handelsdag van zijn slotkoers. `invoer`: de bedragen waaruit `winsten` volgt. */
  jaareinden: Van<{ jaar: number; eind: string; winsten: Uitkomstcijfer[]; invoer: Record<string, Uitkomstcijfer> }> & { laagste?: Punt; hoogste?: Punt };
  perioden: Record<string, Venster>; toelichting: Zin[];
};

/** De winstcijfers van een periode; zij staan er samen of niet. */
export const metWinst = (v: Venster) => v.cijfers.leeszin && v.cijfers as Record<Bijwinst, Uitkomstcijfer> & Venster["cijfers"];
export const vensterdagen = ({ periode: { start, eind } }: Venster) => `${dag(start)} t/m ${dag(eind)}`;
/** De periode van de grafiek waarin een cijfer met dit tijdvak staat. */
export const koersperiode = (verloop: Verloop, tijdvak: string) => Object.keys(verloop.perioden).find(k => vensterdagen(verloop.perioden[k]!) === tijdvak);
export const dividendenIn = (verloop: Verloop, v: Venster) => verloop.dividend.punten.slice(v.vanaf.dividend);
export const splitsingenIn = (verloop: Verloop, v: Venster) => verloop.splitsingen.slice(v.vanaf.splitsingen);
export const vakkenIn = (verloop: Verloop, v: Venster) => verloop.winst.punten.slice(v.vanaf.winst);

// ---------------------------------------------------------------- notatie

/** Twee decimalen, of meer als een klein bedrag anders als nul in beeld staat, zoals een oude winst na splitsingen. */
export const winstbedrag = (w: string, valuta: string) => {
  const grootte = Math.abs(Number(w));
  return perAandeel(w, valuta, grootte > 0 && grootte < 0.005 ? Math.ceil(-Math.log10(grootte)) : 2);
};
export const kaal = (w: string) => winstbedrag(w, "").trim();
export const keer = (c?: Punt) => c?.waarde == null ? "open" : percentage(Number(c.waarde));
/** De verandering in woorden of met haar teken; open zonder beide. */
const beweging = (c: Uitkomstcijfer, decimalen?: number) => c.woorden ?? (c.waarde == null ? undefined : verschil(c.waarde, decimalen));
/** Wat er bij een winst in beeld staat: het bedrag dat telt, of wat het verslag meldt als het niet telt. */
const inBeeld = (c: Uitkomstcijfer) => c.waarde ?? c.herkomst?.gemeld?.waarde;

type Winstcijfers = NonNullable<ReturnType<typeof metWinst>>;
/** De veranderingen van een periode in woorden: voor de kaart, de samenvatting en de openingsvraag. */
export const bijzin = {
  dividend: ({ cijfers: { dividend: som, met_dividend: met } }: Venster) => som && met?.waarde != null
    ? som.woorden ?? `${verschil(met.waarde)} met ${perAandeel(som.waarde!, som.eenheid!)} ${som.begrip}` : undefined,
  bedragen({ winst_begin: begin, winst_eind: eind }: Winstcijfers) {
    const [van, tot] = [inBeeld(begin), inBeeld(eind)];
    if (van == null && tot == null) return undefined;
    return `${van == null ? "open" : begin.eenheid === eind.eenheid ? kaal(van) : winstbedrag(van, begin.eenheid!)} → ${tot == null ? "open" : winstbedrag(tot, eind.eenheid!)}`;
  },
  omrekening: ({ winst }: Winstcijfers) => winst.opbouw ? `, ${winst.opbouw}` : "",
  winst(w: Winstcijfers) {
    const verandering = beweging(w.winst);
    return verandering && `${verandering}, ${bijzin.bedragen(w)}${bijzin.omrekening(w)}`;
  },
  /** De valuta komt van de slotkoers: een winst die al in de koersvaluta staat, heeft geen omgerekend bedrag. */
  in_koersvaluta: ({ winst_in_koersvaluta: c, slotkoers_eind: koers }: Winstcijfers) => c && `${verschil(c.waarde!)} in ${koers.eenheid}`,
  verhouding: ({ koers_winst_begin: begin, koers_winst_eind: eind }: Winstcijfers) =>
    [begin, eind].some(c => c.woorden ?? c.waarde) ? [begin, eind].map(c => c.woorden ?? keer(c)).join(" → ") : undefined,
  /** Of een kant een uitkomst in woorden heeft; de verandering is dan open, maar beide kanten horen erbij. */
  inWoorden: ({ koers_winst_begin: begin, koers_winst_eind: eind }: Winstcijfers) => [begin, eind].some(c => c.woorden),
};

// ---------------------------------------------------------------- de bedragen

/** Eén regel met een bedrag: de tabel op de kaart en de cijferlijst van het gesprek tonen haar allebei. */
export type Bedragregel = {
  id: string; /** De naam op de kaart. */ naam: string; /** De naam zonder de kaart eromheen. */ voluit: string;
  /** Wat onder de naam staat; de eerste regel hoort ook in een lijst bij het cijfer. */ bij: string[];
  /** Ontbreekt bij een open cijfer. */ bedrag?: string; /** De bedragen als er meer onder deze naam staan; `bedrag` noemt ze samen. */ bedragen?: string[];
  /** De reden en de berekening. */ regels: string[]; cijfer: Uitkomstcijfer;
  /** De reeks waarvan de bronnen hier staan, en hoe de tabel haar noemt. */ bronnen?: Reeks; over?: string;
  /** De kaart toont de reden al boven de tabel. */ redenBoven?: true;
};

const aantal = (w: string) => Number(w).toLocaleString("nl-NL", { minimumFractionDigits: 4, maximumFractionDigits: 4 });
const bedragVan = (c: Uitkomstcijfer, decimalen: number) => c.waarde == null ? undefined : grenswoord(c) + perAandeel(c.waarde, c.eenheid!, decimalen);

/** Elk bedrag van een periode in de volgorde van de tabel. */
export function bedragregels(verloop: Verloop, v: Venster): Bedragregel[] {
  const gezien = new Map<string, number>();
  const regel = (veld: string, c: Uitkomstcijfer, bedrag: string | undefined, bij: (string | false | undefined)[], extra: Partial<Bedragregel> = {}): Bedragregel => {
    const id = `koers|${veld}|${v.periode.start}..${v.periode.eind}`, nummer = (gezien.get(id) ?? 0) + 1;
    gezien.set(id, nummer);
    return { id: nummer > 1 ? `${id}|${nummer}` : id, naam: c.begrip, voluit: c.voluit ?? c.begrip, bij: bij.flatMap(b => b || []), bedrag, cijfer: c,
      regels: [...c.reden ? [c.reden] : [], ...c.herkomst?.stappen ?? []], ...extra };
  };
  const { cijfers } = v, w = metWinst(v);
  const verandering = (veld: Veld, extra: Partial<Bedragregel> = {}, c = cijfers[veld]) => c ? [regel(veld, c, beweging(c, 2), [c.herkomst?.formule], extra)] : [];
  const koers = (veld: "slotkoers_begin" | "slotkoers_eind") => regel(veld, cijfers[veld], bedragVan(cijfers[veld], 8), [dag(cijfers[veld].peildatum!)]);
  const kant = (naam: "begin" | "eind") => {
    const c = w![`winst_${naam}`], omgerekend = w![`winst_${naam}_koersvaluta`];
    return [regel(`winst_${naam}`, c, bedragVan(c, 4), [c.periode?.jaar != null && `winst ${c.periode.jaar} op ${dag(c.peildatum!)}`]),
      ...omgerekend ? [regel(`winst_${naam}_koersvaluta`, omgerekend, bedragVan(omgerekend, 4), [])] : []];
  };
  const verhouding = (naam: "koers_winst_begin" | "koers_winst_eind", c = w![naam]) =>
    regel(naam, c, c.waarde == null ? c.woorden : percentage(Number(c.waarde), 2), [dag(c.peildatum!)]);
  const { dividend, winst, jaareinden } = verloop;
  return [
    koers("slotkoers_begin"),
    ...dividendenIn(verloop, v).map(d => regel(`dividend ${d.peildatum}`, { ...d, begrip: dividend.begrip }, bedragVan(d, 8), [`${dividend.peildag} ${dag(d.peildatum)}`],
      { voluit: `${dividend.begrip} ${dag(d.peildatum)}` })),
    koers("slotkoers_eind"),
    ...verandering("koersverandering", { bronnen: verloop.koers, over: "de koerslijn", redenBoven: true }),
    ...verandering("met_dividend", { bronnen: dividend, over: "het dividend" }),
    ...w ? [
      ...vakkenIn(verloop, v).map(({ telt, gemeld: feit, ...vak }) => {
        const naam = `${winst.voluit} ${telt.periode!.jaar}`, c = feit ?? telt;
        return regel(`winst ${vak.vanaf}`, c, feit && gemeld(feit.waarde!, feit.eenheid!), [vak.bekend, telt.basis, vak.herziening],
          { naam, voluit: naam, regels: [...telt.reden ? [telt.reden] : [], ...telt.herkomst?.stappen ?? []] });
      }),
      ...kant("begin"), ...kant("eind"), ...verandering("winst"), ...verandering("winst_in_koersvaluta", { bij: [] }),
      verhouding("koers_winst_begin"), verhouding("koers_winst_eind"), ...verandering("koers_winst"),
      ...w.koersfactor ? [regel("koersfactor", w.koersfactor, w.koersfactor.waarde == null ? w.koersfactor.woorden : aantal(w.koersfactor.waarde), [w.koersfactor.herkomst?.formule])] : [],
      ...jaareinden.punten.toReversed().map(({ jaar, eind, winsten }) => {
        const naam = `${jaareinden.voluit} ${jaar}`;
        const bedragen = winsten.map(c => `${c.waarde == null ? c.woorden ?? "open" : percentage(Number(c.waarde), 2)} ${c.begrip}`);
        // De regel noemt beide uitkomsten; de berekening van elk staat bij haar cijfer in de uitkomst.
        return regel(`jaareinde ${jaar}`, { ...winsten.find(c => c.waarde != null) ?? winsten[0]!, reden: undefined, herkomst: undefined, voorbehoud: [...new Set(winsten.flatMap(c => c.voorbehoud ?? []))] },
          bedragen.join(" · "), [dag(eind)], { naam, voluit: naam, bedragen, regels: winsten.flatMap(c => c.reden ?? []) });
      }),
    ] : [],
  ];
}

/** De bedragen van alle perioden in woorden, voor het gesprek. Twee perioden met dezelfde dagen delen hun cijfers. */
export function koerscijfers(verloop: Verloop): Cijfer[] {
  const cijfers = Object.values(verloop.perioden).flatMap(v => bedragregels(verloop, v).map((r): Cijfer => {
    const tekst = r.bedrag ? [r.bedrag, ...r.regels, ...r.bij.slice(0, 1)].join(" · ") : ["open", ...r.bij.slice(0, 1)].join(" · ");
    const { status, voorbehoud, herkomst } = r.cijfer;
    return { id: r.id, kaart: KAARTEN.koers[1], begrip: r.voluit, jaar: vensterdagen(v), geschat: !!r.cijfer.geschat, ...r.bedragen && { waarden: r.bedragen },
      tekst: r.bedrag && status && !tekst.includes(status) ? metStatus(tekst, r.cijfer) : tekst,
      toelichting: [...new Set([...r.bedrag ? [] : r.regels, ...bronregels(r.bronnen?.herkomst), ...bronregels(herkomst), ...voorbehoud?.length ? [`Voorbehoud · ${voorbehoud.join(" ")}`] : []])] };
  }));
  const ids = new Set<string>();
  return cijfers.filter(({ id }) => !ids.has(id) && ids.add(id));
}
