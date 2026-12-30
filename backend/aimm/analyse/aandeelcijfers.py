"""De cijfers en zinnen van Aandelen en winst per aandeel in de vorm van `cijfer`. De bedragen en de conclusie volgen uit `kapitaalallocatie.py`;
hier staat hoe zij heten, hoe het aantal aandelen is berekend en waarom iets openblijft."""

from decimal import Decimal

from .cijfer import cijfer
from .notatie import gemeld, getal, klein, per_tekst
from .vaststelling import GESCHAT

_WINST, _GEWOON, _AANTAL = "Winst voor aandeelhouders", "Winst voor gewone aandeelhouders", "Aantal aandelen"
_DEEL, _INKOOP, _MAAT = "Mijn deel per aandeel", "Betaald voor inkoop", "Inkoop als deel van de winst"
_GEMIDDELD = "gewogen gemiddelde over het boekjaar, verwaterd"
_BRUTO = "vóór verrekening van uitgifte"
_PER_AANDEEL = "Verwaterde winst per aandeel"


def _miljoenen(waarde, valuta):
    return f"{getal(Decimal(waarde) / 10**6, 3)} miljoen {valuta}"


def _in_miljoenen(aantal, decimalen=1):
    return getal(Decimal(aantal) / 10**6, decimalen, decimalen)


def _ongeveer(deel):
    return "≈ " if deel.get("geschat") else ""


def _verandering(waarde, decimalen):
    """Met teken; wat op nul afrondt, krijgt er geen."""
    tekst = getal(abs(Decimal(waarde)), decimalen, decimalen)
    teken = "" if not tekst.strip("0,.") else "−" if Decimal(waarde) < 0 else "+"
    return f"{teken}{tekst}%"


def _tussen(grenzen, decimalen):
    laag, hoog = ("onbekend" if g is None else _verandering(g, decimalen) for g in grenzen)
    return f"tussen {laag} en {hoog}"


def _groep(feiten, *zinnen, kop=None):
    return {**({"kop": kop} if kop else {}), "posten": [{"zinnen": list(zinnen), "feiten": list(feiten)}]}


def _herkomst(regels, groepen):
    return {"regels": [r for r in regels if r], "groepen": groepen} if groepen or any(regels) else None


def _vastgesteld(deel):
    """De status en de schatting van een bedrag dat er is."""
    return {"status": deel.get("status"), "geschat": GESCHAT if deel.get("geschat") else None}


# ---------------------------------------------------------------- de bedragen van een boekjaar


def _winsten(jaar, bron, winstnaam):
    """De winst voor aandeelhouders, en die voor gewone aandeelhouders als het verslag haar bewijst."""
    periode, valuta = {"jaar": jaar, **{k: bron[k] for k in ("start", "eind") if k in bron}}, bron.get("valuta")
    moeder, teller = bron["moederwinst"], bron.get("teller") or {}
    zelfde = (f"Het verslag meldt geen winst voor minderheden. De {klein(winstnaam)} is dan volledig voor de aandeelhouders."
              if moeder.get("groepswinst") else None)
    uit = {"winst": cijfer(begrip=_WINST, periode=periode, waarde=moeder.get("waarde"), eenheid=valuta, reden=moeder.get("reden"), **_vastgesteld(moeder),
                           herkomst=_herkomst([zelfde], [_groep(moeder["feiten"])]) if moeder.get("feiten") else None)}
    if teller.get("waarde") is None or teller.get("zekerheid") != "bewezen":
        return uit
    groepen = [_groep(_met_rol(teller.get("feiten") or ()))]
    if verloop := teller.get("verloop"):
        groepen.append(_groep(verloop["feiten"], (
            "Het hele jaar bestond het eigen vermogen van de aandeelhouders alleen uit gewoon kapitaal en reserves. De kolommen "
            f"{', '.join(verloop['kolommen'])} tellen aan het begin en het einde op tot het totaal en sluiten op alle gemelde mutaties. "
            "Daarom telt de hele winst van de aandeelhouders voor gewone aandeelhouders.")))
    return {**uit, "gewoon": cijfer(begrip=_GEWOON, periode=periode, waarde=teller["waarde"], eenheid=valuta, **_vastgesteld(teller), herkomst=_herkomst([], groepen))}


def _met_rol(feiten):
    return [{**f, **({"rol": "Afgetrokken"} if f.get("teken") == -1 else {})} for f in feiten]


def _inkoop(periode, bedrag, bron):
    """Wat het verslag als inkoop meldt, met posten waarin een niet gemelde betaling kan zitten en wat het bedrag bevestigt."""
    groepen = [_groep(bron[veld], kop=kop) for veld, kop in (("feiten", None), ("mogelijk", "Kan deze betaling bevatten"), ("bevestiging", "Bevestigd door")) if bron.get(veld)]
    herkomst = _herkomst([bron.get("verslag") and f"Volgens {bron['verslag']}.", bron.get("uitleg")], groepen)
    bekend = bedrag.get("waarde") is not None
    return cijfer(begrip=_INKOOP, periode=periode, waarde=bedrag.get("waarde"), eenheid=bedrag.get("valuta"), reden=bedrag.get("reden"), grens=bedrag.get("grens"),
                  status=bron.get("status") if bekend else None, kort=[_BRUTO] if bekend else None,
                  herkomst=herkomst if any(bron.get(veld) for veld in ("feiten", "mogelijk", "uitleg")) else None)


def _maat(periode, maat, inkoop, winst):
    """De inkoop als percentage van de winst. Mist een van beide bedragen, dan is dat de reden."""
    if maat.get("verlies"):
        return cijfer(begrip=_MAAT, periode=periode, woorden="verlies", reden="verlies, dus geen percentage")
    bekend = maat.get("waarde") is not None
    return cijfer(begrip=_MAAT, periode=periode, waarde=maat.get("waarde"), eenheid="%", grens=maat.get("grens"), status=maat.get("status"),
                  reden=None if bekend else maat.get("reden") or inkoop.get("reden") or winst.get("reden"))


# ---------------------------------------------------------------- het aantal aandelen


def _splitsing(s):
    return f"{getal(s['nieuw'], 6)} voor {getal(s['oud'], 6)}"


def _aantalherkomst(aantal, afgeleid, bron, winst, waarde):
    """De gemelde of afgeleide herkomst van het aantal, met de zekerheid van de winst en de splitsingen."""
    splitsingen, teller, feit = winst.get("splitsingen") or (), bron.get("teller") or {}, bron.get("aantal")
    factoren = "".join(f" × {getal(s['nieuw'], 6)} / {getal(s['oud'], 6)}" for s in splitsingen)
    regels, groepen = [], []
    if afgeleid and teller.get("waarde") is not None and winst.get("gemeld"):
        regels.append(f"Berekening · {_ongeveer(teller)}{_miljoenen(teller['waarde'], bron['valuta'])} / {gemeld(winst['gemeld'], winst['valuta'])}{factoren} = "
                      f"{waarde} miljoen aandelen")
        hoog, laag = aantal.get("hoog"), aantal.get("laag")
        if aantal.get("grens") and hoog:
            regels.append(f"De afronding kan de bovengrens zelf verhogen tot {_in_miljoenen(hoog)} miljoen. Het werkelijke aantal kan lager zijn.")
        if laag:
            regels.append(f"De afronding van de gebruikte bedragen laat {_in_miljoenen(laag)} tot {_in_miljoenen(hoog) if hoog else 'onbekend'} miljoen toe.")
        if teller.get("zekerheid") == "onzeker":
            regels.append("Het verslag meldt geen winst voor gewone aandeelhouders en geen vergoeding op andere eigenvermogensinstrumenten. Het bewijst ook niet "
                          "dat die er niet is. De berekening gaat uit van geen vergoeding.")
        if teller.get("aanwijzing"):
            groepen.append(_groep([teller["aanwijzing"]], (
                "Dit bedrag wijst op andere eigenvermogensinstrumenten. Uit de verankering en de rekenrelaties blijkt niet dat het een vergoeding aan de houders "
                "daarvan is. Daarom is het aantal een bovengrens."), kop="Niet afgetrokken"))
        soorten = ", gemeld zonder uitsplitsing naar soort: zij geldt voor alle soorten aandelen samen" if bron.get("alle_soorten") else ""
        groepen += [_groep(_met_rol(teller.get("feiten") or ())), _groep([winst["feit"]] if winst.get("feit") else [], f"{_PER_AANDEEL}{soorten}")]
    elif feit:
        if factoren:
            regels.append(f"Berekening · {_in_miljoenen(feit['waarde'], 3)} miljoen{factoren} = {_ongeveer(aantal)}{_in_miljoenen(aantal['waarde'], 3)} miljoen aandelen")
        groepen.append(_groep([feit["feit"]]))
    groepen += [_groep([s["feit"]], f"Omgerekend voor de splitsing van {_splitsing(s)}, zoals de winst per aandeel. Het jaarverslag over {s['verslag']} meldt die verhouding.")
                for s in splitsingen]
    return _herkomst(regels, groepen)


def _aantal(jaar, aantal, soort, bron, winst):
    bekend = aantal.get("waarde") is not None
    waarde = bekend and f"{f'{aantal['grens']} ' if aantal.get('grens') else _ongeveer(aantal)}{_in_miljoenen(aantal['waarde'])}"
    return cijfer(begrip=_AANTAL, periode={"jaar": jaar}, waarde=aantal.get("waarde"), eenheid="aandelen", grens=aantal.get("grens"), reden=aantal.get("reden"),
                  status=soort["status"] if bekend else None, geschat=GESCHAT if aantal.get("geschat") else None,
                  kort=["door het verlies tellen mogelijke aandelen niet mee"] if bekend and aantal.get("verlies") else None,
                  voorbehoud=[_GEMIDDELD] if bekend else None,
                  herkomst=_aantalherkomst(aantal, bool(soort.get("merk")), bron, winst, waarde) if bekend else None)


# ---------------------------------------------------------------- de verandering over de periode


def _deel(van, jaar, deel, voorbehoud):
    """De verandering van mijn deel tot dit jaar, met die van het aantal aandelen en de ruimte door afronding."""
    bekend = deel.get("groei") is not None
    ongeveer = _ongeveer(deel)
    kort = [f"aantal aandelen {ongeveer}{_verandering(deel['aantal'], 2)}", *([f"door afronding {_tussen(deel['grenzen'], 2)}"] if deel.get("grenzen") else [])] if bekend else None
    return cijfer(begrip="Groei van mijn deel per aandeel", periode={"van": {"jaar": van}, "tot": {"jaar": jaar}}, waarde=deel.get("groei"), eenheid="%",
                  reden=deel.get("reden"), **_vastgesteld(deel), kort=kort, voorbehoud=voorbehoud,
                  herkomst={"regels": [f"Berekend als aantal in {van} / aantal in {jaar} − 1."]})


def _keten(p):
    """De drie stappen van de groei. Mijn deel blijft open als de verklaring openblijft; het aantal staat er alleen als het vaststaat."""
    keten, periode = p["keten"], {"van": {"jaar": p["van"]}, "tot": {"jaar": p["tot"]}}
    deel, gewoon = keten["deel"], keten["soort"] == "gewoon"

    def groei(begrip, stap, basis=None):
        return cijfer(begrip=begrip, periode=periode, basis=basis, waarde=stap.get("groei"), eenheid="%", woorden=stap.get("woorden"), reden=stap.get("reden"),
                      **_vastgesteld(stap), voorbehoud=p["voorbehoud"])

    houders = f"{'gewone ' if gewoon else ''}aandeelhouders"
    uit = {"winst": groei(f"Groei van de winst voor {houders}", keten["winst"], f"voor {houders}")}
    if "moederwinst" in keten:
        uit["moederwinst"] = groei("Groei van de winst voor aandeelhouders", keten["moederwinst"], "voor alle aandeelhouders van de moeder")
    if "reden" in keten:
        uit["deel"] = cijfer(begrip=_DEEL, periode=periode, reden=keten["reden"])
    elif deel.get("onbeslist"):
        uit["deel"] = cijfer(begrip=_DEEL, periode=periode, woorden="niet vast te stellen", kort=[_tussen(deel["grenzen"], 0)])
    else:
        uit["deel"] = cijfer(begrip=_DEEL, periode=periode, waarde=deel.get("groei"), eenheid="%", **_vastgesteld(deel))
    if deel.get("aantal") is not None and not deel.get("onbeslist"):
        uit["aantal"] = cijfer(begrip=_AANTAL, periode=periode, waarde=deel["aantal"], eenheid="%", **_vastgesteld(deel))
    return {**uit, "per_aandeel": groei("Groei van de winst per aandeel", keten["per_aandeel"])}


# ---------------------------------------------------------------- de zinnen


def _conclusie(p):
    """[gewone tekst, de kern, rest], met de spaties ertussen. Blijft de verklaring open, dan met de reden en het verschil in groei."""
    voor, kern, na = p["conclusie"]
    keten, slot = p["keten"], []
    if na:
        slot.append(na if na.startswith(",") else f" {na}")
    if "reden" in keten:
        slot.append(f" {keten['reden']}")
    if verschil := keten.get("verschil"):
        slot.append(f" De groei van de winst per aandeel ligt {getal(abs(Decimal(verschil)), 1, 1)} procentpunt {'lager' if Decimal(verschil) < 0 else 'hoger'} dan die van de winst.")
    return [f"{voor} " if voor else "", kern, "".join(slot)]


def _open(p):
    """Waarom een getal openblijft: per reden de boekjaren, en wat alleen voor de hele periode geldt."""
    jaren, totaal = p["jaren"], p["totaal"]
    begin = jaren[0]["aantal"].get("reden")

    def deel(j):
        # Een open aantal in dit jaar of het beginjaar staat al bij het aantal.
        reden = j["deel"].get("reden")
        return None if reden in (j["aantal"].get("reden"), begin) else reden

    soorten = ((_AANTAL, lambda j: j["aantal"].get("reden")), (_DEEL, deel), (_INKOOP, lambda j: j["inkoop"].get("reden")),
               (_WINST, lambda j: j["winst"].get("reden")), (_MAAT, lambda j: j["maat"].get("reden")))
    regels = [f"{naam} open in {welke} · {tekst}" for naam, reden in soorten
              for welke, tekst in per_tekst([(j["jaar"], reden(j)) for j in jaren if reden(j)])]
    per_jaar = {j[veld].get("reden") for j in jaren for veld in ("inkoop", "winst")}
    periode = dict.fromkeys(totaal[veld].get("reden") for veld in ("inkoop", "winst", "maat"))
    return regels + [f"Hele periode open · {r}" for r in periode if r and r not in per_jaar]


def _aantalregel(p, winsten):
    """De bron van het aantal aandelen, in één regel."""
    soort, jaren = p["aantal"], p["jaren"]
    teken = "hoogstens (≤), " if any(j["aantal"].get("grens") for j in jaren) else _ongeveer(soort)
    splitsing = ", omgerekend voor de splitsing" if any((winsten.get(str(j["jaar"])) or {}).get("splitsingen") for j in jaren) else ""
    afronding = f" · ≈ {'ook ' if soort.get('geschat') else ''}door afronding in het verslag" if soort.get("afgerond") else ""
    return f"{teken}{soort['kort']}{splitsing}, {_GEMIDDELD}{afronding}"


def _lengte(p):
    lengte = p["keten"]["winst"].get("lengte") or p["keten"]["per_aandeel"].get("lengte")
    return lengte and f"beperkt vergelijkbaar: {p['van']} telt {lengte['van']} weken, {p['tot']} telt er {lengte['tot']}"


def _zinnen(p, winsten):
    methode = ("Aantal = winst voor gewone aandeelhouders / verwaterde winst per aandeel, omdat het begin- of eindjaar geen totaal meldt."
               if p["aantal"].get("merk") else None)
    zinnen = {"conclusie": _conclusie(p), "open": _open(p), "aantal": _aantalregel(p, winsten), "methode": methode, "lengte": _lengte(p)}
    return {naam: zin for naam, zin in zinnen.items() if zin is not None}


def met_aandeelcijfers(analyse):
    """Zet per periode de cijfers en zinnen klaar. De status van elk bedrag staat dan al in de uitkomst."""
    if not (uitkomst := analyse.get("kapitaalallocatie")):
        return analyse
    winsten, bronnen = analyse["groei"]["winst_per_aandeel"], uitkomst["boekjaren"]
    winstnaam = {r[0]: r[1] for r in analyse["winstkwaliteit"]["regels"]}["groepswinst"]
    vast = {jaar: _winsten(int(jaar), bron, winstnaam) for jaar, bron in bronnen.items()}
    for p in uitkomst["perioden"].values():
        if "keten" not in p:
            continue
        van = p["van"]
        for j in p["jaren"]:
            jaar = j["jaar"]
            sleutel, periode = str(jaar), {"jaar": jaar}
            bron = bronnen[sleutel]
            j["cijfers"] = {**vast[sleutel], "aantal": _aantal(jaar, j["aantal"], p["aantal"], bron, winsten.get(sleutel) or {}),
                            **({} if jaar == van else {"deel": _deel(van, jaar, j["deel"], p["voorbehoud"])}),
                            "inkoop": _inkoop(periode, j["inkoop"], bron["inkoop"]), "maat": _maat(periode, j["maat"], j["inkoop"], j["winst"])}
        hele, totaal = {"van": {"jaar": van}, "tot": {"jaar": p["tot"]}}, p["totaal"]
        totaal["cijfers"] = {"inkoop": _inkoop(hele, totaal["inkoop"], {}), "maat": _maat(hele, totaal["maat"], totaal["inkoop"], totaal["winst"]),
                             "winst": cijfer(begrip=_WINST, periode=hele, waarde=totaal["winst"].get("waarde"), eenheid=totaal["winst"].get("valuta"), reden=totaal["winst"].get("reden"))}
        p["keten"]["cijfers"] = _keten(p)
        p["zinnen"] = _zinnen(p, winsten)
    return analyse
