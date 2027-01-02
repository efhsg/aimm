"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import { Aandeelpagina, adres } from "./aandeel";
import { Aandeelmenu } from "./aandeelmenu";
import { Aandelenlijst, Bovenrand } from "./aandelenlijst";
import { koersdatum, Koersregel, NIEUWER, standVan, Toelichting, Uitleg, zelfdeLijst, type Standen } from "./aandelenstand";
import styles from "./aandelen.module.css";
import { Positieknop, type Posities, type Positie } from "./bezit";
import { Bezitvenster, type Bezitconcept } from "./bezitvenster";
import { useKoersen, type Gelezen } from "./koersen";
import { Lijstvenster, type Lijstconcept } from "./lijstvenster";
import { Bijwerken } from "./bijwerken";
import { Importeren, type Resultaat } from "./csvimport";
import { Melding } from "./melding";
import { Beurs, Noteringen, type Groep, type Optie } from "./noteringen";
import { useOverzicht, type Aandeel, type Indeling, type Indelingen } from "./overzicht";
import { Vergelijking } from "./vergelijking";
import { update, vensterOvergenomen, voorHerladen } from "./versie";
import { haal } from "./toegang";
import { ofwel, ophaaldatum } from "./verdienkracht/notatie";

type Beurskeuze = { code: string; naam: string };
type Actie = { soort: "toevoegen"; /** Waarop de belegger al zocht. */ tekst?: string } | { soort: "wijzigen" | "verwijderen"; aandeel: Aandeel };

type Concept = {
  actie: Actie;
  tekst: string;
  beurs: string;
  groepen: Groep[];
  index: number;
  filter?: Beurskeuze;
  /** Na het toevoegen meteen een positie invoeren. */ metPositie: boolean;
};

type Uitkomst = { soort: "fout" | "info"; kop: string; tekst?: string };

const pad = "/api/v1/aandelen";

const WAAROM = { nieuw: "Nog niet opgevraagd.", bezig: "Bezig met ophalen.", mislukt: "Ophalen mislukt.", onbekend: "", bekend: "" };

/** De industrie, en zonder sector waarom die ontbreekt. */
function Industrie({ indeling }: { indeling: Indeling }) {
  return <>
    <dt>Industrie</dt><dd>{indeling.industrie ?? (indeling.sector ? `${indeling.bron} noemt geen industrie.` : "Ontbreekt")}</dd>
    {!indeling.sector && <><dt>Sector</dt><dd className={styles.regels}>Ontbreekt. {WAAROM[indeling.stand]} {indeling.reden}</dd></>}
  </>;
}

/** Per aandeel de indeling met haar ophaaldatum en de koersdatum. */
function Herkomst({ aandelen, standen, mislukt }: { aandelen: Aandeel[]; standen?: Standen; mislukt: boolean }) {
  return <details className={`${styles.uitleg} ${styles.herkomst}`}>
    <summary>Indeling · Herkomst per aandeel</summary>
    <p>De namen zijn die van de bron. Dezelfde industrie betekent nog niet dat twee ondernemingen vergelijkbaar zijn.</p>
    <table className="table">
      <thead><tr><th>Aandeel</th><th>Sector</th><th>Industrie</th><th>Bron van de indeling</th><th>Indeling opgehaald op</th><th>Koersdatum</th></tr></thead>
      <tbody>{aandelen.map(a => <tr key={a.id}>
        <th scope="row">{a.naam}</th>
        <td data-label="Sector">{a.indeling.sector ?? "Ontbreekt"}</td>
        <td data-label="Industrie">{a.indeling.industrie ?? "Ontbreekt"}</td>
        <td data-label="Bron van de indeling">{a.indeling.bron ?? "Ontbreekt"}</td>
        <td data-label="Indeling opgehaald op">{a.indeling.opgehaald_op ? ophaaldatum(a.indeling.opgehaald_op) : "Ontbreekt"}
          {a.indeling.opmerking && <><br/>{NIEUWER} {a.indeling.opmerking}</>}</td>
        <td data-label="Koersdatum">{koersdatum(standVan(standen, a), mislukt)}</td>
      </tr>)}</tbody>
    </table>
  </details>;
}

async function vraag(url: string, init?: RequestInit) {
  const antwoord = await haal(url, init);
  if (!antwoord.ok) throw new Error();
  if (antwoord.status !== 204) return antwoord.json();
}

/** Of de indeling dezelfde aandeelnummers kent. Een nummer te veel of te weinig betekent dat aandelen of lijsten elders zijn gewijzigd. */
const geldtVoor = ({ aandelen }: Indelingen, lijst: Aandeel[]) => aandelen.length === lijst.length && lijst.every(a => aandelen.includes(a.id));

export default function Start() {
  return <Suspense><Aandelen/></Suspense>;
}

function Aandelen() {
  const adresdelen = useSearchParams()!; // Alleen buiten de map app is dit leeg.
  const tabblad = (["prijs", "beslissing"] as const).find(naam => adresdelen.has(naam)) ?? "verdienkracht";
  const selectie = adresdelen.get(tabblad);
  const router = useRouter();
  const [lijst, zetLijst] = useState<Aandeel[]>();
  const [opgeslagen, zetOpgeslagen] = useState<Gelezen>();
  const [standfout, zetStandfout] = useState(false);
  const [gelezen, zetGelezen] = useState(0);
  const [poging, zetPoging] = useState(0);
  const [laden, zetLaden] = useState(true);
  const [laadfout, zetLaadfout] = useState(false);
  const [bestaand, zetBestaand] = useState<Aandeel>();
  /** Ontbreekt zolang de laatste lezing geen indeling gaf. */
  const [indeling, zetIndeling] = useState<Indelingen>();
  /** Ontbreekt zolang de laatste lezing geen posities gaf. */
  const [posities, zetPosities] = useState<Posities>();
  /** De lijsten, alleen als zij voor precies de getoonde aandelen gelden. */
  const lijsten = lijst && indeling && geldtVoor(indeling, lijst) ? indeling.lijsten : undefined;
  /** Telt elke wijziging van de lijsten, ook een onbevestigde: wat eerder is opgevraagd, geldt daarna niet meer. */
  const wijziging = useRef(0);
  const [lijstvenster, openLijstvenster] = useState(() => {
    const venster = update?.venster as Lijstconcept | undefined;
    return venster?.stap && !("bezitVan" in venster) ? venster : undefined;
  });
  const [bezitvenster, openBezit] = useState(() => {
    const venster = update?.venster as Bezitconcept | undefined;
    return venster?.bezitVan && venster;
  });
  const [concept, zetConcept] = useState(() => {
    const venster = update?.venster as Concept | undefined;
    return venster?.actie && venster;
  });
  const [actie, kies] = useState<Actie | undefined>(concept?.actie);
  function sluit() {
    zetConcept(undefined);
    kies(undefined);
  }
  const toevoegen = useRef<HTMLButtonElement>(null);
  const zoekveld = useRef<HTMLInputElement>(null);
  const mislukt = standfout || laadfout;
  const gekozen = lijst?.find(a => String(a.id) === selectie);
  const vergelijk = adresdelen.has("vergelijk");
  const [links, rechts] = ["vergelijk", "met"].map(deel => lijst?.find(a => String(a.id) === adresdelen.get(deel)));
  const vergeleken: [Aandeel, Aandeel] | undefined = vergelijk && links && rechts && links !== rechts ? [links, rechts] : undefined;
  // Alleen als Mijn aandelen zelf in beeld is. Een aandeel of een vergelijking werkt de koersen van de lijst niet bij.
  const importeren = adresdelen.get("importeren");
  const bijwerken = adresdelen.has("bijwerken");
  const opLijst = !gekozen && !vergeleken && importeren === null && !bijwerken;
  /** De laatste import: wat zij opleverde en waarmee zij te herhalen is. */
  const [resultaat, zetResultaat] = useState<Resultaat>();
  /** Met `herzien` het ISIN waarvan de verwerkte regels op die rekening een ander aandeel kunnen krijgen. */
  const importeer = (wat: number | "" | "opnieuw" = "", herzien?: string) => router.push(`/?importeren=${wat}${herzien ? `&herzien=${herzien}` : ""}`);
  const standen = useKoersen(lijst, opgeslagen, opLijst);
  const overzicht = useOverzicht(lijst, lijsten, posities, standen, mislukt, opLijst);

  // Terug op de lijst kan een opvraag intussen een sector hebben opgeleverd. Tot het antwoord blijft de vorige lijst staan.
  const geladen = !!lijst;
  useEffect(() => {
    if (!opLijst && geladen) return;
    const controller = new AbortController();
    zetLaden(true);
    const { signal } = controller, bij = wijziging.current;
    async function lees() {
      let rijen: Aandeel[] | undefined, indeling: Indelingen | undefined, bezit: Posities | undefined;
      try {
        rijen = await vraag(pad, { signal });
        // Pas na de aandelen: zo mist de indeling nooit een aandeel dat wel in beeld komt.
        [indeling, bezit] = await Promise.all(["lijsten", "bezit"].map(naam => vraag(`/api/v1/${naam}`, { signal }).catch(() => undefined)));
      } catch { /* wat ontbreekt, is niet gelezen */ }
      if (signal.aborted) return;
      // Intussen gewijzigd: een deel hiervan is ouder dan die wijziging.
      if (bij !== wijziging.current) return zetPoging(n => n + 1);
      // Zonder nieuwe indeling vervalt de vorige: elders kan zij zijn gewijzigd. De gekozen lijst blijft onthouden.
      // Verschillen de aandelen binnen één lezing, dan geldt de indeling als niet gelezen, zodat het herlezen eindigt.
      zetIndeling(rijen && indeling && geldtVoor(indeling, rijen) ? indeling : undefined);
      zetPosities(bezit);
      zetLaadfout(!rijen);
      if (rijen) {
        zetLijst(vorige => JSON.stringify(vorige) === JSON.stringify(rijen) ? vorige : rijen);
        zetGelezen(n => n + 1);
      }
      zetLaden(false);
    }
    lees();
    return () => controller.abort();
  }, [poging, opLijst]);

  // Zolang een opvraag loopt of de prijs wordt aangevuld, volgt de lijst vanzelf.
  const wacht = opLijst && !!lijst?.some(a => {
    const stand = standVan(standen, a);
    return a.indeling.stand === "bezig" || stand?.kwaliteit?.status === "bezig" || stand?.aanvullen;
  });
  useEffect(() => {
    // Eerst de standen van deze lezing: een volgende breekt haar af en zo komt op een drukke server geen enkele uitkomst binnen.
    if (!wacht || laden || !standfout && opgeslagen?.bij !== gelezen) return;
    const timer = setTimeout(() => zetPoging(n => n + 1), 5000);
    return () => clearTimeout(timer);
  }, [wacht, laden, standfout, opgeslagen, gelezen]);

  // Bij het openen van de lijst vervalt wat eerder is gelezen: een besluit of koers kan intussen zijn gewijzigd.
  useEffect(() => zetOpgeslagen(undefined), [opLijst]);
  // Na elk antwoord met de lijst en na elke wijziging. Tijdens het lezen blijft staan wat bij dezelfde notering hoort.
  useEffect(() => {
    if (!lijst || !opLijst) return;
    const controller = new AbortController(), op = performance.now();
    vraag(`${pad}/standen`, { signal: controller.signal }).then((rijen: Standen) => {
      if (controller.signal.aborted) return;
      zetOpgeslagen({ standen: rijen, op, bij: gelezen });
      zetStandfout(false);
      // In een ander venster gewijzigd: lees de lijst opnieuw, daarna volgen de standen.
      if (!zelfdeLijst(rijen, lijst)) zetPoging(n => n + 1);
    }).catch(() => {
      if (controller.signal.aborted) return;
      zetOpgeslagen(undefined);
      zetStandfout(true);
    });
    return () => controller.abort();
  }, [gelezen, lijst]);

  function klaar(aandeel: Aandeel, nieuw?: boolean, metPositie?: boolean) {
    if (!lijst) return;
    // Een verkocht aandeel dat uit beeld was, gaat weer open; wat in beeld staat, krijgt een melding.
    const terug = nieuw === false && posities?.aandelen[aandeel.id]?.status === "gesloten";
    const verwijderen = actie?.soort === "verwijderen";
    const rest = lijst.filter((rij) => rij.isin !== aandeel.isin);
    if (verwijderen) {
      zetLijst(rest);
      wijziging.current++;
      toevoegen.current?.focus();
    } else if (rest.length === lijst.length) {
      zetLijst([...lijst, aandeel]);
    } else {
      zetLijst(lijst.map((rij) => rij.isin === aandeel.isin ? aandeel : rij));
    }
    zetBestaand(nieuw === false && !terug && !metPositie ? aandeel : undefined);
    // Een nieuw of weer gevolgd aandeel heeft een andere stand dan de laatste lezing.
    if (nieuw || terug) naBezit(aandeel.id);
    if (metPositie) openBezit({ bezitVan: aandeel, stap: { soort: nieuw || !posities?.aandelen[aandeel.id]?.geboekt ? "boeken" : "transacties" }, direct: nieuw });
    else if (nieuw || terug) router.push(adres("verdienkracht", aandeel.id));
    sluit();
  }

  /** Het antwoord op een wijziging, of niets als dat ontbreekt: dan geldt geen indeling tot zij opnieuw is gelezen. */
  function naWijziging(nieuw?: Indelingen) {
    wijziging.current++;
    zetIndeling(nieuw);
    if (!nieuw) zetPoging(n => n + 1);
  }
  /** De nieuwe stand van één aandeel, of niets als die niet te lezen was. Stoppen met volgen wijzigt ook de lijsten; daarom volgt altijd een nieuwe lezing. */
  function naBezit(id: number, nieuw?: Positie) {
    wijziging.current++;
    if (nieuw) zetPosities(vorige => vorige && { ...vorige, aandelen: { ...vorige.aandelen, [id]: nieuw } });
    zetPoging(n => n + 1);
  }
  // De aandelen of de indeling zijn elders gewijzigd: lees ze samen opnieuw. Die lezing geeft een passende indeling of geen, en herhaalt zich dus niet.
  useEffect(() => {
    if (opLijst && lijst && indeling && !lijsten) zetPoging(n => n + 1);
  }, [lijst, indeling]);
  // Verdween met de wijziging ook het vlak met de knop die het venster opende, dan gaat de cursor na het sluiten naar het zoekveld.
  useEffect(() => {
    if (lijstvenster || bezitvenster) return () => { if (document.activeElement === document.body) zoekveld.current?.focus({ preventScroll: true }); };
  }, [lijstvenster, bezitvenster]);

  if (gekozen) return <Aandeelpagina key={gekozen.id + ":" + gekozen.code} aandeel={gekozen} tabblad={tabblad} lijst={lijst!}/>;

  if (vergeleken) return <Vergelijking key={vergeleken.map(a => a.id + ":" + a.code).join("-")}
    aandelen={vergeleken} lijst={lijst!}/>;

  if (importeren !== null) return <Importeren key={`${importeren} ${adresdelen.get("herzien") ?? ""}`} hervat={Number(importeren) || undefined} herzien={adresdelen.get("herzien") ?? undefined} vorige={importeren === "opnieuw" ? resultaat?.vorige : undefined}
    klaar={nieuw => { zetResultaat(nieuw); router.push("/"); }} sluit={() => router.push("/")}/>;

  if (bijwerken) return <Bijwerken klaar={nieuw => { zetResultaat(nieuw); router.push("/"); }} sluit={() => router.push("/")}/>;

  const rijen = (aandelen: Aandeel[]) => aandelen.map(a => ({ naam: a.naam, stand: standVan(standen, a) }));
  return (
    <section>
      <Bovenrand o={overzicht} veld={zoekveld} geladen={!!lijst} beheer={() => openLijstvenster({ stap: { soort: "beheren" } })} toevoegen={<div className={styles.toevoegen}>
        <button ref={toevoegen} disabled={!lijst} className="btn-primary" aria-label="Aandeel toevoegen" onClick={() => kies({ soort: "toevoegen" })}>
          + Aandeel
        </button>
        <button type="button" disabled={!lijst} onClick={() => router.push("/?bijwerken")}>Portefeuille bijwerken</button>
        <button type="button" disabled={!lijst} onClick={() => importeer()}>CSV importeren</button>
      </div>}/>
      {resultaat && <Melding soort="info" kop="Import bevestigd." knop={resultaat.vorige && <button type="button" onClick={() => importeer("opnieuw")}>Dezelfde bestanden opnieuw controleren</button>}>{resultaat.tekst}</Melding>}
      {posities?.open.map(r => <Melding key={r.id} soort="info" kop={`${r.broker} · ${r.naam}: ${r.open} ${r.open === 1 ? "bronregel" : "bronregels"} nog te controleren.`}
        knop={<button type="button" onClick={() => importeer(r.id)}>Controle hervatten</button>}>
        {r.zonder_aandeel > 0 && `De rekening is onvolledig: ${r.zonder_aandeel === 1 ? "1 regel is" : `${r.zonder_aandeel} regels zijn`} nog niet aan een aandeel toe te wijzen.`}
        {r.kandidaten.map(k => <span key={k.tekst} className={styles.kandidaten}>{k.aandelen.length ? `“${k.tekst}” kan ${ofwel.format(k.aandelen.map(a => `${a.naam ?? a.isin}${a.code ? ` (${a.code})` : ""}`))} zijn.` : `Bij “${k.tekst}” is nog geen kandidaat gevonden.`}{!k.volledig && " De zoekactie is niet voltooid; er kan een kandidaat ontbreken."}</span>)}</Melding>)}
      {posities?.gaten.map(r => <Melding key={r.id} soort="info" kop={`${r.broker} · ${r.naam}: niet elke periode is aangeleverd.`}
        knop={<button type="button" onClick={() => importeer()}>Export toevoegen</button>}>{r.teksten.join(" ")} Transacties uit die dagen kunnen ontbreken.</Melding>)}
      {!lijst && !laadfout && <p role="status" className="muted">Aandelen laden…</p>}
      {laadfout && <Melding soort="fout" kop="Laden mislukt."
        knop={<button onClick={() => zetPoging(poging + 1)}>{laden ? "Laden…" : "Opnieuw proberen"}</button>}>Er is niets gewijzigd.</Melding>}
      {vergelijk && lijst && <Melding soort="info" kop="Deze vergelijking is niet te tonen.">Kies twee verschillende aandelen die in Mijn aandelen staan.</Melding>}
      {bestaand && <Melding soort="info" kop={`${bestaand.naam} staat al in Mijn aandelen.`}>
        Notering: {bestaand.ticker} · {bestaand.beursnaam ?? bestaand.beurs} · {bestaand.valuta}.
      </Melding>}
      {standfout && !!lijst?.length && <Melding soort="info" kop="Koersen, rendementen en beslissingen zijn niet geladen."
        knop={<button onClick={() => zetPoging(poging + 1)}>{laden ? "Laden…" : "Opnieuw proberen"}</button>}>Je aandelen staan er wel.</Melding>}
      {lijst && !indeling && <Melding soort="fout" kop="Je lijsten zijn niet geladen."
        knop={<button onClick={() => zetPoging(poging + 1)}>{laden ? "Laden…" : "Opnieuw proberen"}</button>}>Je aandelen staan er wel, zonder indeling.</Melding>}
      {lijst && !posities && <Melding soort="fout" kop="Je posities zijn niet geladen."
        knop={<button onClick={() => zetPoging(poging + 1)}>{laden ? "Laden…" : "Opnieuw proberen"}</button>}>Je aandelen staan er wel. Of je ze bezit, is nu niet bekend.</Melding>}
      {lijst?.length === 0 && <div className="card card-b">Je hebt nog geen aandelen toegevoegd. Voeg er een toe, of haal je transacties op met CSV importeren.</div>}
      {!!lijst?.length && <>
        <Aandelenlijst o={overzicht} veld={zoekveld} standen={standen} mislukt={mislukt} voegToe={tekst => kies({ soort: "toevoegen", tekst })}
          positie={a => <Positieknop aandeel={a} positie={posities?.aandelen[a.id]} filter={overzicht.positie} open={() => openBezit({ bezitVan: a, stap: { soort: "transacties" } })}/>}
          menu={(a, plek, groep) => <Aandeelmenu plek={plek} naam={a.naam} lijst={groep} acties={[
            ["Transacties", "van", () => openBezit({ bezitVan: a, stap: { soort: "transacties" } })],
            ["Lijsten", "van", () => openLijstvenster({ stap: { soort: "indelen", aandeel: a } })],
            ["Beursnotering wijzigen", "voor", () => kies({ soort: "wijzigen", aandeel: a })],
            ...!posities?.aandelen[a.id]?.geboekt ? [["Verwijderen uit Mijn aandelen", "van", () => kies({ soort: "verwijderen", aandeel: a })] as [string, string, () => void]]
              : posities.aandelen[a.id]!.status === "gesloten" && (posities.aandelen[a.id]!.volgen || lijsten?.some(l => l.aandelen.includes(a.id))) ? [["Stoppen met volgen", "van", () => openBezit({ bezitVan: a, stap: { soort: "stoppen" } })] as [string, string, () => void]] : [],
          ]}>
            <dt>ISIN</dt><dd><code>{a.isin}</code></dd>
            <dt>Beurs</dt><dd><Beurs naam={a.beursnaam} code={a.beurs}/></dd>
            <dt>Valuta</dt><dd>{a.valuta}</dd>
            <Industrie indeling={a.indeling}/>
            <dt>Lijsten</dt><dd>{!lijsten ? "Niet geladen" : lijsten.filter(l => l.aandelen.includes(a.id)).map(l => l.naam).join(" · ") || "Zonder lijst"}</dd>
            {["open", "onbekend"].includes(posities?.aandelen[a.id]?.status ?? "") && <><dt>Verwijderen</dt><dd>Kan niet zolang de positie open is of niet vaststaat.</dd></>}
            <Toelichting stand={standVan(standen, a)}/>
          </Aandeelmenu>}/>
        {overzicht.aantal > 0 && <div className={styles.voet}>
          <Koersregel rijen={rijen(overzicht.rijen)}/>
          <Uitleg rijen={rijen(overzicht.alle)} tabel={overzicht.tabel}/>
          <Herkomst aandelen={overzicht.alle} standen={standen} mislukt={mislukt}/>
        </div>}
      </>}
      {lijst && actie && <Venster actie={actie} concept={concept} sluit={sluit} klaar={klaar}/>}
      {lijst && lijstvenster && <Lijstvenster begin={lijstvenster} lijsten={lijsten} klaar={naWijziging}
        sluit={() => openLijstvenster(undefined)}/>}
      {lijst && bezitvenster && <Bezitvenster begin={bezitvenster} klaar={nieuw => naBezit(bezitvenster.bezitVan.id, nieuw)} sluit={() => openBezit(undefined)} herzie={rekening => importeer(rekening, bezitvenster.bezitVan.isin)}
        lijsten={!lijsten ? "Lijsten niet geladen" : lijsten.filter(l => l.aandelen.includes(bezitvenster.bezitVan.id)).map(l => l.naam).join(" · ") || "Zonder lijst"}/>}
    </section>
  );
}

function Venster({ actie, concept, sluit, klaar }: {
  concept?: Concept;
  actie: Actie;
  sluit: () => void;
  klaar: (aandeel: Aandeel, nieuw?: boolean, metPositie?: boolean) => void;
}) {
  const dialoog = useRef<HTMLDialogElement>(null);
  const huidig = actie.soort === "toevoegen" ? undefined : actie.aandeel;
  const verwijderen = actie.soort === "verwijderen";
  const [groepen, toon] = useState<Groep[]>(concept?.groepen ?? []);
  const [keuze, kies] = useState<Optie | undefined>(() => concept?.groepen.flatMap(g => g.opties)[concept.index]);
  const [zoeken, zetZoeken] = useState(false);
  const [bezig, zetBezig] = useState(false);
  const [uitkomst, meld] = useState<Uitkomst | undefined>(concept && {
    soort: "info", kop: "AIMM is bijgewerkt.",
    tekst: !huidig && !concept.groepen.length ? "Kies Zoeken om verder te gaan." : "Controleer je keuze en bevestig de actie.",
  });
  const [metPositie, zetMetPositie] = useState(concept?.metPositie ?? false);
  const [beurzen, zetBeurzen] = useState<Beurskeuze[]>([]);
  const [beursfout, zetBeursfout] = useState(false);
  const [filter, zetFilter] = useState<Beurskeuze | undefined>(concept?.filter);
  const [beurscode, zetBeurscode] = useState(concept?.beurs ?? "");

  useEffect(() => {
    function bewaar(event: Event) {
      const tekst = dialoog.current?.querySelector<HTMLInputElement>("#tekst")?.value ?? "";
      const opties = groepen.flatMap(g => g.opties);
      (event as CustomEvent).detail.venster = {
        actie, tekst, beurs: beurscode, groepen, index: keuze ? opties.indexOf(keuze) : -1, filter, metPositie,
      } satisfies Concept;
    }
    window.addEventListener(voorHerladen, bewaar);
    vensterOvergenomen();
    return () => window.removeEventListener(voorHerladen, bewaar);
  }, [actie, beurscode, groepen, keuze, filter, metPositie]);

  // De gevulde knop wijst steeds de volgende stap aan: zoeken, en na een keuze afronden.
  const kiesbaar = groepen.some(g => g.opties.some(o => o.bewijs));
  // Eén zoekopdracht geeft elke treffer zonder ISIN dezelfde uitleg.
  const uitleg = groepen.find(g => g.uitleg)?.uitleg;

  async function zoek(tekst: string, signal?: AbortSignal, beurs?: Beurskeuze) {
    zetZoeken(true);
    meld(undefined);
    kies(undefined);
    toon([]);
    zetFilter(beurs);
    const query = new URLSearchParams(huidig ? { id: String(huidig.id) } : { tekst, ...(beurs && { beurs: beurs.code }) });
    try {
      const resultaat: Groep[] = await vraag(`${pad}/zoeken?${query}`, { signal });
      if (signal?.aborted) return;
      toon(resultaat);
      const keuzes = resultaat.flatMap(g => g.opties.filter(o => o.bewijs));
      // Naast een treffer zonder bewijs is de enige keuze niet vanzelf de bedoelde, zoals GOOGL bij zoeken op GOOG.
      if (keuzes.length === 1 && resultaat.every(g => g.isin)) kies(keuzes[0]);
      if (huidig && !keuzes.length && !resultaat.some(g => g.uitleg)) {
        meld({ soort: "info", kop: "Geen andere notering beschikbaar voor dit aandeel." });
      } else if (!resultaat.length) {
        meld({ soort: "info", kop: "Geen aandelen gevonden.", tekst: beurs
          ? `Gekozen beurs: ${beurs.naam}. Kies Alle beurzen of probeer een andere zoekterm.`
          : "Probeer een andere zoekterm." });
      }
    } catch {
      if (!signal?.aborted) meld({ soort: "fout", kop: "Zoeken mislukt.", tekst: "Probeer het later opnieuw." });
    } finally {
      if (!signal?.aborted) zetZoeken(false);
    }
  }

  useEffect(() => {
    const venster = dialoog.current!;
    venster.showModal();
    const controller = new AbortController();
    if (actie.soort === "wijzigen" && !concept?.groepen.length) zoek(actie.aandeel.isin, controller.signal);
    if (actie.soort === "toevoegen") {
      vraag("/api/v1/beurzen", { signal: controller.signal }).then(zetBeurzen)
        .catch(() => { if (!controller.signal.aborted) zetBeursfout(true); });
    }
    return () => {
      controller.abort();
      venster.close();
    };
  }, [actie, concept]);

  async function bevestig() {
    zetBezig(true);
    meld(undefined);
    let reden = "Probeer het opnieuw.";
    try {
      const url = huidig ? `${pad}/${huidig.id}` : pad;
      if (actie.soort === "verwijderen") {
        const antwoord = await haal(url, { method: "DELETE" });
        if (!antwoord.ok) {
          const { detail } = await antwoord.json();
          if (typeof detail === "string") reden = detail;
          throw new Error();
        }
        dialoog.current?.close();
        klaar(actie.aandeel);
      } else if (keuze) {
        const resultaat = await vraag(url, {
          method: huidig ? "PUT" : "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ notering: keuze.notering, bewijs: keuze.bewijs, ...!huidig && { met_positie: metPositie } }),
        });
        dialoog.current?.close();
        klaar(resultaat.aandeel, resultaat.nieuw, !huidig && metPositie);
      }
    } catch {
      meld({ soort: "fout", kop: verwijderen ? "Verwijderen mislukt." : "Opslaan mislukt.", tekst: reden });
      zetBezig(false);
    }
  }

  return (
    <dialog ref={dialoog} className={styles.venster} aria-labelledby="titel"
      onCancel={(event) => {
        // Zelf sluiten vóór het venster verdwijnt: anders krijgt de knop die het opende de focus niet terug.
        event.preventDefault();
        if (bezig) return;
        dialoog.current?.close();
        sluit();
      }}>
      <h2 id="titel">{verwijderen ? `${huidig?.naam} verwijderen uit Mijn aandelen?`
        : huidig ? "Beursnotering wijzigen" : "Aandeel toevoegen"}</h2>
      {huidig ? <>
        {!verwijderen && <strong>{huidig.naam} · {huidig.isin}</strong>}
        <p>Huidig · {huidig.ticker} · <Beurs naam={huidig.beursnaam} code={huidig.beurs}/> · {huidig.valuta}</p>
        {verwijderen && <p>Hiermee verdwijnt dit aandeel ook uit alle persoonlijke lijsten.</p>}
      </> : <form className={styles.zoekvak} onSubmit={(event) => {
        event.preventDefault();
        const invoer = new FormData(event.currentTarget);
        const tekst = String(invoer.get("tekst")).trim();
        const beurs = beurzen.find(b => b.code === invoer.get("beurs"));
        if (tekst && !zoeken && !bezig) zoek(tekst, undefined, beurs);
      }}>
        <div className={styles.zoekterm}>
          <label htmlFor="tekst">Naam, ticker of ISIN</label>
          <input id="tekst" name="tekst" defaultValue={concept?.tekst ?? (actie.soort === "toevoegen" ? actie.tekst : undefined)} autoComplete="off" required disabled={bezig}/>
        </div>
        <div className={styles.beurs}>
          <label htmlFor="beurs">Beurs</label>
          <select id="beurs" name="beurs" value={beurscode} onChange={e => zetBeurscode(e.target.value)} disabled={bezig}>
            <option value="">Alle beurzen</option>
            {beurzen.map(b => <option key={b.code} value={b.code}>{b.naam}</option>)}
          </select>
        </div>
        <button className={kiesbaar ? undefined : "btn-primary"} disabled={zoeken || bezig}>Zoeken</button>
      </form>}
      {beursfout && <Melding soort="info" kop="Beurzenlijst niet geladen.">Je zoekt op alle beurzen.</Melding>}
      {zoeken && <p role="status" className="muted">Zoeken…</p>}
      {filter && !!groepen.length &&
        <p className="status-line">Gekozen beurs: {filter.naam}.
          {!groepen.every(g => g.opties.some(o => o.primair)) && " De primaire notering kan op een andere beurs staan."}</p>}
      {groepen.some(g => g.opties.some(o => o.primair)) &&
        <p className="status-line">EODHD bepaalt wat primair is. Dat is niet altijd de grootste beurs; bekijk ook de andere noteringen.</p>}
      <div className={styles.resultaten}>
        {groepen.map((groep, index) => (
          <Noteringen key={index} groep={groep} alles={!!huidig} bezig={bezig} keuze={keuze} kies={kies}/>
        ))}
      </div>
      {uitleg && <Melding soort="info" kop={kiesbaar ? "Niet elke notering is te kiezen." : "Nog geen notering te kiezen."}>{uitleg}</Melding>}
      {uitkomst && <Melding soort={uitkomst.soort} kop={uitkomst.kop}>{uitkomst.tekst}</Melding>}
      {!huidig && kiesbaar && <label className={styles.metpositie}><input type="checkbox" checked={metPositie} disabled={bezig} onChange={e => zetMetPositie(e.target.checked)}/>
        <span>Direct een positie invoeren</span></label>}
      <div className={styles.acties}>
        <button disabled={bezig} onClick={() => { dialoog.current?.close(); sluit(); }}>Annuleren</button>
        {(huidig || kiesbaar) && <button className={verwijderen ? "btn-danger" : keuze ? "btn-primary" : undefined}
          disabled={bezig || (!verwijderen && !keuze)} onClick={bevestig}>
          {verwijderen ? "Verwijderen" : huidig ? "Opslaan" : "Toevoegen"}
        </button>}
      </div>
    </dialog>
  );
}
