"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

from dataclasses import replace
from datetime import UTC, datetime

from ..brondata import Bronbestand, Levering, kies
from .identificatie import KOPPELING, ZOEKEN, Identificatie, gekoppelde_lei, identificatie, noemt_isin, notering as _notering, opgehaald_op, sec_bron
from .lezers import identificatie as lezer
from .lezers.brokercsv import Onbekend
from .lezers.degiro import degiro
from .lezers.esef import register
from .lezers.eurex import berichten as beursberichten
from .lezers.ing import ing
from . import banken, bedrijfsindeling, boekwaarde, geplaatst, grondslag, historie, ondernemingen, overname, per_aandeel, sec_kandidaat, verslagnieuws, verslagtekst, verzekeraars, voor_esef, xbrl
from .prijs import (EENHEID, HANDEL, KOERS, SPLITSINGEN, bronkern, bronnen as prijsbronnen, controleer as controleer_prijsbron, koersbegin, loopt_achter, normaliseer as normaliseer_prijs,
                    onvolledig as prijsbron_onvolledig)
from .rente import bron as rentebron, controleer as controleer_rente

# De verdeling naar model. Elk model beslist zelf wat het extra vraagt of weglaat.
_MODELLEN = {"onderneming": ondernemingen, "bank": banken, "verzekeraar": verzekeraars}

# Per broker de lezer van zijn overzichten.
_OVERZICHTEN = {"DEGIRO": degiro, "ING": ing}


def lees_overzicht(broker, inhoud: bytes):
    """Het soort overzicht, het rekeningkenmerk als de broker dat levert, en de bronregels. Een portefeuilleoverzicht noemt ook
    zijn `datum`, als die in het bestand staat. ValueError met uitleg als dit geen ondersteund overzicht is."""
    if broker not in _OVERZICHTEN:
        raise ValueError(f"Import van {broker} is nog niet mogelijk.")
    return _OVERZICHTEN[broker](inhoud)


def herken_overzicht(inhoud: bytes):
    """Als `lees_overzicht`, met de `broker` waarvan de inhoud is. De naam van het bestand telt niet."""
    for broker, lees in _OVERZICHTEN.items():
        try:
            return {"broker": broker, **lees(inhoud)}
        except Onbekend:
            continue
    raise ValueError("AIMM herkent dit bestand niet als een van de Nederlandstalige CSV’s van DEGIRO of ING.")


def identiteit(bestanden: dict[str, Bronbestand], isin=None, code=None, bevestiging: Levering | None = None):
    """De identificatie uit de bestanden van het verzoek. Met een bevestigende levering geeft die, getoetst
    aan haar eigen verzoek, de LEI bij dezelfde CIK; anders is de koppeling onzeker."""
    kenmerken = _identiteit(bestanden, isin, code)
    if not bevestiging or kenmerken.fout:
        return kenmerken
    koppeling = _identiteit(bevestiging.bestanden, bevestiging.isin, bevestiging.code)
    if koppeling.fout or not koppeling.lei or not kenmerken.cik or kenmerken.lei or koppeling.cik != kenmerken.cik:
        return replace(kenmerken, cik=None, lei=None,
                       fout="De vastgelegde koppeling van de CIK aan een LEI bevestigt deze identificatie niet.")
    return replace(kenmerken, lei=koppeling.lei)


def bevestigt(levering: Levering):
    """De sleutels die de eigen identificatie van deze levering naast haar onderneming bevestigt.
    Een overgenomen bevestiging is geen nieuw bewijs."""
    kenmerken = _identiteit(levering.bestanden, levering.isin, levering.code)
    return sorted(voorgangers(kenmerken)) if kenmerken.onderneming == levering.onderneming else []


def kan_bevestigen(sleutel):
    """Of een levering onder deze sleutel een koppeling kan bevestigen: alleen onder een LEI. Zo hoeft de aanroeper
    de identificatie van de andere leveringen niet te lezen."""
    return lezer.sleutelsoort(sleutel) == "LEI"


def voorlopig(sleutel):
    """Of dit een geïsoleerde sleutel is, die wijkt zodra bij hetzelfde ISIN een onderneming is bevestigd."""
    return lezer.sleutelsoort(sleutel) == "ISIN"


def _identiteit(bestanden, isin=None, code=None):
    try:
        kenmerken = identificatie(bestanden, isin, code)
    except (AttributeError, KeyError, TypeError, ValueError):
        return Identificatie("", None, "Ongeldige bronidentificatie voor dit aandeel.")
    if "SEC" in bestanden and not kenmerken.fout:
        try:
            sec_bron(bestanden["SEC"], kenmerken.cik)
        except ValueError as fout:
            return replace(kenmerken, cik=None, fout=str(fout))
    if "GLEIF" in bestanden and not kenmerken.fout:
        try:
            nummers = lezer.gleif(bestanden["GLEIF"].inhoud)
            if nummers:
                lei, = nummers
            elif "FIRDS" in bestanden:
                verwacht = lezer.isin(isin) if isin else lezer.eodhd(bestanden["EODHD"].inhoud).isin
                regels = lezer.firds(bestanden["FIRDS"].inhoud)
                if any(nummer != verwacht for nummer, _ in regels):
                    raise ValueError
                nummers = {lei for _, lei in regels if lei}
                if not nummers:
                    return kenmerken
                lei, = nummers
            else:
                return kenmerken
            return replace(kenmerken, lei=lei)
        except (KeyError, TypeError, ValueError, AttributeError):
            return replace(kenmerken, cik=None, fout="Geen eenduidige LEI bij dit ISIN.")
    return kenmerken


def indeling(levering: Levering):
    """De indeling die voor deze levering geldt, met haar bron en ophaaldatum en twee oordelen die los van elkaar staan:

    - `isin`: EODHD koppelt foutloos precies het gevraagde ISIN aan de notering. Dat volstaat voor dit aandeel, wat andere
      registers of de koppeling voor de jaarcijfers ook zeggen, en bewijst niets over een ander ISIN.
    - `bevestigd`: alle identificatiebestanden samen bevestigen de onderneming, dus ook haar andere noteringen.

    `reden` zegt waarom de onderneming niet is bevestigd, `open` waarom de sector openblijft en `waarschuwing` waarom een eerdere indeling geldt."""
    kenmerken = identiteit(levering.bestanden, levering.isin, levering.code, levering.bevestiging)
    bevestigd = not kenmerken.fout and kenmerken.onderneming == levering.onderneming
    try:
        gevonden, eigen = bedrijfsindeling.indeling(levering.bestanden), noemt_isin(levering.bestanden, levering.isin, levering.code)
    except (AttributeError, KeyError, TypeError, ValueError):
        gevonden, eigen = None, False
    return {"isin": eigen, "bevestigd": bevestigd, "model": kenmerken.model, **({
        "bron": gevonden.bron, "opgehaald_op": gevonden.opgehaald_op.isoformat(), "sector": gevonden.sector, "industrie": gevonden.industrie,
        "open": gevonden.open or (None if gevonden.sector else f"{gevonden.bron} noemt geen sector."), "waarschuwing": gevonden.waarschuwing} if gevonden else {
        "bron": None, "opgehaald_op": None, "sector": None, "industrie": None, "open": "De levering bevat geen indeling.", "waarschuwing": None}),
            "reden": None if bevestigd else kenmerken.fout or "De bronnen bevestigen de onderneming niet."}


def kies_indeling(leveringen):
    """De indeling van een aandeel uit de nieuwste levering die het aandeel of zijn onderneming bevestigt, of None zonder leveringen. Een
    levering waaruit een rekenmodel volgt gaat voor: een mislukte verversing verdringt de gebruikte indeling niet. Zonder bevestiging
    blijft de sector open, met de `reden` bij de nieuwste levering. `leveringen` noemt per levering `id`, `opgehaald_op` van haar
    koppeling bij EODHD, `eigen` (gevraagd voor het ISIN van dit aandeel) en `indeling` (None als het bestand niet te lezen is)."""
    telt = [v for v in leveringen if (i := v["indeling"]) and (i["bevestigd"] or v["eigen"] and i["isin"])]
    keuze = max(telt or leveringen, default=None, key=lambda v: (bool(telt and v["indeling"]["model"]), v["opgehaald_op"], v["id"]))
    if keuze is None:
        return None
    gekozen = keuze["indeling"] or {}
    uit = {"id": keuze["id"], "gekoppeld_op": keuze["opgehaald_op"], "bevestigd": bool(telt)}
    if not telt:
        return {**uit, **dict.fromkeys(("bron", "opgehaald_op", "sector", "industrie", "waarschuwing")), "reden": gekozen.get("reden")}
    return {**uit, **{k: gekozen[k] for k in ("bron", "opgehaald_op", "sector", "industrie", "waarschuwing")}, "reden": gekozen["open"]}


def notering(bestanden: dict[str, Bronbestand], code):
    """Naam en noteringsvaluta die EODHD bij deze notering noemt. De identificatie bevestigt dat zij bij het ISIN hoort.
    ValueError als een van beide ontbreekt."""
    try:
        naam, valuta = _notering(bestanden, code)
    except (AttributeError, KeyError, TypeError, ValueError):
        naam = valuta = None
    if not (naam and valuta):
        raise ValueError("EODHD noemt geen naam of noteringsvaluta voor deze notering.")
    return naam, valuta


AFM = geplaatst.BRON
# De registers die de onderneming bevestigen, los van de koppeling en de indeling.
REGISTERS = ("GLEIF", "FIRDS")
# Antwoordt een van deze bronnen niet, dan houdt dat de levering niet tegen.
MAG_ONTBREKEN = (bedrijfsindeling.BRON, AFM)


def identificatiebronnen(bestanden, isin, code, opgevraagd=()):
    """De volgende bronnen voor de herkenning en de indeling, of leeg. De indeling gaat vóór GLEIF: zo ligt zij voor dit aandeel vast, wat
    GLEIF ook doet. Vond FinanceDatabase niets op het ISIN en noemt GLEIF een andere LEI, dan zoekt zij nog eens."""
    if KOPPELING not in bestanden:
        return {KOPPELING: isin, ZOEKEN: isin}
    kenmerken = identiteit(bestanden, isin, code)
    if kenmerken.fout:
        return {}
    eerder = tuple(opgevraagd).count(bedrijfsindeling.BRON)
    if not eerder or eerder == 1 and bedrijfsindeling.andere_lei(bestanden, kenmerken.lei):
        return {bedrijfsindeling.BRON: bedrijfsindeling.vraag(isin, kenmerken.lei or gekoppelde_lei(bestanden, code), kenmerken.cik)}
    if "GLEIF" not in opgevraagd and lezer.land(isin) != "US":
        return {"GLEIF": isin}
    return {}


def zonder_groep(kenmerken):
    """Of de indeling uit een eerdere levering nodig is: geen bron gaf een bedrijfsgroep."""
    return not kenmerken.groep


eerdere_indeling = bedrijfsindeling.eerdere


def aanvullende_bronnen(kenmerken, bestanden, isin):
    """De volgende bron, of leeg. Voor de keuze van de publicatie eerst het ESEF-register van de LEI, dan SEC voor de bevestigde CIK als dat
    register geen verslag noemt. Bij ESEF volgt de AFM: haar register kan het aantal aandelen leveren dat het verslag niet meldt."""
    if kenmerken.fout or not kenmerken.model:
        return {}
    if kenmerken.lei and "ESEF-register" not in bestanden:
        return {"ESEF-register": kenmerken.lei}
    if grondslag.esef(kenmerken, bestanden):
        # Het register staat op naam van de instelling. Zo vindt ook een verversing via een andere notering het gewone aandeel.
        return {AFM: sorted({isin, *bedrijfsindeling.isins(bestanden)})}
    if kenmerken.cik and "SEC" not in bestanden:
        return {"SEC": kenmerken.cik}
    return {}


def zonder_jaarstukken(kenmerken):
    """Waarom deze identificatie geen jaarstukken oplevert, of None. Alleen identificatie volstaat niet."""
    if not kenmerken.model:
        return _geen_model(kenmerken)
    if not (kenmerken.lei or kenmerken.cik):
        return "De bronnen noemen geen LEI of CIK; zonder ESEF- of SEC-jaarstukken volstaat alleen identificatie niet."
    return None


def _geen_model(kenmerken):
    if not kenmerken.groep:
        return ("Geen bron noemt een bedrijfsgroep voor deze onderneming en er is geen eerdere indeling. Zonder bedrijfsgroep kan AIMM geen "
                "rekenmodel kiezen.")
    return kenmerken.modelfout or f"Geen passend rekenmodel voor deze bedrijfsgroep ({kenmerken.groep})."


def bijlagen(kenmerken, bestanden):
    if kenmerken.fout or not kenmerken.model:
        return {}
    if grondslag.esef(kenmerken, bestanden):
        return {"ESEF": (kenmerken.lei, bestanden["ESEF-register"].inhoud)}
    publicaties = grondslag.sec(kenmerken, bestanden)
    if not publicaties or grondslag.niet_verwerkt(publicaties):
        return {}
    dossiers = _MODELLEN[kenmerken.model].dossiers(grondslag.us_gaap(bestanden, kenmerken.cik, publicaties))
    return {"SEC-bijlagen": (kenmerken.cik, dossiers)} if dossiers else {}


def sec_bronnen(kenmerken, bestanden, opgevraagd=(), sinds=None):
    """De volgende bron bij de SEC voor de winst sinds het jaarverslag en die van vóór ESEF, of leeg. Mislukt zij, dan blijft de levering
    bruikbaar. Wat al is `opgevraagd` maar ontbreekt, houdt de volgende bron niet tegen. `sinds`: de eerste koersdag (`koersbegin`); een
    jaarverslag van vóór het laatste dat toen bekend was, verandert de vergelijking met de koers niet. Zonder die dag is er geen grens."""
    if kenmerken.fout or not kenmerken.model:
        return {}
    tussentijds = ondernemingen.tussentijds if kenmerken.model == "onderneming" else None
    if not grondslag.esef(kenmerken, bestanden):
        return tussentijds.bronnen(kenmerken, bestanden) if tussentijds else {}
    if zoek := sec_kandidaat.zoekbronnen(kenmerken, bestanden):
        return zoek
    eind = max(r["period_end"] for r in register(bestanden["ESEF-register"].inhoud))
    stappen = {
        sec_kandidaat.LIJSTEN: lambda cik: () if voor_esef.bij_aanvang(cik, bestanden, sinds) else sec_kandidaat.vervolglijsten(cik, bestanden),
        ondernemingen.tussentijds.BERICHTEN: lambda cik: list(dict.fromkeys([
            *(tussentijds.berichten(cik, bestanden, eind) if tussentijds else ()), *voor_esef.nieuwste(cik, bestanden, sinds)])),
        voor_esef.JAARVERSLAGEN: lambda cik: voor_esef.oudere(cik, bestanden, sinds)}
    ciks = sec_kandidaat.kandidaten(kenmerken, bestanden)
    return next(({bron: nodig} for bron, wat in stappen.items() if bron not in opgevraagd and (
        nodig := {cik: namen for cik in ciks if (namen := wat(cik))})), {})


SEC_ZOEKFOUT = sec_kandidaat.ZOEKFOUT
PUBLICATIEKEUZE = 186
# Vanaf deze publicatiekeuze legt een reeks het bewijs voor `prijsreeks` vast zoals nu. Vindt een nieuwe publicatiekeuze meer of ander bewijs,
# zoals een extra soort of een ruimere herkenning van jaarverslagen, dan wordt zij hier de grens.
BEWIJS_SINDS = 157


def verouderd(reeks):
    return not reeks or reeks.get("publicatiekeuze") != PUBLICATIEKEUZE


def normaliseer(levering: Levering, eerdere=()) -> dict:
    """De reeks volgt uitsluitend uit de opgeslagen levering en haar verzoek. Uit `eerdere`, opgeslagen reeksen, komt alleen een uitkomst
    die volgens `overname` bewezen gelijk is; daar kost verwerken geen tijd."""
    bestanden, sleutel = levering.bestanden, levering.onderneming
    kenmerken = identiteit(bestanden, levering.isin, levering.code, levering.bevestiging)
    # De keuze van de gegevensbasis weegt alleen een bevestigde onderneming met bekende indeling.
    bevestigd = not kenmerken.fout and kenmerken.onderneming == sleutel and bool(kenmerken.groep)
    invoer = overname.invoer(sleutel, kenmerken, bestanden)
    if invoer and (gelijk := next((r for r in eerdere if not verouderd(r) and heeft_jaarcijfers(r) and r["verversing"]["invoer"] == invoer), None)):
        return {**overname.neem_over(gelijk, kenmerken, bestanden), "bevestigd": bevestigd, "indelingswaarschuwing": kenmerken.waarschuwing}
    # Per publicatie het bewijs voor haar grondslag; de ESEF-lezer vult het aan bij elk gelezen verslag.
    publicaties = {}
    try:
        reeks = _normaliseer(bestanden, sleutel, kenmerken, publicaties)
    except ValueError as fout:
        # Een onbruikbare levering blijft met haar reden bewaard en verdringt geen bruikbare reeks.
        reeks = {"model": kenmerken.model, "jaren": [], "bron": " en ".join(sorted(bestanden)),
                 "opgehaald_op": max(b.opgehaald_op for b in bestanden.values()).isoformat(),
                 "reden": str(fout) or "De jaarcijfers konden niet worden verwerkt."}
    return {**reeks, **grondslag.vastgesteld(publicaties), "bevestigd": bevestigd, "publicatiekeuze": PUBLICATIEKEUZE,
            "indelingswaarschuwing": kenmerken.waarschuwing,
            "verversing": {"invoer": invoer, "bronnen": verslagnieuws.stukken(kenmerken, bestanden, publicaties, reeks)}}


def kern(reeks: dict) -> dict:
    """Het korte deel van een reeks waarop `verouderd`, `heeft_jaarcijfers`, `gegevensbasis`, `voorbehoud`, `prijsreeks`, `raakt_prijs`,
    `prijsbronnen`, `rentebron` en de herkomst van Prijs hetzelfde antwoord geven als op de hele reeks. Leest een van hen een ander veld, dan hoort dat hier ook."""
    return kies(reeks, _KERN)


_KERN = {**dict.fromkeys(("model", "publicatiekeuze", "opgehaald_op", "bevestigd", "reden", "onbereikbaar", "boekwaarde", "indelingswaarschuwing")),
         "jaren": {"jaar": None, "kas": {"valuta": None}},
         "per_aandeel": dict.fromkeys(("winst", "verslagen", "voor_esef", "zonder_winst", "tussentijds"))}


def indelingswaarschuwing(reeks):
    """Dat het rekenmodel van deze reeks op een eerdere indeling rust, met haar bron en ophaaldatum, of None."""
    return reeks and reeks.get("indelingswaarschuwing")


def heeft_jaarcijfers(reeks):
    return bool(reeks and reeks["jaren"])


def _tijd(reeks):
    return datetime.fromisoformat(reeks["opgehaald_op"]) if reeks else datetime(1, 1, 1, tzinfo=UTC)


def gegevensbasis(reeksen: dict[int, dict | None], vorige: int | None = None, onleesbaar=()) -> int | None:
    """Kies de actuele levering uit alle opgeslagen reeksen van één onderneming.

    `onleesbaar` noemt leveringen waarvan de bronbestanden nu niet te lezen zijn. Is de `vorige` keuze daarbij, dan
    verdringt alleen een nieuwere levering haar cijfers: die zijn nu niet opnieuw te berekenen.

    Alleen modelneutrale eigenschappen tellen: bevestigde identiteit, model, reden,
    aanwezigheid van jaren, onbereikbare bestanden en ophaaltijd. Analyse-uitkomsten tellen niet mee.
    Een levering waaraan een nodig bestand ontbreekt, verdringt dus geen vollediger levering, ook als haar cijfers leesbaar zijn.
    Hetzelfde stel reeksen geeft daardoor in elke volgorde dezelfde keuze.
    """
    geldig = {levering: r for levering, r in reeksen.items() if not verouderd(r)}

    def tijd(levering):
        # Het leveringsnummer beslist alleen bij gelijke ophaaltijd.
        return _tijd(geldig[levering]), levering

    kandidaten = [levering for levering, r in geldig.items() if r["bevestigd"]]
    if kandidaten:
        # De nieuwste bevestigde indeling bepaalt het model, ook als dat model geen jaren oplevert.
        model = geldig[max(kandidaten, key=tijd)]["model"]
        kandidaten = [levering for levering in kandidaten if geldig[levering]["model"] == model]
    else:
        kandidaten = list(geldig)
    keuze = max(kandidaten, default=None, key=lambda levering: (
        heeft_jaarcijfers(geldig[levering]), not geldig[levering]["reden"],
        -len(geldig[levering].get("onbereikbaar", ())), *tijd(levering)))
    if vorige in onleesbaar and (keuze is None or _tijd(geldig[keuze]) <= _tijd(reeksen[vorige])):
        return vorige
    return keuze


def prijsreeks(reeksen: dict[int, dict | None], actueel: int | None) -> dict | None:
    """De reeks van de actuele levering, met wat andere leveringen los van hun jaarcijfers bewijzen: elk jaarverslag uit `verslagbewijs`,
    elke indiening uit `sec_bewijs`, opnieuw gewogen, en de nieuwste zoekopdracht naar tussentijdse berichten bij dezelfde jaarcijfers."""
    def bericht(r):
        return (r.get("per_aandeel") or {}).get("tussentijds")

    reeks = reeksen.get(actueel)
    if not reeks or not reeks.get("per_aandeel"):
        return reeks
    if verouderd(reeks):
        aantal = reeks["per_aandeel"].get("aantal")
        return {**reeks, "per_aandeel": {**reeks["per_aandeel"], "aantal": per_aandeel.eerder_aantal(aantal)}} if aantal else reeks
    bevestigd = sorted((r for r in reeksen.values() if not verouderd(r) and r["bevestigd"]), key=_tijd)
    aandeel = {**reeks["per_aandeel"]}
    if eerder := sec_bewijs(reeksen, actueel):
        aandeel["voor_esef"] = voor_esef.weeg(voor_esef.vul_aan(aandeel["voor_esef"]["bewijs"], [bewijs for _, *bewijs in eerder]), aandeel["verslagen"])
    # Een jaarverslag dat nu niet telt, blijft bekend uit een andere levering, met de reden van nu.
    zonder = (aandeel.get("voor_esef") or {}).get("zonder", {})
    aandeel["zonder_winst"] = [*aandeel.get("zonder_winst", ()), *(
        {**b, "reden": zonder[b["referentie"]]} if b.get("referentie") in zonder else b for _, b in verslagbewijs(reeksen, actueel))]
    if bericht(reeks):
        aandeel["tussentijds"] = ondernemingen.tussentijds.hergebruik(bericht(reeks), [bericht(r) for r in bevestigd if bericht(r)])
    return {**reeks, "per_aandeel": aandeel}


def raakt_jaarcijfers(reeksen, actueel, onleesbaar, opgehaald) -> bool:
    """Of een leesfout bij deze leveringen de getoonde jaarcijfers of hun actualiteit raakt: bij de gekozen levering zelf, bij een nieuwere,
    of bij elke levering als er geen cijfers zijn. `opgehaald` noemt per levering haar ophaaltijd, ook als zij geen reeks heeft, of None."""
    def nieuwer(levering):
        return None not in (opgehaald[levering], opgehaald[actueel]) and opgehaald[levering] > opgehaald[actueel]

    return bool(onleesbaar) and (not heeft_jaarcijfers(reeksen.get(actueel)) or any(k == actueel or nieuwer(k) for k in onleesbaar))


def raakt_prijs(reeksen, actueel, onleesbaar) -> bool:
    """Of `prijsreeks` door een leesfout bij deze leveringen een aanvulling op de gekozen reeks mist of kan missen. Hun verouderde reeksen
    tonen wat zij bijdroegen: verandert Prijs als zij weer meetellen, dan mist er nu iets. Zonder reeks, of met een van vóór `BEWIJS_SINDS`,
    is onbekend wat een levering bewijst."""
    gekozen = reeksen.get(actueel)
    if not onleesbaar or not heeft_jaarcijfers(gekozen) or actueel not in onleesbaar and not gekozen.get("per_aandeel"):
        return False
    # Ook een leesbare reeks kan, tot `werk_bij` haar bijwerkt, nog zo oud zijn.
    if any((r or {}).get("publicatiekeuze") not in range(BEWIJS_SINDS, PUBLICATIEKEUZE + 1) for r in reeksen.values()):
        return True
    nu = {k: r and {**r, "publicatiekeuze": PUBLICATIEKEUZE} for k, r in reeksen.items()}
    # Een onleesbare gekozen reeks krijgt geen enkele aanvulling.
    zonder = {k: r for k, r in nu.items() if k == actueel or actueel not in onleesbaar and k not in onleesbaar}
    return prijsreeks(nu, actueel) != prijsreeks(zonder, actueel)


def verslagbewijs(reeksen: dict, actueel) -> list[tuple]:
    """(levering, verslag) per boekjaar waarvan een andere levering een eerder jaarverslag aantoont dan de actuele, of als enige.

    Dat een verslag er is, blijft gelden: een nieuwere levering kan het noemen zonder de actuele te verdringen, en een oudere kan het
    noemen terwijl de bron het nu niet meldt. Opruimen bewaart daarom precies deze leveringen; bij gelijk bewijs de nieuwste."""
    if verouderd(reeksen.get(actueel)):
        return []
    eerst = {}
    for b in historie.bekende_verslagen(reeksen[actueel]):
        eerst[b["boekjaar"]] = min(b["bekend_op"], eerst.get(b["boekjaar"], b["bekend_op"]))
    andere = [levering for levering, r in reeksen.items() if levering != actueel and not verouderd(r) and r["bevestigd"]]
    uit = {}
    for levering in sorted(andere, key=lambda levering: (_tijd(reeksen[levering]), levering), reverse=True):
        for b in historie.bekende_verslagen(reeksen[levering]):
            jaar = b["boekjaar"]
            if jaar not in eerst or b["bekend_op"] < eerst[jaar]:
                eerst[jaar], uit[jaar] = b["bekend_op"], (levering, b)
    return [uit[jaar] for jaar in sorted(uit)]


def sec_bewijs(reeksen: dict, actueel) -> list[tuple]:
    """(levering, SEC-nummer, indiening) uit andere leveringen voor wat de actuele door een storing bij de SEC mist. Per indiening de nieuwste
    levering die haar las, en anders de nieuwste die haar noemt: dat zij is ingediend en wat zij meldt, kan uit verschillende leveringen komen.
    Een levering hoeft de onderneming daarvoor niet zelf te bewijzen. Of het samen telt, beslist `voor_esef.weeg`. Opruimen bewaart deze leveringen."""
    def oordeel(r):
        return (r.get("per_aandeel") or {}).get("voor_esef") or {}

    eigen = {} if verouderd(reeksen.get(actueel)) else oordeel(reeksen[actueel])
    bewijs = eigen.get("bewijs")
    if not bewijs or not (bewijs["onvolledig"] or bewijs["kandidaten"]):
        return []
    ciks = {k["cik"] for k in bewijs["kandidaten"]}
    beste = {i["referentie"]: (None, k["cik"], i) for k in bewijs["kandidaten"] for i in k["indieningen"]}
    for levering in sorted((k for k, r in reeksen.items() if k != actueel and not verouderd(r) and r["bevestigd"]),
                           key=lambda k: (_tijd(reeksen[k]), k), reverse=True):
        for kandidaat in (oordeel(reeksen[levering]).get("bewijs") or {"kandidaten": ()})["kandidaten"]:
            for i in kandidaat["indieningen"]:
                ouder, al = i["eind"] < bewijs["eerste"], beste.get(i["referentie"])
                # De inhoud van een verslag uit een ESEF-jaar bewijst alleen de onderneming.
                leest = voor_esef.gelezen(i) and al and not voor_esef.gelezen(al[2]) and (ouder or not voor_esef.bewezen(eigen))
                if (not ciks or kandidaat["cik"] in ciks) and (bewijs["onvolledig"] or not ouder) and (not al or leest):
                    beste[i["referentie"]] = (levering, kandidaat["cik"], i)
    return [b for b in beste.values() if b[0] is not None]


def reden(reeks):
    """Waarom de reeks geen of geen volledig onderbouwde jaarcijfers geeft, of None."""
    if not reeks:
        return None
    if not (bestanden := reeks.get("onbereikbaar")):
        return reeks.get("reden")
    gemist, stuk = ([_bestandsnaam(b) for b in bestanden if bool(b.get("onleesbaar")) == onleesbaar] for onleesbaar in (False, True))
    return " ".join([*([f"Wel gepubliceerd, maar niet op te halen bij het ESEF-register: {_opsomming(gemist)}."] if gemist else []),
                     *([f"Wel opgehaald, maar onleesbaar: {_opsomming(stuk)}."] if stuk else [])])


def _bestandsnaam(b):
    return f"{b['soort']} {b['boekjaar']}" + (f" ({', '.join(b['landen'])})" if b["landen"] else "")


def _opsomming(delen):
    *eerste, laatste = delen
    return f"{', '.join(eerste)} en {laatste}" if eerste else laatste


def vervallen_bronnen(reeksen: dict, actueel) -> list[tuple]:
    """(levering, bron) voor elke bron met bewezen jaarverslagen van deze onderneming die in de actuele levering ontbreekt: de nieuwste levering
    die haar noemt. Zonder haar staat niet vast of er een nieuw jaarverslag is, ook niet bij een volgende verversing. Opruimen bewaart deze leveringen."""
    if verouderd(reeksen.get(actueel)):
        return []
    uit = {}
    for levering in sorted((k for k, r in reeksen.items() if not verouderd(r) and r["bevestigd"]), key=lambda k: (_tijd(reeksen[k]), k)):
        uit |= {naam: levering for naam, bron in reeksen[levering]["verversing"]["bronnen"].items() if bron["bewezen"]}
    return [(levering, naam) for naam, levering in uit.items() if naam not in reeksen[actueel]["verversing"]["bronnen"]]


def verslagbericht(reeksen, vorige, nieuw, gekozen):
    """De zin na het verversen: of de bron in levering `nieuw` een nieuw of gewijzigd jaarverslag noemt ten opzichte van de `vorige` getoonde
    levering, of waarom dat niet vaststaat. None als er geen eerdere levering was. `gekozen`: of de belegger de cijfers uit `nieuw` ziet."""
    eerder, reeks = reeksen.get(vorige), reeksen.get(nieuw)
    if eerder is None:
        return None
    if verouderd(eerder) or verouderd(reeks):
        return verslagnieuws.onbekend("Een van de leveringen is nu niet te lezen.")
    return verslagnieuws.bericht(eerder["verversing"]["bronnen"], reeks["verversing"]["bronnen"], bool(vervallen_bronnen(reeksen, nieuw)),
                                 gekozen, reden(reeks) if reeks.get("onbereikbaar") else None)


def voorbehoud(reeksen, actueel):
    """Wat aan de actuele levering ontbreekt en waarom een nieuwere levering haar niet verdringt; anders None."""
    nieuwste = max(reeksen, key=lambda levering: _tijd(reeksen[levering]), default=None)
    reeks, delen = reeksen.get(actueel), []
    if reeks and reeks.get("onbereikbaar"):
        delen.append(f"{reden(reeks)} Alleen uitkomsten die daarop rusten, blijven open.")
    # Wordt een even nieuwe levering alsnog de gegevensbasis zodra het bijwerken slaagt, dan is de nieuwste niet afgekeurd.
    if _tijd(reeksen.get(nieuwste)) > max(_tijd(reeks), _tijd(reeksen.get(gegevensbasis(reeksen)))):
        delen.append(f"De nieuwste levering is niet gekozen. {_niet_gekozen(reeksen[nieuwste], reeks or {})}")
    return " ".join(delen) or None


def _niet_gekozen(nieuw, gekozen):
    """Waarom `gegevensbasis` de nieuwste reeks laat liggen, zonder te herhalen wat aan de gekozen reeks al ontbreekt."""
    if verouderd(nieuw):
        return "Zij kon niet worden bijgewerkt."
    mist, gemist = (r.get("onbereikbaar", ()) for r in (nieuw, gekozen))
    # Elke vermelding telt eenmaal: over hetzelfde boekjaar kunnen meer verslagen zijn gepubliceerd.
    extra, rest = [], list(gemist)
    for b in mist:
        if b in rest:
            rest.remove(b)
        else:
            extra.append(b)
    if extra:
        zin = (f"Daarin {'ontbreken' if len(extra) > 1 else 'ontbreekt'} ook {_opsomming(map(_bestandsnaam, extra))}."
               if gemist and not rest and not any(b.get("onleesbaar") for b in extra) else reden(nieuw))
        jaren = sorted({b["boekjaar"] for b in extra} & {rij.get("jaar") for rij in gekozen.get("jaren", ())}
                       - {b["boekjaar"] for b in gemist})
        return zin + (f" De getoonde cijfers bevatten {_opsomming(map(str, jaren))} wel." if jaren else "")
    if nieuw["reden"] and not mist:
        return nieuw["reden"]
    if heeft_jaarcijfers(nieuw) and not nieuw["bevestigd"]:
        return "Haar identificatie bevestigt de onderneming niet."
    return "Zij bevat geen bruikbare jaarcijfers."


def _normaliseer(bestanden, sleutel, kenmerken, publicaties):
    if kenmerken.fout or (sleutel and kenmerken.onderneming and kenmerken.onderneming != sleutel):
        return {"model": None, "jaren": [], "bron": " en ".join(sorted(bestanden)) + " (identificatie)",
                "opgehaald_op": max(b.opgehaald_op for b in bestanden.values()).isoformat(),
                "reden": kenmerken.fout or "De noteringen vermelden verschillende ondernemingen. De jaarcijfers zijn onzeker."}
    if not kenmerken.model:
        return {"model": None, "jaren": [], "bron": "Alleen identificatie", "opgehaald_op": opgehaald_op(bestanden).isoformat(),
                "reden": _geen_model(kenmerken)}
    publicaties.update(grondslag.sec(kenmerken, bestanden))
    if niet_verwerkt := grondslag.niet_verwerkt(publicaties):
        return {"model": kenmerken.model, "jaren": [], "bron": "SEC",
                "opgehaald_op": bestanden["SEC"].opgehaald_op.isoformat(), "reden": niet_verwerkt}
    model = _MODELLEN[kenmerken.model]
    reeks = model.normaliseer(kenmerken, bestanden, publicaties)
    esef = grondslag.esef(kenmerken, bestanden)
    if model is ondernemingen:
        reeks["verslagtekst"] = (verslagtekst.uit_esef(bestanden) if esef
                                 else verslagtekst.uit_sec(bestanden, kenmerken.cik, reeks["jaren"]))
    if not esef:
        return reeks
    reeks["onbereikbaar"] = xbrl.onbereikbaar(bestanden, pakketten=True, onleesbaar={
        nummer for nummer, p in publicaties.items() if p.get("pakket_onleesbaar")})
    if reeks["onbereikbaar"] and not reeks["jaren"]:
        reeks["reden"] = reden(reeks)
    if reeks.get("per_aandeel"):
        reeks["per_aandeel"] = per_aandeel.begrens(reeks["per_aandeel"], reeks["onbereikbaar"])
    if reeks.get("boekwaarde"):
        reeks["boekwaarde"] = boekwaarde.begrens(reeks["boekwaarde"], reeks["onbereikbaar"])
    return reeks


def onderneming(isin, identificaties):
    """Een ISIN zonder eenduidige identificatie krijgt een eigen, geïsoleerde reeks."""
    sleutels = {i.onderneming for i in identificaties if i.onderneming}
    if len(sleutels) == 1:
        return sleutels.pop()
    return f"ISIN:{isin}"


def voorgangers(kenmerken):
    """Sleutels die volgens deze identificatie dezelfde onderneming aanduiden als haar eigen sleutel:
    de CIK uit EODHD naast de LEI uit GLEIF. Zonder die bevestiging, of bij een fout, geen."""
    if not kenmerken.fout and kenmerken.lei and kenmerken.cik:
        return {f"CIK:{kenmerken.cik}"}
    return set()


def bevestigde_koppeling(bewijs, kenmerken):
    """Toets een identificatie met een CIK aan alle eerdere bevestigingen: één CIK hoort bij één LEI.

    `bewijs` noemt per levering (verwijzing, onderneming, bevestigde sleutels). ValueError als de CIK of de
    LEI eerder met een andere is bevestigd. Levert de identificatie zelf geen LEI, dan is de uitkomst de
    verwijzing naar de levering die haar bevestigt; anders None.
    """
    if kenmerken.fout or not kenmerken.cik:
        return None
    cik = f"CIK:{kenmerken.cik}"
    paren = [(verwijzing, lei, sleutel) for verwijzing, lei, sleutels in bewijs for sleutel in sleutels
             if lezer.sleutelsoort(lei) == "LEI" and lezer.sleutelsoort(sleutel) == "CIK"]
    leis = {lei for _, lei, sleutel in paren if sleutel == cik} | ({kenmerken.onderneming} - {cik})
    ciks = {sleutel for _, lei, sleutel in paren if lei in leis} | {cik}
    if len(leis) > 1 or len(ciks) > 1:
        raise ValueError(f"De koppeling is strijdig met een eerdere bevestiging: {', '.join(sorted(ciks))} bij "
                         f"{', '.join(sorted(leis))}. Er zijn geen jaarstukken opgehaald of cijfers gewijzigd.")
    return None if kenmerken.lei else next((v for v, _, sleutel in paren if sleutel == cik), None)


def controleer_koppeling(vorige, nieuwe, kenmerken):
    # Een identificatie met een fout, zoals een ander ISIN bij EODHD, bevestigt nooit een onderneming.
    if kenmerken.fout:
        raise ValueError(kenmerken.fout)
    # Een bestaande CIK-registratie mag alleen bij bevestiging naar de LEI overgaan.
    if vorige in voorgangers(kenmerken) and nieuwe == kenmerken.onderneming:
        return
    if vorige and lezer.sleutelsoort(vorige) in ("CIK", "LEI") and vorige != nieuwe:
        raise ValueError(kenmerken.fout or "De bron bevestigt de eerder vastgestelde onderneming niet.")
