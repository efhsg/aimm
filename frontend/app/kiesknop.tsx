import { useId, useRef, type KeyboardEvent } from "react";
import styles from "./aandelen.module.css";
import type { Keuze } from "./overzicht";

/** Een filter: de knop toont de keuze van nu, het menu alle keuzes met een vinkje bij de gekozen. De browser regelt Escape en klikken ernaast.
    `beheer` staat als laatste in het menu. */
export function Kiesknop({ naam, keuzes, keuze, kies, beheer }: {
  naam: string; keuzes: Keuze[]; keuze: Keuze; kies: (sleutel: string) => void; beheer?: [tekst: string, doe: () => void];
}) {
  const id = useId();
  const knop = useRef<HTMLButtonElement>(null), menu = useRef<HTMLDivElement>(null);

  /** Onder de knop, of erboven als daar meer ruimte is. Een lange lijst schuift binnen het menu. */
  function plaats() {
    const vlak = menu.current, anker = knop.current?.getBoundingClientRect();
    if (!vlak || !anker) return;
    const onder = window.innerHeight - anker.bottom - 14, boven = anker.top - 14;
    vlak.style.maxHeight = `${Math.max(onder, boven, 160)}px`;
    const omhoog = vlak.offsetHeight > onder && boven > onder;
    vlak.style.top = `${window.scrollY + Math.max(8, omhoog ? anker.top - 6 - vlak.offsetHeight : anker.bottom + 6)}px`;
    vlak.style.left = `${Math.max(8, Math.min(anker.left, document.documentElement.clientWidth - vlak.offsetWidth - 8))}px`;
    const gekozen = vlak.querySelector<HTMLElement>("[aria-current=true]");
    gekozen?.focus({ preventScroll: true });
    if (gekozen) vlak.scrollTop = gekozen.offsetTop - vlak.clientHeight / 2;
  }

  // Eerst sluiten: de focus staat dan op de knop en komt daar na een venster ook terug.
  const na = (doe: () => void) => () => { menu.current?.hidePopover(); knop.current?.focus(); doe(); };

  function toets(event: KeyboardEvent) {
    const knoppen = [...menu.current!.querySelectorAll("button")], nu = knoppen.indexOf(event.target as HTMLButtonElement);
    const naar = { ArrowDown: nu + 1, ArrowUp: nu - 1, Home: 0, End: knoppen.length - 1 }[event.key];
    if (naar === undefined) return;
    event.preventDefault();
    knoppen[naar]?.focus();
  }

  return <>
    <button ref={knop} type="button" popoverTarget={id} aria-label={`${naam}: ${keuze.naam}`} className={`${styles.kiesknop} ${keuze.sleutel ? styles.actief : ""}`}>
      <span>{keuze.knop ?? keuze.naam}</span>
    </button>
    <div ref={menu} id={id} popover="auto" role="group" aria-label={naam} className={styles.keuzes} onKeyDown={toets}
      onBeforeToggle={event => { if (event.newState === "open") requestAnimationFrame(plaats); }}>
      <small aria-hidden="true">{naam}</small>
      {keuzes.map(k => <button key={k.sleutel} type="button" aria-current={k === keuze} className={k.onder ? styles.onder : undefined}
        onClick={na(() => kies(k.sleutel))}>{k.naam}</button>)}
      {beheer && <button type="button" className={styles.beheer} onClick={na(beheer[1])}>{beheer[0]}</button>}
    </div>
  </>;
}
