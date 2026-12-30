import { Tegel, type Tegelinhoud } from "./verdienkracht/kerncijfers";
import { groot, ongeveer, punt } from "./verdienkracht/notatie";
import type { Aandeeldeel, Maatstaf, Prijskaart } from "./prijstabel";
import styles from "./verdienkracht.module.css";

type Verhouding = { waarde?: string; grens?: string; reden?: string; niet_zinvol?: boolean };
/** Een bank of verzekeraar: de koers tegenover het eigen vermogen en de winst van de gewone aandeelhouders. */
export type Boekanalyse = Aandeeldeel & {
  boekwaarde: { boekjaar?: number;
    /** De levering mist de XBRL-bijlagen van het laatste 10-K; opnieuw ophalen vult ze aan. */ bijlagen_ontbreken?: boolean };
  koers_boekwaarde: Verhouding; rendement: Verhouding;
  kaart: Prijskaart<Record<"koers_boekwaarde" | "rendement" | "koers_winst", Maatstaf>>;
};

/** Een maatstaf zoals een tegel of de vergelijking haar toont. `getal` schrijft de waarde zonder eenheid. */
export const maatstaf = ({ periode, cijfer: c, vergelijking, regels }: Maatstaf, getal = (waarde: string) => punt(waarde)): Tegelinhoud => ({ periode, vergelijking, status: regels,
  getal: c?.waarde != null ? <strong>{c.grens && <small>{c.grens} </small>}{ongeveer(c)}{getal(c.waarde)}{c.eenheid}</strong>
    : <span className={styles.ontbreekt}>{c?.woorden ? groot(c.woorden) : "Ontbreekt"}</span> });

type Boektegel = { a: Boekanalyse; achterstand?: string; verdienkracht: string };

export function Boektegels(boek: Boektegel) {
  return <ul className={`${styles.kerncijfers} ${styles.boektegels}`} aria-label="Prijsmaatstaven">
    {boekmaatstaven(boek).map(([naam, inhoud]) => <Tegel key={naam} naam={naam} {...inhoud}/>)}
  </ul>;
}

/** Drie getallen die bij elkaar horen: wat ik voor de boekwaarde betaal, wat zij verdient en de koers tegenover de winst. */
export function boekmaatstaven({ a, achterstand, verdienkracht }: Boektegel): [naam: string, Tegelinhoud][] {
  const { koers_boekwaarde: kb, rendement, koers_winst: kw } = a.kaart.tegels;
  const link: [string, string] | undefined = a.boekwaarde.bijlagen_ontbreken ? [verdienkracht, "Opnieuw ophalen op Verdienkracht"] : undefined;
  return [[kb.naam, { ...maatstaf(kb), status: [...kb.regels, achterstand], link }], [rendement.naam, { ...maatstaf(rendement), link }], [kw.naam, maatstaf(kw)]];
}
