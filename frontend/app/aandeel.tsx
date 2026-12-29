import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Beslissing } from "./beslissing";
import { useBeslissing } from "./beslissing/gegevens";
import { Cijferpakket } from "./cijferpakket";
import { Dialoog, type Oproep } from "./dialoog";
import { afwijking } from "./dialoog/basis";
import type { Scherm } from "./dialoog/gegevens";
import { Besprekingsbron, KAARTEN, toonKaart, type Gekozen, type Kaart } from "./dialoog/kaarten";
import { Markering, Reden, VasteKaart, type Afwijzing, type Controle } from "./dialoog/onderbouwing";
import { koersperiode as koersperiodeVan } from "./koerscijfers";
import { KOERSBEGIN } from "./koersgrafiek";
import { Prijs, usePrijs } from "./prijs";
import { Verdienkracht } from "./verdienkracht";
import { useJaarcijfers } from "./verdienkracht/jaarcijfers";
import { Vergelijkkeuze } from "./vergelijkkeuze";
import { useWaardering } from "./waardering/gegevens";
import styles from "./aandeel.module.css";
import dialoogstijl from "./dialoog/dialoog.module.css";

const tabbladen = { verdienkracht: "Verdienkracht", prijs: "Prijs", beslissing: "Beslissing" };
export type Tabblad = keyof typeof tabbladen;
export type Aandeel = { id: number; code: string; isin: string; naam: string; ticker: string; beurs: string; beursnaam: string | null; valuta: string };

/** Het vaste adres van een tabblad van één aandeel. */
export function adres(tabblad: Tabblad, id: number) {
  return `/?${tabblad}=${id}`;
}

/** Eén kop per aandeel met een tabblad per vraag. Wat bij het wisselen moet blijven, staat hier. */
export function Aandeelpagina({ aandeel, tabblad, lijst }: { aandeel: Aandeel; tabblad: Tabblad; lijst: Aandeel[] }) {
  const cijfers = useJaarcijfers(aandeel, { bron: tabblad !== "beslissing" });
  const [periode, kiesPeriode] = useState(5);
  const [pakket, toonPakket] = useState(false);
  const koersperiode = useState(KOERSBEGIN);
  const [inGesprek, meldGesprek] = useState(false);
  const [alleenLezen, zetAlleenLezen] = useState(false);
  const [oproep, roep] = useState<Oproep>();
  const [kaarten, meldKaarten] = useState<Gekozen[]>([]);
  const bespreking = useMemo(() => ({ inGesprek: kaarten, bespreek: (kaarten: Gekozen[], weg: boolean) => roep({ kaarten, weg }),
    beoordeel: (ids: Kaart[], loopt: boolean) => roep({ oordeel: ids.map(id => ({ id, naam: KAARTEN[id][1] })), loopt }) }), [kaarten]);
  const router = useRouter();
  // Bijwerken hoort bij het tabblad Prijs. Het pakket en een gesprek lezen alleen de opgeslagen prijs, ook als het gesprek
  // mij naar dat tabblad brengt.
  const prijs = usePrijs(aandeel, cijfers, tabblad === "prijs" && !alleenLezen ? "bijwerken" : tabblad === "prijs" || pakket || inGesprek ? "lezen" : undefined);
  const waardering = useWaardering(aandeel, prijs.passend && { versie: prijs.passend.versie, kenmerk: cijfers.kenmerk }, tabblad === "prijs");
  const beslissing = useBeslissing(aandeel, cijfers, tabblad === "beslissing");
  useEffect(() => { if (tabblad !== "prijs") zetAlleenLezen(false); }, [tabblad]);
  const afsluitmaand = cijfers.volledig?.kerncijfers?.afsluitmaand;

  // Een link uit een vergelijking wijst een kaart aan die er pas staat als haar cijfers er zijn.
  const doel = useRef("");
  useEffect(() => { doel.current = location.hash.slice(1); }, []);
  useEffect(() => {
    const kaart = doel.current && document.getElementById(doel.current);
    if (!kaart) return;
    doel.current = "";
    kaart.querySelector(":scope > details")?.setAttribute("open", "");
    // Pas na de eerste weergave hebben de grafieken erboven hun echte hoogte.
    requestAnimationFrame(() => kaart.scrollIntoView({ block: "start" }));
  }, [cijfers.volledig, prijs.passend]);

  const scherm: Scherm = {
    klaar: cijfers.status !== "controleren" && prijs.gelezen && !prijs.werkt, periode,
    versie: { verdienkracht: cijfers.versie, prijs: prijs.passend?.versie ?? null },
    inhoud: { aandeel, verdienkracht: cijfers.volledig ?? null, prijs: prijs.passend?.analyse ?? null, prijs_past: !!prijs.passend, status: cijfers.status,
      fout: cijfers.fout, opmerking: cijfers.opmerking, prijsfout: prijs.fout, fouten: prijs.fouten } };

  /** Het cijfer uit een antwoord dat hier tijdelijk wordt aangewezen, of de vermelding die AIMM niet bevestigt, en waar ik toen was. */
  const [getoond, zetGetoond] = useState<Controle | Afwijzing>();
  const [controle, afwijzing] = getoond && "reden" in getoond ? [undefined, getoond] : [getoond, undefined];
  const analyse = useRef<HTMLDivElement>(null);
  const terug = useRef<{ tabblad: Tabblad; plek: number }>(undefined);
  const keerTerug = useRef<number>(undefined);
  const nu = useRef({ tabblad, open: false });
  nu.current.tabblad = tabblad;
  const meldControle = useCallback((nieuw?: Controle | Afwijzing) => {
    if (nieuw && !nu.current.open) terug.current = { tabblad: nu.current.tabblad, plek: scrollY };
    const naar = nieuw ? undefined : terug.current;
    nu.current.open = !!nieuw;
    keerTerug.current = undefined;
    zetGetoond(nieuw);
    if (!naar) return;
    terug.current = undefined;
    if (naar.tabblad !== nu.current.tabblad) {
      // Terugkeren uit een gesprek vraagt net zomin een koers op.
      zetAlleenLezen(naar.tabblad === "prijs");
      router.replace(adres(naar.tabblad, aandeel.id), { scroll: false });
    }
    keerTerug.current = naar.plek;
  }, [router, aandeel.id]);
  // Pas als het getoonde weg is, klopt de hoogte van de pagina weer.
  useEffect(() => {
    if (getoond || keerTerug.current === undefined) return;
    naarPlek(keerTerug.current);
    keerTerug.current = undefined;
  }, [getoond]);
  // Alleen als het scherm precies de kaart van die beurt toont, wijst AIMM haar daar aan. Tijdens een wisseling van tabblad geldt het laatste oordeel.
  const kaart = controle?.doel.gegeven?.kaart;
  const paste = useRef(false);
  paste.current = !!controle?.vast.basis && !!kaart && (!scherm.klaar ? paste.current
    : !afwijking({ id: kaart, naam: "" }, controle.vast.basis, controle.periode, scherm)
      && (kaart !== "koers" || koersperiodeVan(prijs.passend!.analyse!.verloop, controle.doel.cijfer.jaar) === koersperiode[0]));
  const huidig = paste.current, doeltab = kaart && KAARTEN[kaart][0];
  useEffect(() => {
    if (!huidig || !doeltab || doeltab === nu.current.tabblad) return;
    zetAlleenLezen(doeltab === "prijs");
    router.replace(adres(doeltab, aandeel.id), { scroll: false });
  }, [huidig, doeltab, router, aandeel.id]);
  /** Kies ik zelf een ander beeld, dan is de controle klaar en blijf ik daar. */
  function laatLos() {
    terug.current = undefined;
    getoond?.sluit(true);
  }

  /** Breng de besproken kaart in beeld, met de periode van het gesprek. */
  function toon(kaart: Gekozen | undefined, jaren: number) {
    laatLos();
    kiesPeriode(jaren);
    if (!kaart) return;
    if (kaart.keuze) koersperiode[1](kaart.keuze);
    const [doel] = KAARTEN[kaart.id];
    if (doel !== tabblad) {
      zetAlleenLezen(doel === "prijs");
      router.push(adres(doel, aandeel.id));
    }
    toonKaart(kaart.id);
  }

  /** Toon wat intussen is opgeslagen, zonder bronopvraag. */
  function herlees() {
    zetAlleenLezen(tabblad === "prijs");
    cijfers.herlees();
    prijs.opnieuw();
  }

  return <>
    <header className={styles.kop}>
      <nav className={styles.kruimelpad} aria-label="Kruimelpad">
        <Link href="/">Mijn aandelen</Link> <span aria-hidden="true">/</span> <span>{aandeel.naam}</span>
      </nav>
      <div className={styles.koprij}>
        <div>
          <h1>{aandeel.naam}</h1>
          <p className="muted">{aandeel.ticker} · {aandeel.beursnaam ?? aandeel.beurs} · noteert in {aandeel.valuta}
            {afsluitmaand && ` · boekjaar loopt tot eind ${afsluitmaand}`}</p>
        </div>
        <div className={styles.kopknoppen}>
          <button onClick={() => roep({})}>Dialoog</button>
          <button onClick={() => toonPakket(true)}>Cijferpakket bekijken</button>
          <Vergelijkkeuze aandeel={aandeel} lijst={lijst}/>
        </div>
      </div>
      <nav className={styles.tabbladen} aria-label="Tabbladen">
        {(Object.keys(tabbladen) as Tabblad[]).map(naam => <Link key={naam} href={adres(naam, aandeel.id)}
          onClick={laatLos} aria-current={naam === tabblad ? "page" : undefined}>{tabbladen[naam]}</Link>)}
      </nav>
    </header>
    {afwijzing && <div className={dialoogstijl.naastAnalyse}><Reden afwijzing={afwijzing} scherm={scherm}/></div>}
    {controle && !huidig && <VasteKaart key={controle.nummer} controle={controle} scherm={scherm}/>}
    <div ref={analyse} hidden={!!controle && !huidig}><Besprekingsbron value={bespreking}>{tabblad === "prijs"
      ? <Prijs aandeel={aandeel} cijfers={cijfers} prijs={prijs} waardering={waardering} alleenLezen={alleenLezen} koersperiode={[koersperiode[0], keuze => { laatLos(); koersperiode[1](keuze); }]}
          werkBij={() => { zetAlleenLezen(false); prijs.opnieuw(); }} verdienkracht={adres("verdienkracht", aandeel.id)}/>
      : tabblad === "beslissing" ? <Beslissing aandeel={aandeel} b={beslissing} cijfers={cijfers} verdienkracht={adres("verdienkracht", aandeel.id)}/>
      : <Verdienkracht cijfers={cijfers} periode={periode} kiesPeriode={jaren => { laatLos(); kiesPeriode(jaren); }}/>}</Besprekingsbron></div>
    {controle && huidig && <Markering wortel={analyse} controle={controle} onderbouwing/>}
    <Dialoog aandeel={aandeel} oproep={oproep} toon={toon} herlees={herlees} meldOpen={meldGesprek} meldKaarten={meldKaarten} meldControle={meldControle} scherm={scherm}/>
    {pakket && <Cijferpakket aandeel={aandeel} cijfers={cijfers} prijs={prijs} periode={periode} sluit={() => toonPakket(false)}/>}
  </>;
}

/** Terug naar waar ik las, ook als de pagina daarvoor eerst haar cijfers moet laden. */
function naarPlek(plek: number, poging = 0) {
  requestAnimationFrame(() => {
    scrollTo({ top: plek, behavior: "instant" });
    if (Math.abs(scrollY - plek) > 1 && poging < 40) setTimeout(() => naarPlek(plek, poging + 1), 50);
  });
}
