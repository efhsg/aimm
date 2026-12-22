"""De aflossing op leases uit de toelichting, als geen publicatie van de kasopgave die post rechtstreeks meldt.

Uitdrukkelijke toestemming van stap 09j, alleen voor IFRS. De leasebetaling telt als de publicatie verklaart dat zij
aflossing en rente omvat en onder financiering staat. De rente daarin zit al in de betaalde rente die AIMM aftrekt.
Daarom telt alleen de betaling min de rentelast op leases extra mee; die last benadert de betaalde leaserente. Meldt
een publicatie de betaalde leaserente afzonderlijk, dan vervalt die benadering en blijft de aflossing open.
Beide posten komen uit dezelfde publicatie en periode, per post het XBRL-bedrag als dat er is. Een later verslag laat
de toelichting op een ouder jaar vaak weg; elk verslag met dezelfde kasopgave mag haar daarom leveren.
"""

from datetime import date
from decimal import Decimal
from functools import cache
from typing import NamedTuple

from .. import koppeltabellen
from ..lezers.toelichting import betaalde_leaserente, leasebetalingen, tabellen
from ..lezers.xbrl import boekjaar
from ..publicaties import eerder, laatste
from .groepsstaat import _bedrag

_REGELS = koppeltabellen.ifrs("ondernemingen")
_IFRS, _POSTEN, _KAS = _REGELS["leasebetalingen"], _REGELS["kasposten"], _REGELS["kasstroom"]
_LEASES = _REGELS["vervanging"]["toelichting_leases"]
# De rentelast kan ook in de toelichting op leases zelf staan.
TOELICHTINGEN = (*_IFRS["toelichting_rentelast"], *_LEASES)

# Een publicatie die zichzelf tegenspreekt; ongelijk aan elk bedrag, zodat ook een ander verslag haar niet verbergt.
_STRIJDIG = Decimal("NaN")
_UIT_TOELICHTING = "afgeleid uit toelichting"
_PLAATS_ONBEKEND = ("De toelichting noemt een leasebetaling, maar niet welk deel daarvan onder financiering valt en welke "
                    "rente erin zit. De toerekening aan financiering staat niet vast")


class _Opgave(NamedTuple):
    """Wat één publicatie over één boekjaar meldt. Een bedrag met een reden telt niet mee."""
    betaling: Decimal | None
    rentelast: Decimal | None
    termen: list
    reden: str | None


def vul_aan(jaren, opties, toelichtingen, ankers):
    """Vul de open leasebetaling aan met de geschatte aflossing, of met de reden waarom zij open blijft."""
    @cache
    def zinnen(publicatie):
        return [(begrip, blok, zin) for begrip in _LEASES for blok, taal, html in toelichtingen[begrip].get(publicatie, ())
                for zin in leasebetalingen(html, taal)]

    @cache
    def regels(publicatie):
        return [(begrip, blok, regel) for begrip in TOELICHTINGEN
                for blok, taal, html in toelichtingen[begrip].get(publicatie, ())
                for tabel in tabellen(html, taal) for regel in tabel]

    @cache
    def rentezinnen(publicatie):
        return [zin for begrip in TOELICHTINGEN for _, taal, html in toelichtingen[begrip].get(publicatie, ())
                for zin in betaalde_leaserente(html, taal, verslagjaar(publicatie))]

    def verslagjaar(publicatie):
        return boekjaar(date.fromisoformat(publicatie.verslagperiode))

    def afzonderlijk(jaar, publicatie, posten):
        """Hoe een publicatie de betaalde leaserente of een deel van de betaalde rente zelf meldt."""
        eigen = [smal for breed, smal in ankers.get(publicatie, ())
                 if breed in (_POSTEN["rente_financiering"], _POSTEN["leases"]) and smal in posten]
        # Zonder zeker boekjaar kan een regel over beide jaren van het verslag gaan.
        in_verslag = jaar in (verslagjaar(publicatie), verslagjaar(publicatie) - 1)
        return [*eigen, *(r.tekst for _, _, r in regels(publicatie)
                          if "betaalde_leaserente" in r.soort and (
                              jaar in r.bedragen or jaar in r.open or in_verslag and "boekjaar_onzeker" in r.soort)),
                *(zin for geraakt, zin in rentezinnen(publicatie) if jaar in geraakt)]

    for rij in jaren:
        kas = rij.get("kas") or {}
        gemeld = opties[rij["jaar"]]
        # Een gemelde post gaat altijd voor, ook als haar bedrag tegenstrijdig is.
        if "leases" not in kas.get("ontbreekt", {}) or any(
                not pub.verslagperiode or _POSTEN["leases"] in posten for (pub, _), (posten, _, _) in gemeld.items()):
            continue
        sleutel = kas["start"], kas["datum"], kas["valuta"]
        opgaven = {}
        for (pub, s), (posten, staten, _) in gemeld.items():
            if s == sleutel and (opgave := _lees(kas, posten, staten, zinnen(pub), regels(pub), pub.referentie)):
                opgaven[pub] = opgave
        _kies(kas, opgaven, [m for (pub, _), (posten, _, _) in gemeld.items() for m in afzonderlijk(rij["jaar"], pub, posten)])


def _kies(kas, opgaven, afzonderlijk):
    volledig = {pub: o for pub, o in opgaven.items() if o.reden is None}
    betalingen = {pub: o for pub, o in opgaven.items() if o.betaling is not None}
    if not betalingen:
        return
    actueel = laatste(volledig or betalingen)
    keuze = opgaven[actueel[0]]
    reden = keuze.reden
    if any(None not in (waarde, eigen) and waarde != eigen for pub, o in opgaven.items() if not eerder(pub, actueel[0])
           for waarde, eigen in zip(o[:2], keuze[:2])):
        reden = "De publicaties noemen verschillende bedragen voor de leasebetaling of de rentelast op leases"
    if not reden and afzonderlijk:
        reden = (f"Een publicatie meldt betaalde rente op leases afzonderlijk: \u201c{afzonderlijk[0]}\u201d. De rentelast mag haar "
                 "dan niet benaderen, en dit bedrag is niet als bron toegestaan")
    if reden:
        kas["ontbreekt"]["leases"] = reden
        kas["herkomst"]["leases"] = {"bekend": [[tag, 0, extra] for tag, _, extra in keuze.termen]}
        return
    # Melden meer verslagen dezelfde twee bedragen, dan is het verslag het dichtst bij het boekjaar de vindplaats.
    bron = min((pub for pub, o in volledig.items() if o[:2] == keuze[:2]), key=lambda p: (p.verslagperiode, p.referentie))
    del kas["ontbreekt"]["leases"]
    kas["bedragen"]["leases"] = str(keuze.betaling - keuze.rentelast)
    kas["herkomst"]["leases"] = {"strategie": "leasebetaling_min_rentelast_op_leases", "referentie": bron.referentie,
                                 "termen": volledig[bron].termen}
    kas["uitleg"]["leases"] = (
        "Geschatte aflossing. De leasebetaling omvat ook rente en die zit al in de betaalde rente. De rentelast op "
        "leases benadert dat deel; de betaalde leaserente zelf is niet gemeld.")
    # De analyse geeft deze markeringen door aan elke uitkomst die op de aflossing rust.
    kas.setdefault("markeringen", {})["leases"] = [_UIT_TOELICHTING, "geschat"]


def _lees(kas, posten, staten, zinnen, regels, referentie):
    """De betaling en de rentelast uit één publicatie, of None als zij over dit boekjaar geen van beide noemt."""
    jaar, valuta = boekjaar(date.fromisoformat(kas["datum"])), kas["valuta"]
    betaald = [(z.bedragen[jaar][0], _term(plek, blok, 1, referentie, z.bedragen[jaar], regel=z.onderwerp, zin=z.zin))
               for plek, blok, z in zinnen if jaar in z.bedragen and z.valuta == valuta]
    verklaard = bool(betaald)
    van_jaar = [(plek, blok, r) for plek, blok, r in regels if jaar in r.bedragen and r.valuta == valuta]

    def uit_tabel(soort, teken):
        return [(r.bedragen[jaar][0], _term(plek, blok, teken, referentie, r.bedragen[jaar], regel=r.tekst,
                                            kolom=r.bedragen[jaar][2], eenheid=r.eenheid), r.deel or r.open.get(jaar))
                for plek, blok, r in van_jaar if soort in r.soort]

    # Een tabelregel met alleen het totaal bewijst geen plaats in de kasstroomstaat; zij onderbouwt de reden.
    betaald = betaald or [(b, term) for b, term, _ in uit_tabel("leasebetaling", 1)]
    rente = uit_tabel("leaserente", -1)
    betaling, betaalterm = _een(betaald, posten, _IFRS["betaling"], 1, referentie)
    rentelast, renteterm = _een([(b, t) for b, t, reden in rente if not reden], posten, _IFRS["rentelast"], -1, referentie)
    if not betaald and rentelast is None:
        return None
    termen = [t for t in (betaalterm, renteterm) if t]

    def reden():
        if not verklaard or not _onder_financiering(staten):
            return _PLAATS_ONBEKEND
        if kas["basis"] != "Hele groep":
            return "De leasebetaling betreft de hele groep, de kasstroom alleen de voortgezette activiteiten"
        if "rente" not in kas["bedragen"] or "rente" in kas["verwerkt"]:
            return "Het staat niet vast dat de rente in de leasebetaling al als betaalde rente is afgetrokken"
        if any(_bedrag(posten, [tag]) != Decimal(kas["bedragen"].get(veld, "NaN")) for veld, tag in (
                ("operationeel", _KAS["operationeel"]), ("rente", _POSTEN["rente_financiering"]))):
            return "De publicatie met de leasebetaling meldt een andere kasstroom of betaalde rente dan de kasopgave"
        if rentelast is None:
            return next((r for _, _, r in rente if r), "De publicatie met de leasebetaling noemt geen eenduidige rentelast "
                        "op leases. Zonder dat bedrag zou leaserente dubbel tellen")
        if betaling.is_nan() or rentelast.is_nan():
            return "De publicatie noemt verschillende bedragen voor de leasebetaling of de rentelast op leases"
        if not 0 <= rentelast <= min(betaling, Decimal(kas["bedragen"]["rente"])):
            return "De rentelast op leases past niet binnen de leasebetaling en de betaalde rente"

    return _Opgave(betaling if betaald else None, rentelast, termen, reden())


def _een(gelezen, posten, tag, teken, referentie):
    """Het ene bedrag met zijn term, `_STRIJDIG` bij tegenspraak of None. Het XBRL-bedrag gaat voor de tekst."""
    direct = _bedrag(posten, [tag])
    if direct is not None:
        gelezen = [(direct, [tag, teken, {"referentie": referentie, "waarde": str(direct)}]), *gelezen]
    bedragen = {bedrag for bedrag, _ in gelezen}
    if len(bedragen) > 1 or (direct is None and tag in posten):
        return _STRIJDIG, None
    return gelezen[0] if gelezen else (None, None)


def _onder_financiering(staten):
    """De kasstroomstaat trekt aflossingen en betaalde rente elk af binnen de financiering, en nergens anders rente."""
    delen = [staat[_KAS["financiering"]] for _, staat in staten.values() if _KAS["financiering"] in staat]
    return (bool(delen) and all(d.get(t) == -1 for d in delen for t in (_POSTEN["aflossing_financiering"], _POSTEN["rente_financiering"]))
            and not any(_POSTEN["rente_operationeel"] in d for _, staat in staten.values() for d in staat.values()))


def _term(begrip, blok, teken, referentie, bedrag, **plaats):
    return [begrip, teken, {"referentie": referentie, "waarde": str(bedrag[0]), "tabel": {
        "blok": blok, "gedrukt": bedrag[1], "status": _UIT_TOELICHTING, **plaats}}]
