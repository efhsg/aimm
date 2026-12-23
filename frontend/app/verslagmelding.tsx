import type { ReactNode } from "react";
import type { Jaarcijfers } from "./verdienkracht/jaarcijfers";
import type { Uitkomst } from "./verdienkracht/model";
import { ophaaldatum } from "./verdienkracht/notatie";
import { Melding } from "./melding";
import { AlleenScherm } from "./tekstvorm";

type Verslag = NonNullable<Uitkomst["analyse"]["jaarverslag"]>;

/** Een uitgesloten verslag over het verwachte boekjaar staat met de reden op Verdienkracht. */
export function Uitgesloten({ verslag, pagina = "" }: { verslag: Verslag; pagina?: string }) {
  return verslag.uitgesloten ? <> Een verslag over {verslag.boekjaar} staat al onder{" "}
    <a href={`${pagina}#uitgesloten-${verslag.boekjaar}`}>Niet in de vergelijking</a>, met de reden.</> : null;
}

/** Wanneer het volgende jaarverslag wordt verwacht zolang de jaarcijfers actueel zijn. */
export function Verslagverwachting({ verslag }: { verslag?: Verslag | null }) {
  return verslag?.stand === "actueel" && <div>Jaarverslag over {verslag.boekjaar} verwacht uiterlijk
    eind {verslag.uiterlijk}. Het kan eerder beschikbaar zijn.<Uitgesloten verslag={verslag}/></div>;
}

/** Dezelfde melding op elk tabblad als het ophalen of vernieuwen van de jaarcijfers mislukte. `getroffen`: wat op dit
    tabblad op de getoonde cijfers rust. */
export function Ophaalmelding({ cijfers: { fout, volledig }, getroffen, knop }: {
  cijfers: Jaarcijfers; getroffen: string; knop?: ReactNode;
}) {
  if (!fout) return null;
  const laatste = volledig?.jaren.at(-1)?.jaar;
  const deels = !!volledig?.onbereikbaar?.length;
  return <Melding soort="fout" kop={!laatste ? "Jaarcijfers ophalen mislukt." : deels ? "Jaarcijfers deels opgehaald."
    : "Jaarcijfers vernieuwen mislukt."} knop={knop}>
    {fout}{volledig && laatste && <> {deels ? "Je ziet" : `${getroffen} met`} de jaarcijfers tot en met {laatste}, opgehaald op{" "}
      {ophaaldatum(volledig.opgehaald_op, "short")}.{!deels && " Nieuwe verslagen volgen na een geslaagde verversing."}</>}
  </Melding>;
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
      ? <><AlleenScherm>Kies ‘Opnieuw ophalen’{pagina && <> op <a href={pagina}>Verdienkracht</a></>} voor de cijfers over {verslag.boekjaar}.</AlleenScherm></>
      : <>De op {ophaaldatum(analyse.opgehaald_op)} opgehaalde cijfers lopen tot en met {verslag.laatste}.</>}
    <Uitgesloten verslag={verslag} pagina={pagina}/>
  </Melding>;
}
