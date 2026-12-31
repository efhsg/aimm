"""Operationele marge en kostenverdeling uit de lokale jaarreeks."""

from decimal import Decimal

from .groei import groei, winstgroei as winstgroei
from .herinvestering import herinvestering
from .herkomst import formule, met
from .jaargrenzen import met_jaargrenzen
from .kapitaalallocatie import aandeelhouderswinst as aandeelhouderswinst, kapitaalallocatie
from .brugkaart import brugkaart
from .kasbrug import kasbrug
from .kaskaart import kaskaart
from .kasstroom import winstkwaliteit
from .kerncijfers import kerncijfers, omzetgroei, omzetperiode
from .ondernemingsgrenzen import met_voorbehoud, ondernemingsgrenzen, periodegrenzen
from .ontbrekend import ontbrekend_boekjaar, reden as open_reden, waarom_open
from .rendement import met_rendement
from .toetscijfer import per_jaar, punt
from .vaststelling import GERAPPORTEERD, VOLGENS_AIMM, onderbouwd
from .vergelijking import breuken, jaarcontext, jaren_tekst, markeer_breuken, procent
from .weerbaarheid import weerbaarheid
from .winstbrug import winstbrug


# De uitkomsten die vervallen als de reeks geen jaarcijfers geeft.
UITKOMSTEN = "operationele marge, ROCE en kas tegenover groepswinst"
# Prijs zet de koers af tegen de kas, niet tegen de boekwaarde.
PRIJS_OP_BOEKWAARDE = False
# Hoe het rendement heet: naam, formule en de gangbare afkorting, als die er is.
RENDEMENT = ("Rendement op aangewend kapitaal", "bedrijfsresultaat / gemiddeld aangewend kapitaal × 100%", "ROCE")
# De naam op één korte regel, waar deze maat in een lijst de afwijkende is.
RENDEMENT_KORT = "Rendement op kapitaal (ROCE)"
_DEELNEMINGEN_GEVOLG = ("Het aangewende kapitaal kan die deelnemingen wel bevatten. De ROCE is daardoor beperkt vergelijkbaar met die "
                        "van een bedrijf dat dezelfde activiteiten zelf uitvoert.")
MET_DEELNEMINGEN = "Het bedrijfsresultaat is vóór belasting, het resultaat uit deelnemingen doorgaans ná belasting bij die deelnemingen."
AFGELEID_UITLEG = ("De publicatie noemt geen passend bedrijfsresultaat. AIMM leidt het af uit de winststaat; de herkomst per jaar staat op "
                   "Verdienkracht.")
# Het AIMM-begrip voor het resultaat uit deelnemingen, zoals de herkomst van een feit het noemt.
_DEELNEMINGEN = "ondernemingen.deelnemingen"


def _verdeling(rij):
    """Kosten per 100 omzet; None als de delen niet in één staaf passen."""
    if rij.get("kostprijs") is None or rij.get("brutowinst") is None:
        return None
    # Alleen bedragen uit één publicatie vormen samen één verdeling.
    bronnen = rij.get("bronnen")
    if "omloopbasis" in rij or bronnen and not set.intersection(
            *(set(bronnen.get(veld, ())) for veld in ("omzet", "kostprijs", "brutowinst", "resultaat"))):
        return None
    omzet, kostprijs, brutowinst, resultaat = (
        Decimal(rij[veld]) for veld in ("omzet", "kostprijs", "brutowinst", "resultaat"))
    verschil = omzet - kostprijs - brutowinst
    if abs(verschil) < omzet / 1000:  # afronding in de bron
        verschil = Decimal(0)
    delen = {"kostprijs": kostprijs, "overig": brutowinst - resultaat, "verschil": verschil}
    if min(delen.values()) < 0:
        return None
    return {naam: str(deel / omzet * 100) for naam, deel in delen.items()}


def _per_100(rij):
    """De kostprijs per 100 omzet, of waarom zij open blijft. Rust alleen op netto-omzet en kostprijs."""
    omzet, kostprijs = rij.get("omzet"), rij.get("kostprijs")
    reden = (ontbrekend_boekjaar(rij) or waarom_open(rij, "omzet", "Netto-omzet") if omzet is None
             else "Omzet niet positief" if Decimal(omzet) <= 0
             else rij.get("kostprijs_reden") or "Kostprijs ontbreekt" if kostprijs is None else None)
    if reden:
        return {"reden": reden}
    return met({"waarde": str(Decimal(kostprijs) / Decimal(omzet) * 100),
                **({"voorbehoud": rij["voorbehoud"]} if rij.get("voorbehoud") else {})},
               waarde=formule("Kostprijs / netto-omzet × 100", ("Kostprijs", ["kostprijs"]), ("Netto-omzet", ["omzet"])))


def _vul_per_100(jaren):
    """Leg per jaar de kostprijs per 100 omzet vast, met de overgangen die niet goed vergelijkbaar zijn."""
    for rij in jaren:
        rij["kostprijs_per_100"] = _per_100(rij)
    vlak = [{**rij, "kostprijs_per_100": rij["kostprijs_per_100"].get("waarde")} for rij in jaren]
    per_jaar = {rij.get("jaar"): rij["kostprijs_per_100"] for rij in jaren}
    for rij, _, breuk in breuken(vlak, lambda opgave: {"kostprijs_per_100": _per_100(opgave).get("waarde")},
                                 [("kostprijs_per_100", "kostprijs per 100 omzet", _bedrag_per_100)],
                                 {"kostprijs_per_100": ("omzet", "kostprijs")}):
        per_jaar[rij["jaar"]]["breuk"] = breuk


def _bedrag_per_100(waarde, _valuta):
    return f"{Decimal(waarde):.2f}".replace(".", ",")


def _met_voorbehoud(rij):
    """Een voorbehoud bij de omzet geldt voor het jaar en voor elke maat die op de omzet rust."""
    voorbehoud = rij.get("herkomst", {}).get("omzet", {}).get("voorbehoud")
    return {**rij, "voorbehoud": voorbehoud["tekst"]} if voorbehoud else rij


def _marge(rij, *, enkele_opgave=False):
    # Open invoer krijgt een korte verwijzing; de technische reden staat in de herkomst van het bedrag.
    if reden := open_reden(rij, "marge"):
        return {**rij, "reden": reden}
    if rij.get("marge_reden"):
        return {**rij, "reden": rij["marge_reden"]}
    if rij.get("onzeker"):
        return {**rij, "reden": " ".join(dict.fromkeys(rij["onzeker"].values()))}
    if rij.get("reden"):
        return dict(rij)
    redenen = []
    if not rij.get("valuta"):
        redenen.append("Rapportagevaluta ontbreekt")
    if rij.get("omzet") is None:
        redenen.append("Omzet ontbreekt")
    elif Decimal(rij["omzet"]) <= 0:
        redenen.append("Omzet niet positief")
    if rij.get("resultaat") is None:
        redenen.append("Bedrijfsresultaat ontbreekt")
    if redenen:
        return {**rij, "reden": ". ".join(redenen)}
    bronnen = rij.get("bronnen", {})
    if not enkele_opgave and set(bronnen.get("omzet", ())).isdisjoint(bronnen.get("resultaat", ())):
        return {**rij, "reden": "Geen publicatie bevestigt deze omzet en dit groepsresultaat samen."}
    marge = Decimal(rij["resultaat"]) / Decimal(rij["omzet"]) * 100
    rij = met(rij, marge=formule("Bedrijfsresultaat / netto-omzet × 100%",
                                 ("Bedrijfsresultaat", ["resultaat"]), ("Netto-omzet", ["omzet"])))
    return {**rij, "marge": str(marge), "kostenpercentage": str(100 - marge), "verdeling": _verdeling(rij)}


def _voeg_toe(deel, vorige, huidige, uitleg):
    if "breuk" in deel:
        deel["breuk"]["uitleg"] += " " + uitleg
    else:
        deel["breuk"] = {"van": vorige["jaar"], "tot": huidige["jaar"], "uitleg": uitleg}


def _status(rij):
    return rij.get("onderbouwing", {}).get("resultaat", {}).get("status")


def _markeer_overgang(jaren):
    """Een gerapporteerd en een afgeleid bedrijfsresultaat in opeenvolgende jaren: marge en ROCE beperkt vergelijkbaar."""
    for vorige, huidige in zip(jaren, jaren[1:]):
        was, nu = _status(vorige), _status(huidige)
        if {was, nu} != {GERAPPORTEERD, VOLGENS_AIMM} or huidige.get("jaar") != vorige.get("jaar", 0) + 1:
            continue
        uitleg = (f"Het bedrijfsresultaat is in {vorige['jaar']} {was} en in {huidige['jaar']} {nu}. "
                  "Beide kunnen andere baten en lasten omvatten. De jaren zijn daardoor beperkt vergelijkbaar.")
        if "marge" in vorige and "marge" in huidige:
            _voeg_toe(huidige, vorige, huidige, uitleg)
        for veld in ("rendement", "marge"):
            oud, nieuw = (r.get("kapitaal", {}).get(veld, {}) for r in (vorige, huidige))
            if "waarde" in oud and "waarde" in nieuw:
                _voeg_toe(nieuw, vorige, huidige, uitleg)


def _zonder_deelnemingen(rij):
    """Wat de afleiding van de ROCE-teller aantoonbaar weglaat: alle baten buiten de netto-omzet, of het resultaat uit
    deelnemingen dat de tegenproef van de winst afhaalt. None als geen van beide vaststaat."""
    if rij.get("onderbouwing", {}).get("resultaat", {}).get("buiten"):
        return "alle baten buiten de netto-omzet weg, ook een resultaat uit deelnemingen"
    tegenproef = rij.get("herkomst", {}).get("resultaat", {}).get("tegenproef", {})
    if any(f.get("regel", {}).get("pad") == _DEELNEMINGEN for f in tegenproef.get("feiten", ())):
        return "het resultaat uit deelnemingen weg"
    return None


def _deelnemingen_voorbehoud(jaren):
    """De ROCE-teller mist in een of meer van deze jaren het resultaat uit deelnemingen, terwijl de noemer die
    deelnemingen kan bevatten."""
    getroffen = {}
    for rij in jaren:
        if "waarde" in rij.get("kapitaal", {}).get("rendement", {}) and (weg := _zonder_deelnemingen(rij)):
            getroffen.setdefault(weg, []).append(rij["jaar"])
    if not getroffen:
        return None
    zinnen = [f"In {jaren_tekst(reeks)} laat het afgeleide bedrijfsresultaat {weg}." for weg, reeks in getroffen.items()]
    return {"jaren": sorted(jaar for reeks in getroffen.values() for jaar in reeks),
            "tekst": " ".join([*zinnen, _DEELNEMINGEN_GEVOLG])}


def _miljoenen(bedrag, valuta):
    miljoen = Decimal(bedrag) / 10**6
    getal = f"{miljoen:,.{1 if abs(miljoen) < 100 else 0}f}"
    return getal.translate(str.maketrans(",.", ".,")) + f" miljoen {valuta}"


def analyseer(reeks: dict, winsten=(), aandeelhouders=(), uitkering=(), gegevens=()) -> dict:
    """Per boekjaar uit de jaarverslagen: `winsten` de verwaterde winst per aandeel, `aandeelhouders` de winst en het aantal aandelen
    die daarbij horen, `uitkering` het betaalde dividend en de inkoop, en `gegevens` de rente, kas en verplichtingen."""
    jaren = [onderbouwd(rij) for rij in reeks["jaren"]]
    if not any(r.get("kas") or r.get("onzeker") or r.get("omzet") is not None or r.get("resultaat") is not None for r in jaren):
        return {**reeks, "jaren": [], "berekend": False,
                "reden": "Geen bruikbare omzet of bedrijfsresultaat in de beschikbare boekjaren."}
    jaren = [_marge(jaarcontext(_met_voorbehoud(rij), "omzet", marge={"omzet", "resultaat"})) for rij in jaren]
    valuta = jaren[-1].get("omloopbasis", jaren[-1]).get("valuta") if jaren else None
    markeer_breuken(jaren, lambda opgave: _marge(opgave, enkele_opgave=True),
                    [("marge", "operationele marge", procent), ("omzet", "omzet", _miljoenen)],
                    {"marge": ("omzet", "resultaat"), "omzet": ("omzet",)})
    _vul_per_100(jaren)
    kwaliteit = winstkwaliteit(jaren)
    analyse = {**reeks, "jaren": jaren, "winstkwaliteit": kwaliteit, "kasbrug": kasbrug(jaren, kwaliteit),
            "herinvestering": herinvestering(jaren),
            "berekend": any("marge" in rij for rij in jaren),
            "vraag": f"Hoeveel blijft over van elke 100 {valuta} omzet?" if valuta else "Hoeveel blijft over van de omzet?",
            "maat": "Operationele marge", "eenheid": "%",
            "uitleg": "Operationele marge = bedrijfsresultaat / netto-omzet × 100%"}
    analyse = met_rendement(
        analyse, _kapitaal, RENDEMENT[0], bestaande_marge=True, basis="aangewend kapitaal", resultaat="resultaat", teller="Bedrijfsresultaat",
        baten="omzet", inkomsten="Netto-omzet", marge="Operationele marge", marge_eenheid="%",
        toelichting="ROCE = bedrijfsresultaat / gemiddeld aangewend kapitaal × 100%. Aangewend kapitaal = totale activa − kortlopende verplichtingen.",
    )
    for rij in analyse["jaren"]:
        for veld in ("marge", "omloop"):
            if rij.get("voorbehoud") and "waarde" in rij["kapitaal"][veld]:
                rij["kapitaal"][veld]["voorbehoud"] = rij["voorbehoud"]
        _licht_standen_toe(rij)
    _markeer_overgang(analyse["jaren"])
    analyse["kerncijfers"] = kerncijfers(analyse["jaren"], analyse["winstkwaliteit"])
    for n, periode in (analyse["kerncijfers"] or {"perioden": {}})["perioden"].items():
        if voorbehoud := _deelnemingen_voorbehoud(analyse["jaren"][-int(n):]):
            periode["rendement"]["voorbehoud"] = voorbehoud
    analyse["groei"] = groei(analyse["jaren"], winsten, reeks.get("onbereikbaar") or ())
    analyse["winstbrug"] = winstbrug(analyse["jaren"], analyse["groei"], reeks.get("onbereikbaar") or ())
    analyse["kapitaalallocatie"] = kapitaalallocatie(analyse["groei"], analyse["jaren"], winsten, aandeelhouders, uitkering)
    analyse["weerbaarheid"] = weerbaarheid(analyse["jaren"], gegevens)
    if analyse["kerncijfers"] is None:
        return analyse
    omzetbreuken = list(_omzetbreuken(analyse["jaren"]).values())
    analyse = met_voorbehoud(met_jaargrenzen(
        analyse, ("omzet", "kostprijs", "brutowinst", "resultaat"),
        lambda *grenzen: ondernemingsgrenzen(*grenzen, omzetbreuken, winsten, aandeelhouders, uitkering), periodegrenzen))
    return {**analyse, "kaskaart": kaskaart(analyse), "kasbrug": brugkaart(analyse)}


def _omzetbreuken(jaren):
    """Verdienkracht bundelt de overgangen van marge en omzet per jaar; hier alleen die van de omzet, per jaar."""
    return {rij["jaar"]: breuk for rij, _, breuk in breuken(
        jaren, lambda opgave: opgave, [("omzet", "omzet", _miljoenen)], {"omzet": ("omzet",)})}


def _kapitaal(stand):
    """Aangewend kapitaal: totale activa min kortlopende verplichtingen."""
    if "zonder_pakket" in stand:
        return None, stand["zonder_pakket"]
    if "voortgezet" in stand:
        stand = stand["voortgezet"]
        if stand is None:
            return None, "geen bevestigde balans voor de voortgezette activiteiten"
    ontbreekt = [naam for k, naam in (("activa", "totale activa"), ("kortlopend", "kortlopende verplichtingen"))
                 if stand.get(k) is None]
    if ontbreekt:
        return None, "ontbrekend of onzeker: " + ", ".join(ontbreekt)
    return Decimal(stand["activa"]) - Decimal(stand["kortlopend"]), None


_kapitaal.deel = "voortgezet"
_kapitaal.herkomst = ("Totale activa − kortlopende verplichtingen",
                      ("Totale activa", "activa"), ("Kortlopende verplichtingen", "kortlopend"))


def _licht_standen_toe(rij):
    """Leg per balans naast het aangewend kapitaal vast welke uitsplitsing zij gebruikt en wat haar kortlopende verplichtingen omvatten."""
    for deel, uitkomst in ((rij, rij["kapitaal"]), (rij.get("omloopbasis", {}), rij["kapitaal"].get("omloopbasis"))):
        if toelichting := {kant: uit for kant in ("begin", "eind") if (uit := _toelichting(deel.get(kant) or {}))}:
            uitkomst["toelichting"] = toelichting


def _toelichting(stand):
    uit = {}
    if deel := stand.get("voortgezet"):
        uit["uitsplitsing"] = _segment(deel, "activa")[-1] if deel.get("via_segment") else "Uitsplitsing"
    elif segment := stand.get("segmentactiva"):
        uit["uitsplitsing"] = " · ".join(_segment(segment, "voortgezet"))
    if stand.get("afgeleid") and stand.get("kortlopend") is not None:
        uit["kortlopend"] = "inclusief de afzonderlijk vermelde verplichtingen van onderdelen die te koop staan"
    return uit


def _segment(deel, veld):
    """Het begrip en het segmentlid, zonder voorvoegsel, waarmee de publicatie de afgestoten activiteiten uitsplitst."""
    feiten = deel.get("herkomst", {}).get(veld, {}).get("feiten", ())
    return next(([f["begrip"], f["lid"].rpartition(":")[2]] for f in feiten if f.get("lid")), ["Uitsplitsing"])


def jaarrendement(rij):
    """Het opgeslagen rendement van één boekjaar, met de voorbehouden van Verdienkracht."""
    return _rendementspunt(rij, (_deelnemingen_voorbehoud([rij]) or {}).get("tekst"))


def reeksrendement(rij):
    """Als `jaarrendement`, voor een reeks die zelf de jaren bij elk voorbehoud noemt: dezelfde reden heeft elk jaar dezelfde tekst.
    `redenen` zegt welke tekst over de afleiding gaat en welke over de deelnemingen. `met_deelnemingen` is het rendement met hun
    resultaat erbij; het staat er alleen als vaststaat dat het bedrijfsresultaat dat mist en het bedrag bekend is."""
    weg = _zonder_deelnemingen(rij)
    tekst = weg and f"Het afgeleide bedrijfsresultaat laat {weg}. {_DEELNEMINGEN_GEVOLG}"
    uit = {**_rendementspunt(rij, tekst), "redenen": {k: t for k, t in (("deelnemingen", tekst), ("afgeleid", _vaststelling(rij))) if t}}
    bedrag = rij.get("winstposten", {}).get("deelnemingen", {}).get("bedrag")
    if weg and bedrag is not None and "waarde" in uit:
        uit["met_deelnemingen"] = str(100 * (Decimal(rij["resultaat"]) + Decimal(bedrag)) / Decimal(rij["kapitaal"]["gemiddeld"]))
    return uit


def _rendementspunt(rij, deelnemingen):
    return punt(rij["kapitaal"]["rendement"], rij,
                [("Bedrijfsresultaat", rij, ("resultaat",)), ("Gemiddeld aangewend kapitaal", rij, ("kapitaal", "gemiddeld"))],
                (deelnemingen, _vaststelling(rij)))


def toetscijfers(analyse):
    """De jaarcijfers waaraan de belegger een verwachting kan toetsen, met de waarden en voorbehouden van Verdienkracht."""
    jaren = analyse["jaren"]
    groei = omzetgroei(jaren)
    overgang = {jaar: breuk["uitleg"] for jaar, breuk in _omzetbreuken(jaren).items()}
    vorige = {na["jaar"]: voor for voor, na in zip(jaren, jaren[1:])}

    def marge(rij):
        cijfer = rij["kapitaal"]["marge"]
        return punt(cijfer, rij.get("afwijkende_perioden", {}).get("marge", rij),
                    [("Bedrijfsresultaat", rij, ("resultaat",)), ("Netto-omzet", rij, ("omzet",))], (_vaststelling(rij),))

    def omzet(rij):
        jaar, voor = str(rij["jaar"]), vorige.get(rij["jaar"])
        posten = [(f"Netto-omzet {r['jaar']}", r, ("omzet",)) for r in (rij, voor) if r]
        if not voor:
            return {**punt({"reden": f"Het boekjaar vóór {jaar} staat niet in Verdienkracht."}, omzetperiode(rij), posten, (rij.get("voorbehoud"),)), "zonder_voorganger": True}
        if jaar not in groei["jaren"]:
            return punt({"reden": groei["redenen"][jaar]}, omzetperiode(rij), posten, (rij.get("voorbehoud"),))
        lengte = groei["lengtes"].get(jaar)
        return punt({"waarde": groei["jaren"][jaar]}, omzetperiode(rij), posten, (rij.get("voorbehoud"),), (
            overgang.get(rij["jaar"]), voor.get("voorbehoud"),
            lengte and f"{voor['jaar']} telt {lengte['van']} weken, {jaar} telt er {lengte['tot']}. De groei is beperkt vergelijkbaar."))

    return {"marge": per_jaar(jaren, "Operationele marge", "bedrijfsresultaat / netto-omzet × 100%", marge),
            "rendement": per_jaar(jaren, *RENDEMENT[:2], jaarrendement),
            "omzetgroei": per_jaar(jaren, "Omzetgroei tegenover het vorige boekjaar", "(omzet / vorige omzet − 1) × 100%", omzet)}


def _vaststelling(rij):
    return f"Het bedrijfsresultaat is {VOLGENS_AIMM}." if _status(rij) == VOLGENS_AIMM else None
