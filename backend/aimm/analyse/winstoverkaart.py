"""De kaart Winst over voor de groei in de vorm van `cijfer.py`: per boekjaar wat overbleef, per rendementseis en kasbedrag wat de groei vraagt
met elk oordeel, het verschil en de telling, en de zinnen eronder.

Beslist niets bij: de bedragen, grenzen en oordelen komen uit `winstover.py`, de vereiste groei met haar voorbehoud uit `groeikaart.py` en
dividend en inkoop uit `uitkeringskaart.py`.
"""

from decimal import Decimal

from .cijfer import cijfer
from .groeikaart import rentestatus
from .herkomst import formule, saldo
from .notatie import getal, groot, jarenreeks, klein, miljoen, opsomming, per_tekst, zonder_punt
from .uitkeringskaart import deelredenen
from .vaststelling import BEREKEND, GESCHAT
from .vereistegroei import VOORBEELD
from .winstover import GENOEG, OPEN, TE_WEINIG
from .zonderkas import eindkapitaal

WINST = "Winst voor aandeelhouders van de moedermaatschappij"
_OVER, _GEMIDDELD, _VRAAGT, _KAPITAAL = "Bleef over", "Bleef over, gemiddeld per jaar", "De groei vraagt per jaar", "Kapitaal zonder kas"
_SOORTEN = ("dividend", "inkoop")
_KORT = {GENOEG: "ja", TE_WEINIG: "nee", OPEN: "open"}
_VERSCHIL = {GENOEG: "over", TE_WEINIG: "te kort"}


def winstoverkaart(uitkomst, boekjaren, rijen, kapitaal, uitkering, groei, beurs_geschat):
    """`jaren`: de bedragen per boekjaar. `scenarios`: elke eis op elk kasbedrag, of één open scenario als geen enkele groei is te berekenen.
    `standaard`: welk scenario de kaart eerst toont. `legenda`: wat de staven betekenen. `zinnen`: wat bij elk scenario geldt."""
    valuta = uitkomst["valuta"]
    omzet = [_per_omzet(rij) for rij in rijen]
    jaren = [{"jaar": j["jaar"], "moederwinst": _winst(j, boekjaren.get(str(j["jaar"]), {})), **{s: u[s] for s in _SOORTEN},
              "over": _over(j, valuta), "per_omzet": c} for j, u, c in zip(uitkomst["jaren"], uitkering["jaren"], omzet)]
    g = uitkomst["gemiddeld"]
    return {"jaren": jaren, "standaard": {"eis": VOORBEELD, "kas": "jaar"},
            "gemiddeld": cijfer(begrip=_GEMIDDELD, periode={"jaren": g["jaren"]}, reden=g.get("reden"), **_bedrag(g.get("over"), valuta)),
            "kapitaal": _eindkapitaal(kapitaal), "scenarios": [_scenario(s, uitkomst, beurs_geschat, kapitaal, groei) for s in uitkomst["scenarios"]],
            "legenda": _legenda([*(j["over"] for j in uitkomst["jaren"] if "over" in j and "andere_valuta" not in j), *([g["over"]] if "over" in g else [])]),
            "zinnen": _zinnen(uitkomst, boekjaren, rijen, uitkering["jaren"], omzet, groei)}


def _bedrag(paar, valuta):
    """Een bedrag met zijn grenzen: een waarde, een grens of de laagste en hoogste waarde."""
    if paar is None:
        return {"eenheid": valuta}
    laagst, hoogst = paar
    vast = {"waarde": str(hoogst if laagst is None else laagst)} if laagst is None or hoogst is None or laagst == hoogst else {"bereik": [str(laagst), str(hoogst)]}
    return {**vast, "eenheid": valuta, "status": BEREKEND, "grens": "hoogstens" if laagst is None else "minstens" if hoogst is None else None}


def _legenda(getekend):
    """Wat de getoonde staven betekenen; `soort` kiest het teken ervoor. Een tekort telt alleen als ook de bovengrens onder nul ligt."""
    return [*([{"soort": "tekort", "tekst": "Meer uitgekeerd dan de winst"}] if any(hoogst is not None and hoogst < 0 for _, hoogst in getekend) else []),
            *([{"soort": "grens", "tekst": "Alleen grenzen bekend"}] if any(laagst != hoogst for laagst, hoogst in getekend) else [])]


# ---------------------------------------------------------------- de bedragen per boekjaar


def _winst(j, bron):
    winst = bron.get("moederwinst", {})
    return cijfer(begrip=WINST, periode={"jaar": j["jaar"], **{k: bron[k] for k in ("start", "eind") if k in bron}}, waarde=winst.get("waarde"), eenheid=bron.get("valuta"),
                  status=winst.get("status"), reden=winst.get("reden") or (None if "waarde" in winst else j["reden"]), herkomst={"feiten": winst["feiten"]} if winst.get("feiten") else None)


def _over(j, valuta):
    return cijfer(begrip=_OVER, periode={"jaar": j["jaar"]}, reden=j.get("reden"), **_bedrag(j.get("over"), j.get("valuta", valuta)),
                  vergelijking=[f"Niet op de schaal van de grafiek: {klein(j['andere_valuta'])}"] if "andere_valuta" in j else None,
                  herkomst=saldo("winst − dividend − inkoop", ("winst", ["moederwinst"], 1), *((s, [s], -1) for s in _SOORTEN)))


def _per_omzet(rij):
    """Het kapitaal zonder kas aan het einde van het jaar per 100 omzet, alleen als beide op dezelfde basis staan."""
    kapitaal, omzet = eindkapitaal(rij), rij.get("omzet")
    reden = (kapitaal.get("reden") or ("De netto-omzet ontbreekt." if omzet is None else "De netto-omzet is niet positief." if Decimal(omzet) <= 0 else None)
             or ("De netto-omzet en de balans hebben een andere periode of andere activiteiten." if "omloopbasis" in rij or kapitaal["valuta"] != rij["valuta"] else None))
    return cijfer(begrip=f"{_KAPITAAL} per 100 omzet", periode={"jaar": rij["jaar"]}, reden=reden, **({} if reden else {
        "waarde": str(100 * Decimal(kapitaal["waarde"]) / Decimal(omzet)), "grens": kapitaal.get("grens"), "status": BEREKEND}))


def _eindkapitaal(k):
    return cijfer(begrip=_KAPITAAL, periode={}, peildatum=k.get("datum"), reden=k.get("reden") or k.get("grens_reden"), waarde=k.get("waarde"), eenheid=k.get("valuta"), grens=k.get("grens"),
                  status=BEREKEND if "waarde" in k else None,
                  herkomst={"stappen": [f"Aangewend kapitaal {miljoen(k['eind'])} − kas en kortlopende beleggingen {miljoen(k['kas'])} miljoen {k['valuta']}."]} if "waarde" in k else None)


# ---------------------------------------------------------------- één rendementseis op één kasbedrag


def _scenario(s, uitkomst, beurs_geschat, kapitaal, groeikaart):
    """`naam`: de eis en het kasbedrag. `zinnen`: de aanname en elk voorbehoud dat alleen voor deze keuze geldt."""
    groei, regel, valuta = s["groei"], s["regel"], uitkomst["valuta"]
    redenen = [r for r in (f"de beurswaarde is geschat, want {beurs_geschat}" if beurs_geschat else None, "de kas is geschat" if groei.get("geschat") else None) if r]
    eis = {"eis": groei.get("eis"), "basis": regel.get("naam")}
    vast = {"geschat": GESCHAT if redenen and "bedrag" in s else None, **eis}
    uit = {**{k: v for k, v in {"eis": groei.get("eis"), "kas": regel.get("sleutel"), "kasnaam": regel.get("naam")}.items() if v is not None},
           "naam": f"{groei['eis']}% rendement {regel['naam']}" if "eis" in groei else regel.get("naam", ""), "groei": groei,
           "vraagt": cijfer(begrip=_VRAAGT, periode={}, reden=s.get("reden"), **_bedrag(s.get("bedrag"), valuta), **vast, per="jaar",
                            herkomst=formule("max(0, vereiste groei) × kapitaal zonder kas aan het einde van het laatste boekjaar",
                                             ("vereiste groei", ["groei"]), ("kapitaal zonder kas", ["kapitaal"])))}
    if "reden" in s:
        return {**uit, "zinnen": _voorbehoud(groei, groeikaart)}
    verschil, oordelen, jaren = s["verschil"], s["oordelen"], {j["jaar"]: j for j in uitkomst["jaren"]}
    per_jaar = {jaar: {"reden": _jaarreden(jaren[jaar], s["bedrag"], valuta)} if o == OPEN else {"woorden": o} for jaar, o in oordelen.items()}
    gemiddeld = uitkomst["gemiddeld"]
    waarom = verschil.get("reden") or (_open_reden(gemiddeld["over"], s["bedrag"]) if verschil["oordeel"] == OPEN else None)
    delen = verschil.get("delen")
    return {**uit,
            "oordelen": [cijfer(begrip="Oordeel", periode={"jaar": jaar}, **deel, kort=[_KORT[oordelen[jaar]]], **(vast if "over" in jaren[jaar] and "andere_valuta" not in jaren[jaar] else eis)) for jaar, deel in per_jaar.items()],
            "oordeel": cijfer(begrip="Oordeel over het gemiddelde", periode={"jaren": gemiddeld["jaren"]}, woorden=None if verschil["oordeel"] == OPEN else verschil["oordeel"],
                              reden=waarom, kort=[_KORT[verschil["oordeel"]]], **vast),
            "verschil": cijfer(begrip="Verschil", periode={"jaren": gemiddeld["jaren"]}, reden=groot(zonder_punt(waarom)) + "." if waarom else None, per="jaar", **vast,
                               **({"waarde": str(abs(verschil["saldo"])), "eenheid": valuta, "status": BEREKEND, "betekenis": _VERSCHIL[verschil["oordeel"]],
                                   "grens": "minstens" if verschil["grens"] else None} if delen else {})),
            **({"optelling": {"totaal": str(verschil["saldo"]), "delen": [str(d) for d in delen]}} if delen else {}),
            "telling": _telling(oordelen, vast),
            "zinnen": [{"kop": "Aanname", "tekst": "Het kapitaal groeit even hard als de koers vraagt. Het oordeel en het verschil gelden alleen voor het gekozen rendement en kasbedrag."},
                       *([{"kop": "Schatting (≈)", "tekst": f"{groot(opsomming(redenen))}. Het bedrag dat de groei vraagt, het verschil en elk oordeel rusten daarop."}] if redenen else []),
                       *_ondergrens(groei, kapitaal, s["bedrag"]), *_voorbehoud(groei, groeikaart),
                       *({"kop": f"Open in {jaren}", "tekst": f"{groot(zonder_punt(reden))}."} for jaren, reden in per_tekst((j, d["reden"]) for j, d in per_jaar.items() if "reden" in d))]}


def _jaarreden(j, bedrag, valuta):
    if "andere_valuta" in j:
        return f"wat overbleef staat in {j['valuta']} en wat de groei vraagt in {valuta}; AIMM rekent niet om"
    return _open_reden(j["over"], bedrag) if "over" in j else "wat overbleef is niet bekend"


def _open_reden(over, bedrag):
    """Welke grens het oordeel nog kan omkeren."""
    minst, _ = over
    if bedrag[1] is None and minst is not None and minst >= bedrag[0]:
        return "de groei vraagt minstens dit bedrag en kan meer vragen dan er overbleef"
    return "binnen de grenzen van wat overbleef kan het genoeg of te weinig zijn"


def _telling(oordelen, vast):
    per = {o: [jaar for jaar, oordeel in oordelen.items() if oordeel == o] for o in _KORT}
    open_ = f", {len(per[OPEN])} open" if per[OPEN] else ""
    return cijfer(begrip="Oordeel per boekjaar", periode={"jaren": list(oordelen)}, woorden=f"genoeg in {len(per[GENOEG])} van {len(oordelen)} jaren{open_}",
                  betekenis="; ".join(f"{o} in {jarenreeks(jaren)}" for o, jaren in per.items() if jaren), **vast)


def _ondergrens(groei, kapitaal, bedrag):
    if bedrag[1] is not None:
        return []
    delen = [*(["De vereiste groei is een ondergrens, want van de kas waarop zij rust staat alleen een bovengrens vast."] if groei.get("grens") == "minstens" else []),
             *([f"Het kapitaal zonder kas is een ondergrens. {kapitaal['grens_reden']}"] if "grens" in kapitaal else [])]
    return [{"kop": "Minstens", "tekst": " ".join(delen)}]


def _voorbehoud(groei, groeikaart):
    status, zinnen = rentestatus(groeikaart, groei), groei.get("voorbehoud")
    return [*([{"kop": "Voorbehoud bij de vereiste groei", "tekst": f"{groot('; '.join(zinnen))}."}] if zinnen else []),
            *([status] if status else [])]


# ---------------------------------------------------------------- wat bij elk scenario geldt


def _zinnen(uitkomst, boekjaren, rijen, uitkeringen, omzet, groei):
    buiten = uitkomst["gemiddeld"]["uitgesloten"]
    valuta = uitkomst["valuta"]
    schulden = {}
    for u in uitkomst["jaren"]:
        if "aanname" in u:
            schulden.setdefault(u["valuta"], []).append(f"{miljoen(u['aanname'])} ({u['jaar']})")
    # Een verhouding heeft geen valuta; de kop noemt er alleen een als elk jaar die heeft.
    een_valuta = f"{valuta} " if {r["valuta"] for r, c in zip(rijen, omzet) if "waarde" in c} == {valuta} else ""
    redenen = per_tekst((u["jaar"], zin) for u in uitkeringen for zin in dict.fromkeys((*deelredenen(u), *(z for s in _SOORTEN for z in u[s].get("voorbehoud") or ()))) if zin)
    return [
        {"kop": f"{_KAPITAAL} per 100 {een_valuta}omzet", "tekst": f"{', '.join(map(_omzetdeel, omzet))}. Hoeveel extra kapitaal groei werkelijk vraagt, meten de jaarcijfers niet."},
        *({"kop": jaren, "tekst": f"Kapitaal per 100 omzet open: {klein(zonder_punt(reden))}."} for jaren, reden in per_tekst((c["periode"]["jaar"], c["reden"]) for c in omzet if "waarde" not in c)),
        {"kop": "Tekort", "tekst": "Een tekort kan uit kas of met leningen zijn betaald."},
        *([{"kop": "Dividendschuld", "tekst": "AIMM neemt aan dat de dividendschuld aan het begin van het jaar geheel van de eigen aandeelhouders was: "
            f"{'; '.join(f"{', '.join(w)} miljoen {v}" for v, w in schulden.items())}. Klopt dat niet, dan bleef hoogstens zoveel meer over."}] if schulden else []),
        *({"kop": jaren, "tekst": f"{groot(zonder_punt(tekst))}."} for jaren, tekst in redenen),
        *({"kop": f"{jaren} buiten het gemiddelde", "tekst": reden} for jaren, reden in per_tekst(buiten.items())),
        *([{"kop": "Hele groep", "tekst": "Het kapitaal is dat van de hele groep. Winst en dividend van minderheidsaandeelhouders tellen niet mee."}]
          if any(_wijkt_af(boekjaren.get(str(r["jaar"]), {}).get("moederwinst", {}), r) for r in rijen) else []),
        *groei["toelichting"], *([{"kop": "Eerdere koersdag", "tekst": groei["terugval"]}] if groei.get("terugval") else [])]


def _omzetdeel(c):
    if "waarde" not in c:
        return f"{c['periode']['jaar']}: open"
    return f"{c['periode']['jaar']}: {c['grens'] + ' ' if 'grens' in c else ''}{getal(c['waarde'], 0 if abs(Decimal(c['waarde'])) >= 10 else 1)}"


def _wijkt_af(winst, rij):
    groep = rij.get("kas", {}).get("bedragen", {}).get("groepswinst")
    return "waarde" in winst and groep is not None and Decimal(winst["waarde"]) != Decimal(groep)
