import { useEffect, useRef, useState } from "react";

/** Wat er is gekopieerd, of niet. */
type Uitslag = { tekst: string; gelukt: boolean };

/** Tekst naar het klembord. Lukt dat niet, dan selecteert dit `veld`, waar de aanroeper de tekst uit `uitslag` toont. */
export function useKopie(tekst?: string) {
  const veld = useRef<HTMLTextAreaElement>(null);
  const [uitslag, zet] = useState<Uitslag>();
  useEffect(() => {
    if (!uitslag || uitslag.gelukt) return;
    veld.current?.focus();
    veld.current?.select();
  }, [uitslag]);

  async function kopieer() {
    if (!tekst) return;
    let gelukt = true;
    try {
      await navigator.clipboard.writeText(tekst);
    } catch {
      gelukt = false;
    }
    zet({ tekst, gelukt });
  }

  return { veld, kopieer, uitslag };
}

export const Kopiemelding = ({ uitslag }: { uitslag?: Uitslag }) => <div role="status">{uitslag && (uitslag.gelukt ? <strong>Gekopieerd.</strong>
  : <><strong>Kopiëren is niet gelukt.</strong> De tekst is geselecteerd; kopieer haar zelf.</>)}</div>;
