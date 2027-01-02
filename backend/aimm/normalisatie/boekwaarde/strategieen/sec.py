"""SEC: het laatste 10-K en zijn XBRL-bijlagen. De standaardkolom voor preferente aandelen bewijst ook een aftrek."""

from decimal import Decimal

from ... import gedeeld, koppeltabellen, per_aandeel
from ...lezers.sec import indiening, regels
from ...lezers.xbrl import US_GAAP, samengesteld
from ...per_aandeel import _getal
from ..opbouw import NIET_BEWEZEN, Aftrek, Verslag, ontleed, openstaand, uitkomst

_US = {**koppeltabellen.us_gaap("gedeeld")["boekwaarde"], **{k: koppeltabellen.us_gaap("gedeeld")[k] for k in (
    "eigen_vermogen", "nettowinst")}}
# Een feit telt als kolom als het alleen naar onderdelen van het eigen vermogen is uitgesplitst.
_KOLOMMEN = (lambda leden, stroom: leden[0].standaardlid if leden and len(leden) == 1 and leden[0].as_ == _US["as"] and not stroom else None,
             lambda begrip, stroom: begrip == _US["eigen_vermogen"]["aandeelhouders"])


def dossier(feiten):
    """(nummer, ingediend, start, eind) van het nieuwste 10-K over het laatste boekjaar, bij voorkeur met een balans."""
    jaren = {}
    for _, _, r in per_aandeel._jaarfeiten(feiten):
        jaren[r["accn"]] = max(jaren.get(r["accn"], ("", "", "")), (r["end"], r["start"], r["filed"]))
    if not jaren:
        return None
    begrip = _US["eigen_vermogen"]["aandeelhouders"]
    met_balans = {(r["accn"], r["end"]) for tag, _, r in regels(feiten) if samengesteld(US_GAAP, tag) == begrip and not r.get("start")}
    laatste = max(j[0] for j in jaren.values())
    nummer = max((n for n, j in jaren.items() if j[0] == laatste), key=lambda n: ((n, laatste) in met_balans, jaren[n][2], n))
    eind, start, ingediend = jaren[nummer]
    return nummer, ingediend, start, eind


def dossiers(feiten):
    """De herzieningen, en van de jaarverslagen alleen het laatste: Prijs vraagt daaruit het voorblad en de rekenrelaties."""
    laatste = dossier(feiten)
    return sorted({*gedeeld.dossiers(feiten, False), *(laatste[:1] if laatste else ())}, reverse=True)


def sec(feiten, bestanden, cik, bron):
    """De gegevens per aandeel en de boekwaarde uit het laatste 10-K en zijn XBRL-bijlagen."""
    gevonden = dossier(feiten)
    if not gevonden:
        return {}
    aandeel = per_aandeel.sec(feiten, bron.feiten, bestanden, bron)
    aandeel = per_aandeel.met_gewogen_aantal(aandeel, per_aandeel.gewogen_sec(feiten, aandeel["winst"]["eind"], bron), feiten, bron, bestanden)
    return {"per_aandeel": aandeel, "boekwaarde": _sec(gevonden, feiten, bestanden, cik, bron,
                                                       aandeel["aantal"]["enige_soort"]["stand"] == "bewezen")}


def _sec(gevonden, feiten, bestanden, cik, bron, een_soort):
    nummer, ingediend, start, eind = gevonden
    aandeelhouders, moeder = _US["eigen_vermogen"]["aandeelhouders"], _US["nettowinst"]
    opgaven = {}
    for tag, munt, r in regels(feiten):
        if r["accn"] == nummer and r["end"] == eind and r.get("start") in (None, start):
            opgaven.setdefault((samengesteld(US_GAAP, tag), r.get("start") is not None), set()).add((munt, _getal(r.get("val"))))
    # Het voorblad en de kolommen staan in de instantie, de rekenrelaties in een eigen bestand of in het schema.
    mist = nummer + "_htm.xml" not in bestanden or not {nummer + "_cal.xml", nummer + ".xsd"} & bestanden.keys()
    ontbreekt = {"bijlagen_ontbreken": True} if mist else {}
    munten = {munt for sleutel in ((aandeelhouders, False), (moeder, True), (_US["winst_gewoon"], True))
              for munt, _ in opgaven.get(sleutel, ())}
    if len(munten) != 1:
        return {**openstaand(eind, "Het laatste 10-K meldt eigen vermogen en winst van de aandeelhouders niet in één valuta als XBRL-bedrag."), **ontbreekt}
    valuta, = munten
    kolommen = {}
    perioden, staten = indiening(bestanden, nummer, cik, kolommen, _KOLOMMEN)

    def lees(begrip, jaar=False):
        # De instantie weegt alle herhalingen met hun precisie; zonder haar telt Companyfacts als het één bedrag noemt.
        gelezen = perioden.get((start if jaar else None, eind, valuta), {}).get(begrip)
        if gelezen:
            return gelezen
        waarden = {w for munt, w in opgaven.get((begrip, jaar), ()) if munt == valuta}
        return (waarden.pop(), Decimal(0)) if len(waarden) == 1 else (None, None)

    def gemeld(begrip, jaar=False):
        return (begrip, jaar) in opgaven or begrip in perioden.get((start if jaar else None, eind, valuta), {})

    def feit(begrip, waarde, jaar=False):
        return per_aandeel._feit(bron, nummer, ingediend, ingediend, (start if jaar else None, eind), begrip, waarde, valuta)

    verslag = Verslag(eind, valuta, ingediend, gemeld, lambda b, jaar=False: lees(b, jaar)[0], lambda b: lees(b)[1] or Decimal(0),
                       [cal for _, cal in staten.values()], feit, lambda b: bron.naam(nummer, b))
    totaal = lees(aandeelhouders)[0]
    if totaal is None:
        vermogen = ("Het laatste 10-K meldt tegenstrijdige bedragen voor het eigen vermogen van de aandeelhouders." if gemeld(aandeelhouders)
                    else "Het laatste 10-K meldt het eigen vermogen van de aandeelhouders niet als XBRL-bedrag.")
    else:
        lid = _US["preferent_lid"]
        waarde = kolommen.get((eind, valuta, aandeelhouders), {}).get(lid)
        aftrek, reden = ontleed(verslag, aandeelhouders, _US, een_soort, _US["preferent"], True, [Aftrek(
            waarde, {**feit(aandeelhouders, waarde), "lid": lid}, True, f"De standaardkolom {lid} bevat preferente aandelen.",
            f"Het verslag splitst {aandeelhouders} zelf uit naar deze kolom.")] if waarde and waarde > 0 else [])
        if reden and mist:
            reden = NIET_BEWEZEN + "XBRL-bijlagen van het laatste 10-K ontbreken in deze levering."
        vermogen = totaal, feit(aandeelhouders, totaal), aftrek, reden
    return {**uitkomst(verslag, _US, moeder, vermogen), **ontbreekt}
