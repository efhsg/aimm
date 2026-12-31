import { ophaaldatum } from "../verdienkracht/notatie";
import { vervang } from "./antwoord";
import { bestek } from "./basis";
import { cijfernaam, waardetekst, type Cijfer } from "./cijfers";
import type { Beurt, Vast } from "./gegevens";
import { uitvoering } from "./modelkeuze";
import { gelezenVan, herkomstVan, ongelezenVan, paginaVan, UITTREKSEL } from "./raadpleging";

/** Een intern adres dat geen link werd, zoals in een vraag, een codeblok of een afgebroken antwoord. */
const zonderAdres = (tekst: string) => vervang(tekst, [...tekst.matchAll(/\[([^\]\n]*)\]\(aimm:[^)\s]*\)?/g)]
  .map(({ 0: link, 1: door = "", index }) => ({ begin: index, eind: index + link.length, door }))).replace(/aimm:[\w-]*/g, "interne verwijzing");

/** Een antwoord dat buiten AIMM op zichzelf staat. Alles komt uit deze beurt en de cijfers die daarbij zijn vastgelegd. */
export function antwoordkopie({ beurt: b, dienst, tegenvraag, antwoord, stand, vast, fout, verwijst, cijfers }: {
  beurt: Beurt; dienst: string; /** De vraag van de specialist waarop dit bericht antwoordt. */ tegenvraag?: string;
  /** Het antwoord als Markdown, met de toevoegingen van AIMM. */ antwoord: string;
  /** Alleen bij een antwoord dat niet volledig is. */ stand?: string;
  /** De vastgelegde cijfers, of waarom zij nog niet zijn gelezen. */ vast?: Vast; fout: string;
  /** Of het antwoord naar cijfers verwijst. */ verwijst: boolean; /** De bevestigde cijfers. */ cijfers: Cijfer[];
}) {
  const basis = vast?.basis?.inhoud, reden = vast?.fout || fout || "AIMM had de vastgelegde cijfers van deze vraag nog niet gelezen.";
  const gelezen = basis && bestek(basis, b.periode);
  const delen: (string | false | null | undefined)[] = [
    `# Antwoord van AI-rol ${b.rol}${basis ? ` over ${basis.aandeel.naam}` : ""}`,
    [
      ...basis && gelezen ? [`Bedrijf: ${basis.aandeel.naam}`, `Notering: ${basis.aandeel.ticker} · ${basis.aandeel.beursnaam ?? basis.aandeel.beurs}`,
        `Periode: ${gelezen.periode}`, `Peildata: ${gelezen.peildata}`]
        : [`Periode: ${b.periode} jaar`, `Ontbreekt: bedrijf, notering, boekjaren, ophaaldatum van de jaarcijfers en koersdatum. Reden: ${reden}`],
      `AI-rol: ${b.rol}`, `Dienst: ${dienst} · ${uitvoering(b, dienst)}`, `Datum van het antwoord: ${ophaaldatum(b.gewijzigd_op, "short")}`,
    ].map(regel => `- ${regel}`).join("\n"),
    "## Mijn vraag",
    tegenvraag && `Antwoord op de tegenvraag “${tegenvraag}”`,
    b.vraag,
    "## Antwoord",
    stand && `**${stand} · Dit antwoord is niet volledig.**`,
    antwoord,
    b.tegenvraag && `**Tegenvraag van de specialist:** ${b.tegenvraag.vraag}`,
    b.tegenvraag && b.tegenvraag.opties.length > 0 && `Mogelijke antwoorden: ${b.tegenvraag.opties.join(" · ")}`,
    "## Gebruikte cijfers",
    verwijst && !vast ? `De getallen in dit antwoord zijn nog niet gecontroleerd. ${reden}`
      : cijfers.map(c => `- ${cijfernaam(c)}: ${waardetekst(c)}`).join("\n") || "AIMM kon geen getal in dit antwoord bevestigen.",
    b.raadpleging && "## Geopende webpagina's",
    b.raadpleging && (b.raadpleging.paginas.map(p => `- ${herkomstVan(p)}: ${paginaVan(p)}, geopend ${ophaaldatum(p.geopend_op, "short")}, ${gelezenVan(p) && `${gelezenVan(p)}, `}${p.url}`).join("\n") || "Geen."),
    b.raadpleging?.paginas.some(p => p.uittreksel) && UITTREKSEL,
    !!b.raadpleging?.ongelezen?.length && `Opgevraagd, maar niet gelezen: ${b.raadpleging.ongelezen.map(ongelezenVan).join(" · ")}`,
    !!b.raadpleging?.zoekopdrachten.length && `Gezocht op: ${b.raadpleging.zoekopdrachten.map(z => `“${z}”`).join(" · ")}`,
    "## Let op",
    `Een AI-antwoord kan fouten bevatten. AIMM keurt de uitleg niet en controleert webpagina's niet.${cijfers.length ? " AIMM heeft alleen de cijfers onder Gebruikte cijfers bij hun verwijzing bevestigd. "
      + "Achter zo'n getal noemt AIMM de post. Of de zin die post goed omschrijft, beoordeel je zelf. "
      + "Getallen zonder verwijzing zijn niet gecontroleerd, ook als dezelfde waarde in de lijst staat." : ""}`,
  ];
  return zonderAdres(delen.filter(Boolean).join("\n\n")) + "\n";
}
