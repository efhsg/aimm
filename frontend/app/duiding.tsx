"use client";

import { createContext, useContext } from "react";

export type Rol = { naam: string; /** De vraag die deze rol beantwoordt. */ vraag: string; focus: string[]; tekst: string };
/** De inhoud van de map duiding, gekeurd bij de build. */
export type Duiding = { rollen: Rol[]; sjabloon: string; openingsvraag: string;
  /** De denktijd zolang ik er geen koos. */ denktijd: string;
  /** De openingsvraag bij een kaart: met al haar cijfers bekend, of met een cijfer dat openblijft. `oordeel` vraagt het kwaliteitsoordeel. */
  kaartvraag: { bekend: string; open: string; oordeel: string };
  /** Vraagteksten om in te voegen; daarna zijn zij gewone tekst van de belegger. */
  opdrachten: { naam: string; tekst: string }[] };
type Velden = Record<"bedrijf" | "rol" | "cijferpakket" | "vraag", string>;

const Bron = createContext<Duiding | undefined>(undefined);
export const Duidingsbron = Bron.Provider;
export const useDuiding = () => useContext(Bron)!;

/** De opdracht als platte tekst. Alles wordt in één keer ingevuld: een veld of scheiding in een ingevulde tekst blijft gewone tekst. */
export function stelSamen({ sjabloon, openingsvraag }: Duiding, velden: Velden) {
  const waarden = velden.vraag.trim() ? velden : { ...velden, vraag: openingsvraag };
  return vul(sjabloon, waarden);
}

/** De vraag bij een kaart: haar cijfers met hun status, vanuit de focus van de rol. */
export const stelKaartvraag = ({ kaartvraag }: Duiding, rol: Rol, { open, ...velden }: { kaart: string; cijfers: string; open: boolean }) =>
  vul(open ? kaartvraag.open : kaartvraag.bekend, { ...velden, focus: rol.focus.join(" · ") });

const vul = (tekst: string, waarden: Record<string, string>) => tekst.replace(/\{\{(\w+)\}\}/g, (_, veld: string) => waarden[veld]!);
