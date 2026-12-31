import { useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";
import styles from "./aandelen.module.css";

/** Zet een vlak onder zijn anker, of erboven als het daar niet past, rechts gelijk en binnen het venster. De plaats hoort bij de pagina,
    dus het vlak schuift mee. */
export function zetBij(vlak: HTMLElement, anker: HTMLElement) {
  const a = anker.getBoundingClientRect(), { offsetWidth: b, offsetHeight: h } = vlak;
  const breed = document.documentElement.clientWidth;
  const top = a.bottom + h + 8 <= window.innerHeight ? a.bottom + 4 : a.top - h - 4;
  vlak.style.top = `${window.scrollY + Math.max(8, top)}px`;
  vlak.style.left = `${Math.max(8, Math.min(a.right - b, breed - b - 8))}px`;
}

/** De knop ⋮ met gegevens en beheer van één aandeel. De browser regelt Escape, klikken ernaast en de teruggave van de focus.
    Het vlak staat buiten de lijst: de browser sluit het zodra zijn plaats in de pagina wijzigt, en bij sorteren verhuizen rijen. */
export function Aandeelmenu({ plek, naam, lijst, children, acties }: {
  /** Eén aandeel kan op meer plekken staan, elk met een eigen menu. */ plek: string; naam: string; /** De lijst waarin deze plek staat. */ lijst?: string; children: ReactNode; acties: [tekst: string, voorzetsel: string, doe: () => void][];
}) {
  const knop = useRef<HTMLButtonElement>(null);
  const vlak = useRef<HTMLDivElement>(null);

  const plaats = () => { if (knop.current && vlak.current) zetBij(vlak.current, knop.current); };

  return <>
    <button ref={knop} className={styles.meerknop} popoverTarget={`menu-${plek}`} aria-label={`Details en beheer van ${naam}${lijst ? ` in ${lijst}` : ""}`}>⋮</button>
    {createPortal(<div ref={vlak} id={`menu-${plek}`} popover="auto" role="group" aria-label={`Details en beheer van ${naam}`} className={styles.menu}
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
