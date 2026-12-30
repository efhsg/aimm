"""De jaarbedragen die meer kaarten van Verdienkracht delen, elk eenmaal per boekjaar in de vorm van `cijfer`."""

from .cijfer import cijfer
from .ontbrekend import ontbrekend_boekjaar
from .vaststelling import BEREKEND

_OMZET, _KOSTPRIJS = "Netto-omzet", "Kostprijs"


def _post(rij, veld, begrip, open_reden=None):
    """Een bedrag uit de publicatie, met de periode en valuta waarin het zelf is gemeld."""
    blok, periode = rij.get("herkomst", {}).get(veld) or {}, rij.get("perioden", {}).get(veld) or rij
    return cijfer(begrip=begrip, periode={"jaar": rij["jaar"], **{naam: dag for naam, dag in (("start", periode.get("start")), ("eind", periode.get("datum"))) if dag}},
                  eenheid=periode.get("valuta"), waarde=rij.get(veld), status=blok.get("status"), herkomst=blok or None,
                  reden=None if rij.get(veld) is not None else ontbrekend_boekjaar(rij) or blok.get("reden") or open_reden)


def _maat(rij, veld, begrip, eenheid):
    """Een verhouding die Analyse uit de bedragen van het jaar berekent."""
    uitkomst = rij[veld]
    bekend = "waarde" in uitkomst
    return cijfer(begrip=begrip, periode={"jaar": rij["jaar"]}, eenheid=eenheid, waarde=uitkomst.get("waarde"), reden=uitkomst.get("reden"),
                  status=BEREKEND if bekend else None, herkomst=uitkomst["herkomst"]["waarde"] if bekend else None,
                  voorbehoud=[uitkomst["voorbehoud"]] if uitkomst.get("voorbehoud") else None)


def met_jaarcijfers(analyse):
    """Zet bij elk boekjaar de cijfers klaar. De status van een bronpost staat dan al in haar herkomst."""
    for rij in analyse["jaren"]:
        if "kostprijs_per_100" in rij:
            per = f"per 100 {_OMZET.lower()}"
            rij["cijfers"] = {"omzet": _post(rij, "omzet", _OMZET),
                              "kostprijs": _post(rij, "kostprijs", _KOSTPRIJS, rij.get("kostprijs_reden") or f"{_KOSTPRIJS} ontbreekt"),
                              "kostprijs_per_100": _maat(rij, "kostprijs_per_100", f"{_KOSTPRIJS} {per}", per)}
    return analyse
