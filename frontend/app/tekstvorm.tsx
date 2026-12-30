import { createContext, useContext, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";

/** Of de uitkomsten als tekst worden weergegeven. Dezelfde componenten geven dan hun compacte vorm: een grafiek haar
    beschrijving, een tabel haar jaarreeksen. Zo volgt de tekst elke maatstaf en elk voorbehoud van het scherm. */
const Tekstvorm = createContext(false);
export const useTekstvorm = () => useContext(Tekstvorm);

/** Alleen zinvol naast een beeld of een knop. */
export const AlleenScherm = ({ children }: { children: ReactNode }) => useTekstvorm() ? null : children;
/** Wat het scherm in een beeld toont. */
export const AlleenTekst = ({ children }: { children: ReactNode }) => useTekstvorm() ? children : null;

/** Of ook staat wat de belegger pas na een keuze op de kaart ziet, zoals een ander boekjaar. */
const Voluit = createContext(false);
export const useVoluit = () => useContext(Voluit);

/** Alles wat de inhoud op het scherm kan tonen, om twee standen te vergelijken: elke tekst, beschrijving en vorm, ook uitgeklapt.
    Kenmerken en links die niemand ziet, vallen weg. Maten tellen in hele pixels: zo is een verschil onder de afronding geen wijziging.
    React zet aanhalingstekens in tekst om, dus alleen een kenmerk past op dit patroon. */
export const getoond = (inhoud: ReactNode) => renderToStaticMarkup(<Voluit value={true}>{inhoud}</Voluit>)
  .replace(/ ([\w:-]+)="([^"]*)"/g, (kenmerk, naam: string, waarde: string) => naam.startsWith("data-") || naam === "href" ? ""
    : naam === "aria-label" || naam === "title" ? kenmerk : ` ${naam}="${waarde.replace(/\d+\.\d+/g, maat => String(Math.round(Number(maat))))}"`);

/** Eén regel per reeks, met de afwijking bij het jaar zelf. */
export const reeksregel = (delen: (readonly [jaar: number, tekst: string])[]) => delen.map(([jaar, tekst]) => `${jaar}: ${tekst}`).join("; ");

/** Een open waarde met haar reden. */
export const openTekst = (reden?: string) => reden ? `open (${reden.replace(/\.$/, "")})` : "open";

/** De inhoud als platte tekst. Uitklapbaar bewijs en beelden zonder beschrijving vallen weg. */
export function alsTekst(inhoud: ReactNode) {
  const html = renderToStaticMarkup(<Tekstvorm value={true}>{inhoud}</Tekstvorm>);
  return regels(tekstVan(leesHtml(html)))
    // Een onderdeel zonder inhoud verliest ook zijn kop.
    .filter((regel, i, alle) => !diepte(regel) || !!alle[i + 1] && (!diepte(alle[i + 1]!) || diepte(alle[i + 1]!) > diepte(regel)))
    .map(regel => regel.replaceAll("\t", "  ")).join("\n").replace(/\n(?=#)/g, "\n\n");
}

export const leesHtml = (html: string) => new DOMParser().parseFromString(`<!doctype html><html><body>${html}</body></html>`, "text/html").body;

const diepte = (regel: string) => /^#+(?= )/.exec(regel)?.[0].length ?? 0;
const KOPPEN: Record<string, string> = { H1: "#", H2: "##", H3: "###" };
const BLOKKEN = new Set(["DIV", "SECTION", "P", "UL", "OL", "FIGURE", "FIGCAPTION"]);
const regels = (tekst: string) => tekst.split("\n").map(regel => regel.replace(/ +/g, " ").replace(/^ | $/g, "")).filter(regel => regel.trim());

function tekstVan(knoop: Node): string {
  if (knoop.nodeType === Node.TEXT_NODE) return knoop.textContent!.replace(/\s+/g, " ");
  const element = knoop as Element;
  if (element.getAttribute("role") === "img") return `\n${element.getAttribute("aria-label")}\n`;
  if (element.matches("svg, details, button")) return "";
  if (element.tagName === "BR") return "\n";
  // Naast elkaar geplaatste delen staan op het scherm los van elkaar; in tekst scheidt een spatie ze.
  const inhoud = [...element.childNodes].reduce((tekst, kind) => {
    const deel = tekstVan(kind);
    return tekst + (["SPAN", "SMALL"].includes(kind.nodeName) && /\S$/.test(tekst) && /^[^\s.,;:)]/.test(deel) ? " " : "") + deel;
  }, "");
  if (KOPPEN[element.tagName]) return `\n${KOPPEN[element.tagName]} ${inhoud}\n`;
  if (element.tagName === "LI") return `\n- ${regels(inhoud).join("\n\t")}\n`;
  // Een lijst met een eigen naam is een onderdeel; op het scherm wijst haar plaats dat uit.
  if (element.tagName === "UL" && element.hasAttribute("aria-label")) return `\n## ${element.getAttribute("aria-label")}\n${inhoud}\n`;
  return BLOKKEN.has(element.tagName) ? `\n${inhoud}\n` : inhoud;
}
