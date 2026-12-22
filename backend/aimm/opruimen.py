"""Welke leveringen blijven en welke verdwijnen: onderdeel van de applicatie, los van de webserver.

Een levering blijft zolang één reden uit `beoordeel` geldt. Alleen de app op main ruimt op: na elke geslaagde
verversing die ene onderneming, en bij de overgang naar één broncache alles (scripts/overgang.py).
"""

from dataclasses import dataclass, field

from . import normalisatie
from .brondata import IDENTIFICATIE
from .opslag import bewijs, kenmerk


@dataclass
class Oordeel:
    """Per levering de reden waarom zij blijft, blijft als bewijs of verdwijnt; `gemist` noemt ontbrekende bestanden."""
    blijft: dict = field(default_factory=dict)
    als_bewijs: list = field(default_factory=list)
    weg: list = field(default_factory=list)
    gemist: dict = field(default_factory=dict)
    bestanden: dict = field(default_factory=dict)
    gestopt: str | None = None


def _bevestigt(cache, item):
    """De sleutels die de eigen identificatie van deze levering bevestigt. Onleesbaar bewijs is een fout."""
    return normalisatie.bevestigt(cache.levering(bewijs(item)))


def beoordeel(opslag, cache, sleutel=None, geregistreerd=()):
    """Weeg elke levering in de database, of alleen die van `sleutel`, aan de bewaarregels.

    `geregistreerd` noemt ondernemingen die nog in het register komen. Een levering waarvan niets meer afhangt,
    verdwijnt. De jaarcijfers die de belegger ziet, wijzigen nooit: zou de keuze van Normalisatie zonder de oude
    leveringen anders uitvallen, dan blijft alles van die onderneming staan.
    """
    rijen = opslag.overzicht()
    per_id = {r["id"]: r for r in rijen}
    register = {*geregistreerd, *cache.geregistreerd()}
    items = {r["id"]: opslag.item(r["id"]) for r in rijen}
    lijsten = {kenmerk(v.item) for v in cache.lijsten()}
    per_onderneming, blijft = {}, {}
    for r in rijen:
        per_onderneming.setdefault(r["huidig"], []).append(r)
        if r["registratie"]:
            blijft[r["id"]] = "registratie van een aandeel in de lijst"
        elif kenmerk(items[r["id"]]) in lijsten:
            blijft[r["id"]] = "staat in een vaste lijst"

    for onderneming, groep in per_onderneming.items():
        actueel = next((r for r in groep if r["actueel"]), None)
        volledig = sorted((r for r in groep if r["volledig"]), key=lambda r: (r["opgehaald_op"], r["id"]))
        if not (groep[0]["in_lijst"] or onderneming in register):
            continue
        if not actueel:
            blijft.update({r["id"]: "nog geen gekozen levering" for r in volledig})
            continue
        blijft[actueel["id"]] = "gekozen levering"
        if not actueel["jaarcijfers"] and (met := [r for r in volledig if r["jaarcijfers"]]):
            blijft.setdefault(met[-1]["id"], "laatste levering met jaarcijfers")
        if volledig[-1]["opgehaald_op"] > actueel["opgehaald_op"]:
            blijft.setdefault(volledig[-1]["id"], "nieuwer en nog onbruikbaar")
        reeksen = opslag.reeksen(onderneming)
        if normalisatie.gegevensbasis({i: r for i, r in reeksen.items() if i in blijft}) != actueel["id"]:
            for r in volledig:
                blijft.setdefault(r["id"], "de keuze zou zonder haar wijzigen")

    te_gaan = list(blijft)
    while te_gaan:
        bevestiging = per_id[te_gaan.pop()]["bevestiging"]
        if bevestiging is not None and bevestiging not in blijft:
            blijft[bevestiging] = "bewijst de identificatie van een levering die blijft"
            te_gaan.append(bevestiging)

    # Eén bewijs per koppeling van een LEI en een CIK volstaat; de vaste lijsten verdwijnen nooit.
    bewezen = {(v.item["onderneming"], s) for v in cache.lijsten() if v.item["onderneming"].startswith("LEI:")
               for s in _bevestigt(cache, v.item)}
    oordeel = Oordeel(blijft)
    for r in sorted(rijen, key=lambda r: (r["id"] not in blijft, -r["id"])):
        if sleutel and r["huidig"] != sleutel:
            continue
        paren = set()
        if r["onderneming"].startswith("LEI:"):
            bevestigt = r["bevestigt"] if r["bevestigt"] is not None else _bevestigt(opslag.cache, items[r["id"]])
            paren = {(r["onderneming"], s) for s in bevestigt} - bewezen
            bewezen |= paren
        if r["id"] not in blijft:
            (oordeel.als_bewijs if paren else oordeel.weg).append(r["id"])
    if sleutel:
        oordeel.blijft = {i: reden for i, reden in blijft.items() if per_id[i]["huidig"] == sleutel}
    return oordeel


def ruim_op(db, opslag, sleutel=None, *, uitvoeren=True):
    """Verwijder wat `beoordeel` niet laat blijven: eerst de vermeldingen, dan de bestanden.

    Bewaart op dit moment een omgeving, of mist een gekozen levering een bestand, dan verdwijnt er niets. Bij
    `sleutel` telt elk ontbrekend bestand van die onderneming: haar leveringen zijn dan nog niet overgenomen.
    """
    cache = opslag.cache
    with cache.opruimen() as vrij:
        if not vrij:
            return Oordeel(gestopt="Een andere omgeving bewaart op dit moment een levering.")
        opslag.vergrendel_alles()
        rijen = opslag.overzicht()
        oordeel = beoordeel(opslag, cache, sleutel)
        nodig = {*oordeel.blijft, *oordeel.als_bewijs} | {
            r["id"] for r in rijen if r["actueel"] and r["in_lijst"] or sleutel and r["huidig"] == sleutel}
        items = {r["id"]: opslag.item(r["id"]) for r in rijen}
        gemist = {i: bronnen for i in sorted(nodig) if (bronnen := [
            b for b in opslag.ontbrekend(i) if i not in oordeel.als_bewijs or b in IDENTIFICATIE])}
        if gemist:
            return Oordeel(gemist=gemist, gestopt="Bestanden van bewaarde leveringen ontbreken in de broncache.")
        oude = {i: items[i] for i in oordeel.weg + oordeel.als_bewijs}
        vervallen = ({kenmerk(item) for item in oude.values()} - {kenmerk(items[i]) for i in items.keys() - oude.keys()}
                     - {kenmerk(bewijs(oude[i])) for i in oordeel.als_bewijs})
        if not uitvoeren:
            blijvend = {b["sha256"] for i, item in items.items() if i not in oordeel.weg
                        for b in (bewijs(item) if i in oordeel.als_bewijs else item)["bestanden"]}
            oordeel.bestanden = cache.ongebruikt(blijvend | opslag.oude_bestanden(), vervallen)
            return oordeel
        geregistreerd = {kenmerk(v.item) for v in cache.register()}
        for i in oordeel.als_bewijs:
            if kenmerk(oude[i]) in geregistreerd:
                cache.registreer(bewijs(oude[i]), opslag.voorgangers(oude[i]["onderneming"]))
        opslag.beperk_tot_bewijs(oordeel.als_bewijs)
        opslag.verwijder(oordeel.weg)
        db.commit()
        cache.verwijder_vermeldingen(vervallen)
        oordeel.bestanden = cache.verwijder_bestanden(opslag.bronbestanden())
        return oordeel
