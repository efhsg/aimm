import { useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";
import styles from "./aandelen.module.css";

/** De knop ⋮ met gegevens en beheer van één aandeel. De browser regelt Escape, klikken ernaast en de teruggave van de focus.
    Het vlak staat buiten de lijst: de browser sluit het zodra zijn plaats in de pagina wijzigt, en bij sorteren verhuizen rijen. */
export function Aandeelmenu({ id, naam, children, acties }: {
  id: number; naam: string; children: ReactNode; acties: [tekst: string, voorzetsel: string, doe: () => void][];
}) {
  const knop = useRef<HTMLButtonElement>(null);
  const vlak = useRef<HTMLDivElement>(null);

  /** Onder de knop, of erboven als het daar niet past. De plaats hoort bij de pagina, dus het vlak schuift mee. */
  function plaats() {
    if (!knop.current || !vlak.current) return;
    const k = knop.current.getBoundingClientRect(), { offsetWidth: b, offsetHeight: h } = vlak.current;
    const breed = document.documentElement.clientWidth;
    const top = k.bottom + h + 8 <= window.innerHeight ? k.bottom + 4 : k.top - h - 4;
    vlak.current.style.top = `${window.scrollY + Math.max(8, top)}px`;
    vlak.current.style.left = `${Math.max(8, Math.min(k.right - b, breed - b - 8))}px`;
  }

  return <>
    <button ref={knop} className={styles.meerknop} popoverTarget={`menu-${id}`} aria-label={`Details en beheer van ${naam}`}>⋮</button>
    {createPortal(<div ref={vlak} id={`menu-${id}`} popover="auto" role="group" aria-label={`Details en beheer van ${naam}`} className={styles.menu}
      onBeforeToggle={event => { if (event.newState === "open") requestAnimationFrame(plaats); }}>
      <strong>{naam}</strong>
      <dl>{children}</dl>
      <div className={styles.acties}>{acties.map(([tekst, voorzetsel, doe]) => <button key={tekst} onClick={() => {
        // Eerst sluiten: de focus staat dan op ⋮ en komt daar na het venster ook terug.
        vlak.current?.hidePopover();
        doe();
      }}>{tekst}<span className="visually-hidden"> {voorzetsel} {naam}</span></button>)}</div>
    </div>, document.body)}
  </>;
}
