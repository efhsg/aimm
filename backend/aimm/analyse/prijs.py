"""Prijs: het koersverloop, hoeveel keer de jaarwinst per aandeel de belegger betaalt, ook aan het eind van eerdere
boekjaren, de beurswaarde en het kasrendement.

De koers hoort bij de notering, de winst per aandeel bij de onderneming en de soort aandelen. Beide uitkomsten
hebben hun eigen voorwaarden: blijft de ene open, dan blijft de andere staan. Wat vaststaat, blijft altijd zichtbaar.
Ontbreekt alleen de wisselkoers van de laatste koersdag, dan geldt koers / winst van de laatste dag die wel te rekenen is.
Rekent met onafgeronde bedragen.
"""

from calendar import monthrange
from datetime import date
from decimal import Decimal
from statistics import median

from ..boekjaren import PRIJSJAREN
from .kasstroom import gemiddelde
from .kerncijfers import MAANDEN

# Zoveel mag het aantal bij EODHD van zijn kwartaalcijfer afwijken. De tien reguliere Europese ondernemingen uit
# de bronproef blijven binnen 3,5%; een deel van het totaal, zoals bij Nike (19%), valt erbuiten.
MARGE = Decimal("0.05")
PRIJSVERSIE = 6
# Vanaf zoveel jaren zeggen het laagste, middelste en hoogste getal iets.
MINIMUM = 3
# Zo oud, in maanden, is de winst van het jaar ervoor aan het eind van een boekjaar: de oudste winst in de historie.
OUDSTE = 12
PERIODEN = (10, 5, 3, 1)
_ONGEDEKT = {"bank": "een bank", "verzekeraar": "een verzekeraar"}


def verouderd(uitkomst, reeks, gegevens, analyseversie):
    """Of de opgeslagen uitkomst niet op deze analyse, jaarcijfers en gegevens rust."""
    return not uitkomst or uitkomst["basis"] != _herkomst(reeks, gegevens, analyseversie)


def _herkomst(reeks, gegevens, analyseversie):
    """De versies en ophaaltijden waarop een uitkomst rust, zoals Opslag ze als JSON teruggeeft."""
    return {"prijsversie": PRIJSVERSIE, "analyseversie": analyseversie, "publicatiekeuze": reeks and reeks.get("publicatiekeuze"),
            "jaarcijfers": reeks and reeks.get("opgehaald_op"), "notering": gegevens["notering"],
            "gegevens": {naam: (gegevens.get(naam) or {}).get("opgehaald_op")
                         for naam in ("koers", "wisselkoers", "splitsingen", "eenheid", "begin")}}


def prijs(reeks: dict | None, gegevens: dict, verdienkracht: dict, analyseversie: int) -> dict:
    """De uitkomst voor één notering uit de opgeslagen jaarcijfers en de genormaliseerde gegevens bij de notering.
    `verdienkracht` is de analyse van dezelfde jaarcijfers; daaruit komt de kas."""
    return {**_uitkomst(reeks, gegevens, verdienkracht), "basis": _herkomst(reeks, gegevens, analyseversie)}


def _uitkomst(reeks, gegevens, verdienkracht):
    model = reeks and reeks["model"]
    gegevens = dict(gegevens)
    verloop = _verloop(gegevens.pop("reeks"))
    if model in _ONGEDEKT:
        return {"model": model, **{k: gegevens[k] for k in ("notering", "koers", "begin")}, "verloop": verloop,
                "reden": "Koers / winst en beurswaarde zijn er alleen voor reguliere ondernemingen. "
                                         f"Dit is {_ONGEDEKT[model]}."}
    koers, eenheid = gegevens["koers"], gegevens["eenheid"]
    aandeel = (reeks or {}).get("per_aandeel") or {}
    zonder = {"reden": (reeks and reeks.get("reden")) or "Er zijn nog geen jaarcijfers met winst per aandeel."}
    winst = _winst(aandeel.get("winst") or zonder, eenheid)
    aantal = _aantal(aandeel.get("aantal"), koers, eenheid) or zonder
    koers_winst = _koers_winst(koers, eenheid, winst, gegevens, verloop["punten"])
    beurswaarde = _beurswaarde(koers, eenheid, aantal, gegevens["splitsingen"])
    kas = _kasrendement(verdienkracht, beurswaarde, koers, eenheid, aantal, winst, gegevens, verloop["punten"])
    historie = _historie(gegevens.pop("historie"), koers, eenheid, gegevens["splitsingen"])
    if wissel := gegevens["wisselkoers"]:
        gegevens["wisselkoers"] = {k: v for k, v in wissel.items() if k != "eerder"}
    return {"model": model, "reden": None, **gegevens, "verloop": verloop, "winst": winst, "koers_winst": koers_winst,
            "aantal": aantal, "beurswaarde": beurswaarde, "historie": historie, "kasrendement": kas}


def _verloop(reeks):
    """De vergelijkbare koersen met per periode begin, einde en de verandering zonder dividend."""
    punten = reeks["punten"]
    if not punten:
        return {**reeks, "perioden": {}}
    laatste = date.fromisoformat(punten[-1][0])
    vensters = {"alles": punten}
    for jaren in PERIODEN:
        # 29 februari bestaat niet elk jaar; dan geldt 28 februari.
        dag = min(laatste.day, 28) if laatste.month == 2 else laatste.day
        vanaf = laatste.replace(year=laatste.year - jaren, day=dag).isoformat()
        vensters[str(jaren)] = [p for p in punten if p[0] >= vanaf]
    perioden = {}
    for naam, venster in vensters.items():
        begin, eind = venster[0], venster[-1]
        perioden[naam] = {"begin": begin, "eind": eind, "punten": len(venster), "verandering":
                          str((Decimal(eind[1]) / Decimal(begin[1]) - 1) * 100) if len(venster) > 1 else None,
                          # Loopt de reeks niet tot vóór het venster, dan is zij korter dan de gekozen periode.
                          "korter": naam != "alles" and len(venster) == len(punten)}
    return {**reeks, "perioden": perioden}


def _dag(iso):
    dag = date.fromisoformat(iso)
    return f"{dag.day} {MAANDEN[dag.month - 1]} {dag.year}"


def _kaal(getal):
    return f"{Decimal(getal).normalize():f}"


def _basis(splitsingen, vanaf, bekend, wat, koersdatum, *, na=False):
    """(controleperiode, reden): of de koers en het gegeven op dezelfde aandelenbasis staan.

    `vanaf` is de vroegste dag van de basis van het gegeven, `bekend` de dag waarop het uiterlijk vastlag. De periode
    loopt tot en met de laatste van die dag en de koersdatum, zodat ook een splitsing na een oudere koers telt. Met `na`
    telt een splitsing op de begindatum zelf niet mee."""
    if koersdatum < vanaf:
        return None, (f"De koers van {_dag(koersdatum)} is ouder dan {wat} van {_dag(vanaf)}. "
                      "Niet vast te stellen dat beide op dezelfde aandelenbasis staan.")
    tot = max(koersdatum, bekend)
    if "reden" in splitsingen:
        return None, f"Niet vast te stellen of het aandeel is gesplitst. {splitsingen['reden']}"
    for s in splitsingen["lijst"]:
        if (vanaf < s["datum"] if na else vanaf <= s["datum"]) and s["datum"] <= tot:
            return None, f"Het aandeel is gesplitst op {_dag(s['datum'])} ({_kaal(s['nieuw'])} voor {_kaal(s['oud'])})."
    if splitsingen["tot"] < tot:
        return None, (f"De splitsingshistorie loopt tot {_dag(splitsingen['tot'])} en reikt niet tot {_dag(tot)}. "
                      "Een latere splitsing is niet uitgesloten.")
    return {"vanaf": vanaf, "tot": tot}, None


def _winst(winst, eenheid):
    """De winst per aandeel van beide jaren voor de soort van deze notering."""
    if "jaren" not in winst:
        return winst
    soort = _soort(eenheid)
    jaren = [{"jaar": j["jaar"], **_bedrag(j["bedragen"], soort)} for j in winst["jaren"]]
    vorige = jaren[1] if len(jaren) > 1 else {"jaar": winst["boekjaar"] - 1, "waarde": None,
                                              "reden": "Deze publicatie meldt geen winst per aandeel over het vorige jaar."}
    return {**{k: v for k, v in winst.items() if k != "jaren"}, "jaar": jaren[0], "vorige": vorige}


def _soort(eenheid):
    # Een certificaat verandert niets aan wat de onderneming per gewoon aandeel verdient.
    return "preferent" if eenheid["soort"] == "preferent" else "gewoon"


def _bedrag(bedragen, soort):
    if soort in bedragen:
        return bedragen[soort]
    # Zonder uitsplitsing geldt het bedrag voor elk gewoon aandeel, niet aantoonbaar voor een preferent aandeel.
    if soort == "gewoon" and bedragen.keys() == {"alle"}:
        return bedragen["alle"]
    return {"waarde": None, "reden": "De publicatie koppelt de winst per aandeel niet aan de soort van dit aandeel."}


def _eenheid(eenheid):
    """Waarom de notering niet aantoonbaar één aandeel is, of None."""
    if eenheid["soort"] == "certificaat":
        return "Deze notering is een certificaat (ADR). Eén certificaat kan voor meer of minder dan één aandeel staan."
    if eenheid["soort"] is None:
        return f"Niet vast te stellen dat je op deze beurs één aandeel verhandelt. {eenheid['reden']}"
    return None


def _koers_winst(koers, eenheid, winst, gegevens, punten):
    bedrag = winst.get("jaar") or {}
    reden = koers.get("reden") or _eenheid(eenheid) or winst.get("reden") or bedrag.get("reden")
    if reden:
        return {"reden": reden}
    if Decimal(bedrag["waarde"]) <= 0:
        soort = "verlies" if Decimal(bedrag["waarde"]) < 0 else "geen winst"
        return {"reden": f"Over {bedrag['jaar']} is er {soort} per aandeel. Koers / winst is dan niet zinvol.",
                "niet_zinvol": True}
    wat = "de publicatie van de winst" if winst["controle_soort"] == "publicatie" else "het boekjaareinde"
    periode, reden = _basis(gegevens["splitsingen"], winst["controle_vanaf"], winst["bekend_op"], wat, koers["datum"])
    if reden:
        return {"reden": reden}
    dag = _rekendag(koers, winst["valuta"], winst["bekend_op"], gegevens["wisselkoers"], punten)
    if "reden" in dag:
        return dag
    # Pas als laatste delen, zodat een afgeronde omrekening de uitkomst niet raakt.
    factor = Decimal(dag["wisselkoers"] or 1)
    leeftijd = _maanden(winst["eind"], dag["datum"])
    return {"waarde": str(Decimal(dag["koers"]) * factor / Decimal(bedrag["waarde"])), **dag,
            "leeftijd": leeftijd, "ouder_dan_historie": leeftijd > OUDSTE,
            "winst": str(Decimal(bedrag["waarde"]) / factor), "valuta": koers["valuta"], "controle": periode}


def _maanden(eind, dag):
    """De hele maanden tussen het einde van de winstperiode en een latere dag. Vanaf 31 december is 28 februari twee maanden."""
    van, tot = date.fromisoformat(eind), date.fromisoformat(dag)
    maanden = (tot.year - van.year) * 12 + tot.month - van.month
    return maanden - (tot.day < min(van.day, monthrange(tot.year, tot.month)[1]))


def _rekendag(koers, valuta, bekend_op, stand, punten):
    """De dag waarop een bedrag in `valuta` met de koers is te vergelijken, met beide koersen van die dag, of de reden.

    Dat is de laatste koersdag. Ontbreekt alleen haar wisselkoers, dan telt de laatste eerdere dag met beide koersen waarop de
    publicatie aantoonbaar bekend was. De splitsingscontroles van de aanroeper gelden tot en met de laatste koersdag, dus
    ook voor elke dag ervoor."""
    vandaag = {"datum": koers["datum"], "koers": koers["waarde"], "wisselkoers": None}
    if valuta == koers["valuta"]:
        return vandaag
    stand = stand or {"reden": "De wisselkoers op de koersdatum ontbreekt."}
    if stand.get("naar", valuta) != valuta:
        return {"reden": f"De wisselkoers van {koers['valuta']} naar {valuta} ontbreekt."}
    if stand.get("waarde") is not None:
        return {**vandaag, "wisselkoers": stand["waarde"]}
    eerder = stand.get("eerder", {})
    paar = next(((d, w) for d, w in reversed(punten) if d in eerder and d > bekend_op), None)
    if paar is None:
        return {"reden": f"{stand['reden']} Ook een eerdere dag met beide koersen sinds de publicatie van de winst ontbreekt."}
    return {"datum": paar[0], "koers": paar[1], "wisselkoers": eerder[paar[0]], "terugval": stand["reden"]}


def _kasrendement(verdienkracht, beurswaarde, koers, eenheid, aantal, winst, gegevens, punten):
    """Kas na leases en rente van het laatste boekjaar, en gemiddeld, als percentage van dezelfde beurswaarde."""
    cijfers = verdienkracht.get("kerncijfers")
    if not cijfers:
        return {"reden": verdienkracht.get("reden") or "Er zijn nog geen jaarcijfers met kas na leases en rente."}
    kas = cijfers["perioden"][str(PRIJSJAREN)]["kas_na_leases"]
    uit = {k: kas[k] for k in ("jaar", "bedrag", "valuta", "grens", "grens_reden", "kasmaat") if k in kas}
    if "bedrag" not in kas:
        return {**uit, "reden": kas["reden"]}
    uit["gemiddeld"] = gemiddeld = gemiddelde(verdienkracht["jaren"][-PRIJSJAREN:])
    if "reden" in beurswaarde:
        return {**uit, "reden": beurswaarde["reden"]}
    dag = _rekendag(koers, kas["valuta"], winst.get("bekend_op", "9999"), gegevens["wisselkoers"], punten)
    if "reden" in dag:
        return {**uit, "reden": dag["reden"]}
    # Dezelfde controles op het aantal, nu voor de rekendag; de tegel Beurswaarde houdt de nieuwste koers.
    op_dag = _beurswaarde({**koers, "datum": dag["datum"], "waarde": dag["koers"]}, eenheid, aantal, gegevens["splitsingen"])
    if "reden" in op_dag:
        return {**uit, "reden": op_dag["reden"]}
    noemer = Decimal(op_dag["waarde"]) * Decimal(dag["wisselkoers"] or 1)
    if "bedrag" in gemiddeld:
        uit["gemiddeld"] = {**gemiddeld, "waarde": str(Decimal(gemiddeld["bedrag"]) / noemer * 100)}
    return {**uit, "waarde": str(Decimal(kas["bedrag"]) / noemer * 100), **dag,
            "beurswaarde": op_dag["waarde"], "koersvaluta": koers["valuta"]}


def _historie(jaren, koers, eenheid, splitsingen):
    """Koers / winst aan het eind van de laatste boekjaren, op de winst van het jaar zelf en in `voor` op die van het jaar
    ervoor, met per reeks het laagste, middelste en hoogste getal."""
    if reden := _eenheid(eenheid) or (None if jaren else "Er zijn nog geen jaarcijfers met winst per aandeel."):
        return {"reden": reden}
    soort, uit = _soort(eenheid), []
    basis = _bedrag(jaren[0].get("voor", {}).get("bedragen", {}), soort).get("basis")
    for j in jaren:
        rij = _boekjaar(j, soort, koers)
        # Waar de winst per aandeel op een nieuwe aandelenbasis overgaat, telt van het vorige jaar met een bekende basis.
        nu = rij.pop("basis", None)
        if nu is not None and basis is not None and nu > basis:
            rij["overgang"] = splitsingen["lijst"][basis:nu]
        basis = basis if nu is None else nu
        uit.append(rij)
    return {"jaren": uit, **_spreiding(uit), "voor": _spreiding([r["voor"] for r in uit if "voor" in r])}


def _spreiding(uitkomsten):
    waarden = [Decimal(u["waarde"]) for u in uitkomsten if "waarde" in u]
    if len(waarden) < MINIMUM:
        return {}
    return {"laagste": str(min(waarden)), "mediaan": str(median(waarden)), "hoogste": str(max(waarden))}


def _boekjaar(jaar, soort, koers):
    """Eén boekjaar met wat vaststaat: de koers met datum en de verhouding met de winst van het jaar zelf en het jaar ervoor."""
    if "eind" not in jaar:
        return jaar
    slot, voor = jaar["koers"], jaar["voor"]
    zelf, eerder = _jaarwinst(jaar, soort), _jaarwinst(voor, soort)
    rij = {"jaar": jaar["jaar"], "eind": jaar["eind"], "basis": zelf.get("basis"),
           **_verhouding(zelf, slot, jaar["eind"], koers.get("valuta")),
           "voor": {"jaar": voor["jaar"], **_verhouding(eerder, slot, jaar["eind"], koers.get("valuta"))}}
    if "datum" in slot:
        return {**rij, "koers": {**slot, "valuta": koers["valuta"]}}
    # Zonder koers vervallen beide punten om dezelfde reden, ook als het jaar ervoor een verliesjaar was.
    rij["voor"] = {"jaar": voor["jaar"], "winst": rij["voor"]["winst"], "reden": _zonder_koers(slot["grens"], jaar["eind"])}
    return rij


def _jaarwinst(jaar, soort):
    return {"waarde": None, "reden": jaar["reden"]} if "reden" in jaar else _bedrag(jaar["bedragen"], soort)


def _verhouding(winst, slot, eind, valuta):
    """De winst per aandeel en, als koers en winst op dezelfde basis staan, de verhouding; anders de reden."""
    uit = {"winst": {k: winst[k] for k in ("waarde", "valuta", "voortgezet", "verslag", "feit", "reden") if k in winst}}
    if winst["waarde"] is None:
        return {**uit, "reden": winst["reden"]}
    if Decimal(winst["waarde"]) <= 0:
        soort = "Verlies" if Decimal(winst["waarde"]) < 0 else "Geen winst"
        return {**uit, "reden": f"{soort} per aandeel. Koers / winst is dan niet zinvol.", "niet_zinvol": True}
    if "grens" in slot:
        return {**uit, "reden": _zonder_koers(slot["grens"], eind)}
    if "onzeker" in winst:
        return {**uit, "reden": _andere_basis(winst["onzeker"])}
    uit["splitsingen"] = winst["splitsingen"]
    wissel = None
    if winst["valuta"] != valuta:
        wissel = winst.get("wisselkoers")
        if wissel is None:
            return {**uit, "reden": f"De wisselkoers van {valuta} naar {winst['valuta']} op {_dag(slot['datum'])} ontbreekt."}
        uit["wisselkoers"] = {"van": valuta, "naar": winst["valuta"], "waarde": wissel}
    return {**uit, "waarde": str(Decimal(winst["koers"]) * Decimal(wissel or 1) / Decimal(winst["waarde"]))}


def _zonder_koers(grens, eind):
    if grens["soort"] == "ontbreekt":
        return f"Er is geen slotkoers van de laatste handelsdag tot en met {_dag(eind)}."
    vanaf = _dag(grens["vanaf"])
    return {
        "beurs": f"De huidige notering begon op {vanaf}, na het einde van dit boekjaar.",
        "wisseling": f"De huidige notering is pas vanaf {vanaf} bevestigd, na het einde van dit boekjaar.",
        "verslag": f"De aandelen zijn door andere vervangen. Koersen tellen pas vanaf {vanaf}, na het einde van dit boekjaar.",
        "vervangen": "Op deze beurs is eerder een andere ISIN verhandeld en de dag van de wisseling is niet bekend.",
        "onderbreking": f"Vóór {vanaf} zit een onderbreking of een sprong in de koers die geen splitsing verklaart.",
    }[grens["soort"]]


def _andere_basis(onzeker):
    if onzeker["soort"] == "splitsingshistorie":
        return ("Niet vast te stellen of koers en winst op dezelfde aandelenbasis staan. De splitsingshistorie "
                + (f"loopt maar tot {_dag(onzeker['tot'])}." if onzeker["tot"] else "ontbreekt."))
    if onzeker["soort"] == "vervanging":
        wat = (f"Volgens het jaarverslag zijn de aandelen op {_dag(onzeker['gemeld'])} vervangen" if "gemeld" in onzeker
               else f"De koersen tellen vanaf {_dag(onzeker['vanaf'])}")
        return (f"Niet vast te stellen of koers en winst op dezelfde aandelenbasis staan. {wat}, na het boekjaar van deze "
                "winst, en het volgende jaarverslag bevestigt het bedrag niet.")
    splitsing = f"de splitsing van {_dag(onzeker['datum'])} ({_kaal(onzeker['nieuw'])} voor {_kaal(onzeker['oud'])})"
    if onzeker["soort"] == "winst":
        return f"Niet vast te stellen of de winst per aandeel {splitsing} al bevat."
    return (f"De geleverde koers bevat {splitsing} al, de winst per aandeel niet." if onzeker["verwerkt"]
            else f"Niet vast te stellen of de geleverde koers {splitsing} al bevat.")


def _aantal(aantal, koers, eenheid):
    """Het aantal dat bij de koersdatum hoort, met zijn peil- of controledatum of de reden waarom het niet telt."""
    if not aantal:
        return None
    if aantal["bron"] == "SEC":
        passend = [o for o in aantal["opgaven"] if o["peildatum"] <= koers.get("datum", "9999")]
        rest = {k: v for k, v in aantal.items() if k != "opgaven"}
        if not passend:
            return {**rest, "waarde": None, "reden": "Het SEC-voorblad meldt geen totaal aantal aandelen tot en met de koersdatum."}
        return {**rest, **max(passend, key=lambda o: o["peildatum"])}
    controle, reden = aantal["controle"], None
    if aantal["waarde"] is None:
        reden = "EODHD noemt geen aantal uitstaande aandelen."
    elif aantal["isin"] != eenheid["isin"]:
        reden = "Het aantal bij EODHD hoort bij een ander effect van deze onderneming."
    elif controle is None:
        reden = "EODHD noemt geen gedateerd kwartaalcijfer om het aantal te controleren."
    else:
        verschil = abs(Decimal(aantal["waarde"]) - Decimal(controle["waarde"])) / Decimal(controle["waarde"])
        aantal = {**aantal, "verschil": str(verschil * 100)}
        if verschil > MARGE:
            reden = "Het aantal bij EODHD wijkt te sterk af van het kwartaalcijfer. Het kan een deel van het totaal zijn."
    return {**aantal, "reden": reden} if reden else aantal


def _beurswaarde(koers, eenheid, aantal, splitsingen):
    soorten = aantal.get("enige_soort")
    reden = koers.get("reden") or _eenheid(eenheid)
    if not reden and soorten and soorten["stand"] != "bewezen":
        begin = "Er is meer dan één soort aandelen." if soorten["stand"] == "meer" else "Niet bewezen dat er één soort aandelen uitstaat."
        reden = f"{begin} {soorten['reden']}"
    if not reden and eenheid["soort"] != "gewoon":
        reden = "Het aantal aandelen betreft gewone aandelen, niet de soort van deze notering."
    if reden := reden or aantal.get("reden"):
        return {"reden": reden}
    vanaf, bekend, wat = ((aantal["peildatum"], aantal["feit"]["publicatie"], "de peildatum van het aantal")
                          if aantal["bron"] == "SEC" else
                          (aantal["controle"]["datum"], aantal["opgehaald_op"][:10], "de controledatum van het aantal"))
    periode, reden = _basis(splitsingen, vanaf, bekend, wat, koers["datum"], na=True)
    if reden:
        return {"reden": reden}
    return {"waarde": str(Decimal(koers["waarde"]) * Decimal(aantal["waarde"])), "valuta": koers["valuta"],
            "controle": periode}
