import type { Uitkomst } from "./verdienkracht/model";
import { ophaaldatum } from "./verdienkracht/notatie";
import { Melding } from "./melding";

type Verslag = NonNullable<Uitkomst["analyse"]["jaarverslag"]>;

/** Een uitgesloten verslag over het verwachte boekjaar staat met de reden op Verdienkracht. */
export function Uitgesloten({ verslag, pagina = "" }: { verslag: Verslag; pagina?: string }) {
  return verslag.uitgesloten ? <> Een verslag over {verslag.boekjaar} staat al onder{" "}
    <a href={`${pagina}#uitgesloten-${verslag.boekjaar}`}>Niet in de vergelijking</a>, met de reden.</> : null;
}

/** De kop van de waarschuwing als de jaarcijfers achterlopen. */
export function achterstand(verslag?: Verslag | null) {
  return verslag?.stand === "nieuw" ? "Waarschijnlijk is er een nieuw jaarverslag."
    : verslag?.stand === "ontbreekt" ? `${verslag.boekjaar} ontbreekt in de jaarcijfers.` : undefined;
}

/** Dezelfde waarschuwing op elk tabblad. `pagina` is het adres van Verdienkracht als zij elders staat. */
export function Verslagmelding({ analyse, verslag, pagina }: {
  analyse: Uitkomst["analyse"]; verslag?: Verslag | null; pagina?: string;
}) {
  const kop = achterstand(verslag);
  if (!verslag || !kop) return null;
  return <Melding soort="info" kop={kop}>
    {verslag.stand === "nieuw"
      ? <>Kies ‘Opnieuw ophalen’{pagina && <> op <a href={pagina}>Verdienkracht</a></>} voor de cijfers over {verslag.boekjaar}.</>
      : <>De op {ophaaldatum(analyse.opgehaald_op)} opgehaalde cijfers lopen tot en met {verslag.laatste}.</>}
    <Uitgesloten verslag={verslag} pagina={pagina}/>
  </Melding>;
}
