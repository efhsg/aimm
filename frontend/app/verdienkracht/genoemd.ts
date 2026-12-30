import type { Jaar, Uitkomst } from "./model";
import type { Punt } from "../cijfer";

type Analyse = Uitkomst["analyse"];
type Deel = Record<string, unknown>;
/** `gegeven`: welk cijfer van welk boekjaar dit is, als de uitkomst dat zegt. */
type Wijziging = { houder: Deel; sleutel: string; van: unknown; naar: unknown; gegeven?: string };

const isDeel = (waarde: unknown): waarde is Deel => typeof waarde === "object" && waarde !== null;
const zet = ({ houder, sleutel }: Wijziging, waarde: unknown) => { if (waarde === undefined) delete houder[sleutel]; else houder[sleutel] = waarde; };

/** Waar de vergelijking is: het boekjaar, de plaats in de jaarrij, en het cijfer waar dit deel bij hoort met de weg daarheen. */
type Plek = { jaar?: number; pad?: string; naam?: string; weg?: string };
/** Vanaf een cijfer: zijn waarde, zijn punten in een grafiek en de bronbedragen waaruit het rechtstreeks volgt. */
const WAARDE = /^\.((punten|herkomst\.(feiten|posten))\.\d+\.)?waarde$/;

/** Hoe een cijfer heet: naar zijn plaats in de jaarrij als het die aanwijst, anders naar zijn begrip en eenheid. */
const naamVan = (c: Partial<Punt> & { begrip?: string }, rij?: Jaar): string | undefined =>
  c.herkomst?.pad ? opPlek(c.herkomst.pad.join("."), rij) : c.begrip && `${c.begrip} · ${c.eenheid ?? ""}`;
/** De naam van een plaats in de jaarrij; de bronbedragen van een post horen bij die post. */
function opPlek(pad: string, rij?: Jaar) {
  const plek = pad.replace(/\.(waarde|bedrag)$/, "").replace(/herkomst\.([^.]+)\.feiten\.\d+$/, "$1").replace(/^kas\.bedragen\./, "kas.");
  const c = (rij?.cijfers as Record<string, Punt> | undefined)?.[plek];
  return c ? naamVan({ ...c, herkomst: undefined }) : plek;
}

/** Elke waarde die tussen beide standen verschilt. Een onderdeel dat erbij komt, wegvalt of over een ander jaar gaat, telt niet als waarde. */
function wijzigingen(oud: Deel, nieuw: Deel, rijen: Map<number, Jaar>, hier: Plek = {}): Wijziging[] {
  if (oud.jaar !== nieuw.jaar || Array.isArray(oud) && oud.length !== nieuw.length) return [];
  const jaar = (oud.jaar as number | undefined) ?? (oud.periode as Punt["periode"] | undefined)?.jaar ?? hier.jaar;
  const rij = jaar == null ? undefined : rijen.get(jaar), pad = rij as unknown === oud ? "" : hier.pad;
  const naam = hier.weg?.includes("herkomst") ? undefined : naamVan(oud, rij) ?? (isDeel(oud.cijfer) ? naamVan(oud.cijfer, rij) : undefined);
  const cijfer = naam ? { naam, weg: "" } : { naam: hier.naam, weg: hier.weg };
  return [...new Set([...Object.keys(oud), ...Object.keys(nieuw)])].flatMap(sleutel => {
    const van = oud[sleutel], naar = nieuw[sleutel], weg = `${cijfer.weg ?? ""}.${sleutel}`;
    const verder = pad == null ? undefined : pad ? `${pad}.${sleutel}` : sleutel;
    if (isDeel(van) && isDeel(naar)) return wijzigingen(van, naar, rijen, { jaar: /^\d{4}$/.test(sleutel) ? Number(sleutel) : jaar, naam: cijfer.naam, weg,
      // De ontleding toont per jaar dezelfde maten als `kapitaal` in de jaarrij.
      pad: sleutel === "ontleding" ? "ontleding" : verder });
    if (van === naar || isDeel(van) || isDeel(naar)) return [];
    const maat = /^ontleding\.maten\.(\w+)\.waarden\.(\d{4})$/.exec(verder ?? "");
    const wanneer = maat ? Number(maat[2]) : jaar;
    const wat = maat ? opPlek(`kapitaal.${maat[1]}`, rijen.get(wanneer!)) : cijfer.naam ? WAARDE.test(weg) && cijfer.naam : verder && opPlek(verder, rij);
    return [{ houder: oud, sleutel, van, naar, gegeven: wanneer != null && wat ? `${wanneer} · ${wat}` : undefined }];
  });
}

/** Een getal zonder ruis in de laatste cijfers, leeg als het ontbreekt, of niets als het tekst is. */
const getal = (waarde: unknown) => waarde == null ? "" : typeof waarde === "string" && waarde.trim() && Number.isFinite(Number(waarde))
  ? Number(waarde).toPrecision(10) : undefined;

/** De eerdere stand met alleen de wijzigingen die `lijst` noemt. Wat daarna nog van de nieuwe stand verschilt, noemt de lijst niet.
    Een bedrag staat in de uitkomst op meer plaatsen. Alleen hetzelfde gegeven van hetzelfde jaar met dezelfde overgang is dezelfde wijziging;
    staat dat niet vast, dan geldt zij als niet genoemd. */
export function metGenoemde(eerder: Analyse, nu: Analyse, lijst: (stand: Analyse) => string): Analyse {
  const begin = lijst(eerder);
  if (begin === lijst(nu)) return eerder;
  const stand = structuredClone(eerder);
  const groepen = [...Map.groupBy(wijzigingen(stand as unknown as Deel, nu as unknown as Deel, new Map(stand.jaren.map(r => [r.jaar, r]))), w => {
    const van = getal(w.van), naar = getal(w.naar);
    return !w.gegeven || van === undefined || naar === undefined ? w : `${w.gegeven} · ${van}→${naar}`;
  }).values()];
  /** De groepen waarvan de lijst verandert. Halveren slaat grote delen zonder invloed in één keer over. */
  const genoemd = (deel: Wijziging[][]): Wijziging[][] => {
    let anders = true;
    for (const w of deel.flat()) zet(w, w.naar);
    // Een bedrag zonder zijn nieuwe eenheid is soms niet te lezen; dan zeggen alleen kleinere delen iets.
    try { anders = lijst(stand) !== begin; } catch { if (deel.length < 2) anders = false; }
    for (const w of deel.flat()) zet(w, w.van);
    if (!anders || deel.length < 2) return anders ? deel : [];
    const midden = deel.length >> 1;
    return [...genoemd(deel.slice(0, midden)), ...genoemd(deel.slice(midden))];
  };
  for (const w of genoemd(groepen).flat()) zet(w, w.naar);
  return stand;
}
