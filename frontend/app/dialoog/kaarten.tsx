import { createContext, useContext } from "react";
import styles from "./dialoog.module.css";

/** De analysekaarten die te bespreken zijn: het tabblad waar de kaart staat en haar naam in een gesprek. */
export const KAARTEN = {
  kerncijfers: ["verdienkracht", "Kerncijfers"],
  groei: ["verdienkracht", "Groei van omzet tot winst"],
  aandeelhouder: ["verdienkracht", "Aandelen en winst per aandeel"],
  marge: ["verdienkracht", "Jaarcijfers en marge"],
  rendement: ["verdienkracht", "Rendement op kapitaal"],
  kas: ["verdienkracht", "Winst en kas"],
  kasbrug: ["verdienkracht", "Brug van winst naar kas"],
  herinvestering: ["verdienkracht", "Herinvestering"],
  koers: ["prijs", "Koersverloop"],
  prijsmaatstaven: ["prijs", "Prijsmaatstaven"],
  uitkering: ["prijs", "Uitkering en kas"],
  prijshistorie: ["prijs", "Prijs door de jaren"],
} as const satisfies Record<string, readonly [tabblad: "verdienkracht" | "prijs", naam: string]>;
export type Kaart = keyof typeof KAARTEN;
/** Een kaart zoals zij op het scherm stond. `keuze` is de eigen periode van de koersgrafiek; de naam vermeldt haar. */
export type Gekozen = { id: Kaart; naam: string; keuze?: string | null };

/** Alleen op de pagina van een aandeel is een kaart te bespreken, niet in het cijferpakket of bij vastgelegde cijfers. */
const Bespreking = createContext<((kaart: Gekozen) => void) | undefined>(undefined);
export const Besprekingsbron = Bespreking.Provider;

export function Bespreek({ kaart, keuze, toevoeging }: { kaart: Kaart; keuze?: string; toevoeging?: string }) {
  const bespreek = useContext(Bespreking);
  return bespreek && <button type="button" className={styles.bespreek} data-kaart={kaart}
    aria-label={`Bespreek deze kaart: ${KAARTEN[kaart][1]}`} onClick={() => bespreek({ id: kaart, naam: [KAARTEN[kaart][1], toevoeging].filter(Boolean).join(", "), keuze })}>Bespreek deze kaart</button>;
}

/** Zet de kaart in beeld zodra zij er staat, ook als haar tabblad nog laadt. */
export function toonKaart(kaart: Kaart) {
  let pogingen = 0;
  const zoek = () => {
    const knop = document.querySelector<HTMLElement>(`[data-kaart="${kaart}"]`);
    if (!knop) return ++pogingen < 100 ? void setTimeout(zoek, 100) : undefined;
    (knop.closest(".card") ?? knop).scrollIntoView({ block: "start" });
    knop.focus({ preventScroll: true });
  };
  setTimeout(zoek);
}
