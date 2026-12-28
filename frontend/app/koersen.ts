import { useEffect, useRef, useState } from "react";
import { standVan, type Koers, type Koerswinst, type Standen } from "./aandelenstand";
import { vergelijkNaam, type Aandeel } from "./overzicht";
import { haal } from "./toegang";

/** Het bijwerken van één notering. `koers` ontbreekt zolang de server geen nieuwe stand gaf. */
type Taak = { id: number; code: string; /** Telt mee in de voortgang. */ opvraag: boolean; /** Bij het begin was er nog geen koers. */ zonder: boolean; /** Wanneer het antwoord er was, op de klok van `Gelezen`. */ klaar?: number;
  koers?: Koers | null; prijs?: Koerswinst | null; fout?: string };
/** De opgeslagen standen, wanneer zij zijn opgevraagd en bij welke lezing van de lijst. */
export type Gelezen = { standen: Standen; op: number; bij: number };
type Ronde = { taken: Map<number, Taak>; rij: Taak[]; lopers: number; stop: AbortController };

/** Zoveel aandelen vragen tegelijk om hun koers. */
const TEGELIJK = 3;

async function werkBij({ id, code }: Taak, stop: AbortSignal): Promise<Pick<Taak, "koers" | "prijs" | "fout">> {
  try {
    const antwoord = await haal(`/api/v1/aandelen/${id}/koers?${new URLSearchParams({ code })}`,
      { method: "POST", signal: AbortSignal.any([stop, AbortSignal.timeout(60000)]) });
    if (antwoord.ok) {
      const { koers, prijs, fout } = await antwoord.json();
      return { koers, prijs, fout: fout ?? undefined };
    }
    const detail = await antwoord.json().then(data => data.detail, () => undefined);
    return { fout: typeof detail === "string" ? detail : "De server gaf een fout." };
  } catch {
    return { fout: "Geen verbinding met AIMM." };
  }
}

/** De opgeslagen standen, met per aandeel de koers en koers / winst die na het openen van Mijn aandelen of na een andere notering zijn
    bijgewerkt, tot de standen opnieuw zijn gelezen. De server beslist per notering of een opvraag nodig is; de browser vraagt elke notering
    één keer, en nog eens als haar uitkomst daarna niet meer past, zoals bij nieuwe jaarcijfers. */
export function useKoersen(lijst: Aandeel[] | undefined, gelezen: Gelezen | undefined, open: boolean): Standen | undefined {
  const [taken, toon] = useState<Ronde["taken"]>(new Map());
  const ronde = useRef<Ronde>(undefined);

  useEffect(() => {
    if (!open) return;
    const deze: Ronde = ronde.current = { taken: new Map(), rij: [], lopers: 0, stop: new AbortController() };
    return () => {
      deze.stop.abort();
      ronde.current = undefined;
      toon(new Map());
    };
  }, [open]);

  useEffect(() => {
    const deze = ronde.current;
    if (!deze || !lijst || !gelezen) return;
    const nieuw = lijst.toSorted((a, b) => vergelijkNaam(a.naam, b.naam)).flatMap((a): Taak[] => {
      const stand = standVan(gelezen.standen, a), vorige = deze.taken.get(a.id);
      const past = vorige?.code === a.code && (!vorige.klaar || vorige.koers === undefined || vorige.klaar > gelezen.op
        || !stand || stand.prijs || stand.aanvullen || stand.fouten.includes("prijs"));
      return stand && !past ? [{ id: a.id, code: a.code, opvraag: stand.koersopvraag, zonder: stand.koers?.waarde == null }] : [];
    });
    if (!nieuw.length) return;
    // Een afgeronde telling telt niet mee in de volgende.
    if ([...deze.taken.values()].every(t => t.klaar)) deze.taken.forEach(t => { t.opvraag = false; });
    nieuw.forEach(t => deze.taken.set(t.id, t));
    deze.rij.push(...nieuw);
    toon(new Map(deze.taken));

    async function loop({ taken, rij, stop: { signal } }: Ronde) {
      for (let taak = rij.shift(); taak; taak = rij.shift()) {
        // Intussen kan een andere notering zijn gekozen.
        if (taken.get(taak.id) !== taak) continue;
        const uitkomst = await werkBij(taak, signal);
        if (signal.aborted) return;
        Object.assign(taak, uitkomst, { klaar: performance.now() });
        toon(new Map(taken));
      }
      deze!.lopers--;
    }
    for (let n = Math.min(TEGELIJK - deze.lopers, nieuw.length); n > 0; n--) {
      deze.lopers++;
      loop(deze);
    }
  }, [lijst, gelezen]);

  return gelezen && Object.fromEntries(Object.entries(gelezen.standen).map(([id, stand]) => {
    const taak = taken.get(Number(id));
    // Tot het antwoord er is, kan de uitkomst nog veranderen.
    if (taak?.code !== stand.code) return [id, { ...stand, aanvullen: true, bijwerken: stand.koersopvraag ? "bezig" : undefined }];
    return [id, { ...stand, koersfout: taak.fout, eersteKoers: taak.zonder, bijwerken: !taak.opvraag ? undefined : taak.klaar ? "klaar" : "bezig",
      ...!taak.klaar && { aanvullen: true },
      // Na het antwoord vult de server aan; pas een latere lezing weet of dat klaar is.
      ...taak.koers !== undefined && taak.klaar! > gelezen.op && { koers: taak.koers, prijs: taak.prijs ?? null, aanvullen: true,
        fouten: stand.fouten.filter(veld => veld !== "koers" && veld !== "prijs") } }];
  }));
}
