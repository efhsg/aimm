import type { NextApiRequest, NextApiResponse } from "next";
import { DOMParser, Node } from "linkedom";
import { leesAntwoord } from "../../app/dialoog/antwoord";
import { gesprekspakket } from "../../app/dialoog/cijfers";

// Rapportage maakt hier hetzelfde pakket als in de browser. Alleen de ontleding van HTML ontbreekt in Node.
Object.assign(globalThis, { DOMParser, Node });

export const config = { api: { bodyParser: { sizeLimit: "50mb" } } };

function lees(antwoord: string) {
  try {
    return leesAntwoord(antwoord).leestekst();
  } catch (fout) {
    console.error(fout);
    return null;
  }
}

/** Het cijferpakket en de cijfers daarin, bij de vastgelegde uitkomsten die de applicatie meegeeft. `gelezen`: per id de
    tekst van de opgeslagen `antwoorden` zoals het scherm die toont, om een citaat aan te toetsen; `null` als
    zo'n tekst niet te lezen is, want dat raakt alleen het citaat. Leest en bewaart niets. */
export default function handler({ method, body }: NextApiRequest, antwoord: NextApiResponse) {
  if (method !== "POST") return antwoord.status(405).end();
  try {
    const gelezen = Object.fromEntries(Object.entries<string>(body.antwoorden).map(([id, tekst]) => [id, lees(tekst)]));
    antwoord.json({ ...gesprekspakket(body.inhoud, body.periode), gelezen });
  } catch (fout) {
    console.error(fout);
    antwoord.status(422).end();
  }
}
