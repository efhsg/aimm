"""De cijfers, oordelen en zinnen van Weerbaarheid in de vorm van `cijfer`. Zij volgen uit `weerbaarheid.py`, die elke conclusie trekt; hier
staat hoe zij heten, wat een bedrag een grens maakt en welke rol elke bronpost heeft."""

from decimal import Decimal

from .cijfer import cijfer
from .notatie import getal, jarenreeks, klein, miljoen, per_tekst, zonder_punt
from .vaststelling import BEREKEND

_VERVALT = "wat binnen een jaar vervalt"
_NAMEN = {"rente": "Rente", "dekking": "Resultaat gedeeld door rente", "kas": "Kas", "kort": "Vervalt binnen een jaar",
          "totaal": "Financiële verplichtingen, ook later", "kasdekking": f"Kas gedeeld door {_VERVALT}"}
_MERK = {"vast": "krapste jaar", "ondergrens": "laagste ondergrens", "bovengrens": "laagste bovengrens", "schatting": "laagste schatting", "verlies": "verliesjaar"}
_GESCHAT = "geschat"
# Waarom de rente een grens of benadering is, en daarmee de dekking.
_GRENSREDEN = {
    "financieringslasten": "het verslag meldt alleen de totale financieringslasten",
    "betaald": "op betaalde rente, want het verslag meldt geen brutorente",
    "onbewezen": "naast de rente staat in het verslag een eigen last van het bedrijf die ook rente kan zijn",
    "onderdeel": "de schuld is per bedrijfsonderdeel gemeld. Een deel van de rente kan daardoor al in de bedrijfslasten zitten",
}
_NIETS = "er vervalt niets binnen een jaar"
_NA_RENTE = "na rente in de bedrijfslasten"
_SOORT = {"betaald": "betaalde rente", "financieringslasten": "totale financieringslasten"}
_BEWERKING = {
    "teken": "het verslag meldt deze last als negatief bedrag; AIMM rekent met hetzelfde bedrag zonder minteken",
    "erbij": ("het verslag meldt deze balanspost als negatief bedrag en trekt haar af; aftrekken van een negatief bedrag verhoogt de verplichtingen, "
              "dus AIMM telt het bedrag op"),
    "eraf": "het verslag telt deze balanspost als negatief bedrag mee; dat verlaagt de verplichtingen, dus AIMM trekt het bedrag af",
    "verschil": "zoveel wijkt het gemelde totaal hieronder af van de som van zijn onderdelen; het verslag bewijst niet welk van beide klopt",
    "som": "het verslag meldt alleen de delen hieronder",
    "rest": "wat van de post overblijft na aftrek van de afzonderlijk gemelde delen",
    "onderdelen": "het verslag meldt dit bedrag alleen per bedrijfsonderdeel; AIMM telt de onderdelen op",
}
# Waarom een post met handels- en overige schulden geheel of voor een deel in de bovengrens telt.
_TELLING = {
    "tot_rentelast": "Van {posten} telt {samen}hoogstens {telt} mee in de bovengrens. De grens is de rentelast van dit boekjaar, {grens}{rentelast}.",
    "binnen_rentelast": "De hele post telt mee in de bovengrens, want zij is niet hoger dan {last} van dit boekjaar.",
    "zonder_rentelast": "De hele post telt mee in de bovengrens, want voor dit boekjaar is geen volledige rentelast of bovengrens daarvan bekend.",
    "met_lening": "De hele post telt mee in de bovengrens, want volgens het verslag zit er een lening of lease in zonder afzonderlijk bedrag.",
}
_AANNAME = ("AIMM neemt aan dat handels- en overige schulden in de bovengrens tot {last} van het boekjaar meetellen. "
            "Leveranciersfinanciering daarin telt niet als lening.")
_KASMAXIMUM = "Het verslag meldt alleen de kas samen met geblokkeerde kas. De kas is dus hoogstens dit bedrag. Daaruit volgt nooit een overschot."
_ROLLEN = {
    "rente": (("posten", None), ("onbewezen", "Kan rente zijn, telt niet mee")),
    "kas": (("posten", None), ("bevat", "Zit al in dit bedrag"), ("niet_geteld", "Kan ook iets anders bevatten, telt niet mee")),
    "verplichting": (("zeker", "Zeker financiering"), ("mogelijk", "Kan financiering bevatten, telt alleen in hoogstens"), ("niet_geteld", "Telt niet mee"),
                     ("aftrek", "Gaat van een post af. Minstens rekent alsof alles van de zekere financiering in die post afgaat"),
                     ("verschil", "Verschil tussen het gemelde totaal en zijn onderdelen, maakt de grenzen ruimer")),
}
_MAANDEN = ("januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december")


def _dag(datum):
    jaar, maand, dag = datum.split("-")
    return f"{int(dag)} {_MAANDEN[int(maand) - 1]} {jaar}"


def _gemeld(waarde, valuta):
    return f"{getal(Decimal(waarde) / 10**6, 3)} miljoen {valuta}"


# ---------------------------------------------------------------- de bronposten met hun rol


def _aangehaald(namen):
    return " en ".join(f"“{naam}”" for naam in namen)


def _last(rente):
    """De rentelast als grens, met de kwalificatie die de rente zelf ook heeft."""
    return "het maximum van de rentelast" if _rentegrens(rente) else "de rentelast"


def _tellingzin(post, deel, rente):
    """Welk deel van een post met handels- en overige schulden in de bovengrens telt, en waarom."""
    if not (telling := post.get("telling")):
        return None
    grens, samen = deel.get("rentegrens") or {}, [p["naam"] for p in deel["mogelijk"] if p.get("telling") == telling]
    bedragen = {k: _gemeld(w, post["eenheid"]) for k, w in grens.items()}
    return _TELLING[telling].format(posten=_aangehaald(samen) if len(samen) > 1 else "deze post", samen="samen " if len(samen) > 1 else "",
                                     last=_last(rente), grens=f"{g} " if (g := _rentegrens(rente)) else "", **bedragen)


def _post(post, deel, rente):
    """Eerst wat AIMM met het bedrag deed, daarna de feiten zoals het verslag ze meldt."""
    zinnen, bewerking = [], post.get("bewerking")
    if bewerking:
        status = f"{post['status']}: " if post.get("status") else ""
        zinnen.append(f"{post['naam']} · {_gemeld(post['waarde'], post['eenheid'])} · {status}{_BEWERKING[bewerking]}.")
    in_post, in_mogelijk = post.get("in_post"), post.get("in_mogelijk")
    if in_post or in_mogelijk:
        zinnen.append(". ".join([f"Zit in de balanspost “{in_post}”" if in_post else "Kan in meer dan één balanspost zitten",
                                 *(["Zit ook in een post die alleen in hoogstens telt en verhoogt die grens dus niet"] if in_mogelijk else [])]) + ".")
    if ankers := post.get("ankers"):
        bevat = f" en noemt {_aangehaald(post['bevat'])} als onderdeel" if post.get("bevat") else ""
        zinnen.append(f"Dit is een eigen begrip van het bedrijf. Het verslag koppelt het aan {_aangehaald(ankers)}{bevat}. "
                      "Dat bewijst niet dat het hele bedrag financiering is.")
    if telling := _tellingzin(post, deel, rente):
        zinnen.append(telling)
    return {"zinnen": zinnen, "feiten": [{**feit, **({"rol": rol} if (rol := _rol(feit)) else {})} for feit in post["feiten"]]}


def _rol(feit):
    delen = [f"Onderdeel {feit['onderdeel']}"] if feit.get("onderdeel") else []
    if feit["teken"] < 0:
        delen.append("Negatief gemeld en afgetrokken: verhoogt de verplichtingen" if Decimal(feit["waarde"]) < 0 else "Afgetrokken")
    return " · ".join(delen)


def _herkomst(deel, soort, regels, rente=None):
    groepen = [{**({"kop": kop} if kop else {}), "posten": [_post(p, deel, rente) for p in deel[veld]]} for veld, kop in _ROLLEN[soort] if deel.get(veld)]
    return {"regels": [r for r in regels if r], "groepen": groepen} if groepen or soort == "verplichting" else None


# ---------------------------------------------------------------- de cijfers van een boekjaar


def _keer(waarde, decimalen):
    """Hoeveel keer iets gedekt is. Rond 1 komen er decimalen bij tot de afgeronde waarde aan de goede kant van 1 staat."""
    waarde = Decimal(waarde)
    aantal = 0 if waarde >= 100 else 1 if waarde >= 10 else decimalen
    while aantal < 6 and waarde != 1 and getal(waarde, aantal) == "1":
        aantal += 1
    return getal(waarde, aantal, aantal)


def _dekkingtekst(dekking):
    teken = "≈ " if dekking.get("grens") == "ongeveer" else ""
    return f"{teken}{_grens(dekking)}{_keer(dekking['waarde'], 1)} keer"


def _grens(dekking):
    return f"{dekking['grens']} " if dekking.get("grens") in ("minstens", "hoogstens") else ""


def _kasgrenzen(dekking):
    laag, hoog = (deel and _keer(deel, 2) for deel in (dekking["laag"], dekking["hoog"]))
    if laag and dekking["laag"] == dekking["hoog"]:
        return f"{laag} keer"
    return f"{laag} tot {hoog} keer" if laag and hoog else f"minstens {laag} keer" if laag else f"hoogstens {hoog} keer"


def _rentegrens(rente):
    return "minstens" if rente.get("onbewezen") else "hoogstens" if rente.get("soort") == "financieringslasten" else None


def _tussen(laag, hoog):
    """Een bedrag tussen twee grenzen: één waarde, een grens, of een bereik dat altijd beide grenzen noemt."""
    if laag is not None and laag == hoog:
        return {"waarde": laag}
    if laag and hoog:
        return {"bereik": [laag, hoog]}
    return {"waarde": laag, "grens": "minstens"} if laag else {"waarde": hoog, "grens": "hoogstens"} if hoog else {"reden": "geen bruikbare grens"}


def _grensreden(jaar):
    rente = jaar["rente"]
    if not jaar["dekking"].get("grens"):
        return None
    return _GRENSREDEN["onbewezen" if rente.get("onbewezen") else rente["soort"] if rente["soort"] in _SOORT else "onderdeel"]


def _periode(jaar):
    return {"jaar": jaar["jaar"], **({"eind": jaar["eind"]} if "eind" in jaar else {})}


def _balans(jaar):
    """Uit welk verslag de standen van dit boekjaar komen."""
    vergelijkend = (f", als vergelijkend cijfer per {_dag(jaar['eind'])}. Een ander verslag kan voor deze datum een ander bedrag melden"
                    if jaar.get("vergelijkend") else "")
    return f"Volgens {jaar.get('verslag')}{vergelijkend}."


def _kascijfer(jaar):
    kas = jaar["kas"]
    return cijfer(begrip=_NAMEN["kas"], periode=_periode(jaar), waarde=kas.get("waarde"), eenheid=jaar.get("valuta"), grens=kas.get("grens"),
                  status=None if "reden" in kas else kas.get("status"), reden=kas.get("reden"),
                  herkomst=_herkomst(kas, "kas", [_balans(jaar), _KASMAXIMUM if kas.get("grens") else None]))


def _cijfers(jaar, resultaatnaam):
    periode, valuta, balans = _periode(jaar), jaar.get("valuta"), _balans(jaar)
    resultaat, rente, dekking, kasdekking = (jaar[k] for k in ("resultaat", "rente", "dekking", "kasdekking"))

    def maak(veld, deel, **bij):
        open_ = "reden" in deel
        return cijfer(begrip=_NAMEN.get(veld, resultaatnaam), periode=periode, **{"status": None if open_ else deel.get("status"), "reden": deel.get("reden"),
                      "geschat": _GESCHAT if deel.get("geschat") else None, **bij})

    def verplichting(veld):
        deel = jaar[veld]
        if "reden" in deel:
            return maak(veld, deel)
        verkoop = (f"Verplichtingen bij activa die voor verkoop worden aangehouden tellen niet mee: {_gemeld(jaar['verkoopgroep'], valuta)}."
                   if veld == "totaal" and jaar.get("verkoopgroep") else None)
        return maak(veld, deel, **{"eenheid": valuta, **_tussen(deel["laag"], deel["hoog"])},
                    herkomst=_herkomst(deel, "verplichting", [balans, deel.get("uitleg"), deel.get("aanname"), verkoop], rente))

    # Alleen een tekort dat vaststaat heet zo: bij totale financieringslasten kan de rente zelf lager zijn dan het resultaat.
    tekort = "verlies" in dekking or "waarde" in dekking and rente["soort"] != "financieringslasten" and Decimal(resultaat["waarde"]) < Decimal(rente["waarde"])
    kasoordeel = kasdekking.get("oordeel")
    return {
        "resultaat": maak("resultaat", resultaat, waarde=resultaat.get("waarde"), eenheid=valuta, opbouw=(resultaat.get("herkomst") or {}).get("opbouw"),
                          herkomst=resultaat.get("herkomst")),
        "rente": maak("rente", rente, waarde=rente.get("waarde"), eenheid=valuta, basis=_SOORT.get(rente.get("soort")), grens=_rentegrens(rente),
                      herkomst=_herkomst(rente, "rente", [f"Volgens {rente.get('verslag')}.", rente.get("uitleg")])),
        "dekking": maak("dekking", dekking, waarde=dekking.get("waarde"), eenheid="keer", woorden="verlies" if "verlies" in dekking else None,
                        basis=_NA_RENTE if "verlies" in dekking and jaar.get("per_onderdeel") else None,
                        grens=_grens(dekking).strip() or None, toets={"woorden": "tekort"} if tekort else None,
                        reden=dekking.get("reden") or _grensreden(jaar)),
        "kas": _kascijfer(jaar),
        "kort": verplichting("kort"),
        "kasdekking": maak("kasdekking", kasdekking, eenheid="keer", **{"woorden": _NIETS, "toets": {"woorden": "niets vervalt"}} if kasoordeel == "niets"
                           else {**_tussen(kasdekking["laag"], kasdekking["hoog"]), "toets": {"woorden": kasoordeel}} if kasoordeel else {}),
        "totaal": verplichting("totaal"),
    }


# ---------------------------------------------------------------- de zinnen over de hele reeks


def _open(jaren):
    return f"{jarenreeks(jaren)} {'zijn' if len(jaren) > 1 else 'is'} open"


def _rentezin(w):
    """Het krapste jaar en nu, met de jaren die in de vergelijking ontbreken."""
    jaren, krapste, nu = w["jaren"], w["krapste"], w["jaren"][-1]
    bekend = [j for j in w["zonder"]["dekking"] if j != nu["jaar"]]
    mits = f"Van de bekende jaren ({_open(bekend)})" if bekend else ""
    heeft = "waarde" in nu["dekking"]
    heden = f"nu is het resultaat {_dekkingtekst(nu['dekking'])} de rente" if heeft else "hoeveel keer het resultaat de rente nu dekt, is open"
    if not krapste:
        return f"{heden[0].upper()}{heden[1:]}{'; een ander bekend jaar is er niet' if heeft else ''}."
    if krapste["soort"] == "verlies":
        eerder = [j for j in krapste["jaren"] if j != nu["jaar"]]
        deel = f" {_NA_RENTE}" if any(j["jaar"] in krapste["jaren"] and j.get("per_onderdeel") for j in jaren) else ""
        begin = f"{mits} was er" if mits else "Er was"
        if "verlies" in nu["dekking"]:
            return f"{begin} in {jarenreeks(krapste['jaren'])} verlies{deel}."
        return f"{begin} in {jarenreeks(eerder)} verlies{deel}; {heden}."
    jaar, vast, merk = krapste["jaren"][0], krapste["soort"] == "vast", _MERK[krapste["soort"]]
    dekking = _dekkingtekst(next(j["dekking"] for j in jaren if j["jaar"] == jaar))
    if jaar == nu["jaar"]:
        return f"{f'{mits} is het resultaat' if mits else 'Het resultaat is'} nu {dekking} de rente: {'het' if vast else 'de'} {merk}."
    slot = f"nu is dat {_dekkingtekst(nu['dekking'])}" if heeft else heden
    if vast:
        return f"{f'{mits} was het resultaat' if mits else 'Het resultaat was'} in het krapste jaar, {jaar}, {dekking} de rente; {slot}."
    return f"{f'{mits} heeft {jaar} de {merk}' if mits else f'De {merk} is die van {jaar}'}: het resultaat was {dekking} de rente; {slot}."


def _kasbedrag(kas):
    return f"{_grens(kas)}{miljoen(kas['waarde'])}" if "waarde" in kas else "open"


def _kaszin(jaar):
    dekking, kas, oordeel = jaar["kasdekking"], jaar["kas"], jaar["kasdekking"].get("oordeel")
    if "reden" in dekking:
        return f"Of de kas{f' van {_kasbedrag(kas)}' if 'waarde' in kas else ''} nu volstaat voor {_VERVALT}, is open."
    if oordeel == "niets":
        return "Nu vervalt er niets binnen een jaar."
    if oordeel == "onzeker":
        return f"Of de kas nu volstaat voor {_VERVALT}, is onzeker: {_kasgrenzen(dekking)}."
    # Genoeg is precies genoeg of meer. Alleen als beide grenzen gelijk zijn, staat vast dat er niets overblijft.
    genoeg = "precies genoeg voor" if dekking["laag"] == dekking["hoog"] else "minstens genoeg voor"
    return f"De kas is nu {'kleiner dan' if oordeel == 'tekort' else genoeg if oordeel == 'genoeg' else 'groter dan'} {_VERVALT}: {_kasgrenzen(dekking)}."


def _stelverhouding(dekking):
    """De rentedekking na de daling. Zij kan open zijn terwijl die van nu bekend is: onder 1 werkt de rente in de bedrijfslasten andersom."""
    return f"{_dekkingtekst(dekking)} de rente van nu" if "waarde" in dekking else f"de dekking van de rente is dan open: {klein(zonder_punt(dekking['reden']))}"


def _stelzin(w, resultaatnaam):
    """Wat de zwaarste bekende daling nu zou doen, of waarom dat niet te berekenen is."""
    s, jaren, nu, naam = w["stel"], w["jaren"], w["jaren"][-1], klein(resultaatnaam)
    gaten = [j for j in w["zonder"]["resultaat"] if j != nu["jaar"]]
    buiten = (f" Het {naam} over {jarenreeks(gaten)} is open; dit geldt alleen voor de bekende jaren."
              if gaten and len(w["zonder"]["resultaat"]) < len(jaren) else "")
    soort = s["soort"]
    if soort == "verlies":
        zin = f"verlies, zoals in {jarenreeks(s['jaren'])}; een verlies is niet om te rekenen naar nu, dus staat er geen bedrag"
    elif soort == "daling":
        zin = (f"daalt het resultaat van {nu['jaar']} met {getal(s['percentage'], 1, 1)}%, zoals van {s['van']} naar {s['tot']}, dan blijft "
               f"{miljoen(s['resultaat']['waarde'])} over, {_stelverhouding(s['dekking'])}; dit is een rekensom en geen verwachting")
    elif soort == "geen_daling":
        zin = f"het {naam} daalde in geen van deze jaren; zij laten dus niet zien hoe het bedrijf een tegenvaller opvangt"
    elif soort == "te_kort":
        zin = f"er is maar één bekend {naam}; een daling is dan niet te zien"
    else:
        zin = f"geen berekening, want {f'{nu['jaar']} is zelf een verliesjaar' if soort == 'nu_verlies' else f'de rentedekking van {nu['jaar']} is open'}"
    pakket = f" {nu['dekking']['zonder_pakket']}." if soort == "nu_open" and "zonder_pakket" in nu["dekking"] else ""
    return f"{zin}.{pakket}{buiten}"


def _jaarzin(jaar, valuta):
    """Eén boekjaar in woorden: beide dekkingen met hun bedragen."""
    rente, dekking, kasdekking = jaar["rente"], jaar["dekking"], jaar["kasdekking"]

    def bedrag(deel):
        if "laag" not in deel:
            return miljoen(deel["waarde"]) if deel.get("waarde") is not None else "open"
        tussen = _tussen(deel["laag"], deel["hoog"])
        if "bereik" in tussen:
            return " tot ".join(miljoen(w) for w in tussen["bereik"])
        return f"{tussen['grens']} {miljoen(tussen['waarde'])}" if "grens" in tussen else miljoen(tussen["waarde"]) if "waarde" in tussen else "open"

    verhouding = (f"verlies{f' {_NA_RENTE}' if jaar.get('per_onderdeel') else ''}" if "verlies" in dekking else _dekkingtekst(dekking) if "waarde" in dekking else "open")
    kas = (_NIETS if kasdekking.get("oordeel") == "niets" else f"{_kasgrenzen(kasdekking)}, {kasdekking['oordeel']}" if "oordeel" in kasdekking else "open")
    grens = "" if "waarde" not in rente else f"{g} " if (g := _rentegrens(rente)) else "≈ " if rente.get("geschat") else ""
    return (f"{jaar['jaar']}{f' ({m})' if (m := jaar.get('merk')) and 'verlies' not in dekking else ''}: "
            f"{f'in {v}: ' if (v := jaar.get('valuta')) and v != valuta else ''}resultaat / rente {verhouding} (resultaat {bedrag(jaar['resultaat'])}, "
            f"{_SOORT['betaald'] if rente.get('soort') == 'betaald' else 'rente'} {grens}{bedrag(rente)}); kas / {_VERVALT} {kas} (kas {_kasbedrag(jaar['kas'])}, "
            f"binnen een jaar {bedrag(jaar['kort'])}, totaal ook later {bedrag(jaar['totaal'])})")


def _open_redenen(jaren):
    """Waarom een bedrag open is. Mist het hele verslag, dan volstaat één regel per jaar."""
    regels = []
    for jaar in jaren:
        per_reden = {}
        for naam, veld in (("resultaat / rente", "dekking"), ("kas", "kas"), ("binnen een jaar", "kort"), ("totaal", "totaal")):
            if reden := jaar[veld].get("reden"):
                per_reden.setdefault(reden, []).append(naam)
        regels += [(jaar["jaar"], f"{', '.join(namen)} open: {klein(zonder_punt(reden))}") for reden, namen in per_reden.items()]
    return per_tekst(regels)


def balansregels(jaren, velden):
    """Voor welke jaren de kas alleen een maximum is en de rentelast de bovengrens van deze verplichtingen bepaalt."""
    maxima = [(j["jaar"], _KASMAXIMUM) for j in jaren if j["kas"].get("grens")]
    aannames = [(j["jaar"], zin) for j in jaren if (zin := next((j[veld]["aanname"] for veld in velden if "aanname" in j[veld]), None))]
    return [f"{welke}: {zin}" for welke, zin in per_tekst(maxima + aannames)]


def _regels(w, grondslag, resultaatnaam):
    """Waarom een bedrag een grens is en hoe het is vastgesteld."""
    jaren, nu, uit = w["jaren"], w["jaren"][-1], []

    def voor(keuze, zin):
        if gekozen := [j["jaar"] for j in jaren if keuze(j)]:
            uit.append(f"{jarenreeks(gekozen)}: {zin}")

    def soort(naam):
        return lambda j: j["rente"].get("soort") == naam and "waarde" in j["dekking"]

    voor(soort("financieringslasten"), f"{_GRENSREDEN['financieringslasten']}. De rente is hoogstens zo hoog, de dekking dus minstens wat er staat.")
    voor(soort("betaald"), f"{_GRENSREDEN['betaald']}.")
    voor(lambda j: j["rente"].get("onbewezen"), f"{_GRENSREDEN['onbewezen']}. De rente is daarom minstens wat er staat, de dekking hoogstens.")
    voor(lambda j: j.get("per_onderdeel"), f"{_GRENSREDEN['onderdeel']}. Boven 1 is de dekking dus hoogstens wat er staat, onder 1 minstens. "
         "Bij een verlies staat niet vast of er vóór die rente ook verlies was.")
    if verdeeld := next((p for p in nu["kort"].get("zeker", ()) if p.get("bewerking") == "onderdelen"), None):
        delen = " en ".join(f"{miljoen(f['waarde'])} bij {f['onderdeel']}" for f in verdeeld["feiten"])
        uit.append(f"Van de {miljoen(verdeeld['waarde'])} aan kortlopende leningen in {nu['jaar']} hoort {delen}. "
                   "Tegenover de schuld van een financieringsbedrijf staan leningen aan klanten.")
    if any("reden" not in j["kort"] and (j["kort"]["laag"] is None or j["kort"]["laag"] != j["kort"]["hoog"]) for j in jaren):
        uit.append("Binnen een jaar en totaal: minstens is wat zeker aan geldgevers, verhuurders en andere financiers betaald moet worden. "
                   "Hoogstens telt ook posten mee die financiering kunnen bevatten. Handelsschulden en derivaten met een eigen post tellen niet mee.")
    uit += balansregels(jaren, ("kort", "totaal"))
    afgeleid = [(j["jaar"], j["resultaat"]["opbouw"]) for j in jaren if j["resultaat"].get("opbouw")]
    uit += [f"{resultaatnaam} over {welke}: {opbouw}." for welke, opbouw in per_tekst(afgeleid)]
    leases = [(j["jaar"], status) for j in jaren for status in [j["kort"].get("leases_in_leningen") or j["totaal"].get("leases_in_leningen")] if status]
    uit += [f"Leases over {welke}: zitten in de leningen, {status}." for welke, status in per_tekst(leases)]
    if grondslag == "US GAAP":
        uit.append("Onder US GAAP zit de rente in operationele leases in de bedrijfslasten en niet in de rente hier. Onder IFRS telt zij wel mee.")
    return uit


def _krapste(w):
    krapste = w["krapste"]
    if not krapste:
        return None
    dekking = next(j["cijfers"]["dekking"] for j in w["jaren"] if j["jaar"] == krapste["jaren"][0])
    merk = _MERK[krapste["soort"]]
    return cijfer(begrip=f"{merk[0].upper()}{merk[1:]}", voluit=f"{_NAMEN['dekking']}, {merk}", periode={"jaren": krapste["jaren"]}, betekenis=w["zinnen"]["opening"][0],
                  **{k: dekking[k] for k in ("waarde", "eenheid", "woorden", "grens", "status", "geschat", "reden") if k in dekking})


def _stel(w):
    s, zin, valuta = w["stel"], w["zinnen"]["stel"], w["jaren"][-1].get("valuta")
    hele = f"{zin[0].upper()}{zin[1:]}"
    if s["soort"] != "daling":
        return cijfer(begrip="Stel", periode={"jaar": w["jaren"][-1]["jaar"]}, reden=hele, woorden="verlies" if s["soort"] == "verlies" else None)
    return cijfer(begrip="Stel", periode={"van": {"jaar": s["van"]}, "tot": {"jaar": s["tot"]}}, waarde=s["resultaat"]["waarde"], eenheid=valuta,
                  toets={"woorden": _stelverhouding(s["dekking"])}, status=BEREKEND, geschat=_GESCHAT if s["dekking"].get("grens") == "ongeveer" else None, betekenis=hele)


def _stelcijfers(w):
    """De kolom "stel" in de vorm van een boekjaar: het resultaat en de dekking bij de rente van nu."""
    s, nu = w["stel"], w["jaren"][-1]
    if s["soort"] != "daling":
        return None
    schijn = {**nu, "resultaat": s["resultaat"], "dekking": {**s["dekking"], **({"geschat": True} if s["dekking"].get("grens") == "ongeveer" else {})}}
    return {k: c for k, c in _cijfers(schijn, "").items() if k in ("resultaat", "rente", "dekking")}


def met_weerbaarheidscijfers(analyse):
    """Zet de cijfers en zinnen klaar. De status van elk bedrag staat dan al in de uitkomst."""
    if not (w := analyse.get("weerbaarheid")):
        return analyse
    naam, krapste = analyse["kapitaal"]["teller"], w["krapste"] or {"jaren": ()}
    for jaar in w["jaren"]:
        for veld in ("kort", "totaal"):
            if "rentegrens" in jaar[veld]:
                jaar[veld]["aanname"] = _AANNAME.format(last=_last(jaar["rente"]))
        jaar["cijfers"] = _cijfers(jaar, naam)
        if jaar["jaar"] in krapste["jaren"]:
            jaar["merk"] = _MERK[krapste["soort"]]
        jaar["zin"] = _jaarzin(jaar, w["jaren"][-1].get("valuta"))
    if ervoor := w.get("ervoor"):
        ervoor["cijfers"] = {"kas": _kascijfer(ervoor)}
    w["zinnen"] = {"opening": [_rentezin(w), _kaszin(w["jaren"][-1])], "stel": _stelzin(w, naam), "open": _open_redenen(w["jaren"]),
                   "regels": _regels(w, analyse.get("grondslag"), naam)}
    w["cijfers"] = {k: c for k, c in (("krapste", _krapste(w)), ("stel", _stel(w))) if c}
    if stel := _stelcijfers(w):
        w["stel"]["cijfers"] = stel
    return analyse
