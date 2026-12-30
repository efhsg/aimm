import { useEffect, useState } from "react";
import { haal } from "../toegang";
import { update } from "../versie";
import type { Uitkomst } from "./model";

export type Jaarcijfers = ReturnType<typeof useJaarcijfers>;
/** Wat de meldingen en het cijferpakket nodig hebben, ook bij vastgelegde cijfers. */
export type Cijferstand = Pick<Jaarcijfers, "volledig" | "status" | "bezig" | "fout" | "opmerking">;

/** De opgeslagen jaarcijfers van één notering en de stand van haar ophaalbeurt. Hoort bij de pagina van het
    aandeel, niet bij een tabblad: zo loopt een ophaalbeurt door en blijft de vergelijking bij het wisselen.
    Met `alleenLezen` haalt en rekent ook het openen niets. Zonder `bron` vraagt openen ontbrekende cijfers niet op; dat
    gebeurt alsnog bij het eerste tabblad dat daarom vraagt. */
export function useJaarcijfers({ id, code }: { id: number; code: string }, { alleenLezen = false, bron = true } = {}) {
  const [volledig, toon] = useState<Uitkomst["analyse"]>();
  const [versie, zetVersie] = useState<string | null>(null);
  const [kenmerk, zetKenmerk] = useState<string | null>(null);
  const [vorigeAnalyse, onthoud] = useState<Uitkomst["analyse"]>();
  /** De laatste handeling. `klik` vraagt de bron, `lees` toont alleen wat is opgeslagen; zonder een van beide opent de pagina. */
  const [handeling, begint] = useState<{ klik?: string; lees?: boolean }>({ lees: alleenLezen });
  const { klik, lees } = handeling;
  const [mag, sta] = useState(bron);
  useEffect(() => { if (bron) sta(true); }, [bron]);
  const [status, zetStatus] = useState("controleren");
  const [fout, meld] = useState("");
  const [opmerking, noteer] = useState("");
  const [verslagbericht, bericht] = useState<string>();
  const [begin, start] = useState<number>();
  // Een nieuwe versie van AIMM onderbrak de klik op Opnieuw ophalen; het adres wisselt daarna met het tabblad.
  const [onderbroken] = useState(() => update?.actie === "verversen" && update.url === location.href);

  useEffect(() => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    const url = `/api/v1/aandelen/${id}/verdienkracht`;
    // Wat de belegger vóór deze ophaalbeurt zag; zonder ophaalbeurt valt er niets te vergelijken.
    let vorige = klik ? volledig : undefined;
    let gestart = false;
    let stap = klik ? "verversen" : "openen";
    let query = new URLSearchParams({ code, ...!mag && { bron: "false" } });
    if (klik) {
      query.set("ververs", "true");
      query.set("klik", klik);
    }

    async function open() {
      try {
        const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
        const antwoord = stap === "status"
          ? await haal(`${url}/status?${query}`, { signal })
          : await haal(`${url}?${query}`, { method: lees ? "GET" : "POST", signal },
              stap === "verversen" ? "verversen" : undefined);
        if (antwoord.status >= 500 || antwoord.status === 408 || antwoord.status === 429) throw new Error();
        const data = await antwoord.json();
        if (controller.signal.aborted) return;
        if (!antwoord.ok) {
          zetStatus("mislukt");
          meld(typeof data.detail === "string" ? data.detail : "Probeer het opnieuw.");
          return;
        }
        if (stap === "verversen") query = new URLSearchParams({ code });
        if (stap === "openen") {
          toon(data.analyse);
          zetVersie(data.versie ?? null);
          zetKenmerk(data.kenmerk ?? null);
          if (data.status === "gereed") onthoud(vorige);
          else vorige ??= data.analyse ?? undefined;
        } else if (data.status !== "bezig") {
          // Ook na een mislukte opvraag: de getoonde stand hoort bij de cijfers en de datum van nu.
          stap = "openen";
          open();
          return;
        }
        zetStatus(data.status);
        // Eenmaal per ophaalbeurt, anders verspringt de teller bij elke statuscontrole.
        if (data.status === "bezig" && data.seconden != null && !gestart) {
          gestart = true;
          start(Date.now() - data.seconden * 1000);
        }
        meld(data.fout ?? "");
        noteer(data.opmerking ?? "");
        // Alleen bij het resultaat van een ophaalbeurt die op deze pagina afliep, net als `vorigeAnalyse`.
        bericht(vorige && data.verslagbericht ? data.verslagbericht : undefined);
        if (data.status !== "bezig") return;
        stap = "status";
      } catch {
        if (controller.signal.aborted) return;
        zetStatus("onbekend");
      }
      timer = setTimeout(open, 2000);
    }
    open();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [id, code, handeling, mag]);

  function ververs() {
    meld("");
    noteer("");
    onthoud(undefined);
    bericht(undefined);
    start(undefined);
    zetStatus("bezig");
    begint({ klik: crypto.randomUUID() });
  }

  return { volledig, vorigeAnalyse, status,
    /** Het kenmerk waaraan de server deze cijfers herkent. */
    versie,
    /** Waaraan de server herkent welke prijs bij deze jaarcijfers past. */
    kenmerk,
    /** Toon wat nu is opgeslagen, zonder bronopvraag of berekening. */
    herlees: () => begint({ lees: true }),
    /** Er loopt een ophaalbeurt; wat er staat, hoort nog bij `volledig`. */
    bezig: status === "bezig" || status === "onbekend", fout,
    /** Of de laatste ophaalbeurt een nieuw of gewijzigd jaarverslag vond, of waarom dat niet vaststaat. */
    verslagbericht,
    /** Een gebrek aan een bronbestand dat de getoonde jaarcijfers niet raakt. */
    opmerking, begin, ververs, onderbroken: onderbroken && !klik };
}
