"""Welke leveringen blijven en welke verdwijnen: onderdeel van de applicatie, los van de webserver.

Een levering blijft zolang één reden uit `beoordeel` geldt. Alleen de app op main ruimt op: na elke geslaagde
verversing die ene onderneming.
"""

from dataclasses import dataclass, field
from datetime import datetime

from . import normalisatie
from .opslag import bewijs, kenmerk


@dataclass
class Oordeel:
    """Per levering de reden waarom zij blijft, blijft als bewijs of verdwijnt; `gemist` noemt wat ontbreekt of onleesbaar is."""
    blijft: dict = field(default_factory=dict)
    als_bewijs: list = field(default_factory=list)
    weg: list = field(default_factory=list)
    uit_register: dict = field(default_factory=dict)  # per kenmerk een levering die alleen het register kent
    gemist: dict = field(default_factory=dict)
    bestanden: list = field(default_factory=list)
    gestopt: str | None = None


def _bevestigd(cache, item, bekend=None):
    """De koppelingen (onderneming, sleutel) die de eigen identificatie van deze levering bevestigt. `bekend` noemt de
    sleutels die al vastliggen. Onleesbaar bewijs is een fout."""
    if not normalisatie.kan_bevestigen(item["onderneming"]):
        return set()
    sleutels = bekend if bekend is not None else normalisatie.bevestigt(cache.identificatie(item))
    return {(item["onderneming"], s) for s in sleutels}


def _redenen(leveringen, reeksen, keuze, wat):
    """Wat blijft rond één keuze van Normalisatie. `leveringen` noemt per kenmerk de ophaaltijd."""
    volgorde = sorted(leveringen, key=lambda k: (leveringen[k], k))
    met = [k for k in volgorde if normalisatie.heeft_jaarcijfers(reeksen[k])]
    blijft = {keuze: wat}
    if met and keuze not in met:
        blijft.setdefault(met[-1], "laatste levering met jaarcijfers")
    if leveringen[volgorde[-1]] > leveringen[keuze]:
        blijft.setdefault(volgorde[-1], "nieuwer en nog onbruikbaar")
    return blijft


def _registerkeuzes(opslag, cache, vermeldingen, rijen, kenmerken):
    """De eigen keuze van het register voor één onderneming, met dezelfde regel als de bouwcontrole. Jaarcijfers die
    de database al heeft, tellen opnieuw; de rest berekent Normalisatie."""
    ids = {kenmerken[r["id"]]: r["id"] for r in rijen if r["volledig"]}
    reeksen, leveringen = {}, {}
    for v in vermeldingen:
        k = kenmerk(v.item)
        reeks = opslag.reeks(ids[k]) if k in ids else None
        if normalisatie.verouderd(reeks):
            reeks = normalisatie.normaliseer(cache.levering(v.item))
        reeksen[k] = reeks
        leveringen[k] = max(datetime.fromisoformat(b["opgehaald_op"]) for b in v.item["bestanden"])
    return leveringen, reeksen, normalisatie.gegevensbasis(reeksen)


def beoordeel(opslag, cache, sleutel=None):
    """Weeg elke levering in de database en het register, of alleen die van `sleutel`, aan de bewaarregels.

    De keuze in de database en die uit het register staan los van elkaar: een andere omgeving kan een nieuwere
    levering hebben bewaard. Beide blijven, met wat hun keuze nodig heeft. Zou een van beide keuzes zonder
    de oude leveringen anders uitvallen, dan blijft alles waaruit zij is gekozen.
    """
    rijen = opslag.overzicht()
    per_id = {r["id"]: r for r in rijen}
    items = {r["id"]: opslag.item(r["id"]) for r in rijen}
    kenmerken = {i: kenmerk(item) for i, item in items.items()}
    register = cache.geregistreerd()
    vast = {kenmerk(v.item) for v in cache.lijsten()}
    blijft = {kenmerken[r["id"]]: "registratie van een aandeel in de lijst" for r in rijen if r["registratie"]}
    for k in kenmerken.values():
        if k in vast:
            blijft.setdefault(k, "staat in een vaste lijst")

    # Ook een oudere levering, of een levering voor alleen identificatie, kan de sector van een aandeel dragen. Zonder
    # registratie verbindt alleen een levering met het eigen ISIN het aandeel met zijn onderneming.
    for leveringen in opslag.indelingen().values():
        for keuze in map(normalisatie.kies_indeling, (leveringen, [v for v in leveringen if v["koppelt"]])):
            if keuze and keuze["bevestigd"]:
                blijft.setdefault(kenmerken[keuze["id"]], "geeft de indeling van een aandeel in de lijst")

    per_onderneming, keuzes = {}, []
    for r in rijen:
        per_onderneming.setdefault(r["huidig"], []).append(r)
    for onderneming, groep in per_onderneming.items():
        volledig = [r for r in groep if r["volledig"]]
        if not volledig or not (groep[0]["in_lijst"] or onderneming in register):
            continue
        actueel = next((kenmerken[r["id"]] for r in volledig if r["actueel"]), None)
        if actueel is None:
            for r in volledig:
                blijft.setdefault(kenmerken[r["id"]], "nog geen gekozen levering")
            continue
        reeksen = {kenmerken[i]: reeks for i, reeks in opslag.reeksen(onderneming).items()}
        keuzes.append((reeksen, actueel, {kenmerken[r["id"]]: r["opgehaald_op"] for r in volledig}, "gekozen levering"))
    for onderneming, vermeldingen in register.items():
        if sleutel in (None, onderneming):
            leveringen, reeksen, keuze = _registerkeuzes(opslag, cache, vermeldingen, rijen, kenmerken)
            keuzes.append((reeksen, keuze, leveringen, "gekozen levering in het register"))
    for reeksen, keuze, leveringen, wat in keuzes:
        for k, reden in _redenen(leveringen, reeksen, keuze, wat).items():
            blijft.setdefault(k, reden)
        for k, _ in normalisatie.verslagbewijs(reeksen, keuze):
            blijft.setdefault(k, "noemt een jaarverslag dat de gekozen levering mist")
        for k, *_ in normalisatie.sec_bewijs(reeksen, keuze):
            blijft.setdefault(k, "bevat een SEC-jaarverslag van vóór ESEF dat de gekozen levering mist")
        for k, _ in normalisatie.vervallen_bronnen(reeksen, keuze):
            blijft.setdefault(k, "noemt een bron met jaarverslagen die de gekozen levering mist")
    for reeksen, keuze, leveringen, _ in keuzes:
        if normalisatie.gegevensbasis({k: r for k, r in reeksen.items() if k in blijft}) != keuze:
            for k in leveringen:
                blijft.setdefault(k, "de keuze zou zonder haar wijzigen")

    te_gaan = [i for i in per_id if kenmerken[i] in blijft]
    while te_gaan:
        bevestiging = per_id[te_gaan.pop()]["bevestiging"]
        if bevestiging is not None and kenmerken[bevestiging] not in blijft:
            blijft[kenmerken[bevestiging]] = "bewijst de identificatie van een levering die blijft"
            te_gaan.append(bevestiging)

    # Eén bewijs per koppeling van een LEI en een CIK volstaat; de vaste lijsten verdwijnen nooit.
    bewezen = {koppeling for v in cache.lijsten() for koppeling in _bevestigd(cache, v.item)}
    oordeel = Oordeel()
    for r in sorted(rijen, key=lambda r: (kenmerken[r["id"]] not in blijft, -r["id"])):
        if sleutel and r["huidig"] != sleutel:
            continue
        paren = _bevestigd(opslag.cache, items[r["id"]], r["bevestigt"]) - bewezen
        bewezen |= paren
        if kenmerken[r["id"]] in blijft:
            oordeel.blijft[r["id"]] = blijft[kenmerken[r["id"]]]
        else:
            (oordeel.als_bewijs if paren else oordeel.weg).append(r["id"])
    # Wat alleen het register kent, zoals een oudere levering van de beheeropdracht.
    in_database = set(kenmerken.values())
    for v in (v for onderneming, groep in register.items() if sleutel in (None, onderneming) for v in groep):
        if (k := kenmerk(v.item)) not in blijft and k not in in_database:
            paren = _bevestigd(cache, v.item) - bewezen
            bewezen |= paren
            if not paren:
                oordeel.uit_register[k] = v.item
    return oordeel


def ruim_op(db, opslag, sleutel=None):
    """Verwijder wat `beoordeel` niet laat blijven: eerst de vermeldingen, dan de bestanden.

    Bewaart op dit moment een omgeving, of is een bestand van een gekozen levering er niet zeker, dan verdwijnt er niets.
    Bij `sleutel` telt elk zo'n bestand van die onderneming.
    """
    cache = opslag.cache
    with cache.opruimen() as bezwaar:
        if bezwaar:
            return Oordeel(gestopt=bezwaar)
        opslag.vergrendel_alles()
        rijen = opslag.overzicht()
        oordeel = beoordeel(opslag, cache, sleutel)
        nodig = {*oordeel.blijft, *oordeel.als_bewijs} | {
            r["id"] for r in rijen if r["actueel"] and r["in_lijst"] or sleutel and r["huidig"] == sleutel}
        items = {r["id"]: opslag.item(r["id"]) for r in rijen}
        gemist = {i: gebreken for i in sorted(nodig) if (
            gebreken := cache.gebreken(bewijs(items[i]) if i in oordeel.als_bewijs else items[i]))}
        if gemist:
            return Oordeel(gemist=gemist, gestopt=f"Een bewaarde levering is niet volledig. {next(iter(gemist.values()))[0]}")
        oude = {i: items[i] for i in oordeel.weg + oordeel.als_bewijs}
        vervallen = ({kenmerk(item) for item in oude.values()} - {kenmerk(items[i]) for i in items.keys() - oude.keys()}
                     - {kenmerk(bewijs(oude[i])) for i in oordeel.als_bewijs}) | oordeel.uit_register.keys()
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
