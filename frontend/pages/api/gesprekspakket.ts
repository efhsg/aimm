import type { NextApiRequest, NextApiResponse } from "next";
import { DOMParser, Node } from "linkedom";
import { gesprekspakket } from "../../app/dialoog/cijfers";

// Rapportage maakt hier hetzelfde pakket als in de browser. Alleen de ontleding van HTML ontbreekt in Node.
Object.assign(globalThis, { DOMParser, Node });

export const config = { api: { bodyParser: { sizeLimit: "50mb" } } };

/** Het cijferpakket en de cijfers daarin, bij de vastgelegde uitkomsten die de applicatie meegeeft. Leest en bewaart niets. */
export default function handler({ method, body }: NextApiRequest, antwoord: NextApiResponse) {
  if (method !== "POST") return antwoord.status(405).end();
  try {
    antwoord.json(gesprekspakket(body.inhoud, body.periode));
  } catch (fout) {
    console.error(fout);
    antwoord.status(422).end();
  }
}
