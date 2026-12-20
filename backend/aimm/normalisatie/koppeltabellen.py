"""De koppeltabellen: per verslaggevingsgrondslag de standaardbegrippen bij elk AIMM-begrip.

De tabellen in `tabellen/` zijn gegevens zonder code. Elk bestand heeft een groep per model en
een groep `gedeeld`. Een lijst staat in de volgorde waarin de modelcode de begrippen probeert;
bij een verzameling zet de modelcode de lijst om met `set`.

Elk standaardbegrip staat één keer bij een AIMM-begrip. Een groep voor een afleiding of controle
verwijst met de naam van die koppeling naar haar begrippen: eerst in de eigen modelgroep, anders
in `gedeeld`. Een standaardbegrip heeft altijd een voorvoegsel en is dus nooit zo'n naam.
In een lijst voegt een verwijzing naar een lijst of een gewogen opbouw (begrip met gewicht) al
haar begrippen in; als sleutel van een gewogen opbouw verwijst ze naar één begrip.
"""

import json
from pathlib import Path

_MAP = Path(__file__).with_name("tabellen")


def _lees(bestand):
    tabel = json.loads((_MAP / bestand).read_text(encoding="utf-8"))
    return {groep: _los_op(inhoud, (inhoud, tabel["gedeeld"])) for groep, inhoud in tabel.items()}


def _verwijzing(waarde, bereik):
    return isinstance(waarde, str) and any(waarde in groep for groep in bereik)


def _gewogen(waarde):
    return isinstance(waarde, dict) and bool(waarde) and all(isinstance(w, int) for w in waarde.values())


def _koppeling(naam, bereik, in_lijst=False):
    for groep in bereik:
        waarde = groep.get(naam)
        # Een verwijzing naar dezelfde naam leidt naar de volgende groep.
        if waarde is not None and waarde != naam:
            if isinstance(waarde, dict):
                if not (in_lijst and _gewogen(waarde)):
                    raise ValueError(f"Verwijzing naar een groep: {naam}")
                return list(_los_op(waarde, bereik[bereik.index(groep):]))
            return _los_op(waarde, bereik[bereik.index(groep):])
    raise ValueError(f"Onbekende koppeling: {naam}")


def _los_op(waarde, bereik):
    if isinstance(waarde, str):
        return _koppeling(waarde, bereik) if _verwijzing(waarde, bereik) else waarde
    if isinstance(waarde, list):
        uitkomst = []
        for deel in waarde:
            deel = _koppeling(deel, bereik, True) if _verwijzing(deel, bereik) else _los_op(deel, bereik)
            uitkomst.extend(deel if isinstance(deel, list) else [deel])
        return uitkomst
    if isinstance(waarde, dict):
        uitkomst = {}
        for sleutel, deel in waarde.items():
            if isinstance(deel, int) and _verwijzing(sleutel, bereik):
                sleutel = _koppeling(sleutel, bereik)
                if not isinstance(sleutel, str):
                    raise ValueError(f"Een gewogen opbouw verwijst naar één begrip: {sleutel}")
            uitkomst[sleutel] = _los_op(deel, bereik)
        return uitkomst
    return waarde


def _regels(bestand):
    # Per groep de plaats waar een standaardbegrip in de tabel staat: de eerste vermelding.
    tabel = json.loads((_MAP / bestand).read_text(encoding="utf-8"))
    plaatsen = {}

    def loop(groep, waarde, pad):
        if isinstance(waarde, str):
            if not _verwijzing(waarde, (tabel[groep], tabel["gedeeld"])):
                plaatsen.setdefault((groep, waarde), ".".join(pad))
        elif isinstance(waarde, list):
            for deel in waarde:
                loop(groep, deel, pad)
        elif isinstance(waarde, dict):
            for sleutel, deel in waarde.items():
                if isinstance(deel, int):
                    loop(groep, sleutel, pad)
                else:
                    loop(groep, deel, (*pad, sleutel))

    for groep, inhoud in tabel.items():
        loop(groep, inhoud, (groep,))
    return plaatsen


_IFRS = _lees("ifrs.json")
_US_GAAP = _lees("us-gaap.json")
_REGELS = {"ifrs.json": _regels("ifrs.json"), "us-gaap.json": _regels("us-gaap.json")}


def ifrs(groep):
    """De koppelingen van één groep voor IFRS (ESEF)."""
    return _IFRS[groep]


def us_gaap(groep):
    """De koppelingen van één groep voor US GAAP (SEC)."""
    return _US_GAAP[groep]


def regel(bestand, groep, begrip):
    """De tabelregel van een standaardbegrip: bestand en pad, eerst in de modelgroep, dan in `gedeeld`."""
    for deel in (groep, "gedeeld"):
        if pad := _REGELS[bestand].get((deel, begrip)):
            return {"tabel": bestand, "pad": pad}
    return None
