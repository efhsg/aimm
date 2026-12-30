import { useCallback, useEffect, useRef, useState } from "react";
import type { JSONContent } from "@tiptap/react";
import type { Basisinhoud } from "../cijferpakket";
import { haal } from "../toegang";
import { vasteGegevens, type Cijfer, type Gegeven } from "./cijfers";
import type { Gekozen } from "./kaarten";
import type { Raadpleging } from "./raadpleging";
import type { Aangehaald } from "./verslagtekst";

type Versie = { verdienkracht: string | null; prijs: string | null };
export type Basis = { kenmerk: string; versie: Versie; inhoud: Basisinhoud };
/** Wat de pagina nu toont. `klaar` zodra jaarcijfers en prijs zijn gelezen en de koers niet meer wordt bijgewerkt. */
export type Scherm = { klaar: boolean; versie: Versie; inhoud: Basisinhoud; periode: number };
export type Status = "wacht" | "bezig" | "klaar" | "gestopt" | "mislukt" | "onderbroken";
export type Beurt = {
  id: string; nummer: number; poging_van: string | null; antwoord_op: string | null; inhoud: JSONContent; rol: string;
  /** Mijn vraag zoals de specialist haar kreeg. */ vraag: string;
  kaarten: Gekozen[]; basis: number; /** Het kenmerk van de cijfers die AIMM bij deze beurt vastlegde. */ basiskenmerk: string; periode: number; status: Status; stoppen: boolean;
  /** Het model dat de dienst zelf meldde. */ model: string | null;
  /** Wat AIMM vroeg. Zonder denktijd is de beurt van vóór de keuze; zonder model is het standaardmodel gevraagd. */ gevraagd_model: string | null; gevraagde_denktijd: string | null;
  antwoord: string; lengte: number; tegenvraag: { vraag: string; opties: string[] } | null; fout: string | null; gemaakt_op: string; gewijzigd_op: string;
  /** Wat de specialist het laatst over haar onderzoek meldde. Geen deel van het antwoord. */ mededeling: string | null;
  /** Het einde is gemeld, maar verwijzingen, tegenvraag, fout en eindtijd zijn nog niet gelezen. */ onvolledigGelezen?: boolean;
  /** Begin en eind op de klok van dit apparaat, in milliseconden. Open als het moment niet vaststaat. */ begin?: number; eind?: number;
  /** Per link die de specialist kreeg en in dit antwoord gebruikt: het cijfer zoals het bij het versturen is vastgelegd. */
  verwijzingen: Record<string, Cijfer>;
  /** Hetzelfde voor de passages uit het jaarverslag. */ passages: Record<string, Aangehaald>;
  /** Leeg bij een beurt van vóór het raadplegen van bronnen en zolang zij niet is begonnen. */ raadpleging: Raadpleging | null;
  /** Wat de specialist voorstelt om verder te vragen, los van het antwoord. Zonder `rol` geldt mijn eigen keuze. */ vervolg: Vervolgvraag[] | null;
  /** Het deel van het geheugen van het gesprek dat de laatste stap van deze beurt gebruikte, als de dienst dat meldde. */ context: Context | null;
};
export type Vervolgvraag = { vraag: string; reden: string; rol: string | null };
export type Context = { gebruikt: number; ruimte: number; /** In hele procenten. */ deel: number };
export type Gesprek = { id: string; onderwerp: string; dienst: string; sessie_verloren: boolean; open_tegenvraag: string | null; /** De klok van de server bij dit antwoord. */ nu: string; beurten: Beurt[] };
export type Vermelding = { id: string; onderwerp: string; vraag: string; activiteit: string; status: Status; wacht_op_jou: boolean };
export type Meegestuurd = { basis: Basis | null; fout: string | null; modelinvoer: string; instructieversie: string };

export const loopt = (status?: Status) => status === "wacht" || status === "bezig";

export class Weigering extends Error {
  constructor(public status: number, reden: string) { super(reden); }
}

export async function vraag<T>(url: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const antwoord = await haal(url, { signal, ...(body !== undefined && {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }) });
  if (!antwoord.ok) {
    const detail = await antwoord.json().then(data => data?.detail, () => undefined);
    throw new Weigering(antwoord.status, typeof detail === "string" ? detail : `De server gaf een fout (${antwoord.status}).`);
  }
  // Valt de verbinding tijdens het antwoord weg, dan is dit een mislukte vraag en geen leeg antwoord.
  return antwoord.json();
}

export const reden = (fout: unknown) => fout instanceof Weigering ? fout.message : "Geen verbinding met AIMM.";

/** De vastgelegde uitkomst van een beurt met al haar cijfers. `fout` zegt waarom die niet te lezen is. */
export type Vast = { basis: Basis; gegevens: Map<string, Gegeven>; fout?: undefined } | { basis?: undefined; gegevens?: undefined; fout: string };

/** Beurten op dezelfde cijfers en periode delen één lezing; de inhoud van een basis verandert nooit. */
const gelezen = new Map<string, Promise<Vast>>();
async function leesVast(gesprek: string, beurt: string, periode: number): Promise<Vast> {
  const { basis, fout } = await vraag<Meegestuurd>(`/api/v1/gesprekken/${gesprek}/beurten/${beurt}`);
  if (!basis) return { fout: fout ?? "De vastgelegde cijfers zijn niet gevonden." };
  try {
    return { basis, gegevens: vasteGegevens(basis.inhoud, periode) };
  } catch {
    return { fout: "Deze versie van AIMM kan de vastgelegde vorm niet lezen." };
  }
}

/** De vastgelegde uitkomst achter een antwoord. */
export function useVast(gesprek: string, { id, basis, periode }: Beurt, nodig: boolean) {
  const [vast, zet] = useState<Vast>();
  const [fout, meld] = useState("");
  const [poging, opnieuw] = useState(0);
  useEffect(() => {
    if (!nodig) return;
    let weg = false;
    const sleutel = `${basis}:${periode}`;
    const lezing = gelezen.get(sleutel) ?? leesVast(gesprek, id, periode);
    gelezen.set(sleutel, lezing);
    lezing.then(nieuw => { if (!weg) { zet(nieuw); meld(""); } }, f => {
      gelezen.delete(sleutel);
      if (!weg) meld(reden(f));
    });
    return () => { weg = true; };
  }, [gesprek, id, basis, periode, nodig, poging]);
  return { vast, fout, opnieuw: () => opnieuw(n => n + 1) };
}

/** Begin en eind van een beurt op de klok van dit apparaat; die kan anders lopen dan die van de server. Wanneer een onderbroken beurt ophield,
    weet AIMM niet: zij merkt dat pas later. */
function tijden({ status, gemaakt_op, gewijzigd_op }: Beurt, nu: string) {
  const hier = (moment: string) => { const ms = Date.parse(moment) - Date.parse(nu) + Date.now(); return Number.isFinite(ms) ? ms : undefined; };
  return status === "onderbroken" ? {} : { begin: hier(gemaakt_op), eind: loopt(status) ? undefined : hier(gewijzigd_op) };
}

/** Eén gesprek met zijn lopende antwoord. `bestaat` is onwaar zolang er nog niets is verstuurd. */
export function useGesprek(id: string, bestaat: boolean) {
  const [gesprek, zet] = useState<Gesprek>();
  const [fout, meld] = useState("");
  const [verbonden, zetVerbonden] = useState(true);
  const [poging, opnieuw] = useState(0);
  const huidig = useRef(id);
  huidig.current = id;

  /** Neem de stand van de server over. Tekst die de voortgang al verder bracht en een gemeld einde blijven staan. */
  const neemOver = useCallback((nieuw: Gesprek) => {
    if (nieuw.id !== huidig.current) return;
    meld("");
    // Beurten komen er alleen bij. Een lezing met minder is van vóór wat hier al staat.
    zet(oud => oud?.id === nieuw.id && oud.beurten.length > nieuw.beurten.length ? oud : { ...nieuw, beurten: nieuw.beurten.map(gelezen => {
      const vorige = oud?.id === nieuw.id ? oud.beurten.find(v => v.id === gelezen.id) : undefined;
      if (vorige && !loopt(vorige.status) && loopt(gelezen.status)) return vorige;
      const { begin, eind } = tijden(gelezen, nieuw.nu), b = { ...gelezen, begin: begin && (vorige?.begin ?? begin), eind };
      return vorige && loopt(b.status) && vorige.lengte > b.lengte ? { ...b, antwoord: vorige.antwoord, lengte: vorige.lengte } : b;
    }) });
  }, []);
  /** De stand van de server; `null` als zij dit gesprek niet kent en niets als dat onbekend blijft. */
  const laad = useCallback(async () => {
    try {
      const nieuw = await vraag<Gesprek>(`/api/v1/gesprekken/${id}`);
      neemOver(nieuw);
      return nieuw;
    } catch (f) {
      if (f instanceof Weigering && f.status === 404) return null;
      if (id === huidig.current) meld(reden(f));
    }
  }, [id, neemOver]);

  useEffect(() => {
    if (!bestaat) return;
    laad();
    // Een ander venster kan intussen verder zijn gegaan.
    window.addEventListener("focus", laad);
    return () => window.removeEventListener("focus", laad);
  }, [bestaat, laad]);

  const actueel = gesprek?.id === id ? gesprek : undefined;
  const laatste = actueel?.beurten.at(-1);
  const actief = loopt(laatste?.status) ? laatste!.id : undefined;
  const lengte = useRef(0);
  lengte.current = laatste?.lengte ?? 0;

  useEffect(() => {
    if (!actief) return;
    let timer: ReturnType<typeof setTimeout>;
    // Na een verbroken verbinding vraagt de browser zelf verder vanaf de laatst ontvangen gebeurtenis.
    const bron = new EventSource(`/api/v1/gesprekken/${id}/beurten/${actief}/voortgang?vanaf=${lengte.current}`);
    const verwerk = (event: MessageEvent<string>) => {
      const { vanaf, tekst, status, mededeling, raadpleging } = JSON.parse(event.data) as Pick<Beurt, "status" | "mededeling" | "raadpleging"> & { vanaf: number; tekst: string };
      zetVerbonden(true);
      zet(g => g?.id !== id ? g : { ...g, beurten: g.beurten.map(b => {
        if (b.id !== actief) return b;
        // De server telt tekens zoals Python. Wat al binnen is, telt niet nogmaals.
        const nieuw = [...tekst].slice(b.lengte - vanaf);
        return { ...b, mededeling, raadpleging, status, onvolledigGelezen: event.type === "einde", antwoord: b.antwoord + nieuw.join(""), lengte: b.lengte + nieuw.length };
      }) });
    };
    bron.addEventListener("deel", verwerk);
    bron.addEventListener("einde", event => {
      bron.close();
      verwerk(event);
    });
    bron.onerror = () => {
      zetVerbonden(false);
      if (bron.readyState === EventSource.CLOSED) timer = setTimeout(() => { laad(); opnieuw(n => n + 1); }, 2000);
    };
    return () => {
      bron.close();
      clearTimeout(timer);
    };
  }, [id, actief, poging, laad]);

  // Het einde staat vast zodra de voortgang het meldt. De rest van de beurt lees ik na, tot dat lukt.
  const nalezen = !!laatste?.onvolledigGelezen;
  useEffect(() => {
    if (!nalezen) return;
    laad();
    const timer = setInterval(laad, 2000);
    return () => clearInterval(timer);
  }, [nalezen, laad]);

  return { gesprek: actueel, fout, verbonden, laad, neemOver };
}

/** Mijn vraag zoals zij naar AIMM gaat. `basis` is het kenmerk van de cijfers. */
export type Bericht = Pick<Beurt, "id" | "nummer" | "rol" | "inhoud" | "kaarten" | "periode"> & { basis: string; dienst: string; model: string | null; denktijd: string };
/** Een verzending waarvan nog niet vaststaat dat AIMM haar aannam of weigerde. `id` wordt de beurt en `op` is mijn klik. Zij bewaart het hele verzoek:
    mijn `bericht`, of met `van` de beurt die ik opnieuw probeer. Zo blijft na herladen hetzelfde verzoek over. */
export type Onderweg = { id: string; op: number; url: string } & ({ bericht: Bericht; van?: undefined } | { van: string; bericht?: undefined });

/** Wat ik nog niet heb verstuurd. Wat ontbreekt, volgt het laatste bericht. `basis` is het kenmerk van de cijfers die voor
    een nieuw gesprek of een overstap zijn vastgelegd; zij blijven gelden tot ik zelf overstap.
    `nagaan` geldt zodra dat gebeurt terwijl er al tekst staat: getallen daarin veranderen niet mee. */
export type Concept = { id: string; /** De dienst die ik koos. Bij een lopend gesprek met een andere dienst begint daarmee een nieuw gesprek. */ dienst?: string; nagaan?: boolean; inhoud?: JSONContent; rol?: string; kaarten?: Gekozen[]; periode?: number; basis?: string;
  /** Tot AIMM haar aanneemt of weigert, blijft de rest van dit concept zoals ik het verstuurde. */ onderweg?: Onderweg; /** Mijn laatste aangenomen verzending: daar begint haar klok, ook na herladen. */ begonnen?: Pick<Onderweg, "id" | "op"> };
type Stand = {
  open: boolean; lijst: boolean;
  /** Op een smal scherm even weg voor de cijfers. */ weg: boolean;
  gesprek: string;
  /** Er is nog niets verstuurd. */ nieuw: boolean;
  concepten: Record<string, Concept>;
};

/** De stand van het paneel per notering. Zij overleeft een ander tabblad, een ander aandeel en herladen in dit venster. */
export function usePaneel(notering: string) {
  const sleutel = `aimm-dialoog:${notering}`;
  const [stand, zet] = useState<Stand>(() => {
    try {
      const bewaard = sessionStorage.getItem(sleutel);
      if (bewaard) return JSON.parse(bewaard);
    } catch { /* zonder opslag begint het paneel leeg */ }
    return { open: false, lijst: true, weg: false, gesprek: "", nieuw: true, concepten: {} };
  });
  useEffect(() => {
    try {
      sessionStorage.setItem(sleutel, JSON.stringify(stand));
    } catch { /* de stand blijft dan alleen in deze pagina */ }
  }, [sleutel, stand]);

  const wijzig = useCallback((deel: Partial<Omit<Stand, "concepten">>) => zet(s => ({ ...s, ...deel })), []);
  const schrijf = useCallback((gesprek: string, deel: (concept: Concept) => Concept) =>
    zet(s => ({ ...s, concepten: { ...s.concepten, [gesprek]: deel(s.concepten[gesprek] ?? { id: crypto.randomUUID() }) } })), []);
  /** Een gesprek uit de lijst, of een nieuw met wat het meekrijgt. */
  const open = useCallback((gesprek: string, nieuw: boolean, begin: Partial<Concept> = {}) => {
    schrijf(gesprek, c => ({ ...c, ...begin }));
    wijzig({ open: true, lijst: false, weg: false, gesprek, nieuw });
  }, [schrijf, wijzig]);
  return { ...stand, wijzig, schrijf, ga: open };
}

/** Waarde die pas doorkomt als zij even niet verandert. */
export function useRust<T>(waarde: T, ms: number) {
  const [rustig, zet] = useState(waarde);
  useEffect(() => {
    const timer = setTimeout(() => zet(waarde), ms);
    return () => clearTimeout(timer);
  }, [waarde, ms]);
  return rustig;
}
