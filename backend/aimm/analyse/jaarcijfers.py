"""De jaarbedragen die meer kaarten van Verdienkracht delen, elk eenmaal per boekjaar in de vorm van `cijfer`. De sleutel is de plaats van
het bedrag in de jaarrij, met een punt tussen elke stap."""

from decimal import Decimal

from .cijfer import cijfer
from .notatie import getal, klein, opsomming
from .ontbrekend import ontbrekend_boekjaar
from .vaststelling import BEREKEND

_OMZET, _KOSTPRIJS, _KORTLOPEND = "Netto-omzet", "Kostprijs", "Kortlopende verplichtingen"
_KANTEN = {"begin": "Beginstand", "eind": "Eindstand"}


def _miljoenen(waarde, valuta):
    """Zoals het verslag het meldt, dus zonder af te ronden wat een bronpost zelf noemt."""
    return f"{getal(waarde / 10**6, 6)} miljoen {valuta}"


def _bedragen(posten):
    return {tag: Decimal(waarde) for tag, waarde in posten.items()}


def _uitleg_resultaat(rij):
    """Wat de belegger bij het bedrijfsresultaat moet weten: waarom dit bedrag geldt, wat verschoof en wat AIMM erbuiten laat."""
    keuze = rij.get("onderbouwing", {}).get("resultaat") or {}
    if not keuze.get("status"):
        return None
    zinnen, valuta = [keuze["reden"]] if keuze.get("reden") else [], rij.get("valuta")
    if keuze.get("van"):
        zinnen += [f"{keuze['van']} → {post}: {_miljoenen(bedrag, valuta)}." for post, bedrag in _bedragen(keuze.get("herindeling") or {}).items()]
    if buiten := keuze.get("buiten"):
        herkomst, posten = rij["herkomst"]["resultaat"], _bedragen(keuze["posten"])
        namen = {f["begrip"]: f.get("naam") for f in (*herkomst.get("feiten", ()), *(herkomst.get("tegenproef") or {}).get("feiten", ()))}
        zinnen.append(f"Geen afzonderlijk bedrijfsresultaat gerapporteerd. AIMM laat in {rij['jaar']} "
                      f"{opsomming(f'{namen.get(tag) or tag} van {_miljoenen(posten[tag], valuta)}' for tag in buiten)} buiten de berekening.")
    return " ".join(zinnen) or None


def _post(rij, veld, begrip, open_reden=None, uitleg=None, status=None):
    """Een bedrag uit de publicatie, met de periode en valuta waarin het zelf is gemeld."""
    blok, periode = rij.get("herkomst", {}).get(veld) or {}, rij.get("perioden", {}).get(veld) or rij
    bekend = rij.get(veld) is not None
    return cijfer(begrip=begrip, periode={"jaar": rij["jaar"], **{naam: dag for naam, dag in (("start", periode.get("start")), ("eind", periode.get("datum"))) if dag}},
                  eenheid=periode.get("valuta"), waarde=rij.get(veld), status=(status or blok.get("status")) if bekend else None, opbouw=blok.get("opbouw"),
                  herkomst={**blok, **({"uitleg": uitleg} if uitleg else {})} or None,
                  reden=None if bekend else ontbrekend_boekjaar(rij) or blok.get("reden") or open_reden or f"{begrip} ontbreekt")


def _maat(rij, uitkomst, herkomst, begrip, eenheid):
    """Een verhouding die Analyse uit de bedragen van het jaar berekent."""
    bekend = "waarde" in uitkomst
    return cijfer(begrip=begrip, periode={"jaar": rij["jaar"]}, eenheid=eenheid, waarde=uitkomst.get("waarde"), reden=uitkomst.get("reden"),
                  status=BEREKEND if bekend else None, herkomst=herkomst if bekend else None,
                  voorbehoud=[uitkomst["voorbehoud"]] if uitkomst.get("voorbehoud") else None)


def _uitleg_stand(stand, toelichting):
    """Wat de balans zelf niet laat zien: welke uitsplitsing geldt en wat er in of buiten de stand valt."""
    zinnen, uitsplitsing = [], toelichting.get("uitsplitsing")
    if segment := stand.get("segmentactiva"):
        delen = _bedragen({k: segment[k] for k in ("groep", "afgestoten", "voortgezet")})
        groep, afgestoten = (getal(delen[k] / 10**6, 6) for k in ("groep", "afgestoten"))
        zinnen.append(f"Activa voortgezette activiteiten: groep {groep} − afgestoten {afgestoten} = {_miljoenen(delen['voortgezet'], segment['valuta'])} "
                      f"({uitsplitsing}). {_KORTLOPEND} van de voortgezette activiteiten zijn onbekend.")
    elif deel := stand.get("voortgezet"):
        zinnen.append(f"De groep min de afgestoten activiteiten. {uitsplitsing} uit {deel['referentie']}.")
    if kwartaal := stand.get("kwartaal"):
        zinnen.append(f"Groepsbalans aan het einde van het eerste kwartaal, {kwartaal['datum']}.")
    if toelichting.get("kortlopend"):
        zinnen.append(f"{_KORTLOPEND} {toelichting['kortlopend']}.")
    return " ".join(zinnen) or None


def _standen(rij, balansen, uitkomst, basis, pad, wat=""):
    """De begin-, eind- en gemiddelde stand, met de dag van elke balans."""
    uit, boekjaar = {}, ontbrekend_boekjaar(rij)
    for kant, naam in _KANTEN.items():
        stand, blok = balansen.get(kant) or {}, uitkomst["herkomst"][kant]
        uitleg = _uitleg_stand(stand, uitkomst.get("toelichting", {}).get(kant, {}))
        uit[f"{pad}.{kant}"] = cijfer(
            begrip=f"{naam}{wat}", voluit=f"{naam} {basis}{wat}", periode={"jaar": rij["jaar"]}, peildatum=stand.get("datum"),
            basis="voortgezette activiteiten" if stand.get("voortgezet") else None, waarde=uitkomst.get(kant), eenheid=stand.get("valuta") or balansen.get("valuta"),
            status=BEREKEND if kant in uitkomst else None, reden=blok.get("reden") and (boekjaar or blok["reden"]), herkomst={**blok, **({"uitleg": uitleg} if uitleg else {})},
            voorbehoud=["Leasegrondslag wijkt af · buiten het gemiddelde"] if stand.get("leaseverschil") else None)
    blok = uitkomst["herkomst"]["gemiddeld"]
    uit[f"{pad}.gemiddeld"] = cijfer(begrip=f"Gemiddeld {basis}{wat}", periode={"jaar": rij["jaar"]}, waarde=uitkomst.get("gemiddeld"), eenheid=balansen.get("valuta"),
                                     status=BEREKEND if "gemiddeld" in uitkomst else None, reden=blok.get("reden") and (boekjaar or blok["reden"]), herkomst=blok)
    return uit


def _kapitaal(rij, kaart):
    """De posten, balansstanden en maten van het rendement, zoals de kaart van dit rekenmodel ze noemt."""
    uitkomst = rij["kapitaal"]
    posten = kaart.get("posten") or [(kaart["resultaat"], kaart["teller"]), (kaart["baten"], kaart["inkomsten"])]
    keuze = rij.get("onderbouwing", {}).get("resultaat") or {}
    uit = {veld: _post(rij, veld, naam, **({"uitleg": _uitleg_resultaat(rij), "status": keuze.get("status")} if veld == "resultaat" else {})) for veld, naam in posten}
    uit |= _standen(rij, rij, uitkomst, kaart["basis"], "kapitaal")
    if "omloopbasis" in uitkomst:
        uit |= _standen(rij, rij["omloopbasis"], uitkomst["omloopbasis"], kaart["basis"], "kapitaal.omloopbasis", " voor de omloop")
    return uit | {f"kapitaal.{veld}": _maat(rij, uitkomst[veld], uitkomst["herkomst"].get(veld), naam, eenheid or "per 100") for veld, naam, eenheid in kaart["maten"]}


def met_jaarcijfers(analyse):
    """Zet bij elk boekjaar de cijfers klaar. De status van een bronpost staat dan al in haar herkomst."""
    per = f"per 100 {klein(_OMZET)}"
    if any("kostprijs_per_100" in rij for rij in analyse["jaren"]):
        # Ook als elk jaar open is, zegt de kaart hoe de maat heet en wat zij deelt.
        analyse["klant"] = {"uitleg": f"{_KOSTPRIJS} {per} = {klein(_KOSTPRIJS)} / {klein(_OMZET)} × 100"}
    for rij in analyse["jaren"]:
        cijfers = _kapitaal(rij, analyse["kapitaal"]) if "kapitaal" in rij else {}
        if "kostprijs_per_100" in rij:
            maat = rij["kostprijs_per_100"]
            cijfers |= {"omzet": _post(rij, "omzet", _OMZET), "kostprijs": _post(rij, "kostprijs", _KOSTPRIJS, rij.get("kostprijs_reden")),
                        "kostprijs_per_100": _maat(rij, maat, maat.get("herkomst", {}).get("waarde"), f"{_KOSTPRIJS} {per}", per)}
        if cijfers:
            rij["cijfers"] = cijfers
    return analyse
