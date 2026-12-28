import { kort, opsomming, percentage, perTekst } from "./notatie";

type Getal = string | number;
/** Getallen die met hun som in beeld staan, onafgerond; wat eraf gaat, is negatief. `rond` geeft een getal zoals het scherm het toont,
    in de eenheid van `per`. */
export type Optelsom = {
  totaal: Getal; delen: Getal[]; eenheid: string; per: number; rond: (w: Getal) => number; tekst: (w: number) => string;
  /** Het totaal staat zelf niet in beeld; dan noemt de zin wat de delen samen zijn. */
  samen?: boolean;
  /** Het scherm toont elk jaar apart; dan noemt de zin het verschil per jaar. */
  jaar?: number;
};

/** Bedragen zoals `miljoen` en `afgerond` ze tonen. */
export const bedragsom = (valuta: string | undefined, totaal: Getal, delen: Getal[]): Optelsom => ({ totaal, delen,
  eenheid: valuta ? `miljoen ${valuta}` : "miljoen", per: 1e6, rond: w => kort(String(w)), tekst: w => w.toLocaleString("nl-NL") });

/** Percentages en procentpunten zoals `punt` en `percentage` ze tonen. */
export const procentsom = (totaal: Getal, delen: Getal[], decimalen = 1): Optelsom => ({ totaal, delen, eenheid: "procentpunt", per: 1,
  rond: w => Number(Number(w).toLocaleString("en-US", { maximumFractionDigits: decimalen, useGrouping: false })), tekst: w => percentage(w, decimalen) });

/** Zes decimalen: fijner dan elke weergave en grof genoeg voor de rekenfout van de browser. */
const exact = (w: number) => Math.round(w * 1e6) / 1e6;
const som = (delen: number[]) => exact(delen.reduce((t, w) => t + w, 0));

/** De enige plek die bepaalt of getoonde getallen optellen tot hun getoonde som. Eén zin per kaart met het grootste verschil per eenheid,
    of niets als alles sluit. Sluiten de onafgeronde getallen zelf niet, dan ligt het aan de bron. */
export function sluitzin(sommen: Optelsom[]) {
  const open = sommen.map(s => {
    const samen = som(s.delen.map(s.rond));
    return { ...s, opgeteld: samen, getoond: exact(s.rond(s.totaal) - samen), bron: exact((Number(s.totaal) - s.delen.reduce<number>((t, w) => t + Number(w), 0)) / s.per) };
  }).filter(s => s.getoond !== 0);
  if (!open.length) return undefined;
  const oorzaken = [open.some(s => s.bron !== 0) && "een verschil in de bron", open.some(s => s.bron !== s.getoond) && "afronding"].filter(o => o !== false);
  const verschillen = [...Map.groupBy(open, s => `${s.eenheid} ${s.jaar}`).values()].map(groep => {
    const grootste = groep.reduce((a, b) => Math.abs(b.getoond) > Math.abs(a.getoond) ? b : a);
    return { ...grootste, regel: `${grootste.tekst(Math.abs(grootste.getoond))} ${grootste.eenheid}` };
  });
  const regels = [...verschillen.filter(s => s.jaar == null).map(s => s.regel),
    ...perTekst(verschillen.flatMap(s => s.jaar == null ? [] : [[String(s.jaar), s.regel] as [string, string]])).map(([jaren, regel]) => `${regel} (${jaren})`)];
  const samen = verschillen.find(s => s.samen);
  return `Door ${opsomming.format(oorzaken)} sluiten de getallen niet precies aan: het verschil is ${opsomming.format(regels)}${
    samen ? `; de delen zijn samen ${samen.tekst(samen.opgeteld)}%` : ""}`;
}

/** De melding onder de getallen van een kaart. */
export function Sluiting({ sommen }: { sommen: Optelsom[] }) {
  const zin = sluitzin(sommen);
  return zin ? <p>{zin}.</p> : null;
}
