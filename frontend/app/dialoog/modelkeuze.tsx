import { useEffect, useState } from "react";
import { useDuiding } from "../duiding";
import { useBewaard } from "../overzicht";
import { reden, vraag, type Beurt } from "./gegevens";
import styles from "./dialoog.module.css";

/** Wat een dienst aanbiedt, of waarom dat er niet is. */
/** Een limiet van het abonnement zoals de dienst haar meldde. Zonder `gebruikt` is zij sindsdien opnieuw begonnen. Tijden in seconden. */
export type Limiet = { /** In minuten. */ duur: number; gebruikt: number | null; opnieuw: number | null; gemeten: number };
type Aanbod = { dienst: string; /** Welke limieten vanaf welk moment gelden, oplopend en de verst gebruikte limiet eerst; zonder limieten is er geen meting. */ verbruik: { vanaf: number; limieten: Limiet[] }[]; modellen: { model: string; standaard: boolean; denktijden: string[] }[] | null; fout: string | null };

export const modelnaam = (model: string | null, dienst = "de dienst") => model ?? `standaardmodel van ${dienst}`;

/** Model en denktijd van een beurt. Wat de dienst niet bevestigde, heet aangevraagd; wat niet is vastgelegd, vult AIMM niet in. */
export function uitvoering({ model, gevraagd_model, gevraagde_denktijd }: Beurt, dienst: string) {
  if (!gevraagde_denktijd) return `${model ? `model ${model}` : "model niet vastgelegd"} · denktijd niet vastgelegd`;
  return model ? `model ${model} volgens ${dienst}, aangevraagd was ${modelnaam(gevraagd_model, dienst)} · aangevraagde denktijd ${gevraagde_denktijd}`
    : `aangevraagd: model ${modelnaam(gevraagd_model, dienst)}, denktijd ${gevraagde_denktijd}`;
}

type Keuze = { model?: string; denktijd?: string };
type Voorkeur = { /** De dienst van mijn volgende nieuwe gesprek. */ dienst?: string; /** Mijn laatste keuze per dienst. */ keuzes: Record<string, Keuze> };

/** Mijn laatste keuze, getoetst aan wat de dienst nu aanbiedt. Wat ik nog niet koos, volgt de standaard, ook zonder antwoord van de server.
    `eigen` is de dienst die bij dit gesprek hoort; zonder geldt de dienst die ik het laatst koos. Verandert `stand`, dan leest AIMM de
    gemelde limieten opnieuw; dat kost geen beurt. */
export function useModelkeuze(stand: string, eigen?: string) {
  const { denktijd: standaard } = useDuiding();
  const [aanbod, zet] = useState<Aanbod[]>();
  const [leesfout, meld] = useState("");
  const [voorkeur, bewaar] = useBewaard<Voorkeur>("localStorage", "aimm-dienst-en-model", { keuzes: {} });
  useEffect(() => {
    let weg = false, timer: ReturnType<typeof setTimeout> | undefined;
    const laad = async () => {
      const nieuw = await vraag<Aanbod[]>("/api/v1/gespreksmodellen").catch((f: unknown) => reden(f));
      if (weg) return;
      const gelukt = typeof nieuw !== "string";
      if (gelukt) zet(nieuw);
      meld(gelukt ? "" : nieuw);
      clearTimeout(timer);
      // Ook zonder nieuwe beurt begint een limiet op enig moment opnieuw.
      timer = setTimeout(laad, !gelukt || nieuw.some(a => !a.modellen) ? 15_000 : 60_000);
    };
    laad();
    window.addEventListener("focus", laad);
    return () => {
      weg = true;
      clearTimeout(timer);
      window.removeEventListener("focus", laad);
    };
  }, [stand]);
  const dienst = eigen ?? voorkeur.dienst ?? aanbod?.[0]?.dienst;
  const eerder = voorkeur.keuzes[dienst ?? ""] ?? {};
  const onthoud = (keuze: Keuze) => { if (dienst) bewaar({ keuzes: { ...voorkeur.keuzes, [dienst]: { ...eerder, ...keuze } } }); };
  const bron = aanbod?.find(a => a.dienst === dienst);
  const modellen = bron?.modellen ?? undefined;
  const model = eerder.model ?? modellen?.find(m => m.standaard)?.model ?? null;
  const denktijden = modellen?.find(m => m.model === model)?.denktijden;
  const gewenst = eerder.denktijd ?? standaard;
  const denktijd = !denktijden || denktijden.includes(gewenst) ? gewenst
    : denktijden.includes(standaard) ? standaard : denktijden.at(-1)!;
  return {
    dienst, diensten: aanbod?.map(({ dienst, verbruik }) => ({ dienst, verbruik })) ?? [], model, denktijd, modellen, onthoud,
    /** De dienst waarmee ik een volgend nieuw gesprek begin. */ onthoudDienst: (gekozen: string) => bewaar({ dienst: gekozen }),
    /** Zonder lijst blijft naast mijn laatste keuze de standaard over. */ denktijden: denktijden ?? [...new Set([denktijd, standaard])],
    fout: leesfout || (bron?.fout ?? ""),
    /** Het gekozen model staat niet meer in de lijst. */ weg: !!modellen && model !== null && !denktijden,
    /** De denktijd die dit model niet kent. */ vervangen: denktijd !== gewenst ? gewenst : undefined,
    /** Een vervangen denktijd is na verzending mijn laatste keuze. */ leg: () => { if (eerder.denktijd && denktijd !== gewenst) onthoud({ denktijd }); },
  };
}

export type Modelkeuze = ReturnType<typeof useModelkeuze>;

/** Wat ik vóór het versturen over mijn keuze moet weten. */
export function Modelmelding({ keuze: { dienst, model, denktijd, weg, vervangen, fout } }: { keuze: Modelkeuze }) {
  const tekst = fout ? `De modellenlijst${dienst ? ` van ${dienst}` : ""} is er niet: ${fout} AIMM probeert het opnieuw.${dienst ? ` Tot die tijd geldt ${modelnaam(model, dienst)} met denktijd ${denktijd}.` : ""}`
    : weg ? `${model} staat niet meer in de lijst van ${dienst}. AIMM kiest geen vervanger; kies zelf een ander model.`
      : vervangen && `${model} kent denktijd ${vervangen} niet. Je vraag gaat met ${denktijd}.`;
  return <p className={styles.modelmelding} role="status">{tekst}</p>;
}
