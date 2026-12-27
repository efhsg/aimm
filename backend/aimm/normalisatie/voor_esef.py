"""De jaarwinst per aandeel van vóór het eerste ESEF-verslag, uit het IFRS-jaarverslag van dezelfde onderneming bij de SEC.

Een SEC-jaarverslag telt als drie dingen blijken. Het meldt verwaterde winst per aandeel onder een IFRS-begrip. Zijn winst sluit aan op die
in het volgende verslag: op het eerste ESEF-verslag elk gedeeld bedrag, want een naam bewijst de onderneming niet, en daarna, onder hetzelfde
SEC-nummer, minstens één. En beide verslagen melden de winst per aandeel over een gedeeld jaar onder hetzelfde begrip, zodat `historie` de
aandelenbasis kan vergelijken. Wat zij daar verschillend melden, hoort niet bij de koppeling: dat kan juist door een omruil komen.

De uitkomst staat naast de ESEF-verslagen en vervangt er geen. `bekend` noemt elk ander jaarverslag van deze onderneming bij de SEC: het
geeft geen winst, maar bewijst dat het er op die dag was. `onvolledig`: er ontbrak een bestand, dus eerder bewijs blijft bruikbaar.
"""

from datetime import date

from . import herkomst
from .historie import Winsten
from .lezers.esef import register
from .lezers.xbrl import boekjaar
from .per_aandeel import _IFRS, _feit, _getal, _jaarlang, _jaren, _verslag
from .sec_kandidaat import IFRS_WINST, JAARVERSLAG, KOPPELING, WINST, ZOEKFOUT, bedragen, ingediend, instantie, kandidaten, zoekbronnen

JAARVERSLAGEN = "SEC-jaarverslagen"


def nieuwste(cik, bestanden):
    """Het laatste XBRL-jaarverslag van vóór ESEF, met zijn aanvullingen."""
    return _nummers(cik, bestanden)[0]


def oudere(cik, bestanden):
    """Alle eerdere XBRL-jaarverslagen, als het laatste aantoont dat deze SEC-onderneming winst per aandeel volgens IFRS meldt."""
    laatste, rest = _nummers(cik, bestanden)
    return rest if any(b in IFRS_WINST for n in laatste if instantie(n) in bestanden for b, *_ in bedragen(n, bestanden, cik)) else []


def _nummers(cik, bestanden):
    eerder = [i for i in _jaarverslagen(cik, bestanden)[0] if i.xbrl and i.periode < _eerste(bestanden)]
    laatste = max((i.periode for i in eerder), default=None)
    return [i.nummer for i in eerder if i.periode == laatste], [i.nummer for i in eerder if i.periode != laatste]


def _eerste(bestanden):
    return min(r["period_end"] for r in register(bestanden["ESEF-register"].inhoud))


def _jaarverslagen(cik, bestanden):
    lijst, onvolledig = ingediend(cik, bestanden)
    return sorted((i for i in lijst if i.vorm in JAARVERSLAG and i.periode and i.periode < i.ingediend),
                  key=lambda i: (i.periode, i.ingediend, i.nummer), reverse=True), onvolledig


def jaarverslagen(kenmerken, verslagen, vindplaatsen, bestanden):
    """De SEC-jaarverslagen in de vorm van `per_aandeel.verslagen`, oudste eerst, met `bekend`, `onvolledig` en zo nodig de `reden` zonder."""
    try:
        if zoekbronnen(kenmerken, bestanden):
            return _open("De zoekopdracht naar oudere jaarverslagen bij de SEC mislukte." if ZOEKFOUT in bestanden
                         else "Oudere jaarverslagen bij de SEC zijn voor deze levering nog niet opgezocht.", True)
        uitkomsten = [_kandidaat(cik, verslagen, vindplaatsen, bestanden) for cik in kandidaten(kenmerken, bestanden)]
    except (AttributeError, KeyError, TypeError, ValueError):
        # Een onleesbaar SEC-bestand bewijst niets en houdt de jaarcijfers niet tegen.
        return _open("De SEC gaf een onleesbaar antwoord op de zoekopdracht naar oudere jaarverslagen.", True)
    return next((u for u in uitkomsten if u["verslagen"]), uitkomsten[0] if uitkomsten
                else _open("Bij de SEC staat geen onderneming met deze naam."))


def _open(reden, onvolledig=False):
    return {"verslagen": [], "bekend": [], "onvolledig": onvolledig, "reden": reden}


def _kandidaat(cik, verslagen, vindplaatsen, bestanden):
    lijst, onvolledig = _jaarverslagen(cik, bestanden)
    bron = herkomst.sec_berichten("gedeeld", cik, lijst)
    # Van nieuw naar oud: elk verslag sluit aan op het volgende dat al telt.
    volgende, winst, streng = verslagen[0], _esefwinst(verslagen[0], vindplaatsen), True
    uit, zonder, eerste = [], {}, _eerste(bestanden)
    for eind in dict.fromkeys(i.periode for i in lijst if i.periode < eerste):
        versies, winsten = [], []
        for i in (i for i in lijst if i.periode == eind):
            if instantie(i.nummer) not in bestanden:
                zonder[i.nummer] = {"ontbreekt": True, "reden": _tekst(eind, "staat bij de SEC, maar zijn XBRL-bestand ontbreekt in deze levering. Haal de jaarcijfers opnieuw op")
                                    } if i.xbrl else {"reden": "Het jaarverslag staat bij de SEC zonder XBRL."}
                onvolledig = onvolledig or i.xbrl
                continue
            try:
                feiten = bedragen(i.nummer, bestanden, cik)
            except (AttributeError, KeyError, TypeError, ValueError):
                # Alleen dit verslag blijft open; de andere bewijzen zichzelf.
                zonder[i.nummer], onvolledig = {"ontbreekt": True, "reden": _tekst(eind, "staat bij de SEC, maar zijn XBRL-bestand is onleesbaar")}, True
                continue
            jaren = _winst(i, feiten, bron)
            if reden := _bezwaar(eind, feiten, jaren, volgende, winst, streng):
                zonder[i.nummer] = {"reden": reden}
                continue
            winsten.append({s[:4]: w for s, w in feiten.items() if s[0] in KOPPELING and s[4] == "alle"})
            versies.append({**jaren, "referentie": i.nummer, "soort": "SEC", "bekend_op": i.ingediend, "bekend_soort": "indiening",
                            "link": bron.feit(i.nummer, None, eind, None, None)[2]})
        if versies:
            volgende, winst, streng = _verslag(eind, versies), winsten, False
            uit.append(volgende)
    if not uit:
        reden = next((zonder[i.nummer]["reden"] for i in lijst if i.xbrl and i.nummer in zonder), None)
        return _open(reden or "Bij de SEC staat geen XBRL-jaarverslag van vóór het eerste ESEF-verslag.", onvolledig)
    telt = {v["referentie"] for verslag in uit for v in verslag["versies"]}
    return {"verslagen": uit[::-1], "onvolledig": onvolledig, "bekend": [
        {"boekjaar": _jaar(i.periode), "eind": i.periode, "referentie": i.nummer, "bekend_op": i.ingediend, "bekend_soort": "indiening",
         **zonder.get(i.nummer, {})} for i in lijst if i.nummer not in telt]}


def _jaar(eind):
    return boekjaar(date.fromisoformat(eind))


def _tekst(eind, wat):
    return f"Het jaarverslag over {_jaar(eind)} {wat}."


def _winst(indiening, feiten, bron):
    nummer, dag = indiening.nummer, indiening.ingediend
    # De winst per aandeel kan ook omgerekend in een tweede valuta staan. De winst van de groep wijst die van de jaarrekening aan.
    munten = {s[3] for s in feiten if s[0] in KOPPELING and s[2] == indiening.periode and s[4] == "alle"}
    opgaven = [(b, s, e, munt, soort, waarde, _feit(bron, nummer, dag, dag, (s, e), b, waarde, munt))
               for (b, s, e, munt, soort), waarde in feiten.items() if b in IFRS_WINST and munt and _jaarlang(s, e)]
    return _jaren(([o for o in opgaven if o[3] in munten] if len(munten) == 1 else []) or opgaven, indiening.periode, _IFRS)


def _bezwaar(eind, feiten, jaren, volgende, winsten, streng):
    """Waarom dit SEC-jaarverslag niet telt, of None."""
    if "reden" in jaren:
        ander = any(b in WINST and b not in IFRS_WINST for b, *_ in feiten)
        return _tekst(eind, "staat bij de SEC, maar volgt US GAAP. ESEF volgt IFRS") if ander else jaren["reden"]
    samen = [(waarde, daar[s[:4]]) for daar in winsten for s, waarde in feiten.items() if s[4] == "alle" and s[:4] in daar]
    gelijk = [hier is not None and hier == ginds for hier, ginds in samen]
    if not (gelijk and all(gelijk) if streng else any(gelijk)):
        wat = "meldt een andere winst dan" if gelijk else "deelt geen winstbedrag met"
        return _tekst(eind, f"bij de SEC {wat} het verslag over {volgende['boekjaar']}")
    paar = Winsten([_verslag(eind, [{**jaren, "referentie": "", "bekend_op": eind, "soort": "SEC"}]), volgende], [])
    soorten = {s for j in jaren["jaren"] for s in j["bedragen"]} - {"onbekend"}
    if not all(paar.paren(0, 1, s) for s in soorten):
        return _tekst(eind, f"bij de SEC meldt over geen gedeeld jaar dezelfde soort winst per aandeel als het verslag over {volgende['boekjaar']}")
    return None


def _esefwinst(verslag, vindplaatsen):
    """Per versie van het eerste gelezen ESEF-verslag de winstbedragen van de groep."""
    return [{(begrip, start, eind, munt): _getal(waarde) for (start, eind, munt, begrip), (_, waarde) in vindplaatsen[v["referentie"]].ids.items()
             if begrip in KOPPELING and start} for v in verslag["versies"] if v.get("referentie") in vindplaatsen]
