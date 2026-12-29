import { useEffect, useRef, useState } from "react";
import { haal } from "../toegang";
import { naarServer, nieuw, opNieuweBasis, vanServer, type Basis, type Grondslag, type Invoer, type Uitkomst } from "./model";

export type Bewaard = { id: number; bewaard_op: string; naam: string | null; soort: "rekenproef" | "eigen" | null; koers: string | null; koersdatum: string | null; koersvaluta: string | null; horizon: number | null;
  /** Wat van deze berekening niet te lezen is; dat gegeven is null. */ ontbreekt: string[] };
type Concept = {
  invoer: Invoer; grondslag: Grondslag; basis: Basis; uitkomst?: Uitkomst;
  /** De jaarcijfers waarop de grondslag volgens de server rust. */ kenmerk: string | null;
  /** De bewaarde berekening waar dit concept mee begon. */ van?: number;
  /** Hoeveelste nieuwe berekening: haar invoer begint weer open. */ ronde?: number;
  /** Er is iets ingevuld of gewijzigd dat nog niet is bewaard. */ gewijzigd: boolean;
};
export type Waarderingsstand = ReturnType<typeof useWaardering>;

/** De berekening van de belegger bij één notering. Hoort bij de pagina van het aandeel, zodat een ander tabblad haar niet wist.
    `prijs`: die bij de getoonde jaarcijfers past, met het kenmerk van die jaarcijfers; een nieuwe prijs geeft een nieuwe grondslag naast de
    berekening, niet erin. Tot die is gelezen, blijft de berekening staan en is zij `achter` als zij op andere jaarcijfers rust. */
export function useWaardering({ id, code }: { id: number; code: string }, prijs: { versie?: string | null; kenmerk: string | null } | undefined, actief: boolean) {
  const [gelezen, zetGelezen] = useState<{ kenmerk: string | null; reden?: string; vers?: { grondslag: Grondslag; basis: Basis; kenmerk: string | null } }>();
  const [bewaard, zetBewaard] = useState<Bewaard[]>([]);
  const [concept, zet] = useState<Concept>();
  const [fout, meld] = useState("");
  /** Waarom de grondslag van nu niet te lezen is. */
  const [laadfout, meldLaden] = useState("");
  const [poging, probeer] = useState(0);
  const [bezig, zetBezig] = useState<"bewaren" | "openen">();
  const heeft = useRef(false);
  heeft.current = !!concept?.gewijzigd || concept?.van !== undefined;
  const versie = prijs?.versie, kenmerk = prijs?.kenmerk;
  const { reden, vers: nu } = prijs && gelezen?.kenmerk === kenmerk ? gelezen! : {};
  const achter = !!prijs && !nu && !!concept && concept.kenmerk !== kenmerk;

  async function vraag(pad: string, init?: RequestInit) {
    const reactie = await haal(`/api/v1/aandelen/${id}/waardering${pad}?${new URLSearchParams({ code })}`, { signal: AbortSignal.timeout(30000), ...init });
    const data = await reactie.json();
    if (!reactie.ok) throw new Error(typeof data.detail === "string" ? data.detail : "De server kon deze berekening niet lezen.");
    return data;
  }
  const stuur = (c: Concept, invoer: unknown) => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ invoer, basis: c.grondslag }) });
  const uitleg = (f: unknown) => f instanceof Error && f.name === "Error" ? f.message : "Geen verbinding met AIMM.";

  async function open(nummer: number) {
    zetBezig("openen");
    try {
      const b = await vraag(`/${nummer}`);
      // Omzetten vóór het tonen: mislukt dat, dan blijven de lijst en wat er al stond in beeld.
      const invoer = vanServer(b.invoer), basis = JSON.parse(b.basis.tekst) as Basis;
      zet(c => ({ ronde: c?.ronde, invoer, uitkomst: b.uitkomst, grondslag: b.basis, basis, kenmerk: b.kenmerk, van: nummer, gewijzigd: false }));
      meld("");
    } catch (f) {
      meld(uitleg(f));
    }
    zetBezig(undefined);
  }

  useEffect(() => {
    if (!actief || !versie) return;
    meldLaden("");
    let weg = false;
    vraag("").then(async data => {
      if (weg) return;
      zetBewaard(data.bewaard);
      const vers = data.basis ? { grondslag: data.basis as Grondslag, basis: JSON.parse(data.basis.tekst) as Basis, kenmerk: data.kenmerk as string | null } : undefined;
      zetGelezen({ kenmerk: data.kenmerk, reden: data.reden ?? undefined, vers });
      if (data.kenmerk !== kenmerk) return meldLaden("De opgeslagen jaarcijfers zijn intussen vernieuwd. Open het aandeel opnieuw.");
      if (heeft.current) return;
      if (data.bewaard.length) await open(data.bewaard[0].id);
      else zet(vers && { ...vers, invoer: nieuw(vers.basis), gewijzigd: false });
    }).catch(f => { if (!weg) meldLaden(uitleg(f)); });
    return () => { weg = true; };
  }, [id, code, versie, kenmerk, actief, poging]);

  // Elke wijziging rekent vanzelf door. Een heropende berekening houdt haar bewaarde uitkomst tot er iets wijzigt.
  const { fouten, invoer } = concept ? naarServer(concept.invoer) : { fouten: [], invoer: undefined };
  const nodig = concept && !concept.uitkomst && invoer ? JSON.stringify(invoer) : undefined;
  useEffect(() => {
    if (!concept || !nodig) return;
    const controller = new AbortController();
    const klok = setTimeout(() => {
      vraag("/reken", { ...stuur(concept, invoer), signal: controller.signal }).then(uitkomst => {
        if (controller.signal.aborted) return;
        zet(c => c && { ...c, uitkomst });
        meld("");
      }).catch(f => { if (!controller.signal.aborted) meld(uitleg(f)); });
    }, 300);
    return () => { clearTimeout(klok); controller.abort(); };
  }, [nodig, concept?.grondslag]);

  useEffect(() => {
    if (!concept?.gewijzigd) return;
    const waarschuw = (e: BeforeUnloadEvent) => e.preventDefault();
    addEventListener("beforeunload", waarschuw);
    return () => removeEventListener("beforeunload", waarschuw);
  }, [concept?.gewijzigd]);

  // De laatste uitkomst op dezelfde grondslag blijft in beeld terwijl de nieuwe wordt berekend, met de melding dat zij nog niet bij de invoer past.
  const vorige = useRef<Concept>(undefined);
  if (concept?.uitkomst) vorige.current = concept;
  const eerder = concept && vorige.current?.grondslag.tekst === concept.grondslag.tekst ? vorige.current.uitkomst : undefined;

  return {
    nu, reden, bewaard, concept, achter, fout, laadfout, opnieuw: () => probeer(n => n + 1), bezig, onleesbaar: fouten, open,
    uitkomst: concept?.uitkomst ?? eerder, rekent: !!nodig, bijgewerkt: !!concept?.uitkomst,
    wijzig: (doe: (i: Invoer) => Invoer) => zet(c => c && { ...c, invoer: doe(c.invoer), uitkomst: undefined, gewijzigd: true }),
    begin: () => { if (nu) { vorige.current = undefined; zet(c => ({ ...nu, invoer: nieuw(nu.basis), ronde: (c?.ronde ?? 0) + 1, gewijzigd: false })); } },
    neemNieuweBasis: () => { if (nu) zet(c => c && { ...c, ...nu, invoer: opNieuweBasis(c.invoer, c.basis, nu.basis), uitkomst: undefined, gewijzigd: true }); },
    async bewaar() {
      if (!concept?.uitkomst || !invoer) return;
      zetBezig("bewaren");
      try {
        const data = await vraag("", stuur(concept, invoer));
        zetBewaard(data.bewaard);
        // Wat intussen is getypt, blijft als nog niet bewaarde wijziging staan.
        zet(c => c && (c.invoer === concept.invoer && c.grondslag === concept.grondslag ? { ...c, uitkomst: data.uitkomst, van: data.id, gewijzigd: false } : { ...c, van: data.id }));
        meld("");
      } catch (f) {
        meld(`${uitleg(f)} De berekening is niet bewaard.`);
      }
      zetBezig(undefined);
    },
  };
}
