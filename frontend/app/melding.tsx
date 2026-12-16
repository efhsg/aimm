import type { ReactNode } from "react";

/** Een uitkomst voor de belegger. Alleen een fout krijgt een kader. */
export function Melding({ soort, kop, children, knop }: {
  soort: "fout" | "info";
  kop: string;
  children?: ReactNode;
  knop?: ReactNode;
}) {
  const fout = soort === "fout";
  return (
    <div role={fout ? "alert" : "status"} className={`melding${fout ? " melding-fout" : ""}`}>
      <svg viewBox="0 0 20 20" width={20} height={20} aria-hidden="true">
        <circle cx="10" cy="10" r="8"/>
        <path d={fout ? "M10 5.5v5.5M10 14v.2" : "M10 9.2v5M10 6v.2"}/>
      </svg>
      <p><strong>{kop}</strong> {children}</p>
      {knop}
    </div>
  );
}
