import { useEffect, useRef, useState } from "react";
import { standVan, type Koers, type Standen } from "./aandelenstand";
import { vergelijkNaam, type Aandeel } from "./overzicht";
import { haal } from "./toegang";

/** Het bijwerken van één notering. `koers` ontbreekt zolang de server geen nieuwe stand gaf. */
type Taak = { id: number; code: string; /** Telt mee in de voortgang. */ opvraag: boolean; /** Bij het begin was er nog geen koers. */ zonder: boolean; klaar?: true; koers?: Koers | null; fout?: string };
type Ronde = { taken: Map<number, Taak>; rij: Taak[]; lopers: number; stop: AbortController };

/** Zoveel aandelen vragen tegelijk om hun koers. */
const TEGELIJK = 3;

async function werkBij({ id, code }: Taak, stop: AbortSignal): Promise<Pick<Taak, "koers" | "fout">> {
  try {
    const antwoord = await haal(`/api/v1/aandelen/${id}/koers?${new URLSearchParams({ code })}`,
      { method: "POST", signal: AbortSignal.any([stop, AbortSignal.timeout(60000)]) });
    if (antwoord.ok) {
      const { koers, fout } = await antwoord.json();
      return { koers, fout: fout ?? undefined };
    }
    const detail = await antwoord.json().then(data => data.detail, () => undefined);
    return { fout: typeof detail === "string" ? detail : "De server gaf een fout." };
  } catch {
    return { fout: "Geen verbinding met AIMM." };
  }
}

/** De opgeslagen standen, met per aandeel de koers die na het openen van Mijn aandelen of na een andere notering is bijgewerkt.
    De server beslist per notering of een opvraag nodig is; de browser vraagt elke notering één keer. */
export function useKoersen(lijst: Aandeel[] | undefined, opgeslagen: Standen | undefined, open: boolean): Standen | undefined {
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
    if (!deze || !lijst || !opgeslagen) return;
    const nieuw = lijst.toSorted((a, b) => vergelijkNaam(a.naam, b.naam)).flatMap((a): Taak[] => {
      const stand = standVan(opgeslagen, a);
      return stand && deze.taken.get(a.id)?.code !== a.code ? [{ id: a.id, code: a.code, opvraag: stand.koersopvraag, zonder: stand.koers?.waarde == null }] : [];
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
        Object.assign(taak, uitkomst, { klaar: true });
        toon(new Map(taken));
      }
      deze!.lopers--;
    }
    for (let n = Math.min(TEGELIJK - deze.lopers, nieuw.length); n > 0; n--) {
      deze.lopers++;
      loop(deze);
    }
  }, [lijst, opgeslagen]);

  return opgeslagen && Object.fromEntries(Object.entries(opgeslagen).map(([id, stand]) => {
    const taak = taken.get(Number(id));
    if (taak?.code !== stand.code) return [id, { ...stand, bijwerken: stand.koersopvraag ? "bezig" : undefined }];
    return [id, { ...stand, koersfout: taak.fout, eersteKoers: taak.zonder, bijwerken: !taak.opvraag ? undefined : taak.klaar ? "klaar" : "bezig",
      ...taak.koers !== undefined && { koers: taak.koers, fouten: stand.fouten.filter(veld => veld !== "koers") } }];
  }));
}
