"""Groei en herinvestering: de bruto kasinvesteringen tegenover de vergelijkbare afschrijvingen."""

from decimal import Decimal

from .herkomst import formule
from .kasstroom import waarde

_VELDEN = {"investeringen": "Bruto kasinvesteringen", "vervanging": "Geschatte vervangingsbehoefte"}
_VERSCHIL = f"{_VELDEN['investeringen']} − {_VELDEN['vervanging'].lower()}"
_GRENS = ("Hoogstens en minstens gelden voor de gerapporteerde bedragen. Alleen onzeker is of de afschrijvingen een "
          "leaselast bevatten die er niet in hoort. "
          "Aftrek daarvan kan de vervangingsbehoefte alleen verlagen en het verschil alleen vergroten. Een negatieve "
          "ondergrens bewijst daarom geen tekort.")
_IMMATERIEEL = ("De afschrijvingen kunnen ook gaan over immateriële activa die met overnames zijn verkregen. De "
                "geschatte vervangingsbehoefte kan daardoor te hoog zijn en het verschil te laag.")


def _jaar(kas):
    """Het verschil van één jaar, als grens als de leaselast of een deel van de aankopen onzeker is, of de reden
    waarom het open blijft."""
    bedragen, herkomst = kas.get("bedragen", {}), kas["herkomst"]
    # Zonder kasopgave geldt de reden van het jaar voor elk bedrag.
    herkomst.setdefault("vervanging", {"reden": kas["reden"], "feiten": []})
    aankoop = kas.get("grenzen", {}).get("investeringen")
    # Welke bedragen een grens zijn, ook als het verschil open blijft.
    grenzen = {**({"investeringen": "minstens"} if aankoop else {}), **({"vervanging": "hoogstens"} if "bovengrens" in kas else {})}
    if open_ := [v for v in _VELDEN if waarde(kas, v) is None]:
        redenen = {herkomst[v]["reden"].rstrip(". "): _VELDEN[v] for v in open_}
        # Eén gedeelde reden geldt voor beide bedragen.
        reden = ". ".join([f"{naam} open: {r}" for r, naam in redenen.items()] if len(redenen) == len(open_) else redenen)
        return {"reden": reden, "herkomst": {"verschil": {"reden": reden, "feiten": []}},
                **({"grenzen": grenzen} if grenzen else {})}
    verschil = Decimal(waarde(kas, "investeringen")) - Decimal(bedragen["vervanging"])
    uitkomst = {"verschil": str(verschil),
                # Een ondergrens onder nul bewijst geen tekort.
                "betekenis": "overschot" if verschil >= 0 else "ondergrens" if grenzen else "tekort",
                "herkomst": {"verschil": formule(_VERSCHIL, *((naam, ["kas", v]) for v, naam in _VELDEN.items()))}}
    # Normalisatie bepaalt de status; het verschil rust op hetzelfde bedrag.
    if status := herkomst["vervanging"].get("status"):
        uitkomst["status"] = dict.fromkeys(("vervanging", "verschil"), status)
    if grenzen:
        uitkomst["grens"] = ". ".join(r for r in ((aankoop or {}).get("reden"), kas.get("bovengrens")) if r)
        uitkomst["grenzen"] = {**grenzen, "verschil": "minstens"}
    return uitkomst


def _beantwoordt(uitkomst):
    """Of dit jaar zegt of het bedrijf meer investeert dan vervanging vraagt. Een ondergrens zegt dat alleen boven nul."""
    return "verschil" in uitkomst and ("verschil" not in uitkomst.get("grenzen", {}) or Decimal(uitkomst["verschil"]) > 0)


def _periode(jaren):
    """De drie gemiddelden over dezelfde volledige paren, op de basis en in de valuta van het recentste paar."""
    paren, uitgesloten = [], {}
    for rij in reversed(jaren):
        kas, uitkomst = rij["kas"], rij["herinvestering"]
        anker = paren[0]["kas"] if paren else kas
        if reden := uitkomst.get("reden"):
            pass
        elif "grens" in uitkomst:
            reden = f"Alleen een grens bekend. {uitkomst['grens']}"
        elif kas["valuta"] != anker["valuta"]:
            reden = f"Andere valuta dan {anker['valuta']}"
        elif kas["basis"] != anker["basis"]:
            reden = "Andere activiteiten dan in het recentste volledige jaar"
        if reden:
            uitgesloten[str(rij["jaar"])] = reden
        else:
            paren.append(rij)
    periode = {"jaren": sorted(r["jaar"] for r in paren), "uitgesloten": uitgesloten,
               "beantwoord": any(map(_beantwoordt, (r["herinvestering"] for r in jaren)))}
    if any("vervanging" in r["herinvestering"].get("grenzen", {}) for r in jaren):
        periode["grens_uitleg"] = _GRENS
    if any(r["kas"].get("met_immaterieel") for r in jaren):
        periode["voorbehoud"] = _IMMATERIEEL
    if len(paren) < 2:
        periode["reden"] = "Geen gemiddelden: daarvoor zijn minstens twee volledige jaren nodig."
        return periode
    reeksen = {**{v: [r["kas"]["bedragen"][v] for r in paren] for v in _VELDEN},
               "verschil": [r["herinvestering"]["verschil"] for r in paren]}
    periode["valuta"] = paren[0]["kas"]["valuta"]
    periode["gemiddelden"] = {v: str(sum(map(Decimal, reeks)) / len(paren)) for v, reeks in reeksen.items()}
    if status := {v: s for r in paren for v, s in r["herinvestering"].get("status", {}).items()}:
        periode["status"] = status
    return periode


def herinvestering(jaren):
    """Vul elk jaar aan en geef de perioden; `winstkwaliteit` heeft de kascijfers dan al vastgelegd."""
    if not all("jaar" in rij for rij in jaren):
        return None
    for rij in jaren:
        rij["herinvestering"] = _jaar(rij["kas"])
    return {"regels": [*_VELDEN.items(), ("verschil", "Verschil")],
            "perioden": {str(n): _periode(jaren[-n:]) for n in (5, 10)}}
