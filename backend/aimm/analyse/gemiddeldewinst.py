"""De winst van elk boekjaar en hun gemiddelde per aandeel van het laatste boekjaar, en hoe ver de laatste winst daarvan afwijkt.

Van een winst voor gewone aandeelhouders kan alleen een bovengrens vaststaan (`hoogstens`), of het bedrag onder de aanname dat er geen
vergoeding afgaat (`onzeker`). In beide gevallen kan het werkelijke bedrag alleen lager zijn. Een afgeleid aantal aandelen is de laatste
winst gedeeld door haar winst per aandeel, zodat een lagere laatste winst ook door de noemer werkt. Elke uitkomst weegt daarom per winst
welke kant zij op gaat als die winst lager is. Alleen als dat voor alle onzekere winsten dezelfde kant is, geldt een grens."""

from decimal import Decimal
from itertools import product
from typing import NamedTuple

VERGOEDING = "Een vergoeding op andere instrumenten is niet uitgesloten."
# Een kleiner verschil, in procenten, heet vrijwel gelijk: op één decimaal is het 0,0.
_GELIJK = Decimal("0.05")
_OMGEKEERD = {"minstens": "hoogstens", "hoogstens": "minstens"}


class Winst(NamedTuple):
    waarde: Decimal
    marge: Decimal
    status: str


class Aantal(NamedTuple):
    """`maat` is het gemelde aantal aandelen, of bij `afgeleid` de winst per aandeel waaruit het volgt."""
    maat: Decimal
    marge: Decimal
    afgeleid: bool


def per_aandeel(winsten, jaren, laatste, aantal):
    """De gemiddelde winst over deze jaren, gedeeld door het aantal aandelen van het laatste boekjaar. Eén jaar mag ook."""
    if aantal.afgeleid and jaren == [laatste]:
        # Winst gedeeld door (winst gedeeld door winst per aandeel) is de gemelde winst per aandeel zelf.
        return _uitkomst(aantal.maat, [], [])
    andere, rest, eigen = _verdeling(winsten, jaren, laatste)
    mee = laatste in jaren
    if aantal.afgeleid:
        richting = _teken(rest[0])

        def reken(r, l, maat):
            return maat * (r + l * mee) / l / len(jaren) if l > 0 else None
    else:
        richting = -mee

        def reken(r, l, maat):
            return (r + l * mee) / maat / len(jaren) if maat > 0 else None
    invoer = [rest, eigen[:2], aantal[:2]]
    return _uitkomst(reken(*(w for w, _ in invoer)), _hoeken(reken, invoer), [*((w.status, -1) for w in andere), (eigen.status, richting)])


def verschil(winsten, jaren, laatste):
    """Hoeveel procent de winst van het laatste boekjaar van het gemiddelde afwijkt, rechtstreeks uit de winsten. None als dat jaar niet
    meetelt of het gemiddelde niet positief is; zonder winst in het laatste jaar zegt een percentage niets. `conclusie` zegt wat dit bewijst."""
    if laatste not in jaren or sum(winsten[j].waarde for j in jaren) <= 0:
        return None
    andere, rest, eigen = _verdeling(winsten, jaren, laatste)
    if eigen.waarde <= 0:
        return {"jaar": laatste, "zonder_winst": "verlies" if eigen.waarde < 0 else "geen winst"}

    def reken(r, l):
        return l * len(jaren) / (r + l) if r + l > 0 else None

    invoer = [rest, eigen[:2]]
    verhouding, hoeken = reken(rest[0], eigen.waarde), _hoeken(reken, invoer)
    uit = _uitkomst(verhouding, hoeken, [*((w.status, 1) for w in andere), (eigen.status, -_teken(rest[0]))])
    # Laat de afronding beide kanten toe, dan staat niet vast of de winst boven of onder het gemiddelde ligt.
    onbeslist = None in hoeken or min(hoeken) < 1 < max(hoeken)
    procent = (verhouding - 1) * 100
    return {"jaar": laatste, **uit, "waarde": str(procent), **({"onbeslist": True} if onbeslist else {"conclusie": _conclusie(procent, uit.get("grens"))})}


def _conclusie(procent, grens):
    """Waar de laatste winst tegenover het gemiddelde ligt: `boven`, `onder` of `gelijk`. `grens` geldt voor de afstand, dus onder het gemiddelde
    is zij omgekeerd. Bewijst zij de kant niet, dan noemt `ook` de kant waar de winst evengoed kan liggen."""
    plaats = "gelijk" if abs(procent) < _GELIJK else "boven" if procent > 0 else "onder"
    if not grens:
        return {"plaats": plaats}
    bewezen = plaats == ("boven" if grens == "minstens" else "onder")
    return {"plaats": plaats, "grens": _OMGEKEERD[grens] if plaats == "onder" else grens,
            **({} if bewezen else {"ook": "erboven" if grens == "minstens" else "eronder"})}


def omgekeerd(uitkomst):
    """De status van een bedrag gedeeld door deze positieve uitkomst."""
    status = {k: v for k, v in uitkomst.items() if k != "waarde"}
    return {**status, "grens": _OMGEKEERD[status["grens"]]} if "grens" in status else status


def voorbehoud(winsten, gemiddeld):
    """Wat de gebruikte winsten (jaar -> winst) openlaten, elk eenmaal."""
    begrensd = [str(j) for j, w in winsten.items() if w.status == "hoogstens"]
    uit = [VERGOEDING] if any(w.status == "onzeker" for w in winsten.values()) else []
    if begrensd:
        uit.append(f"Van de winst over {' en '.join(filter(None, (', '.join(begrensd[:-1]), begrensd[-1])))} staat alleen een bovengrens vast: "
                   "het verslag wijst op andere eigenvermogensinstrumenten."
                   + ("" if "grens" in gemiddeld else " Of het gemiddelde daardoor hoger of lager is, staat niet vast."))
    return uit


def _verdeling(winsten, jaren, laatste):
    """De winsten van de andere jaren, hun som met marge, en de laatste winst."""
    andere = [winsten[j] for j in jaren if j != laatste]
    return (andere, (sum((w.waarde for w in andere), Decimal(0)), sum((w.marge for w in andere), Decimal(0))),
            winsten.get(laatste, Winst(Decimal(0), Decimal(0), "bewezen")))


def _hoeken(reken, invoer):
    """De uitkomsten op de grenzen van de afronding; None waar de deling daar geen betekenis heeft."""
    return [reken(*hoek) for hoek in product(*((w - m, w + m) for w, m in invoer))]


def _uitkomst(waarde, hoeken, bijdragen):
    """De waarde met haar status. `bijdragen`: per winst haar status en de richting van de uitkomst (1, 0 of -1) als zij lager is."""
    telt = [(status, richting) for status, richting in bijdragen if richting and status != "bewezen"]
    begrensd, richtingen = any(status == "hoogstens" for status, _ in telt), {richting for _, richting in telt}
    grens = begrensd and len(richtingen) == 1 and ("hoogstens" if -1 in richtingen else "minstens")
    # Dezelfde grens als bij de andere bedragen per aandeel: afronding telt pas boven 1%.
    ruim = any(h is None or abs(h - waarde) * 101 > abs(waarde) for h in hoeken)
    geschat = ruim or any(status == "onzeker" for status, _ in telt) or begrensd and not grens
    return {"waarde": str(waarde), "geschat": geschat, "ruim": ruim, **({"grens": grens} if grens else {})}


def _teken(getal):
    return (getal > 0) - (getal < 0)
