import type { Link } from "./antwoord";
import { PLEK } from "./uitspraak";

type Knoop = { type: string; tagName?: string; value?: unknown; properties?: Record<string, unknown>; children?: Knoop[] };
/** Een stuk van een zin, met de link waar het in staat. `weg`: de specialist streepte het door. */
export type Zindeel = { tekst: string; link?: Link; weg?: boolean };

const knipper = new Intl.Segmenter("nl", { granularity: "sentence" });
/** Een punt die bij een afkorting hoort, beëindigt de zin niet, ook niet vóór een hoofdletter. */
const AFKORTING = /(?:(?<![\p{L}\p{N}])(?:\p{L}\.){2,}|(?<!\p{L})(?:bijv|ca|vs|nr|resp|incl|excl)\.)[^\S\n]+$/iu;
/** De zinnen van een tekst. Een regeleinde begint altijd een nieuwe. */
export const knipZinnen = (tekst: string) => [...knipper.segment(tekst)].reduce<string[]>((zinnen, { segment }) =>
  AFKORTING.test(zinnen.at(-1) ?? "") ? [...zinnen.slice(0, -1), zinnen.at(-1) + segment] : [...zinnen, segment], []);

const alsTekst = (delen: Zindeel[]) => delen.map(d => d.tekst).join("");
/** De leesbare tekst, zonder nadruk maar met doorhalingen. Een regeleinde binnen een alinea beëindigt geen zin. */
function plat({ type, tagName, value, properties, children = [] }: Knoop): Zindeel[] {
  if (type === "text") return [{ tekst: String(value).replace(/\s/g, " ") }];
  if (tagName === "br") return [{ tekst: " " }];
  if (tagName === "img") return [{ tekst: String(properties?.alt ?? "") }];
  const delen = children.flatMap(plat);
  if (tagName === "del") return delen.map(d => ({ ...d, weg: true }));
  if (tagName !== "a") return delen;
  const link: Link = { href: String(properties?.href ?? ""), tekst: alsTekst(delen), plek: properties?.[PLEK] as number | undefined };
  // Een doorhaling binnen de link blijft staan; wat AIMM opmerkt, volgt eenmaal, na haar laatste stuk.
  return delen.map((d, i) => i < delen.length - 1 ? d : { ...d, link });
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

/** Hoeveel van de tekst na een vette opening nog bij het label hoort, of niets als die opening bij de zin hoort. Een label is de hele alinea,
    of er volgt een dubbele punt of streep. Bij twijfel blijft de opening staan: een getal kan een voorwaarde zijn, en een link kan een
    opmerking van AIMM dragen. Een paar strepen om een bijzin is geen label. */
function labelrest(delen: Zindeel[], na: string) {
  const opening = alsTekst(delen).trim();
  if (delen.some(d => d.link)) return undefined;
  if (!na.trim()) return /[.!…]["”’)]*$/.test(opening) ? undefined : na.length;
  if (/\d/.test(opening)) return undefined;
  return /^\s*(?::|[—–-]\s(?!\s*\p{Ll}[^.!?]*\s[—–-]\s))/u.exec(na)?.[0].length ?? (opening.endsWith(":") ? 0 : undefined);
}

/** De eerste zin van één alinea; niets als er alleen een label staat. */
function zinVan(kinderen: Knoop[]): Zindeel[] | undefined {
  const [eerste, ...rest] = kinderen.slice(Math.max(0, kinderen.findIndex(k => alsTekst(plat(k)).trim())));
  if (!eerste) return undefined;
  const opening = plat(eerste), na = rest.flatMap(plat);
  const label = eerste.tagName === "strong" ? labelrest(opening, alsTekst(na)) : undefined;
  const delen = label === undefined ? [...opening, ...na] : snij(na, label);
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
