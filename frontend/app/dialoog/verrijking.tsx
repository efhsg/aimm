import { useEffect, useMemo, useRef, useState, type ReactNode, type RefObject } from "react";
import type { Editor, JSONContent } from "@tiptap/react";
import type { Duiding } from "../duiding";
import { TEGENSTEM } from "../tegenstem";
import { geselecteerd, zinnen, type Passage } from "./antwoord";
import { cijferlijst, cijfernaam, type Cijfer, type Cijferverwijzing } from "./cijfers";
import type { Getypt } from "./editor";
import type { Basis, Beurt } from "./gegevens";
import { Keuzelijst, type Keuze, type Toetsen } from "./keuzelijst";
import { AANNAME, verwijzingen, voegBlokkenIn, voegIn, voegVraagIn, type Citaat } from "./verwijzingen";
import styles from "./dialoog.module.css";

type Soort = "invoegen" | "rol" | "opdracht" | "cijfer" | "citaat";
type Menu = { soort: Soort; getypt?: Getypt; /** Het vervallen cijfer dat ik opnieuw kies. */ vervang?: Cijferverwijzing };

/** De verrijking van het concept: rol, opdracht, aanname, cijfer, citaat en de snelkeuze voor de tegenstem. Geen keuze verstuurt iets. */
export function useVerrijking({ editor, inhoud, basis, periode, beurten, duiding, opening, kiesRol, verloop }: {
  editor: RefObject<Editor | null>; inhoud?: JSONContent; basis?: Basis; periode: number; beurten: Beurt[]; duiding: Duiding;
  /** De openingsvraag; zonder `doe` kan zij nog niet. */ opening: { tekst: string; doe?: () => void };
  kiesRol: (rol: string) => void; verloop: RefObject<HTMLElement | null>;
}) {
  const [menu, zetMenu] = useState<Menu>();
  const [passage, zetPassage] = useState<Passage>();
  const lijst = useRef<Toetsen>(null);
  /** Waar ik een getypte keuzelijst sloot; daar opent zij bij verder typen niet opnieuw. */
  const gesloten = useRef<number>(undefined);

  // De laatste selectie in een antwoord blijft gelden terwijl ik in de tekst de plaats kies.
  useEffect(() => {
    const volg = () => { const nieuw = geselecteerd(); if (nieuw !== undefined) zetPassage(nieuw ?? undefined); };
    document.addEventListener("selectionchange", volg);
    return () => document.removeEventListener("selectionchange", volg);
  }, []);

  const gekozen = useMemo(() => verwijzingen<Cijferverwijzing>(inhoud, "cijfer"), [inhoud]);
  const nodig = gekozen.length > 0 || menu?.soort === "cijfer";
  const cijfers = useMemo(() => {
    if (!basis || !nodig) return undefined;
    try { return cijferlijst(basis, periode); } catch { return []; }
  }, [basis, periode, nodig]);
  const betekenis = (c: Cijferverwijzing) => c.basis === basis?.kenmerk && c.periode === periode
    ? cijfers?.find(d => d.id === c.id && d.tekst === c.tekst && d.kaart === c.kaart) : undefined;
  const vervallen = basis && cijfers ? gekozen.find(c => !betekenis(c)) : undefined;

  const sluit = () => {
    gesloten.current = menu?.getypt?.van;
    zetMenu(undefined);
    editor.current?.view.focus();
  };
  /** Voer een keuze uit. Wat ik typte om haar te vinden, verdwijnt; de tekst eromheen blijft. */
  const doe = (handeling: (editor: Editor) => void) => () => {
    const e = editor.current!;
    if (menu?.getypt) e.chain().focus().deleteRange({ from: menu.getypt.van, to: menu.getypt.tot }).run();
    zetMenu(undefined);
    handeling(e);
    // Tiptap zet de focus pas in het volgende beeld; tot dan zouden mijn eerste toetsen verloren gaan.
    e.view.focus();
  };
  const citaat = ({ beurt, passage }: Passage) => {
    const { nummer, rol } = beurten.find(b => b.id === beurt)!;
    return { type: "citaat", attrs: { beurt, nummer, rol, passage } satisfies Citaat };
  };
  function citeer(e: Editor, deel: Passage) {
    voegBlokkenIn(e, [citaat(deel)]);
    laatLos();
  }
  function laatLos() {
    zetPassage(undefined);
    getSelection()?.removeAllRanges();
  }

  function vraagTegenstem() {
    const e = editor.current!;
    const { tekst } = duiding.opdrachten.find(o => o.naam === TEGENSTEM.opdracht)!;
    const nieuweVraag = !e.getText().includes(tekst);
    const staatEr = passage && verwijzingen<Citaat>(e.getJSON(), "citaat").some(c => c.beurt === passage.beurt && c.passage === passage.passage);
    kiesRol(TEGENSTEM.rol);
    zetMenu(undefined);
    if (passage && !staatEr) voegBlokkenIn(e, [citaat(passage), ...nieuweVraag ? [{ type: "paragraph", content: [{ type: "text", text: tekst }] }] : []]);
    else if (nieuweVraag) voegVraagIn(e, tekst);
    laatLos();
    e.view.focus();
  }

  /** Vervang of verwijder overal in het concept het vervallen cijfer. */
  function herstel(oud: Cijferverwijzing, nieuw?: Cijfer) {
    editor.current!.chain().focus().command(({ tr }) => {
      const plekken: number[] = [];
      tr.doc.descendants((knoop, plek) => { if (knoop.type.name === "cijfer" && zelfde(knoop.attrs as Cijferverwijzing, oud)) plekken.push(plek); });
      for (const plek of plekken.reverse()) {
        if (nieuw) tr.setNodeMarkup(plek, undefined, verwijs(nieuw));
        else tr.delete(plek, plek + 1);
      }
      return true;
    }).run();
  }
  const verwijs = ({ toelichting: _, ...cijfer }: Cijfer): Cijferverwijzing => ({ ...cijfer, basis: basis!.kenmerk, periode });

  const keuzes: Record<Soort, () => { titel: string; leeg: string; zoekveld?: string; begin?: string; keuzes: Keuze[] }> = {
    invoegen: () => ({ titel: "Invoegen", leeg: "", keuzes: [
      { sleutel: "rol", naam: "Rol", bij: "kies de specialist voor deze beurt, of typ @", kies: () => zetMenu({ soort: "rol" }) },
      { sleutel: "opdracht", naam: "Opdracht", bij: "voeg een vraag in, of typ /", kies: () => zetMenu({ soort: "opdracht" }) },
      { sleutel: "opening", naam: opening.tekst, dicht: opening.doe ? undefined : "de cijfers laden nog", kies: () => { zetMenu(undefined); opening.doe!(); } },
      { sleutel: "aanname", naam: "Context toevoegen", bij: `een eigen blok, gelabeld ${AANNAME}`,
        kies: doe(e => voegBlokkenIn(e, [{ type: "aanname", content: [{ type: "paragraph" }] }])) },
      { sleutel: "cijfer", naam: "Cijfer invoegen", bij: "zoek op kaart, begrip en jaar", dicht: basis ? undefined : "de cijfers laden nog", kies: () => zetMenu({ soort: "cijfer" }) },
      { sleutel: "citaat", naam: "Citeer antwoord", bij: passage ? "de geselecteerde passage" : "kies een zin, of selecteer zelf een passage",
        dicht: beurten.some(b => b.antwoord) ? undefined : "er is nog geen antwoord", kies: passage ? doe(e => citeer(e, passage)) : () => zetMenu({ soort: "citaat" }) },
    ] }),
    rol: () => ({ titel: "Rol voor deze beurt", leeg: "Geen rol gevonden.", keuzes: duiding.rollen.map(r =>
      ({ sleutel: r.naam, naam: r.naam, bij: r.focus.join(" · "), zoek: r.naam, kies: doe(() => kiesRol(r.naam)) })) }),
    opdracht: () => ({ titel: "Opdracht invoegen", leeg: "Geen opdracht gevonden.", keuzes: duiding.opdrachten.map(o =>
      ({ sleutel: o.naam, naam: `/${o.naam}`, bij: o.tekst, zoek: o.naam, kies: doe(e => voegVraagIn(e, o.tekst)) })) }),
    cijfer: () => ({ titel: menu?.vervang ? `Kies ${cijfernaam(menu.vervang)} opnieuw` : "Cijfer invoegen", leeg: "Geen cijfer gevonden in het pakket van dit gesprek.",
      zoekveld: "Zoek op kaart, begrip of jaar", begin: menu?.vervang && cijfernaam(menu.vervang),
      keuzes: (cijfers ?? []).map(c => ({ sleutel: c.id, naam: `${cijfernaam(c)}: ${c.tekst}`, bij: c.kaart, zoek: `${cijfernaam(c)} ${c.kaart}`,
        kies: doe(e => menu?.vervang ? herstel(menu.vervang, c) : voegIn(e, { type: "cijfer", attrs: verwijs(c) })) })) }),
    citaat: () => ({ titel: "Citeer antwoord", leeg: "Geen zin gevonden.", zoekveld: "Zoek in de antwoorden",
      keuzes: zinnen(verloop.current!).map((z, i) => ({ sleutel: String(i), naam: z.passage, bij: `antwoord op vraag ${beurten.find(b => b.id === z.beurt)!.nummer}`,
        kies: doe(e => citeer(e, z)) })) }),
  };
  const open = menu && keuzes[menu.soort]();

  return {
    /** De betekenis van elk ingevoegd cijfer, of niets zolang er een vervallen is of de cijfers nog laden. */
    gebruikt: gekozen.length === 0 ? [] : !cijfers || vervallen ? undefined : [...new Map(gekozen.map(c => [c.id, betekenis(c)!])).values()],
    vervallen,
    past: (c: Cijferverwijzing) => !basis || !cijfers || !!betekenis(c),
    kiesOpnieuw: (vervang: Cijferverwijzing) => zetMenu({ soort: "cijfer", vervang }), verwijder: (oud: Cijferverwijzing) => herstel(oud),
    toets: (event: KeyboardEvent) => !!menu?.getypt && !!lijst.current?.toets(event),
    typ(getypt?: Getypt) {
      if (getypt?.van !== gesloten.current) gesloten.current = undefined;
      if (getypt && gesloten.current === undefined) zetMenu({ soort: getypt.teken === "@" ? "rol" : "opdracht", getypt });
      else zetMenu(m => m?.getypt ? undefined : m);
    },
    lijst: open && <Keuzelijst key={`${menu.soort}${menu.getypt?.van ?? ""}`} ref={lijst} {...open} zoek={menu.getypt?.zoek} sluit={sluit}/>,
    knoppen: <>
      <button type="button" aria-haspopup="listbox" aria-expanded={menu?.soort === "invoegen"} onClick={() => zetMenu(menu && !menu.getypt ? undefined : { soort: "invoegen" })}>+ Invoegen</button>
      <button type="button" onClick={vraagTegenstem}>Vraag de tegenstem</button>
    </>,
    selectie: passage && <div className={styles.regel}>
      <p className={styles.selectie}>Geselecteerd uit het antwoord op vraag {beurten.find(b => b.id === passage.beurt)?.nummer}: “{passage.passage}”</p>
      <button type="button" onMouseDown={event => event.preventDefault()} onClick={() => { citeer(editor.current!, passage); editor.current!.view.focus(); }}>Citeer antwoord</button>
      <button type="button" className={styles.weg} aria-label="Selectie loslaten" onClick={laatLos}>×</button></div> as ReactNode,
  };
}

const zelfde = (a: Cijferverwijzing, b: Cijferverwijzing) => a.id === b.id && a.basis === b.basis && a.periode === b.periode && a.tekst === b.tekst;
