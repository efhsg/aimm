import type { Link } from "./antwoord";
import { PLEK } from "./uitspraak";

type Knoop = { type: string; tagName?: string; value?: unknown; properties?: Record<string, unknown>; children?: Knoop[] };
/** Een stuk van een zin, met de link waar het in staat; de stukken van één link delen hetzelfde object. `weg`: de specialist streepte het door. */
export type Zindeel = { tekst: string; link?: Link; weg?: boolean };

const knipper = new Intl.Segmenter("nl", { granularity: "sentence" });
/** Een punt die bij een afkorting hoort, beëindigt de zin niet, ook niet vóór een hoofdletter. */
const AFKORTING = /(?:(?<![\p{L}\p{N}])(?:\p{L}\.){2,}|(?<!\p{L})(?:bijv|ca|vs|nr|resp|incl|excl)\.)[^\S\n]+$/iu;
/** Een absolute waarde, ook met spaties erin, zoals |a − b| of 2|a − b|: de strepen staan tegen de inhoud aan en niet tegen een woord erbuiten.
    De servercontrole in backend/aimm/duiding/vraag.py kent dezelfde regel. \u0002 is de grens tussen twee cellen. */
const FORMULE = /(?<![\p{L}_])\|(?!\s)[^|\u0002]+(?<!\s)\|(?![\p{L}\p{N}_])/gu;
/** De formule waar deze plek middenin valt. */
export const formuleRond = (tekst: string, plek: number) => [...tekst.matchAll(FORMULE)]
  .map(f => ({ begin: f.index, eind: f.index + f[0].length })).find(f => f.begin < plek && plek < f.eind);
/** De zinnen van een tekst. Een regeleinde begint een nieuwe. Midden in een formule of tegen de vorige tekst aan begint er geen. */
export const knipZinnen = (tekst: string) => [...knipper.segment(tekst)].reduce<string[]>((zinnen, { segment, index }) =>
  AFKORTING.test(zinnen.at(-1) ?? "") || /\S$/.test(zinnen.at(-1) ?? "") || formuleRond(tekst, index) ? [...zinnen.slice(0, -1), zinnen.at(-1) + segment] : [...zinnen, segment], []);

const alsTekst = (delen: Zindeel[]) => delen.map(d => d.tekst).join("");
/** De leesbare tekst, zonder nadruk maar met doorhalingen. Een regeleinde binnen een alinea beëindigt geen zin. */
export function plat({ type, tagName, value, properties, children = [] }: Knoop): Zindeel[] {
  if (type === "text") return [{ tekst: String(value).replace(/\s/g, " ") }];
  if (tagName === "br") return [{ tekst: " " }];
  if (tagName === "img") return [{ tekst: String(properties?.alt ?? "") }];
  const delen = children.flatMap(plat);
  if (tagName === "del") return delen.map(d => ({ ...d, weg: true }));
  if (tagName !== "a") return delen;
  const link: Link = { href: String(properties?.href ?? ""), tekst: alsTekst(delen), plek: properties?.[PLEK] as number | undefined };
  return delen.map(d => ({ ...d, link }));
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

/** Een getal kan een voorwaarde zijn en een link kan een opmerking van AIMM dragen. Zo'n kop of vette opening is nooit alleen een label. */
const draagtInhoud = (delen: Zindeel[]) => delen.some(d => d.link) || /\d/.test(alsTekst(delen));

/** De inhoud van een alinea of punt zonder lege tekst eromheen. */
const gevuld = (kinderen: Knoop[]) => {
  const heeftTekst = (k: Knoop) => !!alsTekst(plat(k)).trim();
  return kinderen.slice(Math.max(0, kinderen.findIndex(heeftTekst)), kinderen.findLastIndex(heeftTekst) + 1);
};
/** Of de hele alinea één vette tekst is die zelf geen zin afsluit. */
const isOpschrift = ([eerste, ...rest]: Knoop[]) => eerste?.tagName === "strong" && !rest.length && !/[.!…]["”’)]*$/.test(alsTekst(plat(eerste)).trim());

/** Hoeveel van de tekst na een vette opening nog bij het label hoort, of niets als die opening bij de zin hoort. Alleen met een dubbele punt
    of streep erna is zij een label; een paar strepen om een bijzin maakt dat niet. */
function labelrest(delen: Zindeel[], na: string) {
  if (draagtInhoud(delen)) return undefined;
  return /^\s*(?::|[—–-]\s(?!\s*\p{Ll}[^.!?]*\s[—–-]\s))/u.exec(na)?.[0].length ?? (alsTekst(delen).trim().endsWith(":") ? 0 : undefined);
}

/** De eerste zin van één alinea, zonder label. */
function zinVan(kinderen: Knoop[]): Zindeel[] | undefined {
  const [eerste, ...rest] = kinderen;
  if (!eerste) return undefined;
  const opening = plat(eerste), na = rest.flatMap(plat);
  const label = eerste.tagName === "strong" ? labelrest(opening, alsTekst(na)) : undefined;
  const delen = label === undefined ? [...opening, ...na] : snij(na, label);
  const tekst = alsTekst(delen), begin = /^\s*/.exec(tekst)![0].length;
  const zin = knipZinnen(tekst.slice(begin))[0]?.trimEnd() ?? "";
  return /[\p{L}\p{N}]/u.test(zin) ? snij(delen, begin, begin + zin.length) : undefined;
}

/** De eerste zin van een antwoord. Koppen en labels ervóór tellen niet mee, behalve als zij inhoud dragen: dan staan zij op een eigen regel
    boven de zin. Begint het antwoord met iets anders dan tekst, zoals een tabel, dan is er geen eerste zin. */
export function eersteZin(kinderen: Knoop[]): Zindeel[] | undefined {
  const boven: Zindeel[] = [];
  for (const { type, tagName = "", children = [] } of kinderen) {
    if (type !== "element" || tagName === "hr") continue;
    const kop = /^h[1-6]$/.test(tagName);
    if (!kop && !/^(p|ul|ol|li|blockquote)$/.test(tagName)) return boven;
    // Een lijstpunt heeft zijn tekst los of in een alinea, met daarna eventueel een geneste lijst.
    const blok = children.findIndex(k => /^(p|ul|ol|li|blockquote|table|pre)$/.test(k.tagName ?? ""));
    const tekst = gevuld(blok < 0 ? children : children.slice(0, blok)), opschrift = kop || isOpschrift(tekst);
    if (opschrift) {
      const delen = tekst.flatMap(plat);
      if (draagtInhoud(delen)) boven.push(...delen, { tekst: "\n" });
    }
    const zin = (opschrift ? undefined : zinVan(tekst)) ?? (blok < 0 ? undefined : eersteZin(children.slice(blok)));
    if (zin) return [...boven, ...zin];
  }
  return boven.length ? boven : undefined;
}
