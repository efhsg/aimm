import { Fragment, type ReactNode } from "react";
import type { Cijferstand } from "./verdienkracht/jaarcijfers";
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

/** Wanneer het volgende jaarverslag wordt verwacht zolang de jaarcijfers actueel zijn; volgt op de ophaaldatum. */
export function Verslagverwachting({ verslag }: { verslag?: Verslag | null }) {
  return verslag?.stand === "actueel" && <> · jaarverslag over {verslag.boekjaar} verwacht uiterlijk
    eind {verslag.uiterlijk}{verslag.uitgesloten && "."}<Uitgesloten verslag={verslag}/></>;
}

/** Elke regel van de server op een eigen regel, ook in het cijferpakket. */
const Regels = ({ tekst }: { tekst: string }) => tekst.split("\n").map((regel, i) => <Fragment key={i}>{i > 0 && <br/>}{regel}</Fragment>);

/** Dezelfde melding op elk tabblad als het ophalen of vernieuwen van de jaarcijfers mislukte, of een opmerking over een
    bronbestand dat de getoonde jaarcijfers niet raakt. `getroffen`: wat op dit
    tabblad op de getoonde cijfers rust. */
export function Ophaalmelding({ cijfers: { fout, opmerking, volledig }, getroffen, knop }: {
  cijfers: Cijferstand; getroffen: string; knop?: ReactNode;
}) {
  const laatste = volledig?.jaren.at(-1)?.jaar;
  const deels = !!volledig?.onbereikbaar?.length;
  // Een nieuwe ophaalbeurt wist de fout van de vorige, niet wat aan de getoonde cijfers ontbreekt.
  const reden = fout || (deels && "Niet elk bestand was op te halen en te lezen. Alleen uitkomsten die daarop rusten, blijven open.");
  if (!reden) return opmerking ? <Melding soort="info" kop="Niet elk bronbestand is beschikbaar."><Regels tekst={opmerking}/></Melding> : null;
  return <Melding soort="fout" kop={!laatste ? "Jaarcijfers laden mislukt." : deels ? "Jaarcijfers deels opgehaald."
    : "Jaarcijfers vernieuwen mislukt."} knop={knop}>
    <Regels tekst={reden}/>{volledig && laatste && <>{reden.includes("\n") ? <br/> : " "}{deels ? "Je ziet" : `${getroffen} met`} de jaarcijfers tot en met {laatste}, opgehaald op{" "}
      {ophaaldatum(volledig.opgehaald_op, "short")}.{!deels && " Nieuwe verslagen volgen na een geslaagde verversing."}</>}
  </Melding>;
}

/** De kop van de waarschuwing als de jaarcijfers achterlopen. */
export function achterstand(verslag?: Verslag | null) {
  return verslag?.stand === "nieuw" ? "Waarschijnlijk is er een nieuw jaarverslag."
    : verslag?.stand === "ontbreekt" ? `${verslag.boekjaar} ontbreekt in de jaarcijfers.` : undefined;
}

/** Dezelfde waarschuwing op elk tabblad. Zij hoort bij de getoonde cijfers en blijft dus staan tijdens een ophaalbeurt.
    `pagina` is het adres van Verdienkracht als zij elders staat. */
export function Verslagmelding({ cijfers: { volledig, bezig }, pagina }: { cijfers: Cijferstand; pagina?: string }) {
  const verslag = volledig?.jaarverslag;
  const kop = achterstand(verslag);
  if (!verslag || !kop) return null;
  return <Melding soort="info" kop={kop}>
    {verslag.stand === "nieuw"
      ? !bezig && <AlleenScherm>Kies ‘Opnieuw ophalen’{pagina && <> op <a href={pagina}>Verdienkracht</a></>} voor de cijfers over {verslag.boekjaar}.</AlleenScherm>
      : <>De op {ophaaldatum(volledig!.opgehaald_op)} opgehaalde cijfers lopen tot en met {verslag.laatste}.</>}
    <Uitgesloten verslag={verslag} pagina={pagina}/>
  </Melding>;
}
