"""De cijfers en zinnen van Groei van omzet tot winst in de vorm van `cijfer`. Zij volgen uit `groei.py`, dat elke vergelijking trekt; hier staat
hoe elk bedrag heet, wat de vergelijking begrenst en wat de kaart daarover zegt."""

from decimal import Decimal

from .cijfer import cijfer
from .groei import REEKSEN
from .notatie import gemeld, getal, groot, jarenreeks, klein, met_teken, opsomming, per_aandeel, per_tekst, samen_of_per_jaar
from .vaststelling import GESCHAT

_LID = {"omzet": "de", "resultaat": "het", "groepswinst": "de", "per_aandeel": "de"}
# Waar het jaarbedrag met zijn herkomst in de jaarrij staat; de winst per aandeel staat daar niet.
_PADEN = {"omzet": ["omzet"], "resultaat": ["resultaat"], "groepswinst": ["kas", "groepswinst"]}
_ONZEKER, _BEPERKT = "aandelenbasis onzeker", "beperkt vergelijkbaar"
_AFRONDING = "De afronding in het verslag kan deze uitkomst merkbaar veranderen."


def _naam(veld):
    return REEKSEN[veld][0]


# ---------------------------------------------------------------- de bedragen per boekjaar


def _splitsing(deel):
    return f"{getal(deel['nieuw'], 6)} voor {getal(deel['oud'], 6)}"


def _aandeelherkomst(jaar, punt):
    """Het gemelde bedrag per aandeel en elke splitsing waarvoor het is omgerekend, met het bewijs uit de jaarverslagen."""
    if not punt.get("feit"):
        return None
    waar = "uit" if punt["verslag"] == jaar else f"over {jaar}, als vergelijkend cijfer in"
    splitsingen, valuta = punt["splitsingen"], punt["valuta"]
    posten = [{"zinnen": [], "feiten": [punt["feit"]]}] + [
        {"zinnen": [f"Omgerekend voor de splitsing van {_splitsing(s)}. Het jaarverslag over {s['verslag']} meldt die verhouding en rekent eerdere jaren ermee om."],
         "feiten": [s["feit"]]} for s in splitsingen]
    keer = " ".join([gemeld(punt["gemeld"], valuta), *(f"× {getal(s['oud'], 6)} / {getal(s['nieuw'], 6)}" for s in splitsingen)])
    return {"regels": [f"Verwaterde winst per aandeel {waar} het jaarverslag over {punt['verslag']}."], "groepen": [{"posten": posten}],
            **({"stappen": [f"{keer} = {per_aandeel(punt['bedrag'], valuta, 6)}"]} if splitsingen else {})}


def _bedrag(veld, punt, bron=None):
    bekend, onzeker = "bedrag" in punt, punt.get("basis_onzeker")
    per = veld == "per_aandeel"
    return cijfer(begrip=groot(_naam(veld)), periode={"jaar": punt["jaar"], **{naam: punt[k] for naam, k in (("start", "start"), ("eind", "datum")) if punt.get(k)}},
                  basis=punt.get("basis"), waarde=punt.get("bedrag"), eenheid=punt.get("valuta"), status=punt.get("status") if bekend else None,
                  reden=None if bekend else punt.get("reden"), per="aandeel" if per else None,
                  kort=[f"verwaterd{', gewoon aandeel' if punt.get('soort') else ''}"] if per and bekend else None,
                  toets={"woorden": _ONZEKER, "uitleg": " ".join(onzeker)} if onzeker else None,
                  vergelijking=[punt["onvergelijkbaar"]] if punt.get("onvergelijkbaar") else None,
                  herkomst=_aandeelherkomst(punt["jaar"], bron or {}) if per else {"pad": _PADEN[veld]})


def _merk(punt):
    """Wat in de tabel bij een bedrag staat dat geen gewone index heeft."""
    if "bedrag" not in punt:
        return None
    return ("verlies" if Decimal(punt["bedrag"]) < 0 else "niet vergelijkbaar" if punt.get("onvergelijkbaar")
            else _ONZEKER if "index" not in punt and punt.get("basis_onzeker") else None)


def _is_beperkt(deel):
    return bool(deel.get("lengte") or deel.get("vaststelling"))


# ---------------------------------------------------------------- de groei van een reeks


def _bedragstatus(veld, punten):
    """Hoe beide bedragen zijn vastgesteld en waarover zij gaan."""
    bekend = [p for p in (punten[0], punten[-1]) if "bedrag" in p]

    def per(tekst):
        return samen_of_per_jaar([(p["jaar"], tekst(p)) for p in bekend])

    soort = "verwaterd" + (", gewoon aandeel" if any(p.get("soort") for p in (punten[0], punten[-1])) else "")
    return " · ".join(deel for deel in (soort if veld == "per_aandeel" else None, per(lambda p: p.get("status")), per(lambda p: (p.get("basis") or "").lower()),
                                       per(lambda p: _ONZEKER if p.get("basis_onzeker") else None)) if deel)


def _puntreden(punt):
    """Waarom een jaarbedrag openblijft of niet met het beginjaar te vergelijken is."""
    if reden := punt.get("onvergelijkbaar"):
        return f"niet te vergelijken met het beginjaar · {reden}"
    if reden := punt.get("reden"):
        return f"open · {reden}"
    # Zonder index en zonder vergelijking staat de onzekere basis nergens anders.
    return f"{_ONZEKER} · {punt['basis_onzeker'][0]}" if "index" not in punt and punt.get("basis_onzeker") else None


def _grenzen(veld, van, tot, reeks, basisverschil):
    """Elk voorbehoud van de kaart dat over de groei van deze reeks gaat, voluit."""
    g, punten, uit = reeks["groei"], reeks["punten"], []
    if g.get("geschat"):
        uit.append(f"≈ {_AFRONDING}")
    if lengte := g.get("lengte"):
        uit.append(f"{_BEPERKT}: {van} telt {lengte['van']} weken, {tot} telt er {lengte['tot']}. De groei is niet omgerekend.")
    if hoe := g.get("vaststelling"):
        uit.append(f"{_BEPERKT}: {van} is {hoe['van']}, {tot} {hoe['tot']}. Andere baten en lasten kunnen meetellen.")
    if voorbehoud := g.get("voorbehoud"):
        uit.append(f"voorbehoud bij de {_naam('omzet')} van {jarenreeks(voorbehoud['jaren'])}: {voorbehoud['tekst']}")
    open_ = [(p["jaar"], reden) for p in (punten[0], punten[-1]) if (reden := _puntreden(p))]
    redenen = [f"{jaren}: {reden}" for jaren, reden in per_tekst(open_)]
    uit += redenen or ([g["reden"]] if "groei" not in g and not g.get("woorden") and g.get("reden") else [])
    return uit + (basisverschil if veld == "per_aandeel" else [])


def _groei(veld, van, tot, reeks, basisverschil):
    g = reeks["groei"]
    begrensd = [_AFRONDING] * bool(g.get("geschat")) + (basisverschil if veld in ("groepswinst", "per_aandeel") else [])
    return cijfer(begrip=f"Groei van {_LID[veld]} {_naam(veld)}", periode={"van": {"jaar": van}, "tot": {"jaar": tot}}, waarde=g.get("groei"), eenheid="%",
                  woorden=g.get("woorden"), reden=g.get("reden"), status=g.get("status"), geschat=GESCHAT if g.get("geschat") else None, opbouw=g.get("merk"),
                  kort=[_BEPERKT] if _is_beperkt(g) else None, voorbehoud=begrensd or None, vergelijking=_grenzen(veld, van, tot, reeks, basisverschil) or None)


# ---------------------------------------------------------------- de zinnen over de periode


def _groeitekst(g):
    return f"{'≈ ' if g.get('geschat') else ''}{met_teken(g['groei'], getal(abs(Decimal(g['groei'])), 1, 1))}%"


def _beweging(g):
    waarde = Decimal(g["groei"])
    return ("bleef", "gelijk") if not waarde else ("groeide" if waarde > 0 else "daalde", f"met {'≈ ' if g.get('geschat') else ''}{getal(abs(waarde), 1, 1)}%")


def _vaststaat(van, tot, reeksen):
    """Welke reeks harder ging dan de omzet en welke achterbleef, in één zin."""
    omzet, winst = reeksen["omzet"]["groei"], [(f"{_LID[v]} {_naam(v)}", reeksen[v]["groei"]) for v in list(REEKSEN)[1:]]
    if "groei" in omzet:
        doet, hoeveel = _beweging(omzet)
        delen = [f"{doet} de {_naam('omzet')} {hoeveel}"]
    else:
        delen = [f"blijft de groei van de {_naam('omzet')} open{f' ({omzet["woorden"]})' if omzet.get('woorden') else ''}"]
    for soort, een, meer in (("harder", "lag daarboven", "lagen daarboven"), ("gelijk", "ging ongeveer gelijk op", "gingen ongeveer gelijk op"),
                             ("minder", "lag daaronder", "lagen daaronder")):
        if deel := [f"{naam} ({_groeitekst(g)})" for naam, g in winst if g.get("tegenover_omzet") == soort]:
            delen.append(f"{opsomming(deel)} {meer if len(deel) > 1 else een}")
    delen += [f"{naam} {' '.join(_beweging(g))}" for naam, g in winst if "groei" in g and not g.get("tegenover_omzet")]
    for woorden in dict.fromkeys(g["woorden"] for _, g in winst if g.get("woorden")):
        delen.append(f"bij {opsomming(naam for naam, g in winst if g.get('woorden') == woorden)}: {woorden}")
    if open_ := [naam for naam, g in winst if "groei" not in g and not g.get("woorden")]:
        delen.append(f"de groei van {opsomming(open_)} blijft open")
    return f"van {van} naar {tot} {'; '.join(delen)}."


def _activiteiten(basis):
    return "de hele groep" if basis == "Hele groep" else f"alleen de {klein(basis)}"


def _zinnen(periode):
    """`buiten`: elk jaar buiten de vergelijking met de reden. De andere zinnen bestaan alleen als er reeksen zijn."""
    uit = {"buiten": [f"{jaren} · niet in deze vergelijking, de {_naam('omzet')} is open · {reden}"
                      for jaren, reden in per_tekst([(b["jaar"], b["reden"]) for b in periode.get("buiten", ())])],
           "basisverschil": [f"In {jaren} verschilt ook de winstbasis: {tekst}." for jaren, tekst in per_tekst(
               [(b["jaar"], f"de {_naam('groepswinst')} betreft {_activiteiten(b['groepswinst'])}, de {_naam('per_aandeel')} {_activiteiten(b['per_aandeel'])}")
                for b in periode.get("basisverschil", ())])]}
    if not (reeksen := periode.get("reeksen")):
        return uit
    voorbehoud = reeksen["omzet"]["groei"].get("voorbehoud")
    return {**uit, "vaststaat": _vaststaat(periode["van"], periode["tot"], reeksen),
            "redenen": [f"{groot(_naam(veld))} {jaren}: {reden}" for veld, reeks in reeksen.items() for jaren, reden in per_tekst(
                [(p["jaar"], f"open · {p['reden']}") for p in reeks["punten"] if p.get("reden") and not p.get("onvergelijkbaar")])],
            **({"afronding": f"≈ {_AFRONDING}"} if any(p.get("geschat") for r in reeksen.values() for p in r["punten"]) else {}),
            **({"voorbehoud": {"bij": f"bij de {_naam('omzet')} van {jarenreeks(voorbehoud['jaren'])}", "tekst": voorbehoud["tekst"]}} if voorbehoud else {})}


def met_groeicijfers(analyse):
    """Zet bij elke periode de cijfers en zinnen klaar. De status van elk bedrag staat dan al in de uitkomst."""
    if not (groei := analyse.get("groei")):
        return analyse
    winsten = {jaar: _bedrag("per_aandeel", {"jaar": int(jaar), **winst}, winst) for jaar, winst in groei["winst_per_aandeel"].items()}
    groei["cijfers"] = {"per_aandeel": winsten}
    for periode in groei["perioden"].values():
        zinnen = periode["zinnen"] = _zinnen(periode)
        for veld, reeks in periode.get("reeksen", {}).items():
            reeks["bedragstatus"] = _bedragstatus(veld, reeks["punten"])
            reeks["cijfer"] = _groei(veld, periode["van"], periode["tot"], reeks, zinnen["basisverschil"])
            for punt in reeks["punten"]:
                punt["cijfer"] = _bedrag(veld, punt, groei["winst_per_aandeel"].get(str(punt["jaar"])))
                punt.update({k: v for k, v in (("merk", _merk(punt)), ("beperkt", _is_beperkt(punt))) if v})
    return analyse
