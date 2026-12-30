type Deel = Record<string, unknown>;
type Wijziging = { houder: Deel; sleutel: string; van: unknown; naar: unknown };

const isDeel = (waarde: unknown): waarde is Deel => typeof waarde === "object" && waarde !== null;
const zet = ({ houder, sleutel }: Wijziging, waarde: unknown) => { if (waarde === undefined) delete houder[sleutel]; else houder[sleutel] = waarde; };

/** Elke waarde die tussen beide standen verschilt. Een onderdeel dat erbij komt, wegvalt of over een ander jaar gaat, telt niet als waarde. */
function wijzigingen(oud: Deel, nieuw: Deel): Wijziging[] {
  if (oud.jaar !== nieuw.jaar || Array.isArray(oud) && oud.length !== nieuw.length) return [];
  return [...new Set([...Object.keys(oud), ...Object.keys(nieuw)])].flatMap(sleutel => {
    const van = oud[sleutel], naar = nieuw[sleutel];
    return isDeel(van) && isDeel(naar) ? wijzigingen(van, naar) : van === naar || isDeel(van) || isDeel(naar) ? [] : [{ houder: oud, sleutel, van, naar }];
  });
}

/** Een getal zonder ruis in de laatste cijfers, leeg als het ontbreekt, of niets als het tekst is. */
const getal = (waarde: unknown) => waarde == null ? "" : typeof waarde === "string" && waarde.trim() && Number.isFinite(Number(waarde))
  ? Number(waarde).toPrecision(10) : undefined;

/** De eerdere stand met alleen de wijzigingen die `lijst` noemt. Wat daarna nog van de nieuwe stand verschilt, noemt de lijst niet.
    Een bedrag staat in de uitkomst op meer plaatsen: dezelfde overgang van getal naar getal geldt overal als dezelfde wijziging. */
export function metGenoemde<A extends object>(eerder: A, nu: A, lijst: (stand: A) => string): A {
  const begin = lijst(eerder);
  if (begin === lijst(nu)) return eerder;
  const stand = structuredClone(eerder);
  const groepen = [...Map.groupBy(wijzigingen(stand as Deel, nu as Deel), w => {
    const van = getal(w.van), naar = getal(w.naar);
    return van === undefined || naar === undefined ? w : `${van}→${naar}`;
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
