import { useCallback, useEffect, useState } from "react";
import { Melding } from "../melding";
import { ophaaldatum } from "../verdienkracht/notatie";
import { gelijkvormig } from "./keuzelijst";
import { loopt, reden, vraag, type Concept, type Vermelding } from "./gegevens";
import styles from "./dialoog.module.css";

const stand = (g: Vermelding) => loopt(g.status) ? "Bezig" : g.wacht_op_jou ? "Wacht op jou"
  : { onderbroken: "Onderbroken", mislukt: "Mislukt", gestopt: "Gestopt" }[g.status as string];

/** Hoe een gesprek heet zolang er nog niets is verstuurd; daarna geldt het opgeslagen onderwerp. */
export const conceptnaam = (c?: Concept) => c?.kaarten?.[0]?.naam ?? "Nieuw gesprek";

/** De gesprekken van deze notering, het laatst gebruikte eerst. Een ongestuurd begin staat er als concept bij. */
export function Lijst({ pad, concepten, huidig, kies, nieuw }: {
  pad: string; /** Het gesprek waar ik vandaan kom. */ huidig: string; concepten: Record<string, Concept>; kies: (gesprek: string, nieuw: boolean) => void; nieuw: () => void;
}) {
  const [gesprekken, zet] = useState<Vermelding[]>();
  const [fout, meld] = useState("");
  const [zoek, zetZoek] = useState("");
  const laad = useCallback(() => vraag<Vermelding[]>(pad).then(g => { zet(g); meld(""); }, f => meld(reden(f))), [pad]);
  const bezig = gesprekken?.some(g => loopt(g.status));
  useEffect(() => {
    laad();
    window.addEventListener("focus", laad);
    const timer = bezig ? setInterval(laad, 3000) : undefined;
    return () => {
      window.removeEventListener("focus", laad);
      clearInterval(timer);
    };
  }, [laad, bezig]);

  const ongestuurd = gesprekken ? Object.entries(concepten).filter(([id, c]) => c.inhoud && !gesprekken.some(g => g.id === id)) : [];
  const past = (...teksten: string[]) => gelijkvormig(zoek).split(" ").every(woord => gelijkvormig(teksten.join(" ")).includes(woord));
  const concepttreffers = ongestuurd.filter(([, c]) => past(conceptnaam(c), "concept")), treffers = gesprekken?.filter(g => past(g.onderwerp, g.vraag)) ?? [];
  return <div className={styles.lijst}>
    <div className={styles.lijstkop}>
      <input type="search" value={zoek} placeholder="Zoek een gesprek" aria-label="Zoek een gesprek" onChange={event => zetZoek(event.target.value)}/>
      <button type="button" className="btn-primary" onClick={nieuw}>Nieuw gesprek</button></div>
    {fout && <Melding soort="fout" kop="Gesprekken laden mislukt." knop={<button type="button" onClick={laad}>Opnieuw laden</button>}>{fout}</Melding>}
    {!gesprekken && !fout && <p role="status" className="muted">Gesprekken laden…</p>}
    {gesprekken && !gesprekken.length && !ongestuurd.length && <p className="muted">Nog geen gesprekken bij deze notering. Kies Nieuw
      gesprek, of Bespreek deze kaart bij een kaart.</p>}
    {zoek.trim() && gesprekken && !concepttreffers.length && !treffers.length && <p role="status">Geen gesprek gevonden.</p>}
    <ul>
      {concepttreffers.map(([id, c]) => <li key={id}><button type="button" aria-current={id === huidig || undefined} onClick={() => kies(id, true)}>
        <strong>{conceptnaam(c)}</strong>
        <span className="muted">Concept, nog niet verstuurd</span></button></li>)}
      {treffers.map(g => <li key={g.id}><button type="button" aria-current={g.id === huidig || undefined} onClick={() => kies(g.id, false)}>
        <strong>{g.onderwerp}</strong>
        <span className={styles.eersteVraag}>{g.vraag}</span>
        <span className="muted">Laatste activiteit {ophaaldatum(g.activiteit, "short")}{stand(g) && <> · <b>{stand(g)}</b></>}{concepten[g.id]?.inhoud && " · met concept"}</span>
      </button></li>)}
    </ul>
  </div>;
}
