import { createContext, useContext, type ReactNode } from "react";
import { useTekstvorm } from "../tekstvorm";
import styles from "./dialoog.module.css";

/** De analysekaarten die te bespreken zijn: het tabblad waar de kaart staat en haar naam in een gesprek. */
export const KAARTEN = {
  // De ingang naar een gesprek over meer kaarten. Hoort zij bij de vraag, dan geeft Duiding een eindoordeel (backend/aimm/dialoog.py).
  kwaliteit: ["verdienkracht", "Kwaliteitsoordeel"],
  kerncijfers: ["verdienkracht", "Kerncijfers"],
  groei: ["verdienkracht", "Groei van omzet tot winst"],
  winstbrug: ["verdienkracht", "Van bedrijfsresultaat naar groepswinst"],
  aandeelhouder: ["verdienkracht", "Aandelen en winst per aandeel"],
  marge: ["verdienkracht", "Jaarcijfers en marge"],
  klant: ["verdienkracht", "Klant en concurrentie"],
  rendement: ["verdienkracht", "Rendement op kapitaal"],
  kas: ["verdienkracht", "Winst en kas"],
  kasbrug: ["verdienkracht", "Brug van winst naar kas"],
  herinvestering: ["verdienkracht", "Herinvestering"],
  weerbaarheid: ["verdienkracht", "Weerbaarheid"],
  koers: ["prijs", "Koers en jaarwinst"],
  prijsmaatstaven: ["prijs", "Prijsmaatstaven"],
  uitkering: ["prijs", "Uitkering en kas"],
  vereistegroei: ["prijs", "Vereiste groei"],
  winstover: ["prijs", "Winst over voor de groei"],
  prijshistorie: ["prijs", "Prijs door de jaren"],
} as const satisfies Record<string, readonly [tabblad: "verdienkracht" | "prijs", naam: string]>;
export type Kaart = keyof typeof KAARTEN;
/** Een kaart zoals zij op het scherm stond. `keuze` is de eigen periode van de koersgrafiek; de naam vermeldt haar. */
export type Gekozen = { id: Kaart; naam: string; keuze?: string | null };

/** Om de inhoud van een kaart op de pagina, zodat een gesprek haar cijfers daar kan aanwijzen. Verandert de opmaak niet. */
export const Kaartvak = ({ kaart, children }: { kaart: Kaart; children: ReactNode }) =>
  useTekstvorm() ? children : <div data-bewijs={kaart} style={{ display: "contents" }}>{children}</div>;

/** Dezelfde kaart met dezelfde grafiekperiode. */
export const gelijk = (a: Gekozen, b: Gekozen) => a.id === b.id && (a.keuze ?? undefined) === (b.keuze ?? undefined);

/** Alleen op de pagina van een aandeel is een kaart te bespreken, niet in het cijferpakket of bij vastgelegde cijfers.
    `inGesprek`: de kaarten op dit scherm die precies zo bij de volgende vraag horen. `beoordeel` zet het kwaliteitsoordeel op deze kaarten klaar. */
const Bespreking = createContext<{ inGesprek: Gekozen[]; bespreek: (kaarten: Gekozen[], weg: boolean) => void; beoordeel: (kaarten: Kaart[], loopt: boolean) => void } | undefined>(undefined);
export const Besprekingsbron = Bespreking.Provider;

export function Bespreek({ kaart, keuze, toevoeging }: { kaart: Kaart; keuze?: string; toevoeging?: string }) {
  const bespreking = useContext(Bespreking);
  if (!bespreking) return null;
  const deze = { id: kaart, naam: [KAARTEN[kaart][1], toevoeging].filter(Boolean).join(", "), keuze };
  const gekozen = bespreking.inGesprek.some(k => gelijk(k, deze));
  return <button type="button" className={`${styles.bespreek}${gekozen ? ` ${styles.gekozen}` : ""}`} data-kaart={kaart}
    aria-label={gekozen ? `✓ In gesprek: ${deze.naam}. Haal uit het gesprek` : `Bespreek deze kaart: ${KAARTEN[kaart][1]}`}
    onClick={() => bespreking.bespreek([deze], gekozen)}>{gekozen ? "✓ In gesprek" : "Bespreek deze kaart"}</button>;
}

/** De ingang naar een gesprek onder de tegels. `kaarten` geeft de kaarten die iets tonen; daaruit gaan de kaarten mee die het oordeel dragen.
    `tegels`: de kaarten waaruit de tegels erboven komen. */
export function Kwaliteitsoordeel({ kaarten, tegels }: { kaarten: () => Kaart[]; tegels: Kaart[] }) {
  const bespreking = useContext(Bespreking);
  if (!bespreking) return null;
  const loopt = bespreking.inGesprek.some(k => k.id === "kwaliteit");
  const vanTegels = tegels.map((id): Gekozen => ({ id, naam: KAARTEN[id][1] }));
  const besproken = vanTegels.every(k => bespreking.inGesprek.some(g => gelijk(g, k)));
  return <div className={`card ${styles.oordeelrij}`} id="kwaliteit">
    <div><h2>Kwaliteitsoordeel</h2>
      <p className="muted">Hoe sterk is deze onderneming en wat zou dat oordeel veranderen? Je ziet eerst wat er meegaat.</p></div>
    <div>
      {tegels.length > 0 && <button type="button" className={besproken ? styles.gekozen : undefined} data-kaart="kerncijfers"
        aria-label={besproken ? "✓ In gesprek: de kerncijfers. Haal uit het gesprek" : undefined}
        onClick={() => bespreking.bespreek(vanTegels, besproken)}>{besproken ? "✓ In gesprek" : "Bespreek de kerncijfers"}</button>}
      <button type="button" className={loopt ? styles.gekozen : undefined} data-kaart="kwaliteit"
        aria-label={loopt ? "✓ In gesprek: Kwaliteitsoordeel. Ga naar het gesprek" : undefined}
        onClick={() => bespreking.beoordeel(["kwaliteit", ...kaarten().filter(k => OORDEELKAARTEN.has(k))], loopt)}>
        {loopt ? "✓ In gesprek" : "Vraag een kwaliteitsoordeel"}</button>
    </div>
  </div>;
}
const OORDEELKAARTEN = new Set<Kaart>(["groei", "aandeelhouder", "marge", "klant", "rendement", "kas", "herinvestering", "weerbaarheid"]);

/** Zet de kaart in beeld zodra zij er staat, ook als haar tabblad nog laadt. */
export function toonKaart(kaart: Kaart) {
  let pogingen = 0;
  const zoek = () => {
    const knop = document.querySelector<HTMLElement>(`[data-kaart="${kaart}"]`);
    if (!knop) return ++pogingen < 100 ? void setTimeout(zoek, 100) : undefined;
    // De knop van de tegels staat eronder, niet erin.
    (document.getElementById(kaart) ?? knop.closest(".card") ?? knop).scrollIntoView({ block: "start" });
    knop.focus({ preventScroll: true });
  };
  setTimeout(zoek);
}
