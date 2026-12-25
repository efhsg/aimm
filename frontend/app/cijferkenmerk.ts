/** Waaraan een getoond cijfer te herkennen is, zodat een gesprek ernaar kan verwijzen. De kaart die het cijfer toont, wijst het aan;
    `leesCijfers` (dialoog/cijfers.tsx) leest waarde, eenheid, status en herkomst uit dezelfde weergave. */
export const cijfer = (begrip: string, jaar: number | string = "", bij: {
  /** De waarde met haar status, als de tekst van het element zelf daar niet voor volstaat. */ tekst?: string;
  /** Hoe het bedrag is vastgesteld, als dat niet bij het bedrag staat. */ status?: string | false;
  /** Wat het cijfer begrenst en alleen elders op de kaart staat. */ voorbehoud?: string | false;
} = {}) => ({ "data-cijfer": begrip, "data-jaar": String(jaar), "data-tekst": bij.tekst, "data-status": bij.status || undefined,
  "data-voorbehoud": bij.voorbehoud || undefined });
/** Technisch bewijs: het staat bij de herkomst op het scherm, niet in de korte toelichting bij een cijfer. */
export const BEWIJS = { "data-bewijspost": "" };
