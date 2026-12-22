"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

from dataclasses import replace
from datetime import datetime

from ..brondata import Bronbestand, Levering
from .identificatie import Identificatie, identificatie, sec_bron
from .lezers import identificatie as lezer
from . import banken, gedeeld, grondslag, ondernemingen, verzekeraars

# De identificatiebestanden van de levering die de overgang van een CIK naar een LEI bevestigde,
# met hun naam in een latere levering voor een notering die zelf alleen die CIK oplevert.
KOPPELING = {"EODHD": "Koppeling EODHD", "GLEIF": "Koppeling GLEIF", "FIRDS": "Koppeling FIRDS"}
IDENTIFICATIE = tuple(KOPPELING)


def identiteit(bestanden: dict[str, Bronbestand], isin=None, code=None):
    """De identificatie uit de bestanden van het verzoek. Bevatten ze de bestanden van een bevestigde
    koppeling, dan geeft die de LEI bij dezelfde CIK; anders is de koppeling onzeker."""
    kenmerken = _identiteit(bestanden, isin, code)
    bewijs = {bron: bestanden[naam] for bron, naam in KOPPELING.items() if naam in bestanden}
    if not bewijs or kenmerken.fout:
        return kenmerken
    koppeling = _identiteit(bewijs)
    if koppeling.fout or not koppeling.lei or not kenmerken.cik or kenmerken.lei or koppeling.cik != kenmerken.cik:
        return Identificatie(kenmerken.groep, None,
                             "De vastgelegde koppeling van de CIK aan een LEI bevestigt deze identificatie niet.")
    return replace(kenmerken, lei=koppeling.lei)


def opvolging(kenmerken):
    """De sleutel waarvan Opslag een bevestigde opvolger kan kennen: een CIK zonder eigen LEI, of None."""
    return kenmerken.onderneming if not kenmerken.fout and kenmerken.cik and not kenmerken.lei else None


def koppelbestanden(bevestiging: Levering):
    """De identificatiebestanden van de bevestigende levering, onder hun naam in de nieuwe levering."""
    return {naam: bevestiging.bestanden[bron] for bron, naam in KOPPELING.items() if bron in bevestiging.bestanden}


def _identiteit(bestanden, isin=None, code=None):
    try:
        eodhd = lezer.eodhd(bestanden["EODHD"].inhoud)
        kenmerken = identificatie(eodhd, isin, code)
    except (KeyError, ValueError):
        return Identificatie("", None, "Ongeldige bronidentificatie voor dit aandeel.")
    if "SEC" in bestanden and not kenmerken.fout:
        try:
            sec_bron(bestanden["SEC"], kenmerken.cik)
        except ValueError as fout:
            return Identificatie(kenmerken.groep, None, str(fout))
    if "GLEIF" in bestanden and not kenmerken.fout:
        try:
            nummers = lezer.gleif(bestanden["GLEIF"].inhoud)
            if nummers:
                lei, = nummers
            elif "FIRDS" in bestanden:
                vermeld = eodhd.isin
                verwacht = lezer.isin(isin) if isin else vermeld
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
            return Identificatie(kenmerken.groep, None, "Geen eenduidige LEI bij dit ISIN.")
    return kenmerken


def notering(bestanden: dict[str, Bronbestand]):
    """Naam en noteringsvaluta van de notering van het verzoek, uit het EODHD-bestand van de levering.

    De identificatie bevestigt dat het bestand bij die notering hoort. ValueError als een van beide ontbreekt.
    """
    try:
        naam, valuta = lezer.notering(bestanden["EODHD"].inhoud)
    except (KeyError, AttributeError, ValueError):
        naam = valuta = None
    if not (naam and valuta):
        raise ValueError("Het EODHD-bestand noemt geen naam of noteringsvaluta voor deze notering.")
    return naam, valuta


def identificatiebronnen(kenmerken, isin):
    if not kenmerken.fout and lezer.land(isin) != "US":
        return {"GLEIF": isin}
    return {}


def aanvullende_bronnen(kenmerken, bestanden=None):
    """De volgende bron voor de keuze van de publicatie, of leeg: eerst het ESEF-register van de LEI,
    dan SEC voor de bevestigde CIK als dat register geen verslag noemt."""
    bestanden = bestanden or {}
    if kenmerken.fout or not kenmerken.model:
        return {}
    if kenmerken.lei and "ESEF-register" not in bestanden:
        return {"ESEF-register": kenmerken.lei}
    if kenmerken.cik and "SEC" not in bestanden and not grondslag.esef(kenmerken, bestanden):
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
    return f"Geen passend rekenmodel voor deze bedrijfsgroep ({kenmerken.groep or 'onzeker'})."


def bijlagen(kenmerken, bestanden):
    if kenmerken.fout or not kenmerken.model:
        return {}
    if grondslag.esef(kenmerken, bestanden):
        return {"ESEF": kenmerken.lei}
    bewijs = grondslag.sec(kenmerken, bestanden)
    if not bewijs or not grondslag.verwerkt(bewijs):
        return {}
    bron = sec_bron(bestanden["SEC"], kenmerken.cik)
    dossiers = gedeeld.dossiers(bron["facts"].get("us-gaap", {}), kenmerken.model == "onderneming")
    return {"SEC-bijlagen": (kenmerken.cik, dossiers)} if dossiers else {}


PUBLICATIEKEUZE = 73


def verouderd(reeks):
    return not reeks or reeks.get("publicatiekeuze") != PUBLICATIEKEUZE


def normaliseer(levering: Levering) -> dict:
    """De reeks volgt uitsluitend uit de opgeslagen levering en haar verzoek."""
    bestanden, sleutel = levering.bestanden, levering.onderneming
    kenmerken = identiteit(bestanden, levering.isin, levering.code)
    # De keuze van de gegevensbasis weegt alleen een bevestigde onderneming met bekende indeling.
    bevestigd = not kenmerken.fout and kenmerken.onderneming == sleutel and bool(kenmerken.groep)
    try:
        reeks = _normaliseer(bestanden, sleutel, kenmerken)
    except ValueError as fout:
        # Een onbruikbare levering blijft met haar reden bewaard en verdringt geen bruikbare reeks.
        reeks = {"model": kenmerken.model, "jaren": [], "bron": " en ".join(sorted(bestanden)),
                 "opgehaald_op": max(b.opgehaald_op for b in bestanden.values()).isoformat(),
                 "reden": str(fout) or "De jaarcijfers konden niet worden verwerkt."}
    return {**reeks, "bevestigd": bevestigd, "publicatiekeuze": PUBLICATIEKEUZE}


def gegevensbasis(reeksen: dict[int, dict | None]) -> int | None:
    """Kies de actuele levering uit alle opgeslagen reeksen van één onderneming.

    Alleen modelneutrale eigenschappen tellen: bevestigde identiteit, model, reden,
    aanwezigheid van jaren en ophaaltijd. Analyse-uitkomsten tellen niet mee.
    Hetzelfde stel reeksen geeft daardoor in elke volgorde dezelfde keuze.
    """
    geldig = {levering: r for levering, r in reeksen.items() if not verouderd(r)}

    def tijd(levering):
        # Het leveringsnummer beslist alleen bij gelijke ophaaltijd.
        return datetime.fromisoformat(geldig[levering]["opgehaald_op"]), levering

    kandidaten = [levering for levering, r in geldig.items() if r["bevestigd"]]
    if kandidaten:
        # De nieuwste bevestigde indeling bepaalt het model, ook als dat model geen jaren oplevert.
        model = geldig[max(kandidaten, key=tijd)]["model"]
        kandidaten = [levering for levering in kandidaten if geldig[levering]["model"] == model]
    else:
        kandidaten = list(geldig)
    return max(kandidaten, default=None, key=lambda levering: (
        bool(geldig[levering]["jaren"]), not geldig[levering]["reden"], *tijd(levering)))


def reden(reeks):
    """Waarom de reeks geen jaarcijfers geeft, of None."""
    return reeks.get("reden") if reeks else None


def _normaliseer(bestanden, sleutel, kenmerken):
    if kenmerken.fout or (sleutel and kenmerken.onderneming and kenmerken.onderneming != sleutel):
        return {"model": None, "jaren": [], "bron": " en ".join(sorted(bestanden)) + " (identificatie)",
                "opgehaald_op": max(b.opgehaald_op for b in bestanden.values()).isoformat(),
                "reden": kenmerken.fout or "De noteringen vermelden verschillende ondernemingen. De jaarcijfers zijn onzeker."}
    if not kenmerken.model:
        return {"model": None, "jaren": [], "bron": "EODHD (alleen identificatie)",
                "opgehaald_op": bestanden["EODHD"].opgehaald_op.isoformat(),
                "reden": _geen_model(kenmerken)}
    # Dezelfde publicatie heeft voor elk model dezelfde grondslag.
    bewijs = grondslag.sec(kenmerken, bestanden)
    if bewijs and not grondslag.verwerkt(bewijs):
        return grondslag.niet_verwerkt(kenmerken, bestanden, bewijs)
    model = {"verzekeraar": verzekeraars, "bank": banken}.get(kenmerken.model, ondernemingen)
    reeks = model.normaliseer(kenmerken, bestanden)
    return {**reeks, **grondslag.vastgesteld(reeks["jaren"], bewijs)}


def onderneming(isin, identificaties):
    """Een ISIN zonder eenduidige identificatie krijgt een eigen, geïsoleerde reeks."""
    sleutels = {i.onderneming for i in identificaties if i.onderneming}
    if len(sleutels) == 1:
        return sleutels.pop()
    return f"ISIN:{isin}"


def koppelingen(isin, kenmerken):
    sleutel = onderneming(isin, kenmerken.values())
    bevestigd = {code: i for code, i in kenmerken.items() if i.onderneming == sleutel}
    return sleutel, bevestigd or kenmerken


def voorgangers(kenmerken):
    """Sleutels die volgens deze identificatie dezelfde onderneming aanduiden als haar eigen sleutel:
    de CIK uit EODHD naast de LEI uit GLEIF. Zonder die bevestiging, of bij een fout, geen."""
    if not kenmerken.fout and kenmerken.lei and kenmerken.cik:
        return {f"CIK:{kenmerken.cik}"}
    return set()


def controleer_voorgangers(vastgelegd, kenmerken):
    """Een onderneming heeft één CIK. Bevestigt deze identificatie een CIK naast de LEI terwijl Opslag
    bij die LEI al een andere CIK heeft vastgelegd (`vastgelegd`), dan is de koppeling strijdig."""
    eigen = voorgangers(kenmerken)
    if eigen and any(lezer.sleutelsoort(s) == "CIK" and s not in eigen for s in vastgelegd):
        raise ValueError("De LEI is eerder bevestigd met een andere CIK. De koppeling is strijdig; "
                         "er is niets opgehaald of gewijzigd.")


def controleer_koppeling(vorige, nieuwe, kenmerken):
    # Een identificatie met een fout, zoals een ander ISIN bij EODHD, bevestigt nooit een onderneming.
    if kenmerken.fout:
        raise ValueError(kenmerken.fout)
    # Een bestaande CIK-registratie mag alleen bij bevestiging naar de LEI overgaan.
    if vorige in voorgangers(kenmerken) and nieuwe == kenmerken.onderneming:
        return
    if vorige and lezer.sleutelsoort(vorige) in ("CIK", "LEI") and vorige != nieuwe:
        raise ValueError(kenmerken.fout or "De bron bevestigt de eerder vastgestelde onderneming niet.")
