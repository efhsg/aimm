"""De jaarwinst per aandeel van vóór het eerste ESEF-verslag, uit het IFRS-jaarverslag van dezelfde onderneming bij de SEC.

Een SEC-jaarverslag telt als drie dingen blijken. Het meldt verwaterde winst per aandeel onder een IFRS-begrip. Zijn winst sluit aan op die
in het volgende verslag: op het eerste ESEF-verslag elk gedeeld bedrag, want een naam bewijst de onderneming niet, en daarna, onder hetzelfde
SEC-nummer, minstens één. En beide verslagen melden de winst per aandeel over een gedeeld jaar onder hetzelfde begrip, zodat `historie` de
aandelenbasis kan vergelijken. Wat zij daar verschillend melden, hoort niet bij de koppeling: dat kan juist door een omruil komen.

Sluit één versie van een jaarverslag aan, dan staan ook de andere versies vast als verslag van deze onderneming. Een correctie met een andere
winst gaat dus mee; welk bedrag telt, beslist `historie`. `sluit_aan` noemt de versie die zelf aansluit; alleen die bewijst iets bij een omruil.

`_bewijs` leest per indiening wat zij meldt, of waarom zij niets meldt. `weeg` beslist daarna over al het bewijs samen. Een indiening wijzigt
niet, dus wat in deze levering ontbreekt, kan uit een eerdere komen (`vul_aan`). Het oordeel volgt altijd opnieuw uit het ESEF-verslag van nu:
een eerder oordeel komt nooit terug.

De uitkomst staat naast de ESEF-verslagen en vervangt er geen. `bekend` noemt elk ander jaarverslag van deze onderneming bij de SEC: het
geeft geen winst, maar bewijst dat het er op die dag was. Dat vraagt alleen dat de onderneming vaststaat: door een ouder verslag dat telt, of
door een SEC-jaarverslag dat aansluit op het ESEF-verslag over hetzelfde boekjaar. `zonder`: per indiening waarom zij niet telt, ook als er geen enkele telt.
"""

from datetime import date

from . import herkomst
from .historie import Winsten
from .lezers.esef import register
from .lezers.xbrl import boekjaar
from .per_aandeel import _IFRS, _feit, _getal, _jaarlang, _jaren, _verslag
from .sec_kandidaat import IFRS_WINST, JAARVERSLAG, KOPPELING, WINST, ZOEKFOUT, bedragen, ingediend, instantie, kandidaten, zoekbronnen

JAARVERSLAGEN = "SEC-jaarverslagen"


def nieuwste(cik, bestanden, sinds=None):
    """Het laatste XBRL-jaarverslag van vóór ESEF, met zijn aanvullingen. Is geen ouder jaar nodig, dan dat over het laatste ESEF-boekjaar dat er
    is: het bewijst de onderneming, zodat haar indieningsdagen tellen."""
    if ouder := _nummers(cik, bestanden, sinds)[0]:
        return ouder
    einden = [r["period_end"] for r in register(bestanden["ESEF-register"].inhoud)]
    samen = [i for i in _jaarverslagen(cik, bestanden)[0] if i.xbrl and min(einden) <= i.periode <= max(einden)]
    return [i.nummer for i in samen if i.periode == samen[0].periode]


def oudere(cik, bestanden, sinds=None):
    """Alle eerdere XBRL-jaarverslagen, als het laatste aantoont dat deze SEC-onderneming winst per aandeel volgens IFRS meldt."""
    laatste, rest = _nummers(cik, bestanden, sinds)
    return rest if any(b in IFRS_WINST for n in laatste if instantie(n) in bestanden for b, *_ in bedragen(n, bestanden, cik)) else []


def bij_aanvang(cik, bestanden, sinds):
    """Het boekjaareinde van het laatste jaarverslag dat op de eerste koersdag `sinds` was ingediend, of None. Een ouder jaar kan de
    vergelijking met de koers niet veranderen."""
    return max((i.periode for i in _jaarverslagen(cik, bestanden)[0] if sinds and i.ingediend <= sinds), default=None)


def _nummers(cik, bestanden, sinds):
    vanaf = bij_aanvang(cik, bestanden, sinds) or ""
    eerder = [i for i in _jaarverslagen(cik, bestanden)[0] if i.xbrl and vanaf <= i.periode < _eerste(bestanden)]
    laatste = max((i.periode for i in eerder), default=None)
    return [i.nummer for i in eerder if i.periode == laatste], [i.nummer for i in eerder if i.periode != laatste]


def _eerste(bestanden):
    return min(r["period_end"] for r in register(bestanden["ESEF-register"].inhoud))


def _jaarverslagen(cik, bestanden):
    lijst, onvolledig = ingediend(cik, bestanden)
    return sorted((i for i in lijst if i.vorm in JAARVERSLAG and i.periode and i.periode < i.ingediend),
                  key=lambda i: (i.periode, i.ingediend, i.nummer), reverse=True), onvolledig


def jaarverslagen(kenmerken, verslagen, vindplaatsen, bestanden):
    """De SEC-jaarverslagen in de vorm van `per_aandeel.verslagen`, oudste eerst, met `bekend`, `zonder`, zo nodig de `reden` en het `bewijs`."""
    return weeg(_bewijs(kenmerken, verslagen, vindplaatsen, bestanden), verslagen)


def _bewijs(kenmerken, verslagen, vindplaatsen, bestanden):
    """Wat deze levering over de oudere jaren bevat, zonder oordeel. `onvolledig`: er ontbrak een bestand."""
    uit = {"eerste": _eerste(bestanden), "esef": {v["eind"]: _esefwinst(v, vindplaatsen) for v in verslagen}, "onvolledig": True, "kandidaten": []}
    try:
        if zoekbronnen(kenmerken, bestanden):
            return {**uit, "reden": "De zoekopdracht naar oudere jaarverslagen bij de SEC mislukte." if ZOEKFOUT in bestanden
                    else "Oudere jaarverslagen bij de SEC zijn voor deze levering nog niet opgezocht."}
        gelezen = [(cik, *_jaarverslagen(cik, bestanden)) for cik in kandidaten(kenmerken, bestanden)]
        uit["kandidaten"] = [{"cik": cik, "indieningen": [_indiening(cik, i, uit["eerste"], bestanden, herkomst.sec_berichten("gedeeld", cik, lijst))
                                                          for i in lijst]} for cik, lijst, _ in gelezen]
    except (AttributeError, KeyError, TypeError, ValueError):
        # Een onleesbaar SEC-bestand bewijst niets en houdt de jaarcijfers niet tegen.
        return {**uit, "kandidaten": [], "reden": "De SEC gaf een onleesbaar antwoord op de zoekopdracht naar oudere jaarverslagen."}
    uit["onvolledig"] = any(mist for *_, mist in gelezen) or any(i.get("ontbreekt") for k in uit["kandidaten"] for i in k["indieningen"])
    return uit


def _indiening(cik, i, eerste, bestanden, bron):
    """Eén indiening met de winst per aandeel (`jaren`) en de `winst` waarmee zij aansluit, of de `reden` waarom zij die niet geeft."""
    uit = {"referentie": i.nummer, "eind": i.periode, "bekend_op": i.ingediend, "xbrl": i.xbrl}
    if i.periode >= eerste and instantie(i.nummer) not in bestanden:
        return uit
    if instantie(i.nummer) not in bestanden:
        return {**uit, "ontbreekt": True, "reden": _tekst(i.periode, "staat bij de SEC, maar zijn XBRL-bestand ontbreekt in deze levering. Haal de jaarcijfers opnieuw op")
                } if i.xbrl else {**uit, "reden": "Het jaarverslag staat bij de SEC zonder XBRL."}
    try:
        feiten = bedragen(i.nummer, bestanden, cik)
    except (AttributeError, KeyError, TypeError, ValueError):
        return uit if i.periode >= eerste else {
            **uit, "ontbreekt": True, "reden": _tekst(i.periode, "staat bij de SEC, maar zijn XBRL-bestand is onleesbaar")}
    winst = _bedragen({s[:4]: w for s, w in feiten.items() if s[0] in KOPPELING and s[4] == "alle"})
    if i.periode >= eerste:
        return {**uit, "winst": winst}
    jaren = _winst(i, feiten, bron)
    if "reden" in jaren:
        ander = any(b in WINST and b not in IFRS_WINST for b, *_ in feiten)
        return {**uit, "reden": _tekst(i.periode, "staat bij de SEC, maar volgt US GAAP. ESEF volgt IFRS") if ander else jaren["reden"]}
    return {**uit, "jaren": jaren, "link": bron.feit(i.nummer, None, i.periode, None, None)[2], "winst": winst}


def gelezen(indiening):
    """Of vaststaat wat deze indiening meldt, of waarom zij niets meldt. Een ontbrekend of onleesbaar bestand zegt niets."""
    return not indiening.get("ontbreekt") and ("winst" in indiening or "reden" in indiening)


def bewezen(oordeel):
    """Of de SEC-onderneming in dit oordeel vaststaat; alleen dan noemt het haar jaarverslagen."""
    return bool(oordeel.get("verslagen") or oordeel.get("bekend"))


def vul_aan(bewijs, eerder):
    """Het bewijs met de ontbrekende indieningen uit `eerder`: (SEC-nummer, indiening) uit andere leveringen."""
    per_cik = {k["cik"]: {i["referentie"]: i for i in k["indieningen"]} for k in bewijs["kandidaten"]}
    for cik, i in eerder:
        per_cik.setdefault(cik, {})[i["referentie"]] = i
    return {**bewijs, "kandidaten": [{"cik": cik, "indieningen": sorted(per.values(), key=lambda i: (i["eind"], i["bekend_op"], i["referentie"]), reverse=True)}
                                     for cik, per in per_cik.items()]}


def weeg(bewijs, verslagen):
    """Welke indieningen uit dit bewijs tellen, naast deze ESEF-verslagen."""
    uitkomsten = [_kandidaat(k["indieningen"], bewijs, verslagen[0]) for k in bewijs["kandidaten"]]
    uit = next((u for soort in ("verslagen", "bekend") for u in uitkomsten if u[soort]), uitkomsten[0] if uitkomsten else {
        "verslagen": [], "bekend": [], "zonder": {}, "reden": bewijs.get("reden") or "Bij de SEC staat geen onderneming met deze naam."})
    return {**uit, "bewijs": bewijs}


def _kandidaat(indieningen, bewijs, eerste):
    # Van nieuw naar oud: elk verslag sluit aan op het volgende dat al telt.
    volgende, winst, streng = eerste, bewijs["esef"][eerste["eind"]], True
    uit, zonder = [], {i["referentie"]: i["reden"] for i in indieningen if "reden" in i}
    for eind in dict.fromkeys(i["eind"] for i in indieningen):
        versies = [i for i in indieningen if i["eind"] == eind and eind < bewijs["eerste"] and "jaren" in i]
        bezwaren = {i["referentie"]: _bezwaar(i, volgende, winst, streng) for i in versies}
        if None not in bezwaren.values():
            zonder |= bezwaren
            continue
        volgende, winst, streng = _verslag(eind, [
            {**i["jaren"], "referentie": i["referentie"], "soort": "SEC", "bekend_op": i["bekend_op"], "bekend_soort": "indiening", "link": i["link"],
             "sluit_aan": bezwaren[i["referentie"]] is None}
            for i in versies]), [i["winst"] for i in versies], False
        uit.append(volgende)
    reden = {} if uit else {"reden": next((zonder[i["referentie"]] for i in indieningen if i["xbrl"] and i["referentie"] in zonder),
                                          "Bij de SEC staat geen XBRL-jaarverslag van vóór het eerste ESEF-verslag.")}
    if not uit and not any(all(gelijk) for i in indieningen if "winst" in i and (gelijk := _gelijk(i, bewijs["esef"].get(i["eind"], ())))):
        return {"verslagen": [], "bekend": [], "zonder": zonder, **reden}
    telt = {v["referentie"] for verslag in uit for v in verslag["versies"]}
    return {"verslagen": uit[::-1], "zonder": zonder, **reden, "bekend": [
        {"boekjaar": _jaar(i["eind"]), "eind": i["eind"], "referentie": i["referentie"], "bekend_op": i["bekend_op"], "bekend_soort": "indiening",
         **({"reden": zonder[i["referentie"]]} if i["referentie"] in zonder else {})} for i in indieningen if i["referentie"] not in telt]}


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


def _bezwaar(indiening, volgende, winsten, streng):
    """Waarom dit SEC-jaarverslag niet aansluit op het volgende verslag, of None."""
    eind, jaren = indiening["eind"], indiening["jaren"]
    gelijk = _gelijk(indiening, winsten)
    if not (gelijk and all(gelijk) if streng else any(gelijk)):
        wat = "meldt een andere winst dan" if gelijk else "deelt geen winstbedrag met"
        return _tekst(eind, f"bij de SEC {wat} het verslag over {volgende['boekjaar']}")
    paar = Winsten([_verslag(eind, [{**jaren, "referentie": "", "bekend_op": eind, "soort": "SEC"}]), volgende], [])
    soorten = {s for j in jaren["jaren"] for s in j["bedragen"]} - {"onbekend"}
    if not all(paar.paren(0, 1, s) for s in soorten):
        return _tekst(eind, f"bij de SEC meldt over geen gedeeld jaar dezelfde soort winst per aandeel als het verslag over {volgende['boekjaar']}")
    return None


def _gelijk(indiening, winsten):
    """Per winstbedrag dat de indiening deelt met een van deze versies van een verslag, of het gelijk is."""
    hier = _winstbedragen(indiening["winst"])
    return [hier[s] is not None and hier[s] == waarde for daar in map(_winstbedragen, winsten) for s, waarde in daar.items() if s in hier]


def _esefwinst(verslag, vindplaatsen):
    """Per versie van een ESEF-verslag de winstbedragen van de groep."""
    return [_bedragen({(begrip, start, eind, munt): _getal(waarde) for (start, eind, munt, begrip), (_, waarde) in vindplaatsen[v["referentie"]].ids.items()
                       if begrip in KOPPELING and start}) for v in verslag["versies"] if v.get("referentie") in vindplaatsen]


def _bedragen(per_sleutel):
    """(begrip, start, eind, valuta, bedrag), zoals Opslag ze bewaart. Een tegenstrijdig bedrag blijft leeg."""
    return [[*s, None if w is None else str(w)] for s, w in per_sleutel.items()]


def _winstbedragen(opgeslagen):
    return {tuple(s): _getal(w) for *s, w in opgeslagen}
