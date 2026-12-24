"use client";

import { createContext, useContext } from "react";

export type Rol = { naam: string; focus: string[]; tekst: string };
/** De inhoud van de map duiding, gekeurd bij de build. */
export type Duiding = { rollen: Rol[]; sjabloon: string; openingsvraag: string };
type Velden = Record<"bedrijf" | "rol" | "cijferpakket" | "vraag", string>;

const Bron = createContext<Duiding | undefined>(undefined);
export const Duidingsbron = Bron.Provider;
export const useDuiding = () => useContext(Bron)!;

/** De opdracht als platte tekst. Alles wordt in één keer ingevuld: een veld of scheiding in een ingevulde tekst blijft gewone tekst. */
export function stelSamen({ sjabloon, openingsvraag }: Duiding, velden: Velden) {
  const waarden = velden.vraag.trim() ? velden : { ...velden, vraag: openingsvraag };
  return sjabloon.replace(/\{\{(\w+)\}\}/g, (_, veld: string) => waarden[veld as keyof Velden]);
}
