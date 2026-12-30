"""Groei en herinvestering: de bruto kasinvesteringen tegenover de vergelijkbare afschrijvingen."""

from decimal import Decimal

from .cijfer import cijfer, reeks
from .herkomst import formule, saldo
from .kasstroom import waarde
from .ontbrekend import pakketredenen
from .vaststelling import BEREKEND, UIT_AFSCHRIJVINGEN, als_schatting, opbouw_van, uit_herkomst, van_reeks

_INVESTERINGEN, _VERVANGING = "Bruto kasinvesteringen", "Geschatte vervangingsbehoefte"
_INVOER = {"investeringen": _INVESTERINGEN, "vervanging": _VERVANGING}
# Wat telt mee en wat gaat eraf in het verschil.
_TEKENS = {"investeringen": 1, "vervanging": -1}
_FORMULES = {"vervanging": f"Afschrijvingen op dezelfde soorten activa als de {_INVESTERINGEN.lower()}, zonder bijzondere waardeverminderingen",
             "verschil": f"{_INVESTERINGEN} − {_VERVANGING.lower()}"}
_GRENS = ("Hoogstens en minstens gelden voor de gerapporteerde bedragen. Alleen onzeker is of de afschrijvingen een "
          "leaselast bevatten die er niet in hoort. "
          "Aftrek daarvan kan de vervangingsbehoefte alleen verlagen en het verschil alleen vergroten. Een negatieve "
          "ondergrens bewijst daarom geen tekort.")
_SCHATTING = (f"De {_VERVANGING.lower()} komt uit de afschrijvingen op dezelfde soorten activa. "
              "Vervanging kan meer kosten dan de afschrijving.")
_IMMATERIEEL = ("De afschrijvingen kunnen ook gaan over immateriële activa die met overnames zijn verkregen. De "
                "geschatte vervangingsbehoefte kan daardoor te hoog zijn en het verschil te laag.")
_MERK = f"≈ staat bij de {_VERVANGING.lower()}, die uit de afschrijvingen komt, en bij het verschil."
_GEEN_BEWIJS = ("Het verschil bewijst geen groei of onderinvestering. Een positief verschil kan ook duurdere vervanging zijn en een "
                "tekort kan tijdelijk zijn.")


def _verschil(deel):
    """De berekening van een verschil uit de twee andere cijfers van dit deel."""
    return saldo(_FORMULES["verschil"], *((naam, [deel, veld], _TEKENS[veld]) for veld, naam in _INVOER.items()))


def _betekenis(verschil, grens=False):
    """Wat het teken van een verschil bewijst. Een ondergrens tot en met nul bewijst niets."""
    return "overschot" if verschil > 0 else "ondergrens" if grens else "tekort" if verschil < 0 else "gelijk"


def _jaar(jaar, kas):
    """De drie cijfers van één jaar. Is de leaselast of een deel van de aankopen onzeker, dan is het verschil een grens."""
    herkomst = kas["herkomst"]
    # Zonder kasopgave geldt de reden van het jaar voor elk bedrag.
    blokken = {veld: herkomst.get(veld) or {"reden": kas["reden"], "feiten": []} for veld in _INVOER}
    aankoop = kas.get("grenzen", {}).get("investeringen")
    grenzen = {**({"investeringen": ("minstens", aankoop["reden"])} if aankoop else {}),
               **({"vervanging": ("hoogstens", kas["bovengrens"])} if "bovengrens" in kas else {})}
    deelt = {"periode": {"jaar": jaar, **({"start": kas["start"], "eind": kas["datum"]} if kas.get("bedragen") else {})},
             "basis": kas.get("basis"), "eenheid": kas.get("valuta")}

    def invoer(veld, vaststelling):
        if (bedrag := waarde(kas, veld)) is None:
            return cijfer(**deelt, reden=blokken[veld]["reden"], opbouw=opbouw_van(blokken[veld]), herkomst=blokken[veld])
        grens, reden = grenzen.get(veld, (None, None))
        return cijfer(**deelt, waarde=bedrag, grens=grens, reden=reden, herkomst=blokken[veld],
                      opbouw=opbouw_van(blokken[veld], vaststelling["status"]), **vaststelling)

    schatting = als_schatting(blokken["vervanging"])
    cijfers = {"investeringen": invoer("investeringen", {"status": uit_herkomst(blokken["investeringen"])}), "vervanging": invoer("vervanging", schatting)}
    if open_ := {veld: c["reden"].rstrip(". ") for veld, c in cijfers.items() if "waarde" not in c}:
        redenen = {reden: _INVOER[veld] for veld, reden in open_.items()}
        # Eén gedeelde reden geldt voor beide bedragen.
        reden = ". ".join([f"{naam} open: {r}" for r, naam in redenen.items()] if len(redenen) == len(open_) else redenen)
        return {**cijfers, "verschil": cijfer(**deelt, reden=reden, herkomst={"reden": reden, "feiten": []})}
    verschil = Decimal(cijfers["investeringen"]["waarde"]) - Decimal(cijfers["vervanging"]["waarde"])
    return {**cijfers, "verschil": cijfer(
        **deelt, waarde=str(verschil), **schatting,
        betekenis=_betekenis(verschil, bool(grenzen)),
        **({"grens": "minstens", "reden": ". ".join(reden for _, reden in grenzen.values())} if grenzen else {}),
        # Normalisatie bepaalt hoe de vervanging is vastgesteld; het verschil rust op hetzelfde bedrag.
        herkomst=_verschil("herinvestering"))}


def _beantwoordt(verschil):
    """Of dit jaar zegt of het bedrijf meer investeert dan vervanging vraagt. Een ondergrens zegt dat alleen boven nul."""
    return "waarde" in verschil and verschil["betekenis"] != "ondergrens"


def _periode(jaren):
    """Wat elke reeks over deze jaren deelt, met de drie gemiddelden over dezelfde volledige paren, op de basis en in de valuta van het
    recentste paar."""
    paren, uitgesloten = {}, {}
    for rij in reversed(jaren):
        verschil = rij["herinvestering"]["verschil"]
        anker = next(iter(paren.values()))["verschil"] if paren else verschil
        if "waarde" not in verschil:
            reden = verschil["reden"]
        elif "grens" in verschil:
            reden = f"Alleen een grens bekend. {verschil['reden']}"
        elif verschil["eenheid"] != anker["eenheid"]:
            reden = f"Andere valuta dan {anker['eenheid']}"
        elif verschil["basis"] != anker["basis"]:
            reden = "Andere activiteiten dan in het recentste volledige jaar"
        else:
            paren[rij["jaar"]] = rij["herinvestering"]
            continue
        uitgesloten[str(rij["jaar"])] = reden
    punten = {veld: [rij["herinvestering"][veld] for rij in jaren] for veld in (*_INVOER, "verschil")}
    immaterieel = _IMMATERIEEL if any(r["kas"].get("met_immaterieel") for r in jaren) else None
    bekend = any("waarde" in c for c in punten["verschil"])
    voorbehoud = [_SCHATTING, *([immaterieel] if immaterieel else [])]
    return {
        "reeksen": {
            "investeringen": reeks(begrip=_INVESTERINGEN, status=van_reeks(c.get("status") for c in punten["investeringen"] if "waarde" in c)),
            "vervanging": reeks(begrip=_VERVANGING, status=UIT_AFSCHRIJVINGEN, formule=_FORMULES["vervanging"], voorbehoud=voorbehoud),
            "verschil": reeks(begrip="Verschil", formule=_FORMULES["verschil"], voorbehoud=voorbehoud)},
        "gemiddelden": _gemiddelden(dict(sorted(paren.items())), [immaterieel] if immaterieel else None,
                                    pakketredenen(jaren, "investeringen", "afschrijvingen")),
        "uitgesloten": uitgesloten, "beantwoord": any(map(_beantwoordt, punten["verschil"])),
        # Wat de kaart als geheel bij deze cijfers uitlegt.
        **({"merk_uitleg": _MERK} if len(paren) > 1 else {}),
        **({"let_op": _GEEN_BEWIJS} if immaterieel or bekend else {}),
        **({"grens_uitleg": _GRENS} if any("grens" in c for c in punten["vervanging"]) else {})}


def _gemiddelden(paren, voorbehoud, zonder_pakket):
    def gemiddelde(veld, begrip, **bij):
        periode, cijfers = {"jaren": list(paren)}, [p[veld] for p in paren.values()]
        if len(paren) < 2:
            return cijfer(begrip=begrip, periode=periode, reden="Geen gemiddelden: daarvoor zijn minstens twee volledige jaren nodig." + zonder_pakket, **bij)
        # Een schatting blijft vastgesteld zoals in de jaren zelf; het gemiddelde van gemelde bedragen berekent AIMM.
        geschat = cijfers[0].get("geschat")
        gemiddeld = sum(Decimal(c["waarde"]) for c in cijfers) / len(cijfers)
        return cijfer(begrip=begrip, periode=periode, basis=cijfers[0]["basis"], eenheid=cijfers[0]["eenheid"], per="jaar", waarde=str(gemiddeld),
                      status=van_reeks(c.get("status") for c in cijfers) if geschat else BEREKEND, geschat=geschat,
                      **({"betekenis": _betekenis(gemiddeld), "herkomst": _verschil("gemiddelden")} if veld == "verschil" else {
                          "herkomst": formule("Som van de jaren / aantal jaren", *((str(jaar), ["herinvestering", veld], jaar) for jaar in paren))}), **bij)

    return {"investeringen": gemiddelde("investeringen", _INVESTERINGEN), "vervanging": gemiddelde("vervanging", _VERVANGING, voorbehoud=voorbehoud),
            "verschil": gemiddelde("verschil", "Gemiddeld verschil", voorbehoud=voorbehoud,
                                   voluit=f"Gemiddeld verschil tussen {_INVESTERINGEN.lower()} en {_VERVANGING.lower()}")}


def herinvestering(jaren):
    """Vul elk jaar aan en geef de perioden; `winstkwaliteit` heeft de kascijfers dan al vastgelegd."""
    if not all("jaar" in rij for rij in jaren):
        return None
    for rij in jaren:
        rij["herinvestering"] = _jaar(rij["jaar"], rij["kas"])
    return {"perioden": {str(n): _periode(jaren[-n:]) for n in (5, 10)}}
