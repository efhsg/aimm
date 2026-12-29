import { useEffect, useRef, useState } from "react";
import { haal } from "../toegang";
import type { Jaarcijfers } from "../verdienkracht/jaarcijfers";
import type { Jaar } from "../verdienkracht/model";
import type { Bewaard } from "../waardering/gegevens";
import { uitVeld } from "../waardering/model";

export const KEUZES = { kopen: "Kopen", houden: "Houden", verkopen: "Verkopen", afwachten: "Afwachten" } as const;
export type Keuze = keyof typeof KEUZES;
export type Richting = "minstens" | "hoogstens";
export type Stand = "geen" | "binnen" | "buiten" | "open";
/** Eén boekjaar van een jaarcijfer: de waarde of waarom zij open is, en de bedragen eronder met hun herkomst van dat moment. */
export type Punt = {
  jaar: number; waarde?: string; reden?: string; stand: Exclude<Stand, "geen"> | null;
  /** Afgerond voor weergave, met genoeg decimalen om de kant van de grens te zien. */ getoond?: string;
  start?: string; datum?: string; beperkingen?: string[]; grondslag?: string | null; opgehaald_op?: string;
  posten?: { naam: string; bedrag: string | null; valuta: string | null; pad: string[]; bron: Jaar }[];
  /** Wat er stond vóór een herziening die de status veranderde. */ eerder?: Punt[];
};
export type Toets = {
  maat: string; naam: string; formule: string; richting: Richting | null; grens: string | null; stand: Stand; op_rij: number;
  uitgang: Punt[]; /** Het vertrekjaar volgens de jaarcijfers van nu, alleen als waarde, voorbehoud of grondslag is herzien. */ vertrek_nu: Punt | null; later: Punt[];
};
export type Getoetst = {
  toetsen: Toets[]; stand: Stand; vertrekjaar: number; laatste: number; grondslag: string | null; verslag: string; waarschuwing?: string | null;
  opgehaald_op: string; bijgewerkt_met: string; /** De jaarcijfers van nu bevatten minder dan waarop deze stand rust. */ achter: boolean;
};
export type Besluit = Getoetst & { id: number; bewaard_op: string; keuze: Keuze; reden: string; waardering: (Bewaard & { zone: string | null; /** Null als de zone niet te lezen is. */ wijkt_af: boolean | null }) | null };
type Gegevens = { versie: string | null; vertrekjaar: number | null; maten: { maat: string; naam: string }[]; berekeningen: Bewaard[]; besluiten: Besluit[] };

/** Wat de belegger moet weten vóór hij opnieuw vastlegt. Elk feit staat op zichzelf: het ene verdringt het andere niet. */
type Letop = { /** Uit de vergelijking met wat eerst op het scherm stond. */ besluit?: boolean; cijfers?: boolean;
  /** Waarom de server niets vastlegde. */ geweigerd?: string; /** Het vastleggen kreeg geen antwoord. */ onzeker?: string };
function meldingen({ besluit, cijfers, geweigerd, onzeker }: Letop) {
  const feiten = [besluit && "Er is intussen een nieuw besluit vastgelegd. Dat staat hierboven.",
    cijfers && "De jaarcijfers zijn intussen veranderd. Bekijk de nieuwe cijfers naast je grens."].filter((t): t is string => !!t);
  return [...feiten, ...geweigerd ? [feiten.length ? "Er is niets vastgelegd." : geweigerd] : [], ...onzeker ? [onzeker] : []];
}

type Toetskeuze = { maat: string; richting: "" | Richting; grens: string };
export type Concept = { keuze: "" | Keuze; reden: string; waardering: string; toetsen: Toetskeuze[] };
export const LEGE_TOETS: Toetskeuze = { maat: "", richting: "", grens: "" };
const LEEG: Concept = { keuze: "", reden: "", waardering: "", toetsen: [LEGE_TOETS] };
export type Beslissingsstand = ReturnType<typeof useBeslissing>;

/** De besluiten bij één notering en het besluit dat de belegger voorbereidt. Hoort bij de pagina van het aandeel, zodat een ander tabblad
    het concept niet wist. Leest opnieuw als de jaarcijfers zijn bijgewerkt en bij het openen van het tabblad. */
export function useBeslissing({ id, code }: { id: number; code: string }, { versie, status }: Jaarcijfers, actief: boolean) {
  const [gegevens, toon] = useState<Gegevens>();
  const [concept, zet] = useState<Concept>(LEEG);
  const [vooraf, zetVooraf] = useState<{ sleutel: string; uitkomst: Getoetst }>();
  const [fout, meld] = useState("");
  /** Alleen een geslaagd besluit of wissen haalt dit weg, nooit een hertoets. */
  const [letop, zetLetop] = useState<Letop>({});
  /** Wat het laatst op het scherm stond, en of de belegger daarbij al een besluit voorbereidde. */
  const getoond = useRef<Gegevens>(undefined);
  const voorbereid = useRef(false);
  const [laadfout, meldLaden] = useState("");
  const [bezig, zetBezig] = useState(false);
  const [poging, probeer] = useState(0);
  const gelezen = status !== "controleren";

  async function vraag(pad: string, init?: RequestInit) {
    const reactie = await haal(`/api/v1/aandelen/${id}/beslissing${pad}?${new URLSearchParams({ code })}`, { signal: AbortSignal.timeout(30000), ...init });
    const data = await reactie.json();
    if (!reactie.ok) throw Object.assign(new Error(typeof data.detail === "string" ? data.detail : "De server kon dit besluit niet lezen."), { veranderd: reactie.status === 409 });
    return data;
  }
  const stuur = (inhoud: unknown) => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(inhoud) });
  const uitleg = (f: unknown) => f instanceof Error && f.name === "Error" ? f.message : "Geen verbinding met AIMM.";

  useEffect(() => {
    if (!actief || !gelezen) return;
    let weg = false;
    vraag("").then((data: Gegevens) => {
      if (weg) return;
      const eerst = getoond.current;
      neem(data);
      meldLaden("");
      if (eerst && voorbereid.current) zetLetop(l => ({ ...l, cijfers: l.cijfers || data.versie !== eerst.versie, besluit: l.besluit || data.besluiten[0]?.id !== eerst.besluiten[0]?.id }));
    }).catch(f => { if (!weg) meldLaden(uitleg(f)); });
    return () => { weg = true; };
  }, [id, code, versie, gelezen, actief, poging]);

  // Alleen een gekozen jaarcijfer is te tonen; zonder grens staan de jaren er zonder oordeel.
  const gekozen = concept.toetsen.filter(t => t.maat);
  const toetsing = gegevens?.versie && gekozen.length
    ? { versie: gegevens.versie, toetsen: gekozen.map(t => ({ maat: t.maat, richting: t.richting || null, grens: uitVeld(t.grens) ?? null })) } : undefined;
  const sleutel = toetsing && JSON.stringify(toetsing);
  useEffect(() => {
    if (!sleutel) return;
    const controller = new AbortController();
    const klok = setTimeout(() => {
      vraag("/toets", { ...stuur(JSON.parse(sleutel)), signal: controller.signal }).then(uitkomst => {
        if (!controller.signal.aborted) {
          zetVooraf({ sleutel, uitkomst });
          meld("");
        }
      }).catch(f => {
        if (controller.signal.aborted) return;
        meld(uitleg(f));
        if ((f as { veranderd?: boolean }).veranderd) probeer(n => n + 1);
      });
    }, 300);
    return () => { clearTimeout(klok); controller.abort(); };
  }, [sleutel]);

  function neem(data: Gegevens) {
    getoond.current = data;
    toon(data);
  }
  function wis() {
    meld("");
    zetLetop({});
    zet(LEEG);
  }

  const begonnen = JSON.stringify(concept) !== JSON.stringify(LEEG);
  voorbereid.current = begonnen;
  useEffect(() => {
    if (!begonnen) return;
    const waarschuw = (e: BeforeUnloadEvent) => e.preventDefault();
    addEventListener("beforeunload", waarschuw);
    return () => removeEventListener("beforeunload", waarschuw);
  }, [begonnen]);

  const mist = [
    !concept.keuze && "kies wat je besluit", !concept.reden.trim() && "schrijf je reden op",
    ...concept.toetsen.flatMap((t, i) => {
      const welk = concept.toetsen.length > 1 ? `bij het ${i ? "tweede" : "eerste"} jaarcijfer ` : "";
      return !t.maat ? [`kies ${i ? "een tweede" : "een"} jaarcijfer`] : [!t.richting && `kies ${welk}minstens of hoogstens`, uitVeld(t.grens) == null && `vul ${welk}je grens in`];
    }),
  ].filter((t): t is string => !!t);

  return {
    gegevens, concept, fout, letop: meldingen(letop), laadfout, bezig, begonnen, mist,
    /** De laatste vijf boekjaren naast de grens; `actueel` als zij bij de invoer van nu horen. */
    vooraf: toetsing && vooraf?.uitkomst, actueel: !!sleutel && vooraf?.sleutel === sleutel,
    opnieuw: () => probeer(poging + 1),
    wijzig: (deel: Partial<Concept>) => { meld(""); zet(c => ({ ...c, ...deel })); },
    wis,
    async bewaar() {
      if (!toetsing || mist.length || bezig) return;
      zetBezig(true);
      try {
        neem(await vraag("", stuur({ ...toetsing, keuze: concept.keuze, reden: concept.reden, waardering: concept.waardering ? Number(concept.waardering) : null,
          vorige: gegevens!.besluiten[0]?.id ?? null })));
        wis();
      } catch (f) {
        const veranderd = (f as { veranderd?: boolean }).veranderd;
        // Het opnieuw laden hieronder stelt vast wat er is veranderd, ook als dat meer is dan de server noemt.
        zetLetop(l => veranderd ? { ...l, geweigerd: uitleg(f) } : { ...l, onzeker: `${uitleg(f)} Of je besluit is vastgelegd, zie je na opnieuw laden hieronder.` });
        if (veranderd) probeer(n => n + 1);
      }
      zetBezig(false);
    },
  };
}
