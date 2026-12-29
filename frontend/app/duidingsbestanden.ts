import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import type { Duiding, Rol } from "./duiding";
import { OORDEELROL, TEGENSTEM } from "./vasterollen";

const map = join(process.cwd(), "..", "duiding");
const VELDEN = ["bedrijf", "cijferpakket", "rol", "vraag"];
const KAARTVELDEN = ["cijfers", "focus", "kaart"];
const ONDERDELEN = ["Jouw focus", "Hoe je denkt", "Principes", "Zonder bijdrage"];

/** Leest de rollen en het sjabloon. Wat niet volledig is, geeft een fout met het bestand en de reden. */
export function leesDuiding(): Duiding {
  const rollen = readdirSync(join(map, "rollen")).map(leesRol).sort((a, b) => a.naam.localeCompare(b.naam, "nl"));
  if (!rollen.length) throw new Error("duiding/rollen: er is geen rol");
  const dubbel = rollen.find((rol, i) => rol.naam === rollen[i + 1]?.naam);
  if (dubbel) throw new Error(`duiding/rollen: twee rollen heten ${dubbel.naam}`);
  for (const naam of [TEGENSTEM.rol, OORDEELROL]) if (!rollen.some(rol => rol.naam === naam)) throw new Error(`duiding/rollen: de rol ${naam} ontbreekt`);
  return { rollen, ...leesSjabloon(), denktijd: leesDenktijd(), kaartvraag: leesKaartvraag(), opdrachten: leesOpdrachten() };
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
  eis(heeftVelden(sjabloon, VELDEN), `heeft niet precies de velden ${VELDEN.join(", ")}`);
  return { openingsvraag: openingsvraag.trim(), sjabloon: sjabloon.trim() };
}

function leesDenktijd() {
  const { tekst, eis } = lees("denktijd.md");
  eis(/^[a-z]+$/.test(tekst), "bevat niet precies één denktijd");
  return tekst;
}

function leesKaartvraag() {
  const { tekst, eis } = lees("kaartvraag.md");
  const [, bekend = "", open = "", oordeel = ""] = /^# Bekende cijfers\n([^]*?)\n# Open cijfers\n([^]*?)\n# Kwaliteitsoordeel\n([^]*)$/.exec(tekst) ?? [];
  for (const vraag of [bekend, open]) eis(heeftVelden(vraag, KAARTVELDEN), `heeft niet in beide vragen precies de velden ${KAARTVELDEN.join(", ")}`);
  eis(oordeel.trim() && heeftVelden(oordeel, []), "heeft geen vraag onder Kwaliteitsoordeel of een veld daarin");
  return { bekend: bekend.trim(), open: open.trim(), oordeel: oordeel.trim() };
}

function leesOpdrachten() {
  const { tekst, eis } = lees("opdrachten.md");
  const opdrachten = tekst.split(/^# /m).slice(1).map(deel => {
    const [naam = "", ...regels] = deel.split("\n");
    return { naam: naam.trim(), tekst: regels.join(" ").replace(/\s+/g, " ").trim() };
  });
  eis(opdrachten.every(({ naam, tekst }) => /^[a-z-]+$/.test(naam) && tekst), "heeft een opdracht zonder naam in kleine letters of zonder tekst");
  eis(opdrachten.some(({ naam }) => naam === TEGENSTEM.opdracht), `mist de opdracht ${TEGENSTEM.opdracht}`);
  return opdrachten;
}

/** Precies deze velden, elk minstens één keer en zonder losse accolades. */
function heeftVelden(tekst: string, velden: string[]) {
  const gevonden = [...new Set([...tekst.matchAll(/\{\{(\w+)\}\}/g)].map(veld => veld[1]!))].sort();
  return gevonden.join() === velden.join() && !/\{\{|\}\}/.test(tekst.replace(/\{\{\w+\}\}/g, ""));
}

function lees(bestand: string) {
  return {
    tekst: readFileSync(join(map, bestand), "utf8").replaceAll("\r\n", "\n").trim(),
    eis(voorwaarde: unknown, reden: string) {
      if (!voorwaarde) throw new Error(`duiding/${bestand} ${reden}`);
    },
  };
}
