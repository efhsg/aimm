import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import type { Duiding, Rol } from "./duiding";

const map = join(process.cwd(), "..", "duiding");
const VELDEN = ["bedrijf", "cijferpakket", "rol", "vraag"];
const ONDERDELEN = ["Jouw focus", "Hoe je denkt", "Principes", "Zonder bijdrage"];

/** Leest de rollen en het sjabloon. Wat niet volledig is, geeft een fout met het bestand en de reden. */
export function leesDuiding(): Duiding {
  const rollen = readdirSync(join(map, "rollen")).map(leesRol).sort((a, b) => a.naam.localeCompare(b.naam, "nl"));
  if (!rollen.length) throw new Error("duiding/rollen: er is geen rol");
  const dubbel = rollen.find((rol, i) => rol.naam === rollen[i + 1]?.naam);
  if (dubbel) throw new Error(`duiding/rollen: twee rollen heten ${dubbel.naam}`);
  return { rollen, ...leesSjabloon() };
}

function leesRol(bestand: string): Rol {
  const { tekst, eis } = lees(`rollen/${bestand}`);
  const [kop = "", ...delen] = tekst.split(/^## /m);
  const [, naam, rol] = /^# (.+)\n([^]*)$/.exec(kop) ?? [];
  eis(naam && rol?.trim(), "begint niet met de naam als kop en daaronder de rol");
  eis(leesbaar(naam!), "heeft een naam zonder letter of cijfer");
  const onderdelen = delen.map(deel => /^(.*)\n?([^]*)$/.exec(deel)!.slice(1).map(d => d.trim()));
  eis(onderdelen.map(([titel]) => titel).join() === ONDERDELEN.join(), `heeft niet precies de onderdelen ${ONDERDELEN.join(", ")}`);
  for (const [titel, inhoud] of onderdelen) eis(inhoud, `heeft niets onder ${titel}`);
  // De keuzelijst toont waar de rol naar kijkt: de vetgedrukte punten van de focus.
  const focus = [...onderdelen[0]![1]!.matchAll(/^- \*\*(.+?)\*\*/gm)].map(punt => punt[1]!);
  eis(focus.length, "heeft geen vetgedrukt punt onder Jouw focus");
  eis(focus.every(leesbaar), "heeft onder Jouw focus een vetgedrukt punt zonder letter of cijfer");
  eis(!/\{\{|\}\}/.test(tekst), "bevat een veld; velden horen alleen in het sjabloon");
  return { naam: naam!.trim(), focus, tekst };
}

/** Een letter of cijfer sluit ook onzichtbare tekens uit die trim laat staan. */
function leesbaar(tekst: string) {
  return /[\p{L}\p{N}]/u.test(tekst);
}

function leesSjabloon() {
  const { tekst, eis } = lees("sjabloon.md");
  const [, openingsvraag = "", sjabloon = ""] = /^# Openingsvraag\n([^]*?)\n# Opdracht\n([^]*)$/.exec(tekst) ?? [];
  eis(openingsvraag.trim() && sjabloon.trim(), "heeft geen Openingsvraag en Opdracht");
  eis(!/\{\{|\}\}/.test(openingsvraag), "heeft een veld in de openingsvraag");
  const velden = [...new Set([...sjabloon.matchAll(/\{\{(\w+)\}\}/g)].map(veld => veld[1]!))].sort();
  eis(velden.join() === VELDEN.join() && !/\{\{|\}\}/.test(sjabloon.replace(/\{\{\w+\}\}/g, "")),
    `heeft niet precies de velden ${VELDEN.join(", ")}`);
  return { openingsvraag: openingsvraag.trim(), sjabloon: sjabloon.trim() };
}

function lees(bestand: string) {
  return {
    tekst: readFileSync(join(map, bestand), "utf8").replaceAll("\r\n", "\n").trim(),
    eis(voorwaarde: unknown, reden: string) {
      if (!voorwaarde) throw new Error(`duiding/${bestand} ${reden}`);
    },
  };
}
