"""Waar de koerslijn vandaan komt, waar zij begint en waarom: de zinnen en bronnen bij het koersverloop.

Normalisatie beslist welke koersen vergelijkbaar zijn en noemt de bron van elk gegeven; hier staat dat besluit in woorden.
"""

from datetime import datetime
from decimal import Decimal
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from .herkomst import bron
from .kerncijfers import dagtekst as dag
from .notatie import getal, opsomming, per_aandeel

_TIJDZONE = ZoneInfo("Europe/Amsterdam")
_BEKEND = {"publicatie": "gepubliceerd op", "register": "in het register sinds", "indiening": "ingediend bij de SEC op"}
_NIET_MEE = "Oudere koersen tellen daarom niet mee."
ONBEVESTIGD = "Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen."


def ophaalzin(moment):
    tijd = datetime.fromisoformat(moment).astimezone(_TIJDZONE)
    return f"Opgehaald op {dag(tijd.date().isoformat())} om {tijd:%H:%M}."


def verhouding(splitsing):
    return f"{getal(splitsing['nieuw'], 6)} voor {getal(splitsing['oud'], 6)}"


def koersbron(koers, notering):
    return bron(koers["bron"], f"Slotkoers van `{notering['code']}` bij {koers['bron']}, niet gecorrigeerd voor dividend.",
                ophaalzin(koers["opgehaald_op"]), opgehaald_op=koers["opgehaald_op"])


def dividendbron(dividend):
    return bron(dividend["bron"], f"Dividendreeks van deze notering bij {dividend['bron']}, op de aandelenbasis van de lijn.",
                ophaalzin(dividend["opgehaald_op"]), opgehaald_op=dividend["opgehaald_op"])


def wisselkoersbron(wissel):
    return bron(wissel["bron"], f"Wisselkoers `{wissel['code']}` bij {wissel['bron']}, slotkoers per dag.", ophaalzin(wissel["opgehaald_op"]),
                opgehaald_op=wissel["opgehaald_op"])


def _bekend_op(verslag):
    return f"{_BEKEND.get(verslag['bekend_soort'], 'bekend op')} {dag(verslag['bekend_op'])}"


def _verwerkt_op(verslag):
    return f"goedgekeurd op {dag(verslag['goedgekeurd'])}" if verslag.get("goedgekeurd") else _bekend_op(verslag)


def _omruil(omruil):
    """Wat het verslag over de omruil zegt, bijvoorbeeld "elk A- of B-aandeel één gewoon aandeel"."""
    # Jaarcijfers van een eerdere versie kennen de nieuwe soort niet; zij blijven gelden zolang hun levering niet te lezen is.
    *eerste, laatste = omruil["soorten"] or [""]
    letters = all(len(s) == 1 for s in (*eerste, laatste))
    oud = f"{', '.join(f'{s}-' for s in eerste)}{' of ' if eerste else ''}{laatste}-aandeel" if letters else "oud aandeel"
    return f"elk {oud} één {omruil.get('nieuwe_soort') or 'nieuw'} aandeel"


def doorloop(wissel):
    """Waarom de lijn over een nieuwe ISIN doorloopt."""
    winst, voor, na, omruil = (wissel[k] for k in ("winst", "voor", "na", "een_op_een"))
    van, naar = (per_aandeel(winst[k], winst["valuta"], 8) for k in ("van", "naar"))
    zelfde = (f"dezelfde verwaterde winst per aandeel: {van}" if Decimal(winst["van"]) == Decimal(winst["naar"])
              else f"vrijwel dezelfde verwaterde winst per aandeel: {van} en {naar}")
    return (f"De lijn loopt door over de ISIN-wissel van {dag(wissel['datum'])}. Het jaarverslag over {voor['boekjaar']}, {_bekend_op(voor)}, en het "
            f"jaarverslag over {na['boekjaar']}, {_verwerkt_op(na)}, melden over {winst['jaar']} {zelfde}. Volgens het verslag over {omruil['verslag']} "
            f"werd {_omruil(omruil)}. Tot en met {dag(wissel['laatste'])} handelde het aandeel op deze beurs onder ISIN {opsomming(wissel['eerder'])}.")


def _wisselreden(wissel, bronnaam):
    """Waarom de lijn bij een nieuwe ISIN begint. Alleen een reden die op de vergelijking van twee verslagen rust, noemt hun winst."""
    winst, voor, na, omruil = (wissel.get(k) for k in ("winst", "voor", "na", "een_op_een"))
    reden, eerder = wissel["reden"], opsomming(wissel["eerder"])
    soort = reden["soort"]

    def bedrag(kant):
        return per_aandeel(winst[kant], winst["valuta"], 8)

    def gelijk():
        return f"De verslagen over {voor['boekjaar']} en {na['boekjaar']} melden over {winst['jaar']} wel een vergelijkbare verwaterde winst per aandeel"

    def verklaard():
        return f"Volgens het jaarverslag over {omruil['verslag']} werd {_omruil(omruil)}"

    if soort == "winst":
        return (f"Het jaarverslag over {na['boekjaar']} meldt over {winst['jaar']} een andere verwaterde winst per aandeel ({bedrag('naar')}) dan het verslag "
                f"over {voor['boekjaar']} ({bedrag('van')}). Oudere koersen zijn daarom niet vergelijkbaar en tellen niet mee.")
    if soort == "afronding":
        return (f"De verslagen over {voor['boekjaar']} en {na['boekjaar']} melden over {winst['jaar']} een verwaterde winst per aandeel van {bedrag('van')} en "
                f"{bedrag('naar')}. Die bedragen sluiten een andere verhouding dan één op één niet uit. {_NIET_MEE}")
    if soort == "handelsdagen":
        elders = wissel.get("elders") or []
        deels = [i for i in wissel["onvolledig"] if i not in elders]
        mist = [*([f"noemt niet alle handelsdagen van ISIN {opsomming(deels)} op deze beurs"] if deels else []),
                *([f"noemt op deze beurs geen regel voor ISIN {opsomming(elders)}, {'die' if len(elders) > 1 else 'dat'} rond die dag wel op andere "
                   f"handelsplaatsen {'eindigden' if len(elders) > 1 else 'eindigde'}"] if elders else [])]
        return (f"{verklaard() if omruil else gelijk()}, maar {bronnaam} {' en '.join(mist)}. Daardoor staat niet vast welke oudere koersen vergelijkbaar "
                "zijn; zij tellen niet mee.")
    if soort == "tegenstrijdig":
        return (f"Het jaarverslag over {reden['verslag']} meldt over {reden['jaar']} tegenstrijdige bedragen voor de verwaterde winst per aandeel. {_NIET_MEE}")
    if soort == "per_soort":
        return "De onderneming meldt de winst per soort aandeel. Daarmee staat niet vast dat elk oud aandeel één nieuw aandeel werd; oudere koersen tellen niet mee."
    if soort == "splitsing":
        return (f"{gelijk()}, maar {wissel['splitsingsbron']} meldt rond die dag een omruil van {getal(reden['oud'], 6)} oude in {getal(reden['nieuw'], 6)} nieuwe aandelen "
                f"({dag(reden['datum'])}). {_NIET_MEE}")
    if soort == "splitsingshistorie":
        return f"{gelijk()}, maar de splitsingshistorie dekt die dag niet. {_NIET_MEE}"
    if soort == "koppeling":
        mist = {"regels": f"noemt op deze beurs alleen ISIN {eerder} als voorganger",
                "namen": f"geeft bij ISIN {opsomming(reden.get('zonder_naam') or [''])} geen naam van het aandeel"}.get(
                    reden.get("mist"), f"maakt uit de naam bij ISIN {eerder} niet duidelijk om welke soort het gaat")
        return f"{verklaard()}, maar {bronnaam} {mist}. Daardoor staat niet vast welke soort bij welke ISIN hoort. {_NIET_MEE}"
    if soort == "onbevestigd":
        return f"{gelijk()}, maar AIMM vindt geen uitdrukkelijke bevestiging dat elk aandeel onder ISIN {eerder} één nieuw aandeel werd. {_NIET_MEE}"
    return ("AIMM vindt geen bruikbare jaarverslagen van vóór en na die dag waarvan de verwaterde winst per aandeel te vergelijken is. "
            "Daardoor staat niet vast of oudere koersen vergelijkbaar zijn; zij tellen niet mee.")


def grens(g, begin, splitsingsbron):
    """Waarom de lijn later begint dan de geleverde koersen."""
    soort, wissel, bronnaam, vanaf = g["soort"], begin.get("wissel"), begin["bron"], f"De lijn begint op {dag(g['vanaf'])}"
    if soort in ("beurs", "voorganger") and wissel:
        return (f"{vanaf}: {'die dag' if g['vanaf'] == wissel['datum'] else 'op ' + dag(wissel['datum'])} kreeg het aandeel een nieuwe ISIN. "
                f"{_wisselreden({**wissel, 'splitsingsbron': splitsingsbron}, bronnaam)}")
    if soort == "voorganger":
        return (f"{vanaf}. De handel onder ISIN {opsomming(begin['doorloop'][-1]['eerder'])} op deze beurs begon op {dag(begin['vanaf'])}; dat koersen van een "
                "eerdere notering daarmee vergelijkbaar zijn, is niet aangetoond.")
    if soort == "beurs":
        return (f"{vanaf}: de handel onder deze ISIN op deze beurs begon op {dag(begin['vanaf'])}. Oudere koersen horen bij een eerder effect en tellen niet mee.")
    if soort == "wisseling":
        return (f"{vanaf}. Op {dag(begin['datum'])} verving deze ISIN op {begin['handelsplaatsen']} andere handelsplaatsen ISIN {opsomming(begin['eerder'])}. De eerste "
                f"handelsdag op deze beurs zelf is niet bevestigd; daarom tellen koersen tot en met {dag(begin['datum'])} niet mee.")
    if soort == "verslag":
        waarom = f"{bronnaam} heeft nog geen gegevens geleverd" if begin.get("reden") else f"{bronnaam} geeft geen datum"
        return (f"{vanaf}. Volgens het jaarverslag zijn de aandelen op {dag(begin['datum'])} door andere vervangen. {waarom}; de eerste handelsdag op deze "
                "beurs is niet bevestigd. Daarom tellen ook de koersen van de week erna niet mee.")
    if soort == "vervangen":
        return (f"Alleen de laatste koers telt. Op deze beurs is eerder ISIN {opsomming(begin['eerder'])} verhandeld en de dag van de wisseling is niet bekend.")
    if soort == "onderbreking":
        return (f"{vanaf}. Daarvoor zit een onderbreking of een sprong die geen splitsing verklaart; oudere koersen zijn niet aantoonbaar vergelijkbaar.")
    if soort == "splitsing":
        gemeld = f" (door {splitsingsbron} gemeld op {dag(g['gemeld'])})" if g.get("gemeld") else ""
        return f"{vanaf}. Niet vast te stellen of de geleverde koersen de splitsing van {verhouding(g)} op {dag(g['datum'])}{gemeld} al bevatten."
    dekking = f"dekt {dag(g['van'])} tot en met {dag(g['tot'])}" if g.get("van") and g.get("tot") else "ontbreekt of is ouder dan de koers"
    return f"{vanaf}. De splitsingshistorie {dekking}; van oudere koersen staat de vergelijkbaarheid niet vast."


def _publicatie(tekst, link, linktekst="open de publicatie"):
    return (tekst, link, linktekst) if link else tekst


def _wisselbron(wissel, bronnaam):
    """De twee verslagen en de omruil achter een ISIN-wissel, met hoe het register de effecten noemt."""
    winst, regels = wissel["winst"], []
    for verslag, bedrag, moment in ((wissel["voor"], winst["van"], _bekend_op(wissel["voor"])), (wissel["na"], winst["naar"], _verwerkt_op(wissel["na"]))):
        feit = verslag.get("feit") or {}
        regels += [f"Verwaterde winst per aandeel over {winst['jaar']}: {per_aandeel(bedrag, winst['valuta'], 8)}, uit het jaarverslag over {verslag['boekjaar']}, {moment}",
                   _publicatie(f"`{feit.get('begrip', '')}` in {verslag['referentie']}", feit.get("link"))]
    if omruil := wissel.get("een_op_een"):
        regels += [f"“{omruil['citaat']}”", _publicatie(f"Uit {omruil['referentie']}", omruil.get("link"))]
    if (namen := wissel.get("namen")) is not None:
        elders = wissel.get("elders") or []
        regels.append(f"Bij {bronnaam} op deze beurs: " + "; ".join(
            f"{i} {'geen regel' if i in elders else ' / '.join(genoemd) if genoemd else 'zonder naam'}" for i, genoemd in namen.items()))
    return bron("jaarverslag", *regels, kop=f"ISIN-wissel van {dag(wissel['datum'])}")


def _in_register(isin, bronnaam):
    """Waar elke regel van het register over dit effect terug te lezen is."""
    velden = ["lei", "mic", "gnr_full_name", "gnr_cfi_code", "mrkt_trdng_start_date", "mrkt_trdng_trmination_date"]
    # Dezelfde regels als Ophalen opvraagt: elk aandeel en certificaat met de LEI van dit ISIN, ook wat Normalisatie uitsluit.
    vraag = urlencode({"q": f"{{!join from=lei to=lei}}isin:{isin}", "fq": "gnr_cfi_code:(ES* OR EP* OR ED*) AND latest_received_flag:1",
                       "fl": ",".join(("isin", *velden)), "sort": "isin asc,mic asc", "rows": "5000", "wt": "json"}, safe="*")
    return (f"Velden {opsomming([f'`{v}`' for v in velden])} in {bronnaam}, bij alle aandelen en certificaten waar FIRDS dezelfde LEI vermeldt als bij {isin}. "
            "Daar kan een effect van een andere onderneming tussen staan; een regel bewijst dus geen eerdere ISIN. Een `gnr_cfi_code` met ES is een gewoon "
            "aandeel, met EP een preferent aandeel en met ED een certificaat.",
            ("", f"https://registers.esma.europa.eu/solr/esma_registers_firds/select?{vraag}", "Open de regels in FIRDS"))


def beginbronnen(begin, isin):
    """Waaruit het begin van de notering blijkt."""
    soort, bronnaam = begin["soort"], begin["bron"]
    if soort == "beurs":
        regels = [f"Eerste handelsdag {dag(begin['vanaf'])} op `{begin['mic']}`"]
    elif soort == "voorganger":
        regels = [f"De eerdere notering op `{begin['mic']}` begon op {dag(begin['vanaf'])}"]
    elif soort == "wisseling":
        regels = [f"{opsomming(begin['eerder'])} eindigde en {isin} begon op {begin['handelsplaatsen']} handelsplaatsen, op {dag(begin['datum'])}. Deze beurs zelf staat er niet bij"]
    elif soort == "verslag":
        regels = [f"Vervanging van aandelen op {dag(begin['datum'])}: “{begin['citaat']}”", _publicatie(f"Uit {begin['referentie']}", begin.get("link")),
                  *([begin["reden"]] if begin.get("reden") else [])]
    elif soort == "vervangen":
        regels = [f"Op deze beurs staat alleen {opsomming(begin['eerder'])}"]
    else:
        regels = [begin.get("reden") or "Geen eerste handelsdag op deze beurs en geen aanwijzing voor een eerdere ISIN"]
    wissels = [*begin.get("doorloop", ()), *([begin["wissel"]] if begin.get("wissel") else [])]
    return [*(_wisselbron(w, bronnaam) for w in wissels if w.get("winst")),
            bron(bronnaam, *regels, *(_in_register(isin, bronnaam) if begin.get("opgehaald_op") else ()), kop="Begin van de notering", opgehaald_op=begin.get("opgehaald_op"))]
