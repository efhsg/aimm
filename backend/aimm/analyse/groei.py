"""De groei van omzet, bedrijfsresultaat, groepswinst en winst per aandeel over dezelfde jaren.

Elke reeks vergelijkt elk boekjaar op dezelfde manier met het beginjaar. De groei over de periode is die vergelijking voor het
eindjaar. Waar de vergelijking niet kan, blijven de bedragen staan met de reden.
"""

from decimal import Decimal

from ..aandelensoort import voor_soort
from .kerncijfers import GELIJK, hiaat, omzetperiode
from .prijs import afrondingsmarge, andere_basis, omgerekend
from .vergelijking import lengteverschil

_VOORTGEZET, _HELE_GROEP = "Voortgezette activiteiten", "Hele groep"
# Per reeks: de naam in een zin en hoe een positief en een negatief bedrag heet.
_REEKSEN = {"omzet": ("netto-omzet", "omzet", "negatieve omzet"), "resultaat": ("bedrijfsresultaat", "winst", "verlies"),
            "groepswinst": ("groepswinst", "winst", "verlies"), "per_aandeel": ("winst per aandeel", "winst", "verlies")}


def groei(jaren, winsten, onbereikbaar, perioden=(5, 10)):
    """Per periode de vier reeksen, met de winst per aandeel van elk jaar op de aandelenbasis van het laatste jaarverslag, of met de
    reden waarom dat niet vaststaat."""
    if not jaren or not all("jaar" in rij for rij in jaren):
        return None
    gemist = _gemist(onbereikbaar)
    per_aandeel = _per_aandeel([rij["jaar"] for rij in jaren[-max(perioden):]], winsten, gemist)
    punten = {rij["jaar"]: {"omzet": _omzet(rij, gemist), "resultaat": _resultaat(rij, gemist), "groepswinst": _groepswinst(rij, gemist),
                            "per_aandeel": per_aandeel[rij["jaar"]]} for rij in jaren[-max(perioden):]}
    return {"winst_per_aandeel": {str(jaar): {k: v for k, v in punt.items() if k not in ("afronding", "breuken")}
                                  for jaar, punt in per_aandeel.items()},
            "perioden": {str(n): _periode({jaar: punten[jaar] for jaar in list(punten)[-n:]}) for n in perioden}}


def winstgroei(verdienkracht, reeks, aantal):
    """De groei per jaar van groepswinst en winst per aandeel van het eerste naar het laatste van de laatste `aantal` boekjaren.

    Anders dan `groei` hangt zij niet van de omzet af: is die open, dan blijft de groei van de winst staan. Een
    boekjaar dat in de jaarcijfers ontbreekt, is geen begin of einde."""
    jaren = (verdienkracht.get("jaren") or ())[-aantal:]
    if not jaren or not all("jaar" in rij for rij in jaren):
        return {"reden": verdienkracht.get("reden") or "Er zijn nog geen jaarcijfers met winst."}
    gemist, winsten = _gemist(reeks.get("onbereikbaar") or ()), (reeks.get("per_aandeel") or {}).get("boekjaren", ())
    per_aandeel = _per_aandeel([rij["jaar"] for rij in jaren], winsten, gemist)
    punten = {rij["jaar"]: {"groepswinst": _groepswinst(rij, gemist), "per_aandeel": per_aandeel[rij["jaar"]]} for rij in jaren}
    bekend = [rij["jaar"] for rij in jaren if rij.get("verslag")]
    if len(bekend) < 2:
        return {"reden": "De groei van de winst vraagt minstens twee boekjaren met jaarcijfers."}
    van, tot = bekend[0], bekend[-1]
    return {"van": van, "tot": tot, "buiten": [jaar for jaar in punten if not van <= jaar <= tot],
            **{veld: _per_jaar(van, punten[van][veld], tot, punten[tot][veld], veld) for veld in ("groepswinst", "per_aandeel")}}


def _per_jaar(van, begin, tot, eind, veld):
    uitkomst = {k: v for k, v in vergelijk(van, begin, tot, eind, veld).items() if k != "grenzen"}
    if totaal := uitkomst.pop("groei", None):
        uitkomst["per_jaar"] = str(((1 + Decimal(totaal) / 100) ** (1 / Decimal(tot - van)) - 1) * 100)
    return {**uitkomst, "begin": _punt(begin), "eind": _punt(eind)}


def _punt(punt):
    return {k: punt[k] for k in ("bedrag", "valuta", "basis", "status", "basis_onzeker") if k in punt}


def _gemist(onbereikbaar):
    return {b["boekjaar"] for b in onbereikbaar if b["soort"] == "jaarverslag"}


# ---------------------------------------------------------------- de bedragen per boekjaar


def _open(rij, gemist, reden, verslag=None):
    """Waarom een bedrag openblijft: het jaarverslag ontbreekt, was niet op te halen of geeft geen eenduidig bedrag."""
    if rij["jaar"] in gemist:
        return {"reden": _onbereikbaar(rij["jaar"])}
    # Zonder verslag in de jaarrij ontbreekt het hele boekjaar en niet alleen dit bedrag.
    reden = (reden if rij.get("verslag") else None) or rij.get("reden") or "Boekjaar ontbreekt"
    if reden == "Boekjaar ontbreekt":
        return {"reden": f"Boekjaar {rij['jaar']} ontbreekt in de jaarcijfers van AIMM. Dat betekent niet dat er geen jaarverslag is."}
    return {"reden": hiaat(rij, reden, verslag)}


def _onbereikbaar(jaar):
    return f"Het jaarverslag over {jaar} is gepubliceerd, maar was niet op te halen."


def _afronding(rij, herkomst):
    """De halve afrondingseenheid van een bedrag in deze jaarrij. Een optelsom van posten telt voor elke post mee."""
    bedragen = [rij.get("omzet"), rij.get("resultaat"), rij.get("kas", {}).get("bedragen", {}).get("groepswinst")]
    return max(len(_termen(herkomst)), 1) * halve_eenheid(bedragen)


def halve_eenheid(bedragen):
    """De halve afrondingseenheid volgt uit de nullen waarop alle bedragen van een jaar eindigen, en is hooguit een half miljoen."""
    nullen = [Decimal(b).normalize().as_tuple().exponent for b in bedragen if b is not None and Decimal(b)]
    return Decimal(5).scaleb(min(6, *nullen) - 1) if nullen else Decimal(0)


def _termen(herkomst):
    return [f for f in (herkomst or {}).get("feiten", ()) if f.get("teken")]


def _omzet(rij, gemist):
    herkomst = rij.get("herkomst", {}).get("omzet")
    if rij.get("omzet") is None:
        return _open(rij, gemist, "Geen eenduidige netto-omzet")
    periode = omzetperiode(rij)
    return {"bedrag": rij["omzet"], **_context(periode), "status": "afgeleid" if len(_termen(herkomst)) > 1 else "gerapporteerd",
            "afronding": _afronding(rij, herkomst), **({"voorbehoud": rij["voorbehoud"]} if rij.get("voorbehoud") else {})}


def _resultaat(rij, gemist):
    if rij.get("resultaat") is None:
        return _open(rij, gemist, "Geen eenduidig bedrijfsresultaat")
    return {"bedrag": rij["resultaat"], **_context(rij.get("perioden", {}).get("resultaat", rij)),
            "status": rij.get("onderbouwing", {}).get("resultaat", {}).get("status", "onbekend"),
            "afronding": _afronding(rij, rij.get("herkomst", {}).get("resultaat"))}


def _groepswinst(rij, gemist):
    kas = rij.get("kas", {})
    bedrag, herkomst = (kas.get(k, {}).get("groepswinst") for k in ("bedragen", "herkomst"))
    if bedrag is None:
        # Een grens geeft geen groei.
        return _open(rij, gemist, kas.get("ontbreekt", {}).get("groepswinst") or kas.get("reden"), kas.get("verslag"))
    return {"bedrag": bedrag, **_context(kas.get("winstbron") or kas), "basis": kas["winstbasis"],
            "status": "afgeleid" if len(_termen(herkomst)) > 1 else "gerapporteerd", "afronding": _afronding(rij, herkomst)}


def _context(periode):
    return {k: periode.get(k) for k in ("valuta", "start", "datum")}


def _per_aandeel(jaren, winsten, gemist):
    """De verwaterde winst per gewoon aandeel, los van koers en notering."""
    bekend, uit = {w["jaar"]: w for w in winsten}, {}
    for jaar in jaren:
        rij = bekend.get(jaar, {})
        winst = voor_soort(rij.get("bedragen", {}), "gewoon")
        if winst and winst["waarde"] is not None:
            uit[jaar] = {"bedrag": winst["waarde"], "gemeld": winst["gemeld"], "splitsingen": winst["splitsingen"],
                         "valuta": winst["valuta"], "start": winst["feit"]["start"], "datum": winst["feit"]["eind"],
                         "basis": _VOORTGEZET if winst["voortgezet"] else _HELE_GROEP,
                         "status": "omgerekend" if winst["splitsingen"] else "gerapporteerd",
                         "verslag": winst["verslag"], "feit": winst["feit"], "breuken": winst["breuken"],
                         "afronding": omgerekend(afrondingsmarge(winst["gemeld"]), winst["splitsingen"]),
                         # Dit bedrag staat dan niet aantoonbaar op de aandelenbasis van het laatste jaarverslag.
                         **({"basis_onzeker": [_onzekere_basis(b) for b in winst["breuken"]]} if winst["breuken"] else {}),
                         **({"soort": "gewoon"} if "gewoon" in rij["bedragen"] else {})}
        elif winst:
            uit[jaar] = {"reden": winst["reden"]}
        elif rij.get("bedragen"):
            uit[jaar] = {"reden": f"Het jaarverslag koppelt de winst per aandeel over {jaar} niet aan het gewone aandeel."}
        else:
            uit[jaar] = {"reden": _onbereikbaar(jaar) if jaar in gemist else rij.get("reden")
                         or f"De gelezen jaarverslagen noemen geen verwaterde winst per aandeel over {jaar}."}
    return uit


# ---------------------------------------------------------------- de vergelijking


def _periode(jaren):
    bekend = [jaar for jaar, punten in jaren.items() if "bedrag" in punten["omzet"]]
    # Een jaar buiten de vergelijking verdwijnt niet stil.
    if not bekend:
        return {"reden": "Van geen boekjaar in deze periode staat de netto-omzet vast."}
    van, tot = bekend[0], bekend[-1]
    uit = {"van": van, "tot": tot}
    if buiten := [{"jaar": jaar, "reden": p["omzet"]["reden"]} for jaar, p in jaren.items() if not van <= jaar <= tot]:
        uit["buiten"] = buiten
    if van == tot:
        return {**uit, "reden": f"Alleen van {van} staat de netto-omzet vast. Er is geen ander jaar om mee te vergelijken."}
    reeksen = {veld: _reeks({jaar: p[veld] for jaar, p in jaren.items() if van <= jaar <= tot}, veld) for veld in _REEKSEN}
    omzet = reeksen["omzet"]["groei"]
    for veld in list(_REEKSEN)[1:]:
        if plaats := _tegenover(reeksen[veld]["groei"], omzet):
            reeksen[veld]["groei"]["tegenover_omzet"] = plaats
    verschil = [jaar for jaar, p in jaren.items() if van <= jaar <= tot
                and "bedrag" in p["groepswinst"] and "bedrag" in p["per_aandeel"] and p["groepswinst"]["basis"] != p["per_aandeel"]["basis"]]
    if verschil:
        uit["basisverschil"] = [{"jaar": jaar, **{v: jaren[jaar][v]["basis"] for v in ("groepswinst", "per_aandeel")}} for jaar in verschil]
    # De grenzen van de afronding dienen alleen de plaats tegenover de omzet.
    for reeks in reeksen.values():
        reeks["groei"].pop("grenzen", None)
    return {**uit, "reeksen": reeksen}


def _reeks(punten, veld):
    van, tot = min(punten), max(punten)
    vergeleken = {jaar: vergelijk(van, punten[van], jaar, punt, veld) for jaar, punt in punten.items()}
    positief = "bedrag" in punten[van] and Decimal(punten[van]["bedrag"]) > 0
    rijen = []
    for jaar, punt in punten.items():
        rij = {"jaar": jaar, **{k: punt[k] for k in ("bedrag", "valuta", "start", "datum", "basis", "status", "soort", "reden", "basis_onzeker") if k in punt}}
        uitkomst = vergeleken[jaar]
        if "bedrag" in punt and "bedrag" in punten[van]:
            # Zonder positief beginbedrag staan er alleen bedragen; een verschil in valuta of basis blijft ook dan genoemd.
            if positief and "groei" in uitkomst:
                rij["index"] = str(100 + Decimal(uitkomst["groei"]))
            rij.update({k: uitkomst[k] for k in ("geschat", "lengte", "vaststelling", "woorden") if k in uitkomst})
            if "reden" in uitkomst:
                rij["onvergelijkbaar"] = uitkomst["reden"]
        rijen.append(rij)
    afgeleid = [jaar for jaar in (van, tot) if punten[jaar].get("status") == "afgeleid"]
    return {"punten": rijen, "index": positief, "groei": {**vergeleken[tot], **({"afgeleid": afgeleid} if afgeleid else {})}}


def vergelijk(van, begin, jaar, punt, veld):
    """De groei van het beginjaar naar dit jaar, in procenten of bij verlies in woorden, of de reden waarom de vergelijking openblijft."""
    for bedrag in (begin, punt):
        if "bedrag" not in bedrag:
            return {"reden": bedrag["reden"]}
    if reden := onvergelijkbaar(van, begin, punt):
        return {"reden": reden}
    uit, was, nu = {}, Decimal(begin["bedrag"]), Decimal(punt["bedrag"])
    if lengte := lengteverschil(begin, punt):
        uit["lengte"] = lengte
    # Een gerapporteerd en een afgeleid bedrijfsresultaat kunnen andere baten en lasten omvatten: beperkt vergelijkbaar.
    if veld == "resultaat" and {begin["status"], punt["status"]} == {"gerapporteerd", "afgeleid"}:
        uit["vaststelling"] = {"van": begin["status"], "tot": punt["status"]}
    if voorbehoud := {j: p["voorbehoud"] for j, p in ((van, begin), (jaar, punt)) if p.get("voorbehoud")}:
        uit["voorbehoud"] = {"jaren": list(voorbehoud), "tekst": next(iter(voorbehoud.values()))}
    if was <= 0 or nu <= 0:
        return {**uit, "woorden": _in_woorden(was, nu, veld)}
    verhouding = nu / was
    uit["groei"] = str((verhouding - 1) * 100)
    if jaar != van and (begin["afronding"] or punt["afronding"]):
        ruim, krap = was - begin["afronding"], was + begin["afronding"]
        hoogst = (nu + punt["afronding"]) / ruim if ruim > 0 else None
        # Dezelfde grens als bij Prijs: de afronding kan de verhouding meer dan 1% veranderen.
        if hoogst is None or hoogst * 100 > verhouding * 101:
            uit["geschat"] = True
        uit["grenzen"] = [(nu - punt["afronding"]) / krap, hoogst]
    return uit


def onvergelijkbaar(van, begin, punt):
    """Waarom dit boekjaar niet met het beginjaar te vergelijken is, of None."""
    if begin["valuta"] != punt["valuta"]:
        return f"Gerapporteerd in {punt['valuta']}, {van} in {begin['valuta']}."
    if begin.get("basis") != punt.get("basis"):
        return f"Betreft {_activiteiten(punt['basis'])}, {van} {_activiteiten(begin['basis'])}."
    if begin.get("soort") != punt.get("soort"):
        return f"Het verslag splitst de soorten aandelen anders uit dan dat over {van}."
    # Beide bedragen staan op de basis van het laatste verslag, behalve waar een overgang na het ene en vóór het andere onverklaard is.
    ouder, nieuwer = begin.get("breuken", []), punt.get("breuken", [])
    breuk = next((b for b in ouder + nieuwer if b not in ouder or b not in nieuwer), None)
    return _onzekere_basis(breuk) if breuk else None


def _onzekere_basis(breuk):
    """Waarom de aandelenbasis vóór en na deze overgang niet aantoonbaar gelijk is."""
    if breuk["soort"] == "gat":
        return ("Niet vast te stellen op welke aandelenbasis deze winst per aandeel staat. Geen later jaarverslag herhaalt een bedrag uit "
                f"het verslag over het boekjaar tot {breuk['na']} onder hetzelfde begrip.")
    if breuk["soort"] == "onbeslist":
        return ("Niet vast te stellen op welke aandelenbasis deze winst per aandeel staat. Het jaarverslag over "
                f"{breuk['verslag']} meldt een splitsing (verhouding {' of '.join(breuk['verhoudingen'])}), maar de afgeronde bedragen over "
                "eerdere jaren laten niet zien of zij daarin is verwerkt.")
    return andere_basis(breuk)


def _activiteiten(basis):
    return "alleen de voortgezette activiteiten" if basis == _VOORTGEZET else "de hele groep"


def _in_woorden(was, nu, veld):
    _, winst, verlies = _REEKSEN[veld]
    if was < 0 and nu < 0:
        return f"{verlies} werd {'kleiner' if nu > was else 'groter'}" if nu != was else f"{verlies} bleef gelijk"
    if was == nu:
        return "bleef nul"
    naam = [winst if w > 0 else verlies if w < 0 else "nul" for w in (was, nu)]
    return f"van {naam[0]} naar {naam[1]}"


def _tegenover(groei, omzet):
    """Of een reeks harder of minder hard groeit dan de omzet; gelijk als het verschil binnen de weergave of de afronding valt."""
    if "groei" not in groei or "groei" not in omzet:
        return None
    verschil = Decimal(groei["groei"]) - Decimal(omzet["groei"])
    (laag, hoog), (omzet_laag, omzet_hoog) = (g.get("grenzen") or [1 + Decimal(g["groei"]) / 100] * 2 for g in (groei, omzet))
    overlapt = (hoog is None or hoog >= omzet_laag) and (omzet_hoog is None or omzet_hoog >= laag)
    return "gelijk" if abs(verschil) < GELIJK or overlapt else "harder" if verschil > 0 else "minder"
