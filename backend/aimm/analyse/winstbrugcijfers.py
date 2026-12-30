"""De cijfers en zinnen van Van bedrijfsresultaat naar groepswinst in de vorm van `cijfer`. De bedragen volgen uit `winstbrug.py`; hier staat
hoe zij heten, wat een open bedrag begrenst en wat de stroom van een jaar betekent."""

from decimal import Decimal

from .cijfer import cijfer
from .notatie import getal, jarenreeks, klein, opsomming

# Per post de plaats van haar herkomst in de jaarrij.
_HERKOMST = {"resultaat": ["resultaat"], "deelnemingen": ["winstposten", "deelnemingen"], "overig": ["winstbrug", "overig"],
             "belasting": ["winstbelasting", "bedrag"], "rente": ["winstposten", "rente"], "groepswinst": ["kas", "groepswinst"]}
_NAMEN = {"deelnemingen": "Deelnemingen", "overig": "Overig", "belasting": "Winstbelasting"}
_RENTE, _FINANCIERING = "Rentelasten", "Financieringslasten"
_VOORTGEZET = "Voortgezette activiteiten"


def _rentenaam(punt):
    return _FINANCIERING if punt.get("soort") == "financieringslasten" else _RENTE


def _rentenamen(jaren):
    """Het ene verslag meldt brutorente, het andere alleen de totale financieringslasten. Een open jaar heet als het eerste bekende jaar erna,
    en anders als het laatste ervoor."""
    bekend = {rij["jaar"]: _rentenaam(rij["winstbrug"]["rente"]) for rij in jaren if "bedrag" in rij["winstbrug"]["rente"]}
    uit = {}
    for jaar in (rij["jaar"] for rij in jaren):
        later, eerder = [j for j in bekend if j >= jaar], [j for j in bekend if j < jaar]
        uit[jaar] = bekend[min(later)] if later else bekend[max(eerder)] if eerder else _RENTE
    return uit


def _cijfers(rij, namen):
    brug, periode = rij["winstbrug"], {"jaar": rij["jaar"]}
    resultaat, winst = namen["resultaat"], namen["groepswinst"]

    def post(veld):
        p = brug[veld]
        bij = "Rentelasten of financieringslasten" if veld == "rente" else namen[veld]
        bate = veld == "belasting" and "bedrag" in p and Decimal(p["bedrag"]) > 0
        return cijfer(begrip=namen[veld], voluit=None if veld in ("resultaat", "groepswinst") else f"{bij}, bijdrage aan de {klein(winst)}",
                      periode={**periode, **{naam: p[plek] for naam, plek in (("start", "start"), ("eind", "datum")) if p.get(plek)}},
                      basis=klein(p["basis"]) if p.get("basis") else None, waarde=p.get("bedrag"), eenheid=p.get("valuta"),
                      grens="minstens" if p.get("minstens") else None, reden=p.get("reden"), status=p.get("status"), opbouw=p.get("opbouw"),
                      kort=["belastingbate"] if bate else None, betekenis=p.get("uitleg"), herkomst={"pad": _HERKOMST[veld]})

    per_100 = brug["per_100"]
    verlies = "verlies" in per_100
    return {**{veld: post(veld) for veld in _HERKOMST},
            "per_100": cijfer(begrip=f"{winst} per 100 {klein(resultaat)}", periode=periode, waarde=per_100.get("waarde"), status=per_100.get("status"),
                              **({"woorden": "verlies", "kort": ["geen getal per 100"], "reden": "een verlies geeft geen getal per 100"} if verlies
                                 else {"reden": per_100.get("reden")}), herkomst=None if verlies else {"pad": ["winstbrug", "per_100"]})}


def _zinnen(rij, namen):
    """`kern`: de vaststelling met wat eronder hoort. `uitleg`: hoe de bedragen zijn samengesteld en welke post niet apart staat."""
    brug, jaar = rij["winstbrug"], rij["jaar"]
    resultaat, winst, per_100 = klein(namen["resultaat"]), klein(namen["groepswinst"]), brug["per_100"]
    if "bedrag" not in brug["overig"]:
        return {"kern": [f"{jaar} is open.", per_100.get("reden", "")], "uitleg": []}
    uitleg = []
    if "verlies" in per_100:
        kern = [f"Verlies in {jaar}.", f"Het {resultaat} of de {winst} is niet positief. Daarom is er geen stroom en geen getal per 100."]
    else:
        munt = brug["resultaat"].get("valuta")
        kern = [f"Tegenover elke 100 {munt} {resultaat} stond in {jaar} {getal(per_100['waarde'], 0)} {munt} {winst}."]
        if opbouw := brug["resultaat"].get("opbouw"):
            uitleg.append(f"Het {resultaat} en het getal per 100 zijn {opbouw}.")
        rente = f", {klein(namen['rente'])} {brug['rente']['opbouw']}" if brug["rente"].get("opbouw") else ""
        uitleg.append(f"{namen['overig']} is de {brug['overig']['opbouw']}{rente}.")
    for veld, naam in (("deelnemingen", namen["deelnemingen"]), ("rente", _rentenaam(brug["rente"]))):
        if reden := brug[veld].get("reden"):
            uitleg.append(f"{naam} staan niet apart: {reden}.")
        elif tekst := brug[veld].get("uitleg"):
            uitleg.append(f"{naam}: {tekst}")
    return {"kern": kern, "uitleg": uitleg}


def _winstbasis(jaren, namen):
    """Waarover belasting en groepswinst gaan; een verschil daartussen zit in Overig. None zonder bevestigd jaar."""
    bevestigd = [rij for rij in jaren if "bedrag" in rij["winstbrug"]["overig"]]
    if not bevestigd:
        return None
    winst = klein(namen["groepswinst"])
    bases = {rij["jaar"]: basis for rij in bevestigd if (basis := rij["winstbrug"]["groepswinst"].get("basis"))}
    voortgezet = [jaar for jaar, basis in bases.items() if basis == _VOORTGEZET]
    zinnen = [f"De {klein(namen['belasting'])} betreft de {klein(_VOORTGEZET)}."]
    if voortgezet:
        zinnen.append(f"In {jarenreeks(voortgezet)} betreft ook de {winst} alleen die activiteiten.")
    if len(voortgezet) < len(bases):
        zinnen.append(f"{f'In de andere jaren betreft de {winst}' if voortgezet else f'De {winst} betreft'} de hele groep; "
                      f"een resultaat uit beëindigde activiteiten zit dan in {namen['overig']}.")
    return " ".join(zinnen)


def _vergelijking(verschillen, namen):
    """Waarin de jaren verder verschillen: de lengte van het boekjaar en hoe het bedrijfsresultaat is vastgesteld."""
    uit = []
    if weken := verschillen.get("weken"):
        delen = [f"{jarenreeks(jaren)} {'tellen' if len(jaren) > 1 else 'telt'} {aantal} weken" for aantal, jaren in weken.items()]
        uit.append(f"Beperkt vergelijkbaar: {opsomming(delen)}; de bedragen zijn niet omgerekend.")
    if vaststelling := verschillen.get("vaststelling"):
        delen = [f"{hoe} in {jarenreeks(jaren)}" for hoe, jaren in vaststelling.items()]
        uit.append(f"Beperkt vergelijkbaar: het {klein(namen['resultaat'])} is {opsomming(delen)}. Andere baten en lasten kunnen meetellen.")
    return uit


def met_winstbrugcijfers(analyse):
    """Zet per boekjaar de cijfers en zinnen klaar, en per periode wat haar jaren begrenst."""
    if not (brug := analyse.get("winstbrug")):
        return analyse
    jaren = analyse["jaren"]
    namen = {**_NAMEN, "resultaat": analyse["kapitaal"]["teller"], "groepswinst": {r[0]: r[1] for r in analyse["winstkwaliteit"]["regels"]}["groepswinst"]}
    rentenamen = _rentenamen(jaren)
    for rij in jaren:
        van_jaar = {**namen, "rente": rentenamen[rij["jaar"]]}
        rij["winstbrug"] |= {"cijfers": _cijfers(rij, van_jaar), "zinnen": _zinnen(rij, van_jaar)}
    for aantal, verschillen in brug["perioden"].items():
        basis = _winstbasis(jaren[-int(aantal):], namen)
        verschillen["zinnen"] = {**({"basis": basis} if basis else {}), "vergelijking": _vergelijking(verschillen, namen)}
    return analyse
