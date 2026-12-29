import { ophaaldatum } from "../verdienkracht/notatie";
import styles from "./dialoog.module.css";

/** Een webpagina die de specialist opende. `herkomst` zegt in woorden van wie zij is, of ontbreekt als de specialist dat niet noemde. */
export type Pagina = { url: string; titel: string | null; herkomst: string | null; geopend_op: string;
  /** De specialist kreeg een samenvatting en niet de tekst zelf. */ uittreksel?: boolean; /** De gelezen bladzijden, als dat niet het hele document was. */ delen?: string | null };
/** Wat de specialist voor één antwoord op het web deed, in de volgorde waarin het gebeurde. */
export type Raadpleging = { zoekopdrachten: string[]; paginas: Pagina[];
  /** Opgevraagd en niet gelezen: de hele pagina, of alleen het genoemde deel. Ontbreekt bij een beurt van vóór deze vastlegging. */ ongelezen?: Ongelezen[] };
type Ongelezen = { url: string; deel: string | null };

export const isLeeg = (r: Raadpleging | null) => !r?.zoekopdrachten.length && !r?.paginas.length && !r?.ongelezen?.length;
export const herkomstVan = ({ herkomst }: Pagina) => herkomst ?? "Herkomst niet genoemd";
export const paginaVan = (pagina: Pagina) => `${titelVan(pagina)} (${domein(pagina.url)})`;
/** Hoeveel de specialist van de pagina kreeg, als dat niet alles was. */
export const gelezenVan = ({ uittreksel, delen }: Pagina) => uittreksel ? "alleen een uittreksel" : delen ? `bladzijde ${delen}` : "";
export const ongelezenVan = ({ url, deel }: Ongelezen) => `${url}${deel ? `, bladzijde ${deel}` : ""}`;
export const UITTREKSEL = "Bij een uittreksel kreeg de specialist een samenvatting van de pagina, niet de tekst zelf.";
/** Zonder titel zegt de naam van het bestand nog welke pagina het is. */
const titelVan = ({ titel, url }: Pagina) => titel ?? (new URL(url).pathname.split("/").filter(Boolean).at(-1) || domein(url));
const domein = (url: string) => new URL(url).hostname.replace(/^www\./, "");

/** Waaraan dezelfde pagina te herkennen is: een plek erin en een slotstreep tellen niet, zoals in backend/aimm/duiding/raadpleging.py. */
const pagina = (url: string) => url.replace(/#.*$/, "").replace(/\/+$/, "");
/** De pagina's die in deze beurten zijn geopend: per herkenning het adres waarop dat lukte. */
export type Geopend = ReadonlyMap<string, string>;
export const geopendePaginas = (beurten: { raadpleging: Raadpleging | null }[]): Geopend =>
  new Map(beurten.flatMap(b => b.raadpleging?.paginas.map(p => [pagina(p.url), p.url] as const) ?? []));
/** Het adres waarop de specialist deze pagina opende, met de plek die de link noemt. Alleen dat adres is bewezen: met een slotstreep
    erbij kan dezelfde site een fout geven. Niets als de pagina niet is geopend. */
export function geopendAdres(href: string, geopend: Geopend) {
  const adres = geopend.get(pagina(href));
  return adres && adres + (/#.*$/.exec(href)?.[0] ?? "");
}

/** Onder het antwoord: wie de specialist las, en waarop zij zocht. */
export function Bronnen({ raadpleging: { zoekopdrachten, paginas, ongelezen = [] }, actief }: { raadpleging: Raadpleging; actief: boolean }) {
  if (actief && !zoekopdrachten.length && !paginas.length) return null;
  return <section className={styles.bronnen} aria-label="Geraadpleegde bronnen">
    <h4>Geopende webpagina&apos;s{paginas.length > 0 && ` · ${paginas.length}`}</h4>
    {paginas.length ? <ol>{paginas.map(p => <li key={p.url}>
      <strong>{actief && !p.herkomst ? "Herkomst volgt bij het antwoord" : herkomstVan(p)}</strong><br/>
      <a className={styles.naarWeb} href={p.url} target="_blank" rel="noreferrer">{titelVan(p)}</a> <span className="muted">{domein(p.url)} · geopend {ophaaldatum(p.geopend_op, "short")}</span>{gelezenVan(p) && <> · <b>{gelezenVan(p)}</b></>}
    </li>)}</ol> : <p className="muted">{actief ? "Nog geen." : "Geen. Dit antwoord rust niet op een pagina die voor deze vraag is geopend."}</p>}
    {paginas.length > 0 && !actief && <p className="muted">Van wie een pagina is, noemt de specialist. AIMM controleert niet of klopt wat erop staat.{paginas.some(p => p.uittreksel) && ` ${UITTREKSEL}`}</p>}
    {ongelezen.length > 0 && !actief && <>
      <h4>Opgevraagd, maar niet gelezen · {ongelezen.length}</h4>
      <ul>{ongelezen.map(o => <li key={o.url}><a className={styles.naarWeb} href={o.url} target="_blank" rel="noreferrer">{o.url}</a>{o.deel && <> · <b>bladzijde {o.deel}</b></>}</li>)}</ul>
    </>}
    {zoekopdrachten.length > 0 && <details>
      <summary>Waarop de specialist zocht · {zoekopdrachten.length}</summary>
      <ul>{zoekopdrachten.map(z => <li key={z}>{z}</li>)}</ul>
    </details>}
  </section>;
}
