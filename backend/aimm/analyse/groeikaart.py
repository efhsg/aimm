"""De kaart Vereiste groei in de vorm van `cijfer.py`: per kasbedrag en rendementseis de groei met haar grens en toets, de invoer waaruit zij
volgt, het deel van de koers zonder groei en de eigen groei van de winst.

Rekent niets uit: de bedragen en toetsen komen uit `vereistegroei.py`, de kas en de beurswaarde uit het kasrendement.
"""

from .cijfer import cijfer, reeks
from .herkomst import bron, formule
from .kasvoorbehoud import betalingen, onzeker, ontvangsten, vastgesteld
from .kerncijfers import dagtekst as dag
from .koersverantwoording import koersbron
from .notatie import getal, jarenreeks, klein, opsomming, per_tekst, zonder_punt
from .vaststelling import BEREKEND, GESCHAT, UIT_POSTEN, rust_op_schatting

_BEGRIP = "Vereiste groei per jaar"
_TOETSEN = {
    "meer": {"woorden": "Meer dan de rente",
             "uitleg": "Hier vraagt de koers meer dan blijvende groei kan leveren. Deze eenvoudige berekening volstaat dan niet."},
    "onzeker": {"woorden": "Overschrijding onzeker",
                "uitleg": "Tellen de mogelijke extra ontvangsten bij de kas, dan kan de vereiste groei op of onder de rente liggen."},
    "niet_uitgesloten": {"woorden": "Overschrijding van de rente niet uitgesloten"}}
_AANNAME = "De groei houdt voor altijd aan en de uitkering volgt de kas. Kortere, snellere groei vraagt een hoger percentage."
_EIGEN = {"groepswinst": "Groepswinst", "per_aandeel": "Winst per aandeel"}


def groeikaart(uitkomst, kas, koers_winst, winst, koers, notering):
    """`kas` is het kasrendement, `koers_winst` en `winst` zijn die van de tegel. De `rente` blijft zoals zij geleverd is, want ook de waardering
    gebruikt haar. Voor elke berekende groei gelden `toelichting`, het voorbehoud van de beurswaarde, `terugval` en `aanname`. Wat voor één groei geldt, zoals
    haar toets, staat alleen bij dat cijfer."""
    rente, regels = uitkomst["rente"], uitkomst.get("regels")
    dag_ = kas if "beurswaarde" in kas else koers_winst if "datum" in koers_winst else {"datum": koers.get("datum")}
    slotkoers = cijfer(begrip="Slotkoers", peildatum=dag_.get("datum"), waarde=dag_.get("koers"), eenheid=koers.get("valuta"), per="aandeel",
                       herkomst={"bronnen": [koersbron(koers, notering)]}) if koers.get("datum") else None
    terugval = f"Berekend op {dag(kas['datum'])}; voor {dag(koers['datum'])} ontbreekt nog de wisselkoers." if kas.get("terugval") else None
    beurs = f"≈ van de beurswaarde: {kas['beurs_geschat']}" if "beurs_geschat" in kas else None
    cellen = [c for r in (regels or {}).values() for c in r.get("cellen", ())]
    niet_getoetst = f"AIMM kon niet toetsen of deze groei blijvend kan zijn. {rente['reden']}" if cellen and rente and "waarde" not in rente else None
    uit = {"eisen": uitkomst["eisen"], "rente": rente, "eigen": _eigen_groei(uitkomst["eigen"]), "zonder_groei": _zonder_groei(uitkomst["zonder_groei"], winst),
           "reeks": reeks(begrip=_BEGRIP, voluit=f"{_BEGRIP} bij een rendementseis van", eenheid="%", per="jaar", reden=uitkomst.get("reden"),
                          formule="(rendementseis − kasrendement) ÷ (1 + kasrendement)"),
           "aanname": _AANNAME, "terugval": terugval,
           "toelichting": [{"kop": "Niet getoetst", "tekst": niet_getoetst}] if niet_getoetst else [],
           "invoer": {"slotkoers": slotkoers}}
    if cellen and rente and "waarde" in rente:
        uit["grens"] = cijfer(begrip="De grens voor blijvende groei", voluit=f"de rente op tienjaars staatsleningen in {rente['valuta']}", peildatum=rente["datum"],
                              waarde=rente["waarde"], eenheid="%")
    if regels:
        wissel, geschat = kas.get("wisselkoers"), GESCHAT if beurs else None
        uit["invoer"] |= {
            "beurswaarde": cijfer(begrip="Beurswaarde", peildatum=kas["datum"], waarde=uitkomst["beurswaarde"], eenheid=kas["valuta"], status=BEREKEND, geschat=geschat,
                                  voorbehoud=[beurs] if beurs else None),
            **({"beurswaarde_koersvaluta": cijfer(begrip="Beurswaarde", peildatum=kas["datum"], waarde=kas["beurswaarde"], eenheid=kas["koersvaluta"], status=BEREKEND, geschat=geschat),
                "wisselkoers": cijfer(begrip="Wisselkoers", peildatum=kas["datum"], waarde=wissel, eenheid=f"{kas['valuta']} per {kas['koersvaluta']}")} if wissel else {}),
            **({"rente": cijfer(begrip="Rente", peildatum=rente["datum"], waarde=rente["waarde"], eenheid="%", herkomst={"bronnen": [
                bron(rente["bron"], (f"{rente['meting']}, tien jaar", rente["link"], rente["bron"]), opgehaald_op=rente["opgehaald_op"])]})} if rente and "waarde" in rente else {})}
        uit["regels"] = [_regel("jaar", regels["jaar"], {**kas, "jaren": [kas["jaar"]]}, kas), _regel("gemiddeld", regels["gemiddeld"], kas["gemiddeld"], kas)]
    return {k: v for k, v in uit.items() if v is not None}


def rentestatus(kaart, groei):
    """Wat voor deze groei vaststaat tegenover de rente, als zin; None als de groei zelf openblijft. Een kaart die alleen waarschuwingen toont, laat
    de gunstige status weg. Ontbreekt de rente, dan is er niet getoetst; de reden staat dan in `toelichting`."""
    if "waarde" not in groei:
        return None
    if toets := groei.get("toets"):
        return {"kop": toets["woorden"], "tekst": toets.get("uitleg") or "De vereiste groei kan boven de rente op tienjaars staatsleningen liggen."}
    if grens := kaart.get("grens"):
        return {"kop": "Niet meer dan de rente", "tekst": f"De vereiste groei ligt niet boven {grens['voluit']}: {getal(grens['waarde'], 2)}% op {dag(grens['peildatum'])}."}
    return None if kaart["toelichting"] else {"kop": "Niet getoetst", "tekst": "AIMM kon niet toetsen of deze groei blijvend kan zijn. De rente ontbreekt."}


def _regel(sleutel, regel, eigen, kas):
    """Eén kasbedrag met de vereiste groei bij elke eis, of als open cijfer met de reden. `eigen` is het deel van het kasrendement met dit bedrag."""
    jaren, valuta, maat, beurs = eigen.get("jaren") or [], kas.get("valuta"), eigen.get("kasmaat"), "beurs_geschat" in kas
    per_jaar, bij = sleutel == "jaar", f" {jarenreeks(jaren)}" if jaren else ""
    periode, op_schatting = {"jaar": jaren[0]} if per_jaar else {"jaren": jaren}, rust_op_schatting(eigen)
    deelt = {"begrip": _BEGRIP, "periode": periode, "basis": "op de kas over" if per_jaar else "op de gemiddelde kas", "eenheid": "%", "per": "jaar",
             "voorbehoud": _voorbehoud(maat, eigen, jaren, valuta) or None}
    uit = {"sleutel": sleutel, "naam": f"{deelt['basis']}{bij}"}
    if "bedrag" in eigen:
        uit["kas"] = cijfer(begrip=f"{'Kas over' if per_jaar else 'Gemiddelde kas'}{bij}", periode=periode, waarde=eigen["bedrag"], eenheid=valuta,
                            grens=(maat or {}).get("grens"), status=BEREKEND, **vastgesteld(maat or {}), voorbehoud=deelt["voorbehoud"])
    if "waarde" in eigen:
        uit["kasrendement"] = cijfer(begrip="Kasrendement", periode=periode, waarde=eigen["waarde"], eenheid="%", grens=(maat or {}).get("grens"), status=BEREKEND,
                                     geschat=GESCHAT if beurs or op_schatting else None, voorbehoud=[kas["beurs_geschat"]] if beurs else None,
                                     herkomst=formule("kas na leases en rente ÷ beurswaarde", ("kas na leases en rente", ["kas"]), ("beurswaarde", ["invoer", "beurswaarde"])))
    if "cellen" not in regel:
        return {**uit, "open": cijfer(**deelt, reden=regel["reden"])}

    def cel(eis, waarde, toets=None):
        return cijfer(**deelt, voluit=f"{_BEGRIP} bij een eis van {eis}%", waarde=waarde, grens=regel.get("grens"), eis=eis, toets=_TOETSEN.get(toets),
                      status=BEREKEND, geschat=GESCHAT if regel.get("geschat") else None)

    ruim = [cel(c["eis"], c["met_ontvangsten"]) for c in regel["cellen"] if "met_ontvangsten" in c]
    return {**uit, "cijfers": [cel(c["eis"], c["waarde"], c.get("toets")) for c in regel["cellen"]],
            **({"met_ontvangsten": {"begrip": "met de niet in te delen ontvangsten", "cijfers": ruim,
                                    "ontvangsten": cijfer(begrip="Niet in te delen ontvangsten", waarde=regel["ontvangsten_per_jaar"], eenheid=valuta, per="jaar")}} if ruim else {})}


def _voorbehoud(maat, eigen, jaren, valuta):
    """Elk voorbehoud van het kasrendement dat voor dit kasbedrag geldt, en welke jaren niet meetellen."""
    maat = maat or {}
    vast, los, meer = vastgesteld(maat), ontvangsten(maat, valuta), len(jaren) > 1
    grens = (klein(zonder_punt(eigen["grens_reden"])) if eigen.get("grens_reden")
             else f"van de kas staat {'in een of meer jaren ' if meer else ''}alleen een bovengrens vast") if "grens" in maat else None
    bereik = f"{min(jaren)}–{max(jaren)}" if meer else jaren and jaren[0]
    return [*([f"≈: de kas is {vast['geschat']}"] if vast["geschat"] else []), *([vast["opbouw"]] if vast["opbouw"] else []), *betalingen(maat, len(jaren)), *onzeker(maat),
            *([f"{los} aan niet in te delen ontvangsten over {bereik}"] if los else []), *([grens] if grens else []),
            *(f"{welke} telt niet mee: {klein(zonder_punt(reden))}" for welke, reden in per_tekst((eigen.get("uitgesloten") or {}).items()) if jaren)]


def _zonder_groei(z, winst):
    bekend = "waarde" in z
    return cijfer(begrip=f"Deel van de koers zonder groei bij een eis van {z['eis']}%", periode={"jaar": z["jaar"]} if z["jaar"] else None, peildatum=z.get("datum"),
                  waarde=z.get("waarde"), eenheid="%", eis=z["eis"], reden=z.get("reden"),
                  **({"status": BEREKEND, "geschat": GESCHAT, "voorbehoud": ["Dit is de winst uit voortgezette activiteiten."] if winst.get("voortgezet") else None} if bekend else {}))


def _eigen_groei(eigen):
    """De groei van beide winsten. Staat zij voor geen van beide vast, dan noemt de reeks de reden eenmaal."""
    open_, van, tot = eigen.get("van") is None or eigen.get("tot") is None, eigen.get("van"), eigen.get("tot")
    uit = reeks(begrip="Eigen groei", voluit="Eigen groei per jaar", reden=eigen.get("reden") if open_ else None, eenheid="%", per="jaar",
                formule="(winst in het laatste jaar ÷ winst in het eerste jaar) tot de macht (1 ÷ aantal jaren ertussen) − 1")
    if open_:
        return {**uit, "cijfers": {veld: cijfer(begrip=naam, reden=eigen.get("reden")) for veld, naam in _EIGEN.items()}}
    buiten = eigen.get("buiten")
    return {**uit, "jaren": [van, tot], **({"buiten": f"{opsomming(map(str, buiten))} ontbreekt in de jaarcijfers."} if buiten else {}),
            "cijfers": {veld: _winst(veld, naam, eigen[veld], van, tot) for veld, naam in _EIGEN.items()}}


def _winst(veld, naam, g, van, tot):
    bekend, geschat, lengte = "per_jaar" in g, bool(g.get("geschat")), g.get("lengte")
    kanten = [g["begin"], g["eind"]]
    voorbehoud = [
        "≈: de afronding in het verslag kan deze uitkomst merkbaar veranderen" if geschat else None,
        f"beperkt vergelijkbaar: {van} telt {lengte['van']} weken, {tot} telt er {lengte['tot']}" if lengte else None,
        UIT_POSTEN if any(p.get("status") == UIT_POSTEN for p in kanten) else None,
        klein(g["eind"]["basis"]) if g["eind"].get("basis") == "Voortgezette activiteiten" else None,
        "aandelenbasis onzeker" if any(p.get("basis_onzeker") for p in kanten) else None]
    return cijfer(begrip=naam, voluit=f"Eigen groei per jaar van de {klein(naam)}", periode={"van": {"jaar": van}, "tot": {"jaar": tot}}, waarde=g.get("per_jaar"), eenheid="%",
                  per="jaar", woorden=None if bekend else g.get("woorden"), reden=None if bekend or g.get("woorden") else g.get("reden"),
                  status=BEREKEND if bekend else None, geschat=GESCHAT if geschat else None, voorbehoud=[v for v in voorbehoud if v] or None,
                  herkomst={"invoer": [{"naam": naam, "pad": ["groei", veld], "jaar": jaar} for jaar in (van, tot)]})
