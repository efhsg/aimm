"""Hoeveel van de groei bij één aandeel terechtkomt: de winst, het deel van het bedrijf per aandeel en de inkoop.

De verwaterde winst per aandeel groeit door meer winst of doordat elk aandeel een groter deel van het bedrijf werd. Dat deel is het
omgekeerde van het aantal aandelen. De verklaring geldt alleen als winst, aantal en winst per aandeel in begin- en eindjaar bij
elkaar horen; anders blijven de bekende bedragen staan met de reden. De periode is die van de groei van omzet tot winst.
"""

from decimal import Decimal

from ..aandelensoort import voor_soort
from .gemiddeldewinst import VERGOEDING
from .groei import halve_eenheid, onvergelijkbaar, vergelijk
from .prijs import afrondingsmarge, omgerekend

PRIJS = "Dit zegt niet of de inkoop goed geprijsd was."
# Onder deze verandering in procenten toont de kaart +0,0%.
_GELIJK = Decimal("0.05")
_BIJNA_GELIJK = Decimal("1.02")


def kapitaalallocatie(groei, rijen, winsten, aandeelhouders, uitkeringen):
    """Per periode de keten, het verloop per boekjaar en de vaststelling. `boekjaren` bevat eenmaal de bronbedragen."""
    if not groei:
        return None
    winsten, aandeelhouders, uitkeringen = ({r["jaar"]: r for r in lijst} for lijst in (winsten, aandeelhouders, uitkeringen))
    jaren = {rij["jaar"]: _boekjaar(rij, winsten.get(rij["jaar"], {}), aandeelhouders.get(rij["jaar"], {}),
                                    uitkeringen.get(rij["jaar"], {})) for rij in rijen[-10:]}
    return {"boekjaren": {str(jaar): b["bron"] for jaar, b in jaren.items()},
            "perioden": {n: _periode(p, jaren) for n, p in groei["perioden"].items()}}


def aandeelhouderswinst(reeks):
    """Voor Prijs, met dezelfde bedragen en afleiding als in de kaart: per boekjaar de `winsten` voor gewone aandeelhouders, en van het
    laatste boekjaar het gemelde en het afgeleide aantal aandelen met de winst per aandeel die daarbij hoort, of telkens de reden."""
    aandeel = reeks.get("per_aandeel") or {}
    jaar = (aandeel.get("winst") or {}).get("boekjaar")
    rijen, winsten, bronnen = ({r["jaar"]: r for r in lijst or () if "jaar" in r}
                               for lijst in (reeks.get("jaren"), aandeel.get("boekjaren"), reeks.get("aandeelhouders")))
    rij, winst = rijen.get(jaar, {}), winsten.get(jaar, {})
    bron = bronnen.get(jaar) or _uit_boekwaarde(reeks.get("boekwaarde") or {}, jaar)
    laatste, bedrag = _boekjaar(rij, winst, bron, {}), _per_aandeel(winst.get("bedragen", {}))
    return {"jaar": jaar, "per_aandeel": bedrag if "reden" in bedrag else {**bedrag, "marge": _marge_per_aandeel(bron, bedrag)},
            "gemeld": {**laatste["gemeld"], **({"feit": bron["aantal"]["feit"]} if "aantal" in bron else {})}, "afgeleid": laatste["afgeleid"],
            "winsten": {j: _winst_gewoon(rijen.get(j, {}), bron) for j, bron in bronnen.items()}}


def _uit_boekwaarde(boekwaarde, jaar):
    """Bij een bank of verzekeraar staat de winst voor gewone aandeelhouders bij de boekwaarde. Een grens blijft een grens."""
    winst = boekwaarde.get("winst") or {}
    if boekwaarde.get("boekjaar") != jaar or "waarde" not in winst:
        return {"teller": {"reden": winst.get("reden")}}
    return {"eind": boekwaarde["eind"], "valuta": boekwaarde["valuta"],
            "teller": {"waarde": winst["waarde"], "feiten": winst["feiten"], "status": winst.get("grens") or "bewezen"}}


def _winst_gewoon(rij, bron):
    """De winst voor gewone aandeelhouders van één boekjaar uit het verslag over dat jaar en anders uit het volgende, met haar
    afrondingsmarge. De kaart volgt juist het verslag van de winst per aandeel."""
    if "aanvulling" in bron:
        rij, bron = {}, bron["aanvulling"]
    teller = bron.get("teller") or {}
    if "waarde" not in teller:
        return {"reden": teller.get("reden") or (bron.get("moederwinst") or {}).get("reden") or "De winst voor aandeelhouders ontbreekt."}
    return {**{k: teller[k] for k in ("waarde", "status", "feiten", "aanwijzing") if k in teller}, "valuta": bron["valuta"],
            "marge": str(_marge(teller, _terugval(rij, bron))), **{k: bron[k] for k in ("verslag", "voortgezet") if k in bron},
            "andere_activiteiten": _andere_activiteiten(bron)}


# ---------------------------------------------------------------- de bedragen per boekjaar


def _boekjaar(rij, winst, bron, uitkering):
    moeder, teller = bron.get("moederwinst") or {"reden": "Geen jaarcijfers over dit boekjaar."}, bron.get("teller") or {}
    inkoop = uitkering.get("inkoop") or {"reden": "Geen verslag meldt de kasstromen over dit boekjaar."}
    if "waarde" in inkoop:
        inkoop = {**inkoop, "valuta": uitkering["valuta"]}
    per_aandeel = _per_aandeel(winst.get("bedragen", {}))
    terugval = _terugval(rij, bron)
    marge = _marge(teller, terugval)
    context = {"valuta": bron.get("valuta"), "start": bron.get("start"), "datum": bron.get("eind")}
    aandeel = voor_soort(winst.get("bedragen", {}), "gewoon") or {}
    return {"moeder": {**context, "bedrag": moeder["waarde"], "afronding": _marge(moeder, terugval), "opgegeven": _marge(moeder)} if "waarde" in moeder else {"reden": moeder["reden"]},
            "teller": {**context, "bedrag": teller["waarde"], "afronding": marge, "opgegeven": _marge(teller),
                       "bewezen": teller["status"] == "bewezen"} if "waarde" in teller else None,
            "aandeel": {**aandeel, "marge": _marge_per_aandeel(bron, aandeel)}, "grondslag": _grondslag(bron, aandeel),
            "gemeld": _gemeld(bron.get("aantal"), aandeel), "afgeleid": _afgeleid(bron, teller, marge, per_aandeel),
            "inkoop": inkoop,
            "bron": {k: v for k, v in {**{k: bron.get(k) for k in ("start", "eind", "valuta", "aantal", "afgestoten", "teller")},
                                       "moederwinst": moeder, "inkoop": inkoop,
                                       "alle_soorten": "alle" in winst.get("bedragen", {}) or None}.items() if v is not None}}


def _terugval(rij, bron):
    """De eenheid waarop de bedragen van dit jaar eindigen, voor een bedrag zonder opgegeven nauwkeurigheid."""
    moeder, teller = bron.get("moederwinst") or {}, bron.get("teller") or {}
    return halve_eenheid([moeder.get("waarde"), teller.get("waarde"), rij.get("omzet"), rij.get("resultaat")])


def _marge(uitkomst, terugval=Decimal(0)):
    """Hoeveel een bedrag door afronding kan afwijken: de marges van al zijn bronbedragen samen, ook van wat ervan afging. Zonder
    opgegeven nauwkeurigheid telt `terugval`: voor een grens de eenheid waarop de bedragen van het jaar eindigen, voor een
    aansluiting niets, want ruimte die het verslag niet geeft, bewijst geen aansluiting."""
    return sum((Decimal(f["marge"]) if "marge" in f else terugval for f in uitkomst.get("feiten") or [{}]), Decimal(0))


def _marge_per_aandeel(bron, aandeel):
    if not aandeel.get("gemeld"):
        return None
    return Decimal(bron["marge_per_aandeel"]) if "marge_per_aandeel" in bron else afrondingsmarge(aandeel["gemeld"])


def _grondslag(bron, aandeel):
    """Waarom de winst en de winst per aandeel van dit jaar niet dezelfde activiteiten betreffen, of None."""
    return _andere_activiteiten(bron) if aandeel.get("voortgezet") else None


def _andere_activiteiten(bron):
    """Waarom niet vaststaat dat de winst alleen voortgezette activiteiten omvat, of None."""
    if afgestoten := bron.get("afgestoten"):
        return afgestoten.get("reden") or "De winst per aandeel betreft voortgezette activiteiten, de winst ook beëindigde activiteiten."
    return None if "voortgezet" in bron else ("De winst per aandeel betreft voortgezette activiteiten. Het verslag bewijst niet met XBRL-bedragen "
                                              "dat de winst geen beëindigde activiteiten omvat.")


def _per_aandeel(bedragen):
    """De verwaterde winst per aandeel die voor alle soorten samen geldt, of de reden waarom die er niet is."""
    if not bedragen:
        return {"reden": "Het jaarverslag meldt geen verwaterde winst per aandeel."}
    if "alle" not in bedragen and len({b["waarde"] and Decimal(b["waarde"]) for b in bedragen.values()}) > 1:
        return {"reden": "De winst per aandeel verschilt per soort en het verslag meldt haar niet voor alle soorten samen."}
    bedrag = bedragen.get("alle") or next(iter(bedragen.values()))
    return bedrag if bedrag["waarde"] is not None else {"reden": bedrag["reden"]}


def _op_basis(aantal, aandeel):
    """Een aantal op de aandelenbasis van het laatste jaarverslag: een splitsing werkt omgekeerd aan die op een bedrag per aandeel."""
    return aantal / omgerekend(1, aandeel["splitsingen"])


def _gemeld(aantal, aandeel):
    if not aantal:
        return {"reden": "Het jaarverslag meldt het gemiddelde aantal verwaterde aandelen niet als totaal in XBRL."}
    if aandeel.get("waarde") is None:
        return {"reden": "Zonder winst per aandeel staat niet vast op welke aandelenbasis het gemelde aantal staat."}
    return {"waarde": _op_basis(Decimal(aantal["waarde"]), aandeel), "ruw": Decimal(aantal["waarde"]),
            "marge": _marge({"feiten": [aantal["feit"]]}), "breuken": aandeel["breuken"],
            "verlies": Decimal(aandeel["gemeld"]) < 0}


def _afgeleid(bron, teller, marge, aandeel):
    """Winst voor gewone aandeelhouders gedeeld door de verwaterde winst per aandeel, met de grenzen die de afronding toelaat."""
    if "reden" in aandeel:
        return {"reden": aandeel["reden"]}
    if "waarde" not in teller:
        return {"reden": teller.get("reden") or bron.get("moederwinst", {}).get("reden") or "De winst voor aandeelhouders ontbreekt."}
    if reden := _grondslag(bron, aandeel):
        return {"reden": reden}
    winst, per_aandeel = Decimal(teller["waarde"]), Decimal(aandeel["gemeld"])
    if winst <= 0 or per_aandeel <= 0:
        return {"reden": "Zonder winst is het aantal aandelen niet uit de winst per aandeel af te leiden.", "verlies": True}
    ruimte = _marge_per_aandeel(bron, aandeel)
    aantal, laag = winst / per_aandeel, max(winst - marge, Decimal(0)) / (per_aandeel + ruimte)
    # Is de winst per aandeel zelf niet groter dan haar afronding, dan is er geen bovengrens.
    hoog = (winst + marge) / (per_aandeel - ruimte) if per_aandeel > ruimte else None
    uit = {k: w if w is None else _op_basis(w, aandeel) for k, w in (("waarde", aantal), ("laag", laag), ("hoog", hoog))}
    return {**uit, "breuken": aandeel["breuken"], **({"onzeker": True} if teller["status"] == "onzeker" else {}),
            **({"grens": "hoogstens"} if teller["status"] == "hoogstens" else {}),
            # Dezelfde grens als bij Prijs: de afronding kan de uitkomst meer dan 1% veranderen.
            **({"ruim": True} if hoog is None or hoog * 100 > aantal * 101 or laag * 101 < aantal * 100 else {})}


# ---------------------------------------------------------------- de vergelijking


def _periode(groei, jaren):
    if "reeksen" not in groei:
        return {k: groei[k] for k in ("van", "tot", "reden") if k in groei}
    van, tot = groei["van"], groei["tot"]
    reeks = {jaar: b for jaar, b in jaren.items() if van <= jaar <= tot}
    # Eén methode per kaart: gemeld als begin- en eindjaar het aantal melden, anders is elk jaar afgeleid.
    methode = "gemeld" if all("waarde" in reeks[jaar]["gemeld"] for jaar in (van, tot)) else "afgeleid"
    tellers = _tellers(reeks[van], reeks[tot])
    rijen = [_rij(van, reeks[van], jaar, b, methode) for jaar, b in reeks.items()]
    totaal = _totaal(reeks.values())
    keten = _keten(van, reeks[van], tot, reeks[tot], methode, tellers, rijen[-1]["deel"], groei["reeksen"]["per_aandeel"]["groei"])
    return {"van": van, "tot": tot, "methode": methode, "keten": keten, "jaren": rijen, "totaal": totaal,
            "conclusie": _conclusie(keten, any(Decimal(r["inkoop"].get("waarde", 0)) > 0 for r in rijen)),
            "voorbehoud": [*_voorbehoud(van, tot, keten, rijen), PRIJS]}


def _tellers(begin, eind):
    """Welke winst bij de winst per aandeel hoort. Verschilt de bewezen teller van de moederwinst, dan telt hij alleen als hij in beide
    jaren vaststaat; anders is de reden dat de tellers niet te vergelijken zijn."""
    def eigen(b):
        return b["teller"] and b["teller"]["bewezen"] and ("bedrag" not in b["moeder"]
                                                           or Decimal(b["teller"]["bedrag"]) != Decimal(b["moeder"]["bedrag"]))

    if not (eigen(begin) or eigen(eind)):
        return "moeder", None
    if all(b["teller"] and b["teller"]["bewezen"] for b in (begin, eind)):
        return "teller", None
    return "moeder", ("De winst voor gewone aandeelhouders staat maar in één van beide jaren vast. In het andere jaar kan een deel van de winst "
                      "naar andere houders gaan.")


def _rij(van, begin, jaar, b, methode):
    aantal, eerste = b[methode], begin[methode]
    deel = {} if jaar == van else _deel(van, eerste, aantal, _tellers(begin, b)[1] if methode == "afgeleid" else None)
    # Bij een bovengrens kan het werkelijke aantal lager zijn dan elke afronding; een ondergrens zou dat tegenspreken.
    toon = {k: str(aantal[k]) for k in ("waarde", "hoog", *(() if "grens" in aantal else ("laag",))) if aantal.get(k) is not None}
    return {"jaar": jaar, "aantal": {**toon, **{k: aantal[k] for k in ("reden", "grens", "onzeker", "ruim", "verlies") if aantal.get(k)}},
            "deel": deel, "inkoop": {k: b["inkoop"][k] for k in ("waarde", "valuta", "reden") if k in b["inkoop"]},
            "winst": _winst(b), "maat": _maat(b["inkoop"], _winst(b))}


def _winst(b):
    return {"waarde": b["moeder"]["bedrag"], "valuta": b["moeder"]["valuta"]} if "bedrag" in b["moeder"] else {"reden": b["moeder"]["reden"]}


def _deel(van, begin, punt, tellers):
    """De verandering van het deel van het bedrijf per aandeel: het omgekeerde van die van het aantal aandelen."""
    if reden := next((a["reden"] for a in (begin, punt) if "reden" in a), None):
        return {"reden": reden}
    if "grens" in begin or "grens" in punt:
        return {"reden": "Van het aantal aandelen staat alleen een bovengrens vast."}
    # Een aantal heeft geen valuta of winstbasis; hier telt alleen of beide op dezelfde aandelenbasis staan.
    if reden := tellers or onvergelijkbaar(van, {"valuta": None, **begin}, {"valuta": None, **punt}):
        return {"reden": reden}
    verhouding = begin["waarde"] / punt["waarde"]
    uit = {"groei": str((verhouding - 1) * 100), "aantal": str((1 / verhouding - 1) * 100)}
    if begin.get("onzeker") or punt.get("onzeker"):
        uit["onzeker"] = True
    if begin.get("verlies") != punt.get("verlies"):
        uit["telling"] = True
    if "laag" in begin:
        laag = (begin["laag"] / punt["hoog"] - 1) * 100 if punt["hoog"] else None
        hoog = (begin["hoog"] / punt["laag"] - 1) * 100 if begin["hoog"] and punt["laag"] > 0 else None
        uit["grenzen"] = [str(g) if g is not None else None for g in (laag, hoog)]
        if (laag is None or laag < 0) and (hoog is None or hoog > 0):
            uit["onbeslist"] = True
        if hoog is None or laag is None or (100 + hoog) * 100 > verhouding * 100 * 101 or (100 + laag) * 101 < verhouding * 100 * 100:
            uit["ruim"] = True
    return uit


def _keten(van, begin, tot, eind, methode, tellers, deel, per_aandeel):
    soort, reden = tellers
    winst = vergelijk(van, begin[soort], tot, eind[soort], "groepswinst")
    uit = {"soort": "gewoon" if soort == "teller" else "moeder", "winst": winst, "deel": deel, "per_aandeel": per_aandeel}
    if soort == "teller":
        uit["moederwinst"] = vergelijk(van, begin["moeder"], tot, eind["moeder"], "groepswinst")
    for groei in (winst, uit.get("moederwinst", {})):
        groei.pop("grenzen", None)
    reden = next(filter(None, (
        next((f"Van {van} naar {tot}: {g['woorden']}. Vanaf of naar verlies is er geen groeipercentage om te verklaren."
              for g in (winst, per_aandeel) if "woorden" in g), None),
        *(g.get("reden") for g in (winst, per_aandeel)),
        # Eerst of de bedragen bij elkaar horen: een passende som bewijst dat niet.
        *(b["grondslag"] and f"Over {jaar} geldt: {b['grondslag'][0].lower()}{b['grondslag'][1:]}" for jaar, b in ((van, begin), (tot, eind))),
        reden, deel.get("reden"),
        "In het verliesjaar tellen mogelijke aandelen niet mee." if deel.get("telling") else None,
        *(_sluit(jaar, b, soort) for jaar, b in ((van, begin), (tot, eind)) if methode == "gemeld"),
        _rest(winst, deel, per_aandeel))), None)
    if reden:
        uit["reden"] = reden
        if "groei" in winst and "groei" in per_aandeel:
            uit["verschil"] = str(Decimal(per_aandeel["groei"]) - Decimal(winst["groei"]))
    return uit


def _rest(winst, deel, per_aandeel):
    """Waarom de twee stappen samen de verandering per aandeel niet verklaren, of None. Elk jaar kan binnen een grove afronding sluiten
    terwijl winst en aantal niet bewegen. Een tiende is ook de grens waaronder de conclusie een stap klein noemt."""
    if not all("groei" in stap for stap in (winst, deel, per_aandeel)):
        return None
    w, d, uitkomst = ((1 + Decimal(stap["groei"]) / 100).ln() for stap in (winst, deel, per_aandeel))
    if abs(uitkomst - w - d) * 10 > abs(uitkomst) and uitkomst:
        return "De afgeronde winst en aantallen verklaren samen niet de verandering van de winst per aandeel."
    return None


def _sluit(jaar, b, soort):
    """Waarom de winst in dit jaar niet binnen de afronding gelijk is aan het gemelde aantal maal de winst per aandeel, of None."""
    aantal, per_aandeel, winst = b["gemeld"]["ruw"], Decimal(b["aandeel"]["gemeld"]), Decimal(b[soort]["bedrag"])
    d_aantal, d_aandeel = b["gemeld"]["marge"], b["aandeel"]["marge"]
    laag, hoog = (aantal - d_aantal) * (per_aandeel - d_aandeel), (aantal + d_aantal) * (per_aandeel + d_aandeel)
    if laag <= winst + b[soort]["opgegeven"] and winst - b[soort]["opgegeven"] <= hoog:
        return None
    return f"In {jaar} is de winst niet gelijk aan het gemelde aantal aandelen maal de winst per aandeel, ook niet binnen de opgegeven afronding."


# ---------------------------------------------------------------- inkoop


def _maat(inkoop, winst):
    """De inkoop als percentage van de winst voor aandeelhouders, alleen als beide in dezelfde valuta staan."""
    if "waarde" in winst and Decimal(winst["waarde"]) <= 0:
        return {"verlies": True}
    if "waarde" not in inkoop or "waarde" not in winst:
        return {}
    if inkoop["valuta"] != winst["valuta"]:
        return {"reden": f"De inkoop staat in {inkoop['valuta']}, de winst in {winst['valuta']}."}
    return {"waarde": str(Decimal(inkoop["waarde"]) / Decimal(winst["waarde"]) * 100)}


def _som(bedragen):
    """De som van de bekende bedragen in één valuta, een ondergrens als er een jaar openblijft, of de reden waarom zij openblijft."""
    bekend = [b for b in bedragen if "waarde" in b]
    if not bekend:
        return {"reden": bedragen[-1]["reden"]}
    if len(valuta := sorted({b["valuta"] for b in bekend})) > 1:
        return {"reden": f"De bedragen staan niet in één valuta: {' en '.join(valuta)}."}
    return {"waarde": str(sum(Decimal(b["waarde"]) for b in bekend)), "valuta": valuta[0],
            **({"grens": "minstens"} if len(bekend) < len(bedragen) else {})}


def _totaal(boekjaren):
    """Som van de inkoop gedeeld door de som van de winst. Een open jaar maakt de som van de inkoop een ondergrens en laat de winstsom open."""
    boekjaren = list(boekjaren)
    inkoop, winst = _som([b["inkoop"] for b in boekjaren]), _som([_winst(b) for b in boekjaren])
    if "grens" in winst:
        winst = {"reden": "De winst voor aandeelhouders ontbreekt in minstens één boekjaar."}
    maat = _maat(inkoop, winst)
    return {"inkoop": inkoop, "winst": winst, "maat": {**maat, **({"grens": inkoop["grens"]} if "waarde" in maat and "grens" in inkoop else {})}}


# ---------------------------------------------------------------- de vaststelling


def _conclusie(keten, inkoop):
    """[gewone tekst, de kern, rest]: één zin met wat vaststaat, zonder de getallen te herhalen."""
    if "reden" in keten:
        return ["", "Welk deel van de verandering per aandeel uit het aantal aandelen komt, blijft open.", ""]
    per_aandeel, winst, deel = (1 + Decimal(keten[k]["groei"]) / 100 for k in ("per_aandeel", "winst", "deel"))
    # Groei vermenigvuldigt; het aandeel van een stap in de uitkomst volgt dus uit de logaritmen.
    aandeel = abs(deel.ln() / per_aandeel.ln()) if per_aandeel != 1 else None
    if keten["deel"].get("onbeslist"):
        volgt = aandeel is not None and aandeel < Decimal("0.1") and (per_aandeel > 1) == (winst > 1)
        return [f"De {'groei' if per_aandeel > 1 else 'daling'} per aandeel volgt de winst." if volgt else "",
                "Of een aandeel een groter deel van het bedrijf werd, is niet vast te stellen.", ""]
    gelijk = abs(Decimal(keten["deel"]["groei"])) < _GELIJK
    erbij = "er kwamen aandelen bij" + (", ondanks de inkoop" if inkoop else "")
    bedrijf = f"De winst van het bedrijf {'daalde' if winst < 1 else 'steeg' if winst > 1 else 'bleef gelijk'}."
    if per_aandeel > 1:
        if gelijk:
            return ["", "De groei per aandeel komt uit meer winst.", "Het aantal aandelen bleef vrijwel gelijk."]
        if deel < 1:
            return ["De groei komt uit meer winst.", f"E{erbij[1:]}.", ""]
        if winst <= 1:
            return [bedrijf, "De winst per aandeel steeg alleen doordat er minder aandelen zijn.", ""]
        if aandeel >= Decimal("0.9"):
            return ["", "Bijna alle groei per aandeel komt uit minder aandelen", ", niet uit meer winst."]
        if aandeel <= Decimal("0.1"):
            return ["", "Vrijwel alle groei per aandeel komt uit meer winst.",
                    "Het aantal aandelen bleef bijna gelijk." if deel < _BIJNA_GELIJK else "Een klein deel komt uit minder aandelen."]
        bron, rest = ("minder aandelen", "meer winst") if aandeel > Decimal("0.5") else ("meer winst", "minder aandelen")
        return ["", f"De groei per aandeel komt vooral uit {bron}", f", de rest uit {rest}."]
    if per_aandeel == 1:
        return [bedrijf, "De winst per aandeel bleef gelijk.", ""]
    if gelijk:
        return ["", "De daling per aandeel komt uit minder winst.", "Het aantal aandelen bleef vrijwel gelijk."]
    if winst >= 1:
        return [bedrijf, f"Per aandeel kwam dat niet aan: {erbij}.", ""]
    return [bedrijf, "Minder aandelen dempten de daling per aandeel." if deel > 1 else f"De daling per aandeel is groter: {erbij}.", ""]


def _voorbehoud(van, tot, keten, rijen):
    deel = keten["deel"]
    if any(r["aantal"].get("onzeker") for r in rijen):
        yield VERGOEDING
    if any("grens" in r["aantal"] for r in rijen):
        yield "Het aantal aandelen is een bovengrens: het verslag wijst op andere eigenvermogensinstrumenten."
    if deel.get("ruim") or deel.get("onbeslist"):
        laag, hoog = deel["grenzen"]
        grens = (f"{_procent(laag)} tot {_procent(hoog)}" if laag and hoog else f"minstens {_procent(laag)}" if laag
                 else f"hoogstens {_procent(hoog)}" if hoog else "elke verandering")
        yield f"De afronding in het verslag laat voor mijn deel per aandeel {grens} toe."
    if lengte := keten["winst"].get("lengte") or keten["per_aandeel"].get("lengte"):
        yield f"{van} telt {lengte['van']} weken, {tot} telt er {lengte['tot']}."
    if verlies := [str(r["jaar"]) for r in rijen if "waarde" in r["aantal"] and r["aantal"].get("verlies")]:
        yield (f"In verliesjaar {verlies[0]} tellen" if len(verlies) == 1 else
               f"In de verliesjaren {', '.join(verlies[:-1])} en {verlies[-1]} tellen") + (
                   " mogelijke aandelen niet mee; een verandering kan daar deels door de telling komen.")


def _procent(waarde):
    """Een grens in hele procenten, met een echt minteken."""
    getal = f"{Decimal(waarde):+.0f}"
    return ("0" if getal in ("+0", "-0") else getal.replace("-", "−")) + "%"
