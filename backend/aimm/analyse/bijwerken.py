"""De portefeuille bijwerken met de exports van DEGIRO en ING samen: of de bestanden van een broker één volledige groep zijn, en welke periode en
standdag daarbij horen. Wat de bestanden aan de boekingen toevoegen, beslist `bronimport.py` per rekening."""

from collections import Counter, defaultdict
from datetime import date

from .bronimport import OVERZICHT, boekingsdagen, dekking, standdag, standvragen
from .notatie import opsomming

# Per broker de twee exports met boekingen. Een portefeuilleoverzicht mag erbij en controleert alleen de eindstand.
VERPLICHT = {"DEGIRO": ("transacties", "rekening"), "ING": ("beleggingen", "geld")}


def _periode(dagen, vandaag):
    """Het voorstel voor de exportperiode. De boekingen bewijzen haar grenzen niet; het blijft een aanname tot de belegger haar bevestigt."""
    van, tot = (dagen[0], min(dagen[-1], vandaag)) if dagen else (vandaag, vandaag)
    if van.year != tot.year:
        return van, tot
    return van.replace(month=1, day=1), min(tot.replace(month=12, day=31), vandaag)


def verwachte_bestanden(broker, bestanden):
    """Per soort export van een broker of zij er is, ook als er nog niets is gekozen: `niet_gekozen`, `ontbreekt`, `optioneel`, `ontvangen` of `dubbel`."""
    aantal = Counter(b["overzicht"] for b in bestanden)
    def status(soort):
        if aantal[soort]:
            return "dubbel" if aantal[soort] > 1 else "ontvangen"
        return "optioneel" if soort not in VERPLICHT[broker] else "ontbreekt" if bestanden else "niet_gekozen"
    return [{"soort": soort, "status": status(soort)} for soort in (*VERPLICHT[broker], "portefeuille")]


def importgroep(broker, bestanden, rekeningen, rekening, periode, opgegeven, vandaag):
    """De bestanden van één broker, in vaste volgorde en klaar voor `importvoorstel`, met wat eerst te herstellen is.

    `bestanden`: gelezen overzichten met hun `naam`. `rekeningen`: de nummers van de bestaande rekeningen bij deze broker. `rekening`, `periode` (van, tot) en `opgegeven` (de standdag):
    de keuzes van de belegger, of None. Een ontbrekende keuze krijgt een voorstel, behalve een rekening als er meer zijn."""
    per = defaultdict(list)
    for b in bestanden:
        per[b["overzicht"]].append(b)
    rekening = rekening if rekening in rekeningen else rekeningen[0] if len(rekeningen) == 1 else None
    vragen = []
    if not rekeningen:
        vragen.append(f"Je hebt nog geen rekening bij {broker}. Gebruik voor de eerste import CSV importeren.")
    elif rekening is None:
        vragen.append(f"Kies je rekening bij {broker}.")
    for soort, status in (v.values() for v in verwachte_bestanden(broker, bestanden)):
        if status == "dubbel":
            vragen.append(f"{OVERZICHT[soort]} van {broker} staat er {len(per[soort])} keer: {opsomming(b['naam'] for b in per[soort])}. Houd er één over.")
        elif status == "ontbreekt":
            vragen.append(f"{OVERZICHT[soort]} van {broker} ontbreekt nog.")
    exports = [b for soort in VERPLICHT[broker] for b in per[soort]]
    voorstel = _periode(sorted(date.fromisoformat(dag) for b in exports for dag in boekingsdagen(b)), vandaag)
    van, tot = (zelf or voor for zelf, voor in zip(periode, voorstel))
    exports = [{**b, "van": van, "tot": tot} for b in exports]
    controles = [{**b, "opgegeven": opgegeven or tot, "doel": "controle"} for b in per["portefeuille"]]
    vragen += dekking(exports, [], vandaag)[0]
    if len(controles) == 1:
        vragen += standvragen(controles, None, vandaag)
    stand = standdag(controles[0]) if controles else None
    return {"bestanden": [*exports, *controles], "rekening": rekening, "van": van, "tot": tot, "aanname": None in periode,
            "stand": stand and {**stand, "aanname": not stand["in_bestand"] and opgegeven is None}, "vragen": vragen}


def bijgewerkt(voorstellen):
    """De voorstellen van meer rekeningen na elkaar. Raken zij hetzelfde aandeel, dan noemt elk de gezamenlijke stand van vóór het eerste en na het laatste."""
    was, wordt = {}, {}
    for p in (p for v in voorstellen for p in v["posities"]):
        was.setdefault(p["isin"], p["samen"]["was"])
        wordt[p["isin"]] = p["samen"]["wordt"]
    return [{**v, "posities": [{**p, "samen": {"was": was[p["isin"]], "wordt": wordt[p["isin"]]}} for p in v["posities"]]} for v in voorstellen]
