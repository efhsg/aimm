import { useEffect, useState } from "react";
import { useBewaard } from "../overzicht";
import { vraag, type Beurt } from "./gegevens";
import styles from "./dialoog.module.css";

/** Wat de dienst aanbiedt, of waarom dat er niet is. `denktijd` is de standaard van AIMM. */
type Aanbod = { modellen: { model: string; standaard: boolean; denktijden: string[] }[] | null; fout: string | null; denktijd: string };

const STANDAARDMODEL = "standaardmodel van Codex";
export const modelnaam = (model: string | null) => model ?? STANDAARDMODEL;

/** Model en denktijd van een beurt. Wat de dienst niet bevestigde, heet aangevraagd; wat niet is vastgelegd, vult AIMM niet in. */
export function uitvoering({ model, gevraagd_model, gevraagde_denktijd }: Beurt, dienst: string) {
  if (!gevraagde_denktijd) return `${model ? `model ${model}` : "model niet vastgelegd"} · denktijd niet vastgelegd`;
  return model ? `model ${model} volgens ${dienst}, aangevraagd was ${modelnaam(gevraagd_model)} · aangevraagde denktijd ${gevraagde_denktijd}`
    : `aangevraagd: model ${modelnaam(gevraagd_model)}, denktijd ${gevraagde_denktijd}`;
}

/** Mijn laatste keuze, getoetst aan wat de dienst nu aanbiedt. Wat ik nog niet koos, volgt de standaard. `denktijd` ontbreekt zolang AIMM laadt. */
export function useModelkeuze() {
  const [aanbod, zet] = useState<Aanbod>();
  const [voorkeur, onthoud] = useBewaard<{ model?: string; denktijd?: string }>("localStorage", "aimm-model-en-denktijd", {});
  useEffect(() => {
    let weg = false, timer: ReturnType<typeof setTimeout> | undefined;
    const laad = async () => {
      const nieuw = await vraag<Aanbod>("/api/v1/gespreksmodellen").catch(() => undefined);
      if (weg) return;
      if (nieuw) zet(nieuw);
      clearTimeout(timer);
      if (!nieuw?.modellen) timer = setTimeout(laad, 15_000);
    };
    laad();
    window.addEventListener("focus", laad);
    return () => {
      weg = true;
      clearTimeout(timer);
      window.removeEventListener("focus", laad);
    };
  }, []);
  const modellen = aanbod?.modellen ?? undefined;
  const model = voorkeur.model ?? modellen?.find(m => m.standaard)?.model ?? null;
  const denktijden = modellen?.find(m => m.model === model)?.denktijden;
  const gewenst = voorkeur.denktijd ?? aanbod?.denktijd;
  const denktijd = !gewenst || !denktijden || denktijden.includes(gewenst) ? gewenst
    : denktijden.includes(aanbod!.denktijd) ? aanbod!.denktijd : denktijden.at(-1)!;
  return {
    model, denktijd, modellen, denktijden, onthoud, standaarddenktijd: aanbod?.denktijd, fout: aanbod?.fout,
    /** Het gekozen model staat niet meer in de lijst. */ weg: !!modellen && model !== null && !denktijden,
    /** De denktijd die dit model niet kent. */ vervangen: denktijd !== gewenst ? gewenst : undefined,
    /** Een vervangen denktijd is na verzending mijn laatste keuze. */ leg: () => { if (voorkeur.denktijd && denktijd !== gewenst) onthoud({ denktijd }); },
  };
}

type Modelkeuze = ReturnType<typeof useModelkeuze>;

export function Modelkeuze({ keuze: { model, denktijd, modellen, denktijden, onthoud, weg } }: { keuze: Modelkeuze }) {
  return <div className={styles.modelkeuze}>
    <label className={styles.rolkeuze}><span>Model</span>
      <select value={model ?? ""} onChange={event => onthoud({ model: event.target.value })}>
        {(!modellen || weg || model === null) && <option value={model ?? ""} disabled={!!modellen}>{modelnaam(model)}{weg && " (niet beschikbaar)"}</option>}
        {modellen?.map(m => <option key={m.model} value={m.model}>{m.model}{m.standaard && " (standaard)"}</option>)}
      </select></label>
    <label className={styles.rolkeuze}><span>Denktijd</span>
      <select value={denktijd ?? ""} onChange={event => onthoud({ denktijd: event.target.value })}>
        {(denktijden ?? [denktijd ?? ""]).map(d => <option key={d}>{d}</option>)}
      </select></label>
  </div>;
}

/** Wat ik vóór het versturen over mijn keuze moet weten. */
export function Modelmelding({ keuze: { model, denktijd, weg, vervangen, fout } }: { keuze: Modelkeuze }) {
  const tekst = fout ? `De modellenlijst is er niet: ${fout} AIMM probeert het opnieuw. Je kunt verder met ${modelnaam(model)} en denktijd ${denktijd}.`
    : weg ? `${model} staat niet meer in de lijst van Codex. AIMM kiest geen vervanger; kies zelf een ander model.`
      : vervangen && `${model} kent denktijd ${vervangen} niet. Je vraag gaat met ${denktijd}.`;
  return <p className={styles.modelmelding} role="status">{tekst}</p>;
}
