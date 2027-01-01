import { grenswoord, inMiljoenen, samenstelling, type Uitkomstcijfer } from "../cijfer";
import { uitBasis, type Basisinhoud } from "../cijferpakket";
import { stelKaartvraag, type Duiding, type Rol } from "../duiding";
import { bijzin, metWinst } from "../koerscijfers";
import { KOERSBEGIN } from "../koersgrafiek";
import { geenOordeel } from "../koerswinst";
import type { Prijsuitkomst } from "../prijs";
import { nogmaals } from "../prijshistorie";
import { vanDeKas } from "../uitkering";
import { vereistecijfers } from "../vereistegroei";
import { winstoverkort } from "../winstover";
import { overPeriode, rendementsvoorbehoud } from "../verdienkracht";
import { groeitekst, groeiwaarde, reeksnamen } from "../verdienkracht/groei";
import { deeltekst } from "../verdienkracht/kapitaalallocatie";
import { afleiding, voorbehoud } from "../verdienkracht/kasmaat";
import { kostprijsnamen, per100 } from "../verdienkracht/klant";
import type { Uitkomst } from "../verdienkracht/model";
import { maatnaam, postnamen } from "../verdienkracht/namen";
import { bereik, dag, jarenreeks, klein, metTeken, miljoen, ongeveer, percentage, procent, punt, verschil } from "../verdienkracht/notatie";
import { dekkingtekst, kasdekkingtekst } from "../verdienkracht/weerbaarheid";
import { brugcijfers, brugvoorbehoud } from "../verdienkracht/winstbrug";
import { openreden } from "../verdienkracht/winstkwaliteit";
import { KAARTEN, type Gekozen, type Kaart } from "./kaarten";

type Bron = { analyse?: Uitkomst["analyse"]; a?: Prijsuitkomst | null; periode: number; keuze?: string | null };
/** Een cijfer van de kaart met zijn status. Zonder tekst is het open. */
type Cijfer = [naam: string, tekst?: string];
type Bij = string | false | null | undefined;

const met = (tekst: string | undefined, ...bij: Bij[]) => tekst && [tekst, ...bij.filter(Boolean)].join(", ");
const begrensd = (v: { grens?: string }, tekst: string) => v.grens ? `${v.grens} ${tekst}` : tekst;
const resultaatstatus = (analyse: Bron["analyse"], jaar?: number) =>
  analyse?.jaren.find(r => r.jaar === jaar)?.onderbouwing?.resultaat?.opbouw;
/** Het voorbehoud van de kaart gaat alleen over het rendement, niet over marge of omloop. */
function rendementstatus({ analyse, periode }: Bron, jaar?: number) {
  const v = analyse && rendementsvoorbehoud(analyse, periode);
  return v && (v.jaren ? v.jaren.includes(jaar!) && "met voorbehoud" : "mogelijk met voorbehoud");
}

/** Per kaart de cijfers waar zij om draait, uit dezelfde uitkomst en met dezelfde notatie als op de kaart. */
const CIJFERS: Record<Exclude<Kaart, "kwaliteit">, (bron: Bron) => Cijfer[]> = {
  kerncijfers(bron) {
    const { analyse, periode } = bron;
    const k = analyse?.kerncijfers?.perioden[periode];
    return [
      [`${klein(maatnaam(analyse, "marge"))} ${k?.marge.jaar ?? ""}`, met(k?.marge.waarde && `${punt(k.marge.waarde)}%`, resultaatstatus(analyse, k?.marge.jaar),
        k?.marge.voorbehoud?.jaren.includes(k.marge.jaar) && "met voorbehoud")],
      [`${klein(maatnaam(analyse, "rendement"))} ${k?.rendement.jaar ?? ""}`, met(k?.rendement.waarde && `${punt(k.rendement.waarde)}%`,
        resultaatstatus(analyse, k?.rendement.jaar), rendementstatus(bron, k?.rendement.jaar))],
    ];
  },
  groei({ analyse, periode }) {
    const g = analyse?.groei?.perioden[periode];
    const namen = new Map(reeksnamen(analyse));
    return (["per_aandeel", "groepswinst"] as const).map((veld, i) => {
      const { cijfer: c, punten = [] } = g?.reeksen?.[veld] ?? {};
      return [`groei${!i && g?.van ? ` van ${g.van} naar ${g.tot}` : ""} van de ${klein(namen.get(veld)!)}`, met(c && groeiwaarde(c), samenstelling(c ?? {}), ...c?.kort ?? [],
        [punten[0], punten.at(-1)].find(p => p?.cijfer.toets)?.cijfer.toets?.woorden)];
    });
  },
  winstbrug: ({ analyse }) => brugcijfers(analyse),
  aandeelhouder({ analyse, periode }) {
    const p = analyse?.kapitaalallocatie?.perioden[periode];
    const keten = p?.keten;
    const over = p?.van ? ` van ${p.van} naar ${p.tot}` : "";
    return [
      [`groei${over} van de winst voor ${keten?.soort === "gewoon" ? "gewone " : ""}aandeelhouders`, keten && (groeitekst(keten.winst) ?? keten.winst.woorden)],
      ["groei van mijn deel per aandeel", met(keten && deeltekst(keten), p?.aantal?.merk)],
      ["groei van de winst per aandeel", keten && (groeitekst(keten.per_aandeel) ?? keten.per_aandeel.woorden)],
    ];
  },
  marge({ analyse }) {
    const r = analyse?.jaren.findLast(j => j.ratio != null) ?? analyse?.jaren.at(-1);
    return [[`${klein(analyse?.maat ?? "marge")} ${r?.jaar ?? ""}`, met(analyse && !analyse.reden && r ? procent(r, analyse.eenheid) : undefined,
      resultaatstatus(analyse, r?.jaar), r?.voorbehoud && "met voorbehoud")]];
  },
  klant({ analyse }) {
    const r = analyse?.jaren.findLast(j => per100(j)) ?? analyse?.jaren.at(-1);
    return [[`${klein(kostprijsnamen(analyse).maat)} ${r?.jaar ?? ""}`, met(r && per100(r), r?.kostprijs_per_100?.voorbehoud && "met voorbehoud")]];
  },
  rendement(bron) {
    const { analyse } = bron;
    const r = analyse?.jaren.at(-1), zonder = r?.cijfers?.["kapitaal.zonder_kas.rendement"], conclusie = analyse?.zonder_kas?.conclusie;
    return [...(analyse?.kapitaal?.maten ?? [["rendement", "Rendement", "%"] as const]).map(([veld, naam, eenheid]): Cijfer => {
      const maat = r?.kapitaal?.[veld];
      return [`${klein(naam)} ${r?.jaar ?? ""}`, met(maat?.waarde && punt(maat.waarde) + eenheid, resultaatstatus(analyse, veld === "omloop" ? undefined : r?.jaar),
        maat?.voorbehoud ? "met voorbehoud" : veld === "rendement" && rendementstatus(bron, r?.jaar))];
    }), ...zonder ? [[`${klein(zonder.begrip)} ${r!.jaar}`, met(zonder.waarde && grenswoord(zonder) + punt(zonder.waarde) + zonder.eenheid,
      resultaatstatus(analyse, r!.jaar), ...zonder.kort ?? [])] as Cijfer] : [],
      ...conclusie ? [[`${klein(conclusie.begrip)} ${conclusie.periode.van!.jaar}–${conclusie.periode.tot!.jaar}`, conclusie.betekenis?.replace(/\.$/, "") ?? `open, ${conclusie.reden!.replace(/\.$/, "")}`] as Cijfer] : []];
  },
  kas({ analyse, periode }) {
    const p = analyse?.kaskaart?.perioden[periode];
    if (!p) return [[klein(KAARTEN.kas[1])]];
    const { verhouding: v, conclusie: c } = p;
    return [[`${klein(v.begrip)} ${bereik(v.periode.jaren)}`, met(v.waarde && `${grenswoord(v)}${ongeveer(v)}${punt(v.waarde)}%`, samenstelling({ opbouw: v.opbouw }), ...v.kort ?? [],
      c && (c.woorden ? klein(c.woorden) : `${klein(c.begrip)} open: ${openreden(c, p.buiten)}`))]];
  },
  kasbrug({ analyse, periode }) {
    const b = analyse?.kasbrug?.perioden[periode];
    if (!b) return [[klein(KAARTEN.kasbrug[1])]];
    const { groepswinst: winst, operationeel: kas } = b.totalen, bedrag = (c: Uitkomstcijfer) => c.waarde && inMiljoenen(miljoen(c.waarde), c);
    return [[`${klein(winst.begrip)} ${jarenreeks(b.jaren)}`, bedrag(winst)], [klein(kas.begrip), bedrag(kas)]];
  },
  herinvestering({ analyse, periode }) {
    const c = analyse?.herinvestering?.perioden[periode]?.gemiddelden.verschil;
    return c ? [[`${klein(c.voluit ?? c.begrip)} ${jarenreeks(c.periode.jaren ?? [])}`,
      met(c.waarde && ongeveer(c) + inMiljoenen(metTeken(Number(c.waarde), miljoen(c.waarde).replace(/^\u2212/, "")), c), c.status)]] : [["herinvestering"]];
  },
  weerbaarheid({ analyse }) {
    const w = analyse?.weerbaarheid;
    const nu = w?.jaren.at(-1);
    if (!w || !nu) return [];
    return [
      [`${klein(nu.cijfers.dekking.begrip)} ${nu.jaar}`, dekkingtekst(nu)],
      [`${klein(nu.cijfers.kasdekking.begrip)} ${nu.jaar}`, kasdekkingtekst(nu)],
      ["stel", w.zinnen.stel],
    ];
  },
  koers({ a, keuze }) {
    const v = a?.verloop.perioden[keuze ?? KOERSBEGIN], w = v && metWinst(v);
    if (!v) return [["koersverandering zonder dividend"]];
    const { koersverandering: c } = v.cijfers;
    return [
      [`${klein(c.voluit!)} van ${dag(v.periode.start)} tot ${dag(v.periode.eind)}`, met(c.waarde != null ? verschil(c.waarde) : undefined, ...v.kort)],
      ...w ? [
        [klein(w.winst.begrip), met(bijzin.winst(w), bijzin.in_koersvaluta(w))],
        [klein(w.koers_winst.begrip), met(w.koers_winst.waarde != null ? verschil(w.koers_winst.waarde) : w.koers_winst.woorden ?? (bijzin.inWoorden(w) ? "open" : undefined), bijzin.verhouding(w), w.koers_winst_eind.betekenis)],
        [klein(w.leeszin.begrip), w.leeszin.woorden?.replace(/\.$/, "")]] satisfies Cijfer[] : [],
    ];
  },
  prijsmaatstaven({ a }) {
    const kw = koersWinst(a);
    if (a && "boekwaarde" in a) return [
      ["koers / boekwaarde", verhoudingstekst(a.koers_boekwaarde)],
      [`rendement op boekwaarde ${a.boekwaarde.boekjaar ?? ""}`, verhoudingstekst(a.rendement, "%")], kw];
    const k = a?.kasrendement;
    return [kw, [`kasrendement op de kas van ${k?.jaar ?? "het laatste jaar"}`, met(k?.waarde && begrensd(k, `${ongeveer(k)}${punt(k.waarde)}%`), k?.beurs_geschat,
      k?.terugval && `berekend op ${dag(k.datum!)}`, afleiding(k?.kasmaat?.markeringen), ...voorbehoud(k?.kasmaat, k?.valuta))]];
  },
  uitkering({ a }) {
    const p = a && "uitkering" in a ? a.uitkering.periode : undefined;
    if (!p) return [["uitkering en kas"]];
    const { van_de_kas: deel, kas } = p;
    return [[`${klein(deel.voluit!)} ${jarenreeks(deel.periode.jaren ?? [])}`,
      met(deel.waarde != null ? vanDeKas(deel) : deel.woorden, typeof kas?.opbouw === "string" && kas.opbouw, ...kas?.voorbehoud ?? [])]];
  },
  vereistegroei: ({ a }) => a && "vereiste_groei" in a ? vereistecijfers(a.vereiste_groei) : [["vereiste groei per jaar"]],
  winstover: ({ a }) => winstoverkort(a && "winst_over" in a ? a.winst_over : undefined),
  prijshistorie({ a }) {
    if (!a || !("historie" in a)) return [koersWinst(a)];
    const { zelf: { middelste: zelf }, ervoor: { middelste: ervoor } } = a.historie.spreiding;
    const midden = (c: Uitkomstcijfer) => c.waarde && percentage(Number(c.waarde));
    return [koersWinst(a), [`${klein(zelf.voluit!)} ${zelf.basis}`, midden(zelf)], [nogmaals(ervoor.basis!), midden(ervoor)]];
  },
};

/** Wat de kaart als geheel bij deze cijfers voorbehoudt, in haar eigen woorden. */
const VOORBEHOUD: Partial<Record<Kaart, (bron: Bron) => Bij[]>> = {
  groei({ analyse, periode }) {
    return analyse?.groei?.perioden[periode]?.zinnen.basisverschil ?? [];
  },
  winstbrug: ({ analyse, periode }) => analyse ? brugvoorbehoud(analyse, periode) : [],
  aandeelhouder: ({ analyse, periode }) => analyse?.kapitaalallocatie?.perioden[periode]?.voorbehoud ?? [],
  herinvestering: ({ analyse, periode }) => analyse?.herinvestering?.perioden[periode]?.gemiddelden.verschil.voorbehoud ?? [],
  koers({ a, keuze }) {
    const v = a?.verloop.perioden[keuze ?? KOERSBEGIN];
    return v ? [v.cijfers.leeszin?.reden, v.leeftijd, geenOordeel] : [];
  },
  // Zonder historie blijft staan wat de koerslijn begrenst.
  prijshistorie: ({ a }) => (a && "historie" in a && a.historie.reden === undefined ? a.historie : a?.verloop.koers)?.voorbehoud ?? [],
};

const verhoudingstekst = (v: { waarde?: string; grens?: string; niet_zinvol?: boolean }, eenheid = "") =>
  v.waarde != null ? begrensd(v, punt(v.waarde) + eenheid) : v.niet_zinvol ? "niet zinvol" : undefined;

const koersWinst = (a: Bron["a"]): Cijfer => {
  const kw = a?.koers_winst;
  return [`koers / winst${kw?.datum ? ` op ${dag(kw.datum)}` : ""} op de winst over ${a?.winst.boekjaar ?? "het laatste jaar"}`, met(kw && verhoudingstekst(kw),
    a?.winst.voortgezet && "winst uit voortgezette activiteiten")];
};

/** De openingsvraag bij één kaart, op de cijfers van het gesprek en met de focus van de rol. */
export function kaartvraag(duiding: Duiding, rol: Rol, kaart: Gekozen, inhoud: Basisinhoud, gespreksperiode: number) {
  if (kaart.id === "kwaliteit") return duiding.kaartvraag.oordeel;
  const { cijfers, prijs, periode } = uitBasis(inhoud, gespreksperiode);
  const bron = { analyse: cijfers.volledig && overPeriode(cijfers.volledig, periode), a: prijs.passend?.analyse, periode, keuze: kaart.keuze };
  // Zonder jaarcijfers levert de uitkomst ook geen namen.
  const lijst: Cijfer[] = KAARTEN[kaart.id][0] === "verdienkracht" && !bron.analyse?.jaren.length ? [["de jaarcijfers"]] : CIJFERS[kaart.id](bron);
  const letOp = VOORBEHOUD[kaart.id]?.(bron).filter(Boolean).join(" ").replace(/\.$/, "");
  return stelKaartvraag(duiding, rol, { kaart: kaart.naam, open: lijst.some(([, tekst]) => !tekst),
    cijfers: lijst.map(([naam, tekst]) => `${naam.trim()}: ${tekst ?? "open"}`).join("; ") + (letOp ? `. Let op: ${letOp}` : "") });
}
