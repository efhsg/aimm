import { uitBasis, type Basisinhoud } from "../cijferpakket";
import { stelKaartvraag, type Duiding, type Rol } from "../duiding";
import { KOERSBEGIN } from "../koersgrafiek";
import { SAMEN, geenOordeel, koerswinstTekst, positietekst } from "../koerswinst";
import type { Prijsuitkomst } from "../prijs";
import { vanDeKas } from "../uitkering";
import { vereistecijfers } from "../vereistegroei";
import { overPeriode, rendementsvoorbehoud } from "../verdienkracht";
import { ONZEKER, basisverschillen, beperkt, groeitekst, reeksnamen } from "../verdienkracht/groei";
import { deeltekst } from "../verdienkracht/kapitaalallocatie";
import { afleiding, circa, conclusie, ontbrekendeBetalingen, openReden, rendementteken, voorbehoud } from "../verdienkracht/kasmaat";
import { kostprijsnamen, per100 } from "../verdienkracht/klant";
import type { Uitkomst } from "../verdienkracht/model";
import { kasPerWinstnaam, kasnamen, maatnaam, postnamen } from "../verdienkracht/namen";
import { bereik, dag, jarenreeks, klein, metTeken, miljoen, percentage, procent, punt, verschil } from "../verdienkracht/notatie";
import { dekkingtekst, kasdekkingtekst, steltekst } from "../verdienkracht/weerbaarheid";
import { brugcijfers, brugvoorbehoud } from "../verdienkracht/winstbrug";
import { KAARTEN, type Gekozen, type Kaart } from "./kaarten";

type Bron = { analyse?: Uitkomst["analyse"]; a?: Prijsuitkomst | null; periode: number; keuze?: string | null };
/** Een cijfer van de kaart met zijn status. Zonder tekst is het open. */
type Cijfer = [naam: string, tekst?: string];
type Bij = string | false | null | undefined;

const met = (tekst: string | undefined, ...bij: Bij[]) => tekst && [tekst, ...bij.filter(Boolean)].join(", ");
const begrensd = (v: { grens?: string }, tekst: string) => v.grens ? `${v.grens} ${tekst}` : tekst;
const resultaatstatus = (analyse: Bron["analyse"], jaar?: number) =>
  analyse?.jaren.find(r => r.jaar === jaar)?.onderbouwing?.resultaat?.status === "afgeleid" && "afgeleid volgens AIMM";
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
    const namen = reeksnamen(analyse);
    return (["per_aandeel", "groepswinst"] as const).map((veld, i) => {
      const naam = klein(namen.find(([v]) => v === veld)![1]);
      const reeks = g?.reeksen?.[veld];
      const punten = reeks ? [reeks.punten[0]!, reeks.punten.at(-1)!] : [];
      return [`groei${!i && g?.van ? ` van ${g.van} naar ${g.tot}` : ""} van de ${naam}`, met(reeks && (groeitekst(reeks.groei) ?? reeks.groei.woorden),
        !!reeks?.groei.afgeleid && "afgeleid", reeks && beperkt(reeks.groei) && "beperkt vergelijkbaar",
        punten.some(p => p.basis_onzeker) && ONZEKER)];
    });
  },
  winstbrug: ({ analyse }) => brugcijfers(analyse),
  aandeelhouder({ analyse, periode }) {
    const p = analyse?.kapitaalallocatie?.perioden[periode];
    const keten = p?.keten;
    const over = p?.van ? ` van ${p.van} naar ${p.tot}` : "";
    return [
      [`groei${over} van de winst voor ${keten?.soort === "gewoon" ? "gewone " : ""}aandeelhouders`, keten && (groeitekst(keten.winst) ?? keten.winst.woorden)],
      ["groei van mijn deel per aandeel", met(keten && deeltekst(keten), p?.methode === "afgeleid" && "afgeleid")],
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
    const r = analyse?.jaren.at(-1);
    return (analyse?.kapitaal?.maten ?? [["rendement", "Rendement", "%"] as const]).map(([veld, naam, eenheid]) => {
      const maat = r?.kapitaal?.[veld];
      return [`${klein(naam)} ${r?.jaar ?? ""}`, met(maat?.waarde && punt(maat.waarde) + eenheid, resultaatstatus(analyse, veld === "omloop" ? undefined : r?.jaar),
        maat?.voorbehoud ? "met voorbehoud" : veld === "rendement" && rendementstatus(bron, r?.jaar))];
    });
  },
  kas({ analyse, periode }) {
    const k = analyse?.kerncijfers?.perioden[periode]?.kas_per_winst;
    const maat = k?.kasmaat;
    const reden = openReden(maat, k?.valuta);
    return [[`${klein(kasPerWinstnaam(kasnamen(analyse)))} ${bereik(k?.jaren)}`, met(k?.verhouding
      && begrensd({ grens: k.grens?.soort }, `${circa(maat?.markeringen)}${punt(k.verhouding)}%`), afleiding(maat?.markeringen),
      ontbrekendeBetalingen(maat, k?.jaren?.length ?? 0), conclusie(maat) ? klein(conclusie(maat)!) : reden && `conclusie open: ${reden}`)]];
  },
  kasbrug({ analyse, periode }) {
    const b = analyse?.kasbrug?.perioden[periode];
    const bedrag = (w?: string) => b && `${miljoen(w)} miljoen ${b.valuta}`;
    const namen = kasnamen(analyse);
    return [[`${klein(namen.groepswinst ?? "")} ${b ? jarenreeks(b.jaren) : ""}`, bedrag(b?.totalen.groepswinst)], [klein(namen.operationeel ?? ""), bedrag(b?.totalen.operationeel)]];
  },
  herinvestering({ analyse, periode }) {
    const h = analyse?.herinvestering;
    const p = h?.perioden[periode];
    const w = p?.gemiddelden?.verschil;
    const namen = Object.fromEntries(h?.regels ?? []);
    return [[`gemiddeld ${klein(namen.verschil ?? "")} tussen ${klein(namen.investeringen ?? "")} en ${klein(namen.vervanging ?? "")} ${p ? jarenreeks(p.jaren) : ""}`,
      met(w && `≈ ${metTeken(Number(w), miljoen(w).replace(/^\u2212/, ""))} miljoen ${p!.valuta} per jaar`, p?.status?.verschil)]];
  },
  weerbaarheid({ analyse }) {
    const w = analyse?.weerbaarheid;
    const nu = w?.jaren.at(-1);
    return [
      [`resultaat gedeeld door rente ${nu?.jaar ?? ""}`, nu && dekkingtekst(nu.dekking, nu.per_onderdeel)],
      [`kas gedeeld door wat binnen een jaar vervalt ${nu?.jaar ?? ""}`, nu && kasdekkingtekst(nu.kasdekking)],
      ...w ? [["stel", steltekst(w, postnamen(analyse).resultaat)] satisfies Cijfer] : [],
    ];
  },
  koers({ a, keuze }) {
    const v = a?.verloop.perioden[keuze ?? KOERSBEGIN];
    const w = v?.winst;
    return [
      [`koersverandering zonder dividend${v ? ` van ${dag(v.begin[0])} tot ${dag(v.eind[0])}` : ""}`, met(v?.verandering != null ? verschil(v.verandering) : undefined,
        v?.korter && "kortere reeks", a?.begin.soort === "onbevestigd" && "begin van de notering niet bevestigd")],
      ...v && w ? [
        ["verandering van de winst per aandeel", w.winst.reden === undefined ? met(koerswinstTekst.winst(w), koerswinstTekst.omgerekend(w, a!.koers.valuta!)) : undefined],
        ["verandering van koers / winst", w.koers_winst.reden === undefined ? met(verschil(w.koers_winst.waarde), koerswinstTekst.verhouding(w), positietekst(w, a!.verloop.winst!.strook)) : undefined],
        [SAMEN, w.leeszin.reden === undefined ? w.leeszin.tekst.replace(/\.$/, "") : undefined]] satisfies Cijfer[] : [],
    ];
  },
  prijsmaatstaven({ a }) {
    const kw = koersWinst(a);
    if (a && "boekwaarde" in a) return [
      ["koers / boekwaarde", verhoudingstekst(a.koers_boekwaarde)],
      [`rendement op boekwaarde ${a.boekwaarde.boekjaar ?? ""}`, verhoudingstekst(a.rendement, "%")], kw];
    const k = a?.kasrendement;
    return [kw, [`kasrendement op de kas van ${k?.jaar ?? "het laatste jaar"}`, met(k?.waarde && begrensd(k, `${rendementteken(k.geschat, k.kasmaat)}${punt(k.waarde)}%`), k?.geschat,
      k?.terugval && `berekend op ${dag(k.datum!)}`, afleiding(k?.kasmaat?.markeringen), ...voorbehoud(k?.kasmaat, k?.valuta))]];
  },
  uitkering({ a }) {
    const u = a && "uitkering" in a && a.uitkering.reden === undefined ? a.uitkering : undefined;
    const p = u?.periode;
    const maat = p?.kas?.kasmaat;
    return [[`dividend en inkoop als deel van de kas na leases en rente ${p ? jarenreeks(p.jaren) : ""}`, met(p?.waarde != null ? vanDeKas(p, p.kas!) : undefined,
      afleiding(maat?.markeringen), ...voorbehoud(maat, p?.kas?.valuta))]];
  },
  vereistegroei: ({ a }) => a && "vereiste_groei" in a ? vereistecijfers(a) : [["vereiste groei per jaar"]],
  prijshistorie({ a }) {
    const h = a && "historie" in a && a.historie.reden === undefined ? a.historie : undefined;
    const midden = (w?: string) => w && percentage(Number(w));
    return [koersWinst(a), ["middelste waarde aan het eind van de boekjaren op de winst van het jaar zelf", midden(h?.mediaan)],
      ["op die van het jaar ervoor", midden(h?.voor.mediaan)]];
  },
};

/** Wat de kaart als geheel bij deze cijfers voorbehoudt, in haar eigen woorden. */
const VOORBEHOUD: Partial<Record<Kaart, (bron: Bron) => Bij[]>> = {
  groei({ analyse, periode }) {
    const g = analyse?.groei?.perioden[periode];
    return g ? basisverschillen(g, reeksnamen(analyse)) : [];
  },
  winstbrug: ({ analyse, periode }) => analyse ? brugvoorbehoud(analyse, periode) : [],
  aandeelhouder: ({ analyse, periode }) => analyse?.kapitaalallocatie?.perioden[periode]?.voorbehoud ?? [],
  herinvestering: ({ analyse, periode }) => [analyse?.herinvestering?.perioden[periode]?.voorbehoud],
  koers({ a, keuze }) {
    const w = a?.verloop.perioden[keuze ?? KOERSBEGIN]?.winst;
    return a?.koers.datum ? [w?.leeszin.reden, w && koerswinstTekst.leeftijd(a.verloop.winst!, a), geenOordeel] : [];
  },
  prijshistorie: ({ a }) => [a?.begin.soort === "onbevestigd" && "Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen."],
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
