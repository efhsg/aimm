import type { Link } from "./antwoord";
import { PLEK } from "./uitspraak";

type Knoop = { type: string; tagName?: string; value?: unknown; properties?: Record<string, unknown>; children?: Knoop[] };
/** Een stuk van een zin, met de link waar het in staat. */
export type Zindeel = { tekst: string; link?: Link };

const knipper = new Intl.Segmenter("nl", { granularity: "sentence" });
/** Een punt die bij een afkorting hoort, beëindigt de zin niet, ook niet vóór een hoofdletter. */
const AFKORTING = /(?:(?<![\p{L}\p{N}])(?:\p{L}\.){2,}|(?<!\p{L})(?:bijv|ca|vs|nr|resp|incl|excl)\.)[^\S\n\u2028]+$/iu;
/** De zinnen van een tekst. Een regeleinde begint altijd een nieuwe. */
export const knipZinnen = (tekst: string) => [...knipper.segment(tekst)].reduce<string[]>((zinnen, { segment }) =>
  AFKORTING.test(zinnen.at(-1) ?? "") ? [...zinnen.slice(0, -1), zinnen.at(-1) + segment] : [...zinnen, segment], []);

const REGEL = "\u2028";
const alsTekst = (delen: Zindeel[]) => delen.map(d => d.tekst).join("");
/** De leesbare tekst zonder opmaak. Een regeleinde uit de bron blijft hier nog `\n`; een afgedwongen regeleinde wordt `REGEL`. */
function plat({ type, tagName, value, properties, children = [] }: Knoop): Zindeel[] {
  if (type === "text") return [{ tekst: String(value).replace(/[^\S\n]/g, " ") }];
  if (tagName === "br") return [{ tekst: REGEL }];
  if (tagName === "img") return [{ tekst: String(properties?.alt ?? "") }];
  const delen = children.flatMap(plat);
  if (tagName !== "a") return delen;
  const tekst = alsTekst(delen);
  return [{ tekst, link: { href: String(properties?.href ?? ""), tekst, plek: properties?.[PLEK] as number | undefined } }];
}
function snij(delen: Zindeel[], begin: number, eind = Infinity) {
  let plek = 0;
  return delen.flatMap(deel => {
    const van = plek;
    plek += deel.tekst.length;
    const tekst = deel.tekst.slice(Math.max(0, begin - van), Math.max(0, eind - van));
    return tekst ? [{ ...deel, tekst }] : [];
  });
}

/** Hoeveel van de tekst na een vette opening nog bij het label hoort, of niets als die opening zelf de zin draagt. Een label staat op een
    eigen regel of wordt gevolgd door een dubbele punt of streep. Een paar strepen om een bijzin is geen label. */
function labelrest(opening: string, na: string) {
  const teken = /^\s*(?::|[—–-]\s(?!\s*\p{Ll}[^.!?]*\s[—–-]\s))\s*/u.exec(na);
  if (teken) return teken[0].length;
  return opening.endsWith(":") || /^ *(?:[\n\u2028]|$)/.test(na) && !/[.!…]["”’)]*$/.test(opening) ? 0 : undefined;
}

/** De eerste zin van één alinea; niets als er alleen een label staat. */
function zinVan(kinderen: Knoop[]): Zindeel[] | undefined {
  const [eerste, ...rest] = kinderen.slice(Math.max(0, kinderen.findIndex(k => alsTekst(plat(k)).trim())));
  if (!eerste) return undefined;
  let delen = [eerste, ...rest].flatMap(plat);
  if (eerste.tagName === "strong") {
    const na = rest.flatMap(plat), label = labelrest(alsTekst(plat(eerste)).trim(), alsTekst(na));
    if (label !== undefined) delen = snij(na, label);
  }
  delen = delen.map(d => ({ ...d, tekst: d.tekst.replaceAll("\n", " ") }));
  const tekst = alsTekst(delen), begin = /^\s*/.exec(tekst)![0].length;
  const zin = knipZinnen(tekst.slice(begin))[0]?.trimEnd() ?? "";
  return /[\p{L}\p{N}]/u.test(zin) ? snij(delen, begin, begin + zin.length) : undefined;
}

/** De eerste zin van een antwoord. Koppen en labels ervóór tellen niet mee; begint het met iets anders dan tekst, zoals een tabel, dan is
    er geen eerste zin en is de uitkomst leeg. */
export function eersteZin(kinderen: Knoop[]): Zindeel[] | undefined {
  for (const { type, tagName = "", children = [] } of kinderen) {
    if (type !== "element" || /^(h[1-6]|hr)$/.test(tagName)) continue;
    if (!/^(p|ul|ol|li|blockquote)$/.test(tagName)) return [];
    // Een lijstpunt heeft zijn tekst los of in een alinea, met daarna eventueel een geneste lijst.
    const blok = tagName === "p" ? -1 : children.findIndex(k => /^(p|ul|ol|li|blockquote|table|pre)$/.test(k.tagName ?? ""));
    const zin = zinVan(blok < 0 ? children : children.slice(0, blok)) ?? (blok < 0 ? undefined : eersteZin(children.slice(blok)));
    if (zin) return zin;
  }
  return undefined;
}
