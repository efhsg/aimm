"""Verdienkracht volgens het opgeslagen model, de prijs van een notering (`prijs`), de economische waarde bij aannames van
de belegger (`waardeer`, met `waarderingsbasis` als grondslag) , de prijsgrenzen bij diens eigen keuzes (`prijsgrenzen`),
de grootte van een belang op het gekozen stresspad (`positie`), wat de belegger volgens zijn boekingen bezit (`bezit`),
wat bronregels van een broker daaraan toevoegen (`importvoorstel`), de stand van een vastgelegd besluit (`beslissing`)
en per aandeel in de lijst de ene indicator voor kwaliteit (`kwaliteit`) en die voor prijs (`prijsindicator`)."""

from decimal import Decimal

from ..boekjaren import MAX_BOEKJAREN, PRIJSJAREN
from ..brondata import kies
from . import banken, ondernemingen, verzekeraars
from . import beslissing as beslissing
from .aandeelcijfers import met_aandeelcijfers
from .bezit import BOEKINGSOORTEN as BOEKINGSOORTEN
from .bezit import bezit as bezit
from .bezit import bezit_verouderd as bezit_verouderd
from .bezit import bezitskern as bezitskern
from .bezit import open_punten as open_punten
from .bezit import wijzig_bezit as wijzig_bezit
from .bijwerken import bijgewerkt as bijgewerkt
from .bijwerken import importgroep as importgroep
from .bijwerken import verwachte_bestanden as verwachte_bestanden
from .bronimport import OVERZICHT as OVERZICHT
from .bronimport import boekingsdagen as boekingsdagen
from .bronimport import bronvermelding as bronvermelding
from .bronimport import elders as elders
from .bronimport import gaten as gaten
from .bronimport import herhaald as herhaald
from .bronimport import importvoorstel as importvoorstel
from .bronimport import open_kandidaten as open_kandidaten
from .bronimport import rekeningcontrole as rekeningcontrole
from .bronimport import standdag as standdag
from .bronimport import standvragen as standvragen
from .bronimport import wisselbronnen as wisselbronnen
from .groeicijfers import met_groeicijfers
from .isinwissel import WISSELGEVOLG as WISSELGEVOLG
from .isinwissel import wisseldagen as wisseldagen
from .isinwissel import wisselketen as wisselketen
from .jaarcijfers import met_jaarcijfers
from .kapitaalallocatie import aandeelhouderswinst
from .kerncijfers import PERIODEN, gemiddelde
from .kerntegels import met_kerntegels
from .positie import met_keuzes as met_keuzes
from .positie import positie as positie
from .prijs import gegevenskern as gegevenskern
from .prijs import jaarcijferkenmerk as jaarcijferkenmerk
from .prijs import op_koersbestand as prijs_op_koersbestand
from .prijs import past as prijs_past
from .prijs import past_bij as prijs_past_bij
from .prijs import prijs as _prijs
from .prijs import verouderd as _prijs_verouderd
from .prijsgrenzen import WIJZEN as VERKOOPWIJZEN
from .prijsgrenzen import prijsgrenzen as prijsgrenzen
from .vaststelling import VOLGENS_AIMM, bij_verdienkracht
from .verwachting import jaarverslag as jaarverslag
from .waardering import OORDELEN as OORDELEN
from .waardering import PADEN as PADEN
from .waardering import SOORTEN as SOORTEN
from .waardering import VELDEN as WAARDERINGSVELDEN
from .waardering import samenvatting as samenvatting
from .waardering import waardeer as waardeer
from .waarderingsbasis import grondslagkenmerk as grondslagkenmerk
from .waarderingsbasis import waarderingsbasis as waarderingsbasis
from .weerbaarheidscijfers import met_weerbaarheidscijfers
from .winstbrugcijfers import met_winstbrugcijfers
from .zonderkas import met_zonder_kas


ANALYSEVERSIE = 67
# Vanaf welke versie Rapportage elke uitkomst nog kan tonen zoals zij toen was. Een nieuwere versie verhoogt alleen de grens van de uitkomst waarvan de
# vorm wijzigt: Prijs rekent bij een onleesbaar bronbestand met de jaarcijfers van de bewaarde Verdienkracht, en die blijft dan geldig.
# Verdienkracht: `jaargrenzen` bij elk jaarbedrag, los van de schermperiode. Beide: elk cijfer van elke kaart in de vorm van `cijfer.py`.
_LEESBAAR_VANAF = {"verdienkracht": 57, "prijs": 57}
# De verdeling naar model. Elk model noemt zelf zijn uitkomsten en waartegen Prijs de koers afzet.
_MODELLEN = {"onderneming": ondernemingen, "bank": banken, "verzekeraar": verzekeraars}


def verouderd(analyse, reeks):
    return (not analyse or analyse.get("analyseversie") != ANALYSEVERSIE
            or analyse.get("max_boekjaren") != MAX_BOEKJAREN
            or analyse.get("publicatiekeuze") != reeks.get("publicatiekeuze")
            or analyse.get("opgehaald_op") != reeks.get("opgehaald_op"))


def leesbaar(verdienkracht: dict | None, uitkomst: dict | None) -> bool:
    """Of deze vastgelegde uitkomsten van Verdienkracht en Prijs alles dragen wat Rapportage erbij toont."""
    versies = {"verdienkracht": verdienkracht, "prijs": uitkomst and uitkomst["basis"]}
    return all((deel.get("analyseversie") or 0) >= _LEESBAAR_VANAF[naam] for naam, deel in versies.items() if deel)


def prijs(reeks: dict | None, gegevens: dict) -> dict:
    """Het kasrendement rust op dezelfde kas, met dezelfde voorbehouden, als Verdienkracht."""
    model = _MODELLEN.get(reeks and reeks["model"])
    op_boekwaarde = bool(model and model.PRIJS_OP_BOEKWAARDE)
    verdienkracht = analyseer(reeks) if model and not op_boekwaarde else {}
    aandeelhouders = aandeelhouderswinst(reeks) if model else None
    winstgroei = model.winstgroei(verdienkracht, reeks, PRIJSJAREN) if model and not op_boekwaarde else None
    return _prijs(reeks, gegevens, verdienkracht, ANALYSEVERSIE, op_boekwaarde, aandeelhouders, winstgroei)


def prijs_verouderd(uitkomst, reeks, gegevens):
    return _prijs_verouderd(uitkomst, reeks, gegevens, ANALYSEVERSIE)


def analyseer(reeks: dict) -> dict:
    # De boekwaarde hoort bij Prijs. De winst per aandeel, de aandeelhouders en de inkoop gebruikt Verdienkracht alleen in de groei
    # van een onderneming; die bewaart zelf wat zij toont.
    winsten = (reeks.get("per_aandeel") or {}).get("boekjaren", ())
    aandeelhouders, uitkering = reeks.get("aandeelhouders") or (), reeks.get("uitkering") or ()
    weerbaarheid = reeks.get("weerbaarheid") or ()
    reeks = {k: v for k, v in reeks.items() if k not in ("per_aandeel", "boekwaarde", "uitkering", "aandeelhouders", "weerbaarheid",
                                                   "verslagtekst", "verversing", "indelingswaarschuwing")}  # voor Duiding en voor Normalisatie zelf
    reeks = {**reeks, "analyseversie": ANALYSEVERSIE, "max_boekjaren": MAX_BOEKJAREN}
    model = _MODELLEN.get(reeks["model"])
    if reeks["reden"]:
        return {**reeks, "berekend": False, "ontbrekend": model and model.UITKOMSTEN}
    jaren = reeks["jaren"]
    if jaren and "jaar" in jaren[-1]:
        per_jaar = {r["jaar"]: r for r in jaren}
        laatste = jaren[-1]["jaar"]
        uitgesloten = {p["boekjaar"]: f"Boekjaar ontbreekt. {p['verslag']} {p['referentie']}: {p['uitgesloten']}"
                       for p in reeks.get("grondslagbewijs", ()) if p["uitgesloten"]}
        jaren = [per_jaar.get(j, {"jaar": j, "reden": uitgesloten.get(j, "Boekjaar ontbreekt")})
                 for j in range(max(min(per_jaar), laatste + 1 - MAX_BOEKJAREN), laatste + 1)]
        reeks["jaren"] = jaren
    if model is ondernemingen:
        return met_kerntegels(met_groeicijfers(met_zonder_kas(met_weerbaarheidscijfers(met_aandeelcijfers(met_winstbrugcijfers(met_jaarcijfers(
            bij_verdienkracht(model.analyseer(reeks, winsten, aandeelhouders, uitkering, weerbaarheid)))))))))
    if model:
        return met_jaarcijfers(bij_verdienkracht(model.analyseer(reeks)))
    return {**reeks, "model": None, "berekend": False, "reden": "Geen passend rekenmodel.", "jaren": []}


def _model_met_jaren(analyse):
    """Het model van een uitkomst met een jaarreeks, of None."""
    model = _MODELLEN.get(analyse and analyse["model"])
    return model if model and not analyse["reden"] and analyse["jaren"] and "jaar" in analyse["jaren"][-1] else None


def laatste_boekjaar(analyse: dict | None) -> int | None:
    """Het laatste boekjaar waaraan een besluit te toetsen is, of None zonder jaarreeks. Rekent geen jaarcijfer uit."""
    return analyse["jaren"][-1]["jaar"] if _model_met_jaren(analyse) else None


def toetscijfers(analyse: dict | None) -> dict | None:
    """De jaarcijfers van Verdienkracht waaraan een besluit te toetsen is, of None zonder jaarreeks."""
    if not (model := _model_met_jaren(analyse)):
        return None
    maten = model.toetscijfers(analyse)
    for maat in maten.values():
        maat["punten"][0]["oudste"] = True
    return {**{k: analyse.get(k) for k in ("model", "grondslag", "opgehaald_op", "waarschuwing")}, "verslag": analyse.get("verslag") or analyse["bron"],
            "vertrekjaar": laatste_boekjaar(analyse), "maten": maten}


def kwaliteit(analyse: dict | None) -> dict | None:
    """De ene indicator voor kwaliteit in Mijn aandelen: het gemiddelde rendement volgens het eigen model over de bekende jaren in de korte
    periode van Verdienkracht, met wat het begrenst, en het laatste boekjaar apart met zijn waarde of reden. Bij een onderneming ook het
    gemiddelde met het resultaat uit deelnemingen, als dat voor elk van die jaren vaststaat. None zonder opgeslagen uitkomst."""
    if not analyse:
        return None
    if not (model := _model_met_jaren(analyse)):
        return {"reden": analyse["reden"] or "Er zijn geen boekjaren met een rendement."}
    naam, formule, afkorting = model.RENDEMENT
    punten = {rij["jaar"]: model.reeksrendement(rij) for rij in analyse["jaren"][-PERIODEN[0]:]}
    bekend = {jaar: Decimal(p["waarde"]) for jaar, p in punten.items() if "waarde" in p}
    jaar, laatste = next(reversed(punten.items()))
    mee = {jaar: punten[jaar] for jaar in bekend}
    voorbehoud, erbij = _voorbehouden(analyse.get("waarschuwing"), mee), _met_deelnemingen(model, mee)
    return {"naam": naam, "afkorting": afkorting, "kort": model.RENDEMENT_KORT, "formule": formule, **{k: analyse.get(k) for k in ("grondslag", "opgehaald_op")},
            "jaar": jaar, **{k: laatste[k] for k in ("waarde", "reden") if k in laatste}, "voorbehoud": voorbehoud,
            # Zonder gemiddelde is er niets om naast een ander te leggen; het voorbehoud blijft dan wel staan.
            **({**gemiddelde(bekend), "met_deelnemingen": erbij, "regel": _regel(model, voorbehoud, mee, erbij)} if bekend else {})}


def _met_deelnemingen(model, punten):
    """Het gemiddelde over dezelfde jaren met het resultaat uit deelnemingen erbij, of None als één jaar dat niet geeft."""
    met = {jaar: Decimal(p["met_deelnemingen"]) for jaar, p in punten.items() if "met_deelnemingen" in p}
    if not met or len(met) < len(punten):
        return None
    return {"gemiddeld": gemiddelde(met)["gemiddeld"], "tekst": model.MET_DEELNEMINGEN,
            "jaren": [{"jaar": jaar, "zonder": punten[jaar]["waarde"], "met": str(waarde)} for jaar, waarde in met.items()]}


def _regel(model, voorbehoud, punten, erbij):
    """De ene korte regel bij het gemiddelde: wat het zwaarst weegt voor wie het naast een ander legt. `let_op`: het getal is niet
    zonder meer te vergelijken. `uitleg`: de voorbehouden die de regel bepalen; `aanvulling`: wat daarvan niet in `voorbehoud` staat.
    None zonder reden. Een andere maat gaat voor; dat beslist `vergelijk_maten` over de hele lijst."""
    redenen = [p.get("redenen", {}) for p in punten.values()]
    bekend = {tekst for r in redenen for tekst in r.values()}
    if zwaar := [v for v in voorbehoud if v.get("overgang") or v["tekst"] not in bekend]:
        return {"tekst": "Met voorbehoud", "let_op": True, "uitleg": zwaar}
    per_reden = {reden: [v for v in voorbehoud if v["tekst"] in {r.get(reden) for r in redenen}] for reden in ("deelnemingen", "afgeleid")}
    if erbij:
        return {"tekst": "Met deelnemingen", "waarde": erbij["gemiddeld"], "uitleg": per_reden["deelnemingen"]}
    for reden, geheel, deels in (("deelnemingen", "Zonder deelnemingen", "Deels zonder deelnemingen"),
                                 ("afgeleid", VOLGENS_AIMM[0].upper() + VOLGENS_AIMM[1:], f"Deels {VOLGENS_AIMM}")):
        if aantal := sum(reden in r for r in redenen):
            regel = {"tekst": geheel if aantal == len(redenen) else deels, "uitleg": per_reden[reden]}
            if reden == "afgeleid":  # De reden zelf herhaalt alleen de regel.
                [afleiding] = regel["uitleg"]
                regel["aanvulling"] = {**afleiding, "tekst": model.AFGELEID_UITLEG}
                regel["uitleg"] = [regel["aanvulling"]]
            return regel
    return None


def vergelijk_maten(indicatoren: dict) -> dict:
    """De indicatoren van `kwaliteit` voor een hele lijst, op naam, elk met zijn `maat`: haar naam en haar plaats. Plaats 0 is de maat die
    het vaakst voorkomt, bij gelijke aantallen die van het eerste aandeel. Een gemiddelde met een andere maat krijgt die als regel,
    met de gewone maat in de uitleg."""
    namen = [i["naam"] for i in indicatoren.values() if "naam" in i]
    plaatsen = {naam: plaats for plaats, naam in enumerate(sorted(dict.fromkeys(namen), key=namen.count, reverse=True))}

    voluit = {i["naam"]: f"{i['naam']} ({i['afkorting']})" if i["afkorting"] else i["naam"] for i in indicatoren.values() if "naam" in i}
    gewoon = next(iter(plaatsen), None)

    def andere_maat(i):
        verschil = (f"De gewone maat in je lijst is {voluit[gewoon][0].lower()}{voluit[gewoon][1:]}. "
                    "De getallen zijn niet zonder meer te vergelijken.")
        return {"tekst": i["kort"], "let_op": True, "uitleg": [{"tekst": f"{voluit[i['naam']]}. {verschil}"}], "aanvulling": {"tekst": verschil}}

    def met_maat(i):
        plaats = plaatsen[i["naam"]]
        return {**i, "maat": {"naam": voluit[i["naam"]], "plaats": plaats}, **({"regel": andere_maat(i)} if plaats and "gemiddeld" in i else {})}

    return {sleutel: met_maat(i) if "naam" in i else i for sleutel, i in indicatoren.items()}


def kern(analyse: dict) -> dict:
    """Wat Mijn aandelen van Verdienkracht toont: de indicator, met genoeg voor `jaarverslag`, `laatste_boekjaar` en `verouderd`.
    Is de indicator niet te bepalen, dan staat de oorzaak in `kwaliteitsfout`: dat houdt het bewaren van de uitkomst niet tegen en blijkt bij het lezen."""
    uit = kies(analyse, {**dict.fromkeys(("model", "reden", "opgehaald_op", "grondslagbewijs", "analyseversie", "max_boekjaren", "publicatiekeuze")),
                         "jaren": {"jaar": None, "datum": None}})
    try:
        return {**uit, "kwaliteit": kwaliteit(analyse)}
    except Exception as fout:  # noqa: BLE001 - elk gebrek in de jaarcijfers geldt hier hetzelfde
        return {**uit, "kwaliteitsfout": repr(fout)}


# Wat Mijn aandelen van de winst per jaar toont: per boekjaar het bedrag met zijn status, en het verschil met het gemiddelde.
_REEKS = {**dict.fromkeys(("basisjaar", "valuta", "mee", "verschil")), "jaren": dict.fromkeys(("jaar", "waarde", "geschat", "grens"))}


def prijskern(uitkomst: dict) -> dict:
    """Het korte deel van Prijs waarop `prijsindicator`, `prijs_verouderd`, `prijs_past` en `prijs_op_koersbestand` hetzelfde antwoord geven als op de hele uitkomst, met de koers."""
    return kies(uitkomst, {**dict.fromkeys(("basis", "koers", "winst", "koers_winst")),
                           "gemiddelde_winst": {**_REEKS, "koers_winst": None}})


def prijsindicator(uitkomst: dict | None) -> dict | None:
    """De ene indicator voor prijs in Mijn aandelen: koers / winst op de winst van het laatste boekjaar zoals Prijs haar geeft, met haar koersdag of
    de reden waarom zij openblijft, en als Prijs die heeft ook koers / winst op de gemiddelde winst en de `reeks`: de winst per jaar, per aandeel van
    het laatste boekjaar, met het verschil tussen de laatste winst en het gemiddelde. None zonder opgeslagen uitkomst."""
    if not uitkomst:
        return None
    verhouding, gemiddeld = uitkomst["koers_winst"], uitkomst.get("gemiddelde_winst") or {}
    return {"jaar": uitkomst["winst"].get("boekjaar"), **{k: verhouding[k] for k in ("waarde", "reden", "niet_zinvol", "datum", "terugval") if k in verhouding},
            **({"gemiddeld": {k: gemiddeld[k] for k in ("basisjaar", "mee", "koers_winst")}} if "waarde" in gemiddeld.get("koers_winst", {}) else {}),
            **({"reeks": kies(gemiddeld, _REEKS)} if gemiddeld.get("mee") else {})}


def _voorbehouden(waarschuwing, punten):
    """Elke reden voor een voorbehoud bij het gemiddelde van deze jaren, één keer. `jaren` ontbreekt als zij voor alles geldt.
    Een `overgang` telt alleen als ook het jaar ervoor meetelt."""
    per_tekst = {}
    for jaar, punt in punten.items():
        for tekst in punt["beperkingen"]:
            per_tekst.setdefault(tekst, []).append(jaar)
    return [*([{"tekst": waarschuwing}] if waarschuwing else []),
            *({"tekst": tekst, **({"jaren": jaren} if len(jaren) < len(punten) else {})} for tekst, jaren in per_tekst.items()),
            *({"tekst": tekst, "jaren": [jaar - 1, jaar], "overgang": True}
              for jaar, punt in punten.items() if jaar - 1 in punten for tekst in punt["overgang"])]
