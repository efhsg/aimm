import { useMemo } from "react";
import { Melding } from "../melding";
import { Antwoord } from "./antwoord";
import type { Cijferverwijzing } from "./cijfers";
import { Bericht } from "./editor";
import type { Beurt as Gegevens } from "./gegevens";
import { loopt } from "./gegevens";
import { Verwijzingsbron } from "./verwijzingen";
import styles from "./dialoog.module.css";

const STAND = { wacht: "In de wachtrij", bezig: "Bezig", klaar: "", gestopt: "Gestopt", mislukt: "Mislukt", onderbroken: "Onderbroken" } as const;

/** Eén vraag met het antwoord dat erbij hoort. */
export function Beurt({ beurt: b, dienst, vorige, tegenvraag, open, kies, toonCijfers, toonBeurt, opnieuw, stop, verbonden }: {
  beurt: Gegevens; dienst: string; vorige?: Gegevens;
  /** De vraag van de specialist waarop dit bericht antwoordt. */ tegenvraag?: string;
  /** Of de tegenvraag van dit antwoord nog openstaat. */ open: boolean;
  kies: (optie: string) => void; toonCijfers: (kaart?: string, cijfer?: Cijferverwijzing) => void; toonBeurt: (beurt: string) => void;
  /** Alleen waar een nieuwe poging kan. */ opnieuw?: () => void;
  stop: () => void; verbonden: boolean;
}) {
  const actief = loopt(b.status);
  const bron = { toonCijfer: (cijfer: Cijferverwijzing) => toonCijfers(undefined, cijfer), toonBeurt, past: () => true };
  const kaarten = useMemo(() => b.kaarten.map(k => k.id), [b.kaarten]);
  const stand = b.stoppen && actief ? "Stopt…" : STAND[b.status];
  return <article className={styles.beurt} data-beurt={b.id} tabIndex={-1} aria-label={`Vraag ${b.nummer}`}>
    {vorige && (vorige.basis !== b.basis || vorige.periode !== b.periode) &&
      <p className={styles.overstap}>Vanaf hier geldt een andere basis: {b.periode} jaar{vorige.basis !== b.basis && ", met andere cijfers of waarschuwingen"}. Eerdere cijfers zijn historie.</p>}
    {b.poging_van ? <p className="muted">Nieuwe poging op dezelfde vraag</p> : <div className={styles.vraag}>
      <p className={styles.van}><strong>Jij</strong>{tegenvraag && <> · antwoord op “{tegenvraag}”</>}</p>
      <Verwijzingsbron value={bron}><Bericht inhoud={b.inhoud}/></Verwijzingsbron>
      {b.kaarten.length > 0 && <p className="muted">Kaarten: {b.kaarten.map(k => k.naam).join(", ")}</p>}
    </div>}
    <div>
      <p className={styles.van}><strong>{b.rol}</strong> · AI-rol via {dienst}{b.model && ` (${b.model})`}</p>
      {b.antwoord && <Antwoord tekst={b.antwoord} kaarten={kaarten} open={toonCijfers} citeerbaar={actief ? undefined : b.id}/>}
      <p className={styles.stand} role="status">{stand && <strong>{stand}</strong>}
        {actief && !verbonden ? " · Geen verbinding. We proberen het opnieuw." : b.status === "bezig" && !b.antwoord && !b.stoppen && " · De specialist leest de cijfers…"}
        {(b.status === "gestopt" || b.status === "onderbroken" || b.status === "mislukt") && b.antwoord && " · Dit antwoord is niet volledig."}</p>
      {b.fout && <Melding soort="fout" kop={b.status === "onderbroken" ? "Het antwoord werd onderbroken." : "Er kwam geen volledig antwoord."}>{b.fout}</Melding>}
      {b.tegenvraag && <div className={styles.tegenvraag}>
        <p><strong>{open ? "De specialist wacht op jou" : "Tegenvraag"}</strong><br/>{b.tegenvraag.vraag}</p>
        {open ? <>
          {b.tegenvraag.opties.length > 0 && <div className={styles.opties}>{b.tegenvraag.opties.map(o =>
            <button key={o} type="button" onClick={() => kies(o)}>{o}</button>)}</div>}
          <p className="muted">{b.tegenvraag.opties.length > 0 ? "Een keuze komt in je bericht. " : ""}Schrijf hieronder je antwoord en verstuur het zelf.</p>
        </> : b.tegenvraag.opties.length > 0 && <p className="muted">Mogelijke antwoorden: {b.tegenvraag.opties.join(" · ")}</p>}
      </div>}
      <div className={styles.acties}>
        {actief && <button type="button" disabled={b.stoppen} onClick={stop}>Stop</button>}
        {!actief && <button type="button" onClick={() => toonCijfers()}>Gebruikte cijfers</button>}
        {opnieuw && <button type="button" onClick={opnieuw}>Opnieuw proberen</button>}
        {b.antwoord && <small className="muted">Een AI-antwoord kan fouten bevatten.{!actief && " Controleer het via Gebruikte cijfers."}</small>}
      </div>
    </div>
  </article>;
}
