"""De afschrijvingen op dezelfde activasoorten als de bruto kasinvesteringen.

US GAAP: de aankoop betreft materiële activa, dus telt alleen de afschrijving daarop. IFRS: het volledige
brutototaal omvat materiële en immateriële activa. Dan tellen alle afschrijvingen zonder bijzondere
waardeverminderingen, min de last op gebruiksrechten, want die activa zijn niet met deze kasuitgave gekocht.
Een directe XBRL-post gaat voor. Een tabelbedrag telt alleen als de tabel zelf boekjaar, groep en betekenis bewijst
en het aansluit: op het gerapporteerde XBRL-totaal, of binnen een mutatiestaat die in elke richting sluit.
"""

from datetime import date
from decimal import Decimal
from typing import NamedTuple

from .. import koppeltabellen
from ..lezers.toelichting import mutatiestaten, tabellen
from ..lezers.xbrl import boekjaar
from ..publicaties import eerder, laatste

_IFRS = koppeltabellen.ifrs("ondernemingen")["vervanging"]
_US = koppeltabellen.us_gaap("ondernemingen")["vervanging"]
_US_KAS = koppeltabellen.us_gaap("ondernemingen")["kasposten"]
TOELICHTINGEN = (*_IFRS["toelichting_afschrijvingen"], *_IFRS["toelichting_leases"], *_IFRS["mutatiestaten"])


class _Open(Exception):
    """Het bedrag blijft open. `bekend` zijn de termen die wel vaststaan."""

    def __init__(self, reden, bekend=()):
        super().__init__(reden)
        self.reden, self.bekend = reden, list(bekend)


def vergelijkbaar(jaren, opties, toelichtingen):
    """Vul elke kasopgave aan met de vergelijkbare afschrijvingen, een bovengrens daarvan of de reden."""
    gelezen = {}

    def lees(lezer, publicatie, begrippen):
        # Lees een tekstblok alleen als een jaar het nodig heeft, en dan één keer.
        for begrip in begrippen:
            if (lezer, publicatie, begrip) not in gelezen:
                gelezen[lezer, publicatie, begrip] = [
                    (blok, deel) for blok, taal, html in toelichtingen[begrip].get(publicatie, ())
                    for deel in lezer(html, taal)]
            for blok, deel in gelezen[lezer, publicatie, begrip]:
                yield begrip, blok, deel

    for rij in jaren:
        kas = rij.get("kas") or {}
        if "bedragen" not in kas:
            continue
        bevestigd = kas.pop("aankoop_bevestigd", ())
        sleutel = kas["start"], kas["datum"], kas["valuta"]
        passend = {pub: posten for (pub, s), (posten, _, _) in opties[rij["jaar"]].items() if s == sleutel}
        try:
            if any(pub.verslagperiode for pub in passend):
                _ifrs(kas, passend, bevestigd, lees)
            else:
                _us_gaap(kas, passend)
        except _Open as fout:
            kas["ontbreekt"]["vervanging"] = fout.reden
            kas["herkomst"]["vervanging"] = {"bekend": fout.bekend}


def _enkel(posten, tag):
    waarden = posten.get(tag, ())
    return next(iter(waarden)) if len(waarden) == 1 and None not in waarden else None


def _bekende_totalen(posten_per_publicatie, tags):
    """Gerapporteerde totalen die niet meetellen, uit de laatste publicatie die er een noemt."""
    for pub in laatste([p for p, posten in posten_per_publicatie.items()
                        if any(_enkel(posten, t) is not None for t in tags)])[:1]:
        posten = posten_per_publicatie[pub]
        tag = next(t for t in tags if _enkel(posten, t) is not None)
        return [[tag, 0, {"referentie": pub.referentie, "waarde": str(_enkel(posten, tag))}]]
    return []


def _toets_aankoop(kas, bekend):
    if "investeringen" not in kas["bedragen"]:
        raise _Open("De bruto kasinvesteringen staan niet volledig vast. Daardoor is onbekend op welke activa de "
                    "afschrijvingen moeten slaan", bekend)
    if kas["basis"] != "Hele groep":
        raise _Open("De aankopen betreffen alleen voortgezette activiteiten. Voor de afschrijvingen is dat niet "
                    "bevestigd", bekend)


# ---- US GAAP

def _us_gaap(kas, passend):
    materieel, totaal = _US_KAS["afschrijving"], _US["totaal"]
    _toets_aankoop(kas, _bekende_totalen(passend, (materieel, totaal)))
    referentie = kas["herkomst"]["investeringen"]["referentie"]
    # Een latere publicatie kan een post anders indelen; alleen die van de kasopgave zelf telt.
    pub, posten = next((p, f) for p, f in passend.items() if p.referentie == referentie)
    bekend = _bekende_totalen({pub: posten}, (materieel, totaal))
    if set(kas["bronnen"]["investeringen"]) != {_US_KAS["materieel"]}:
        raise _Open("De aankopen omvatten meer dan materiële activa. Een passende afschrijving daarop is niet "
                    "bevestigd", bekend)
    if any(posten.get(t, {0}) != {0} for t in (*_US["uitputting"], _US_KAS["investeringen_beeindigd"])):
        raise _Open("Uitputting of beëindigde activiteiten staan apart. De aansluiting op de aankopen is niet "
                    "bevestigd", bekend)
    bedrag = _enkel(posten, materieel)
    if bedrag is None or bedrag < 0:
        raise _Open("De publicatie van de kasstroom vermeldt geen afzonderlijke afschrijving op materiële activa"
                    + (". Het gemelde totaal kan ook andere activa omvatten" if bekend else ""), bekend)
    lease = _enkel(posten, _US["leaselast"])
    termen = [[materieel, 1, {"referentie": referentie, "waarde": str(bedrag)}]]
    herkomst = {"strategie": "afschrijving_op_materiele_activa", "termen": termen, "referentie": referentie}
    kas["bedragen"]["vervanging"] = str(bedrag)
    kas["herkomst"]["vervanging"] = herkomst
    kas["uitleg"]["vervanging"] = "Afschrijving op materiële activa, passend bij de aankoop van materiële activa."
    if lease != 0:
        # Alleen de opname van de leaselast is onzeker; aftrek kan de schatting alleen verlagen.
        kas["bovengrens"] = (
            "De publicatie vermeldt geen afzonderlijke jaarlast op gebruiksrechten uit financiële leases"
            if lease is None else "De publicatie vermeldt een jaarlast op gebruiksrechten uit financiële leases, "
            "maar niet of die in de afschrijvingen zit")
        kas["uitleg"]["vervanging"] += f" {kas['bovengrens']}. Het bedrag is daarom een bovengrens."
        if lease is not None:
            termen.append([_US["leaselast"], 0, {"referentie": referentie, "waarde": str(lease)}])


# ---- IFRS

def _tabelterm(plaats, regel, jaar, teken, waarde, referentie, voetnoot=None):
    _, cel, kolom = regel.bedragen[jaar]
    uit_mutatiestaat = "jaarlast" in regel.soort and regel.kop
    tekst = f"{regel.kop} \u203a {regel.tekst}" if uit_mutatiestaat else regel.tekst
    return _term(plaats, tekst, kolom, regel.eenheid, {"voetnoot": voetnoot} if voetnoot else {"gedrukt": cel},
                 teken, waarde, referentie)


def _term(plaats, regel, kolom, eenheid, bewijs, teken, waarde, referentie):
    begrip, blok = plaats
    return [begrip, teken, {"referentie": referentie, "waarde": str(waarde), "tabel": {
        "blok": blok, "regel": regel, "kolom": kolom, "eenheid": eenheid, **bewijs}}]


def _eenmaal(delen, jaar):
    """Dezelfde onderdelen zonder overlap: een regel gelijk aan de som van zijn buren is hun subtotaal en vervangt ze."""
    delen = list(delen)
    for lengte in range(len(delen) - 1, 1, -1):
        for i, regel in enumerate(delen):
            for buren in (delen[max(0, i - lengte):i], delen[i + 1:i + 1 + lengte]):
                if len(buren) == lengte and sum(b.bedragen[jaar][0] for b in buren) == regel.bedragen[jaar][0]:
                    return _eenmaal([d for d in delen if d not in buren], jaar)
    return delen


def _onderdelen(tabel, i, jaar):
    """De waardeverminderingen direct onder een totaal, elk eenmaal, of None als dat niet vaststaat."""
    delen = []
    for regel in tabel[i + 1:]:
        if not regel.soort & {"waardevermindering", "terugneming"}:
            if "apart" not in regel.soort:
                return None
            break
        # Een onderdeel met eigen onderdelen, met ook afschrijvingen of met een open voetnoot telt niet eenduidig mee.
        if regel.soort & {"waarvan", "afschrijving"} or jaar not in regel.bedragen or (
                jaar in regel.noten and not regel.noten[jaar].verdeelt):
            return None
        delen.append(regel)
    delen = _eenmaal(delen, jaar)
    terug = ["terugneming" in d.soort for d in delen]
    # Zonder sluitend subtotaal kunnen twee verliezen of een nettoregel elkaar overlappen.
    if len(delen) > 1 and (len(set(terug)) != len(terug) or any("netto" in d.soort for d in delen)):
        return None
    return delen


def _totale_afschrijving(regels, jaar, totaal, valuta, referentie):
    """De afschrijvingen zonder bijzondere waardeverminderingen, aansluitend op het XBRL-totaal dat ze wel omvat.

    Een publicatie meldt het totaal met de waardeverminderingen eronder ("of which"), of beide naast elkaar.
    """
    gevonden, redenen = {}, []
    toelichting = False
    for begrip, blok, tabel in regels:
        plaats, toelichting = (begrip, blok), True
        for i, regel in enumerate(tabel):
            if ("afschrijving" not in regel.soort or "gebruiksrecht" in regel.soort
                    or jaar not in regel.bedragen or regel.valuta != valuta):
                continue
            bedrag = regel.bedragen[jaar][0]
            if "waarvan" in regel.soort:
                delen, teken = _onderdelen(tabel, i, jaar), -1
                sluit = bedrag == totaal
                if sluit and delen is None:
                    redenen.append("Niet elke regel onder het totaal aan afschrijvingen is eenduidig als bijzondere "
                                   "waardevermindering of terugneming te verklaren")
            else:
                delen, teken = [r for r in tabel if r.soort & {"waardevermindering", "terugneming"}
                                and "afschrijving" not in r.soort], 0
                volledig = all(jaar in r.bedragen and (jaar not in r.noten or r.noten[jaar].verdeelt) for r in delen)
                delen = _eenmaal(delen, jaar) if volledig else delen
                # Elk gedrukt bedrag kan een halve eenheid zijn afgerond.
                sluit = volledig and abs(bedrag + sum(r.bedragen[jaar][0] for r in delen) - totaal) <= (
                    regel.stap * (len(delen) + 1) / 2)
                if bedrag == totaal and not delen:
                    redenen.append("Het gerapporteerde totaal bevat ook bijzondere waardeverminderingen, zonder "
                                   "bruikbare uitsplitsing")
            if not sluit or not delen:
                continue
            if jaar in regel.noten:
                redenen.append("Bij de afschrijvingen staat een voetnoot waarvan het gevolg niet vaststaat")
                continue
            # Een terugneming verlaagt de last en een verlies verhoogt haar; anders is het teken onduidelijk.
            if teken and any((r.bedragen[jaar][0] > 0) if "terugneming" in r.soort else (r.bedragen[jaar][0] < 0)
                             for r in delen):
                redenen.append("Het teken van een bijzondere waardevermindering is niet eenduidig")
                continue
            waarde = bedrag + teken * sum(r.bedragen[jaar][0] for r in delen)
            termen = [_tabelterm(plaats, regel, jaar, 1, bedrag, referentie)]
            for deel in delen:
                b = deel.bedragen[jaar][0]
                termen.append(_tabelterm(plaats, deel, jaar, teken * (-1 if b < 0 else 1), abs(b), referentie))
            gevonden.setdefault(waarde, termen)
    if len(gevonden) == 1:
        return next(iter(gevonden.items()))
    if gevonden:
        raise _Open("De toelichting noemt verschillende bedragen aan afschrijvingen")
    raise _Open("De publicatie bevat geen leesbare tabel over de afschrijvingen in een XBRL-tekstblok" if not toelichting
                else redenen[0] if redenen
                else "Geen tabelregel met afschrijvingen zonder bijzondere waardeverminderingen sluit "
                     "eenduidig aan op het gerapporteerde totaal")


def _directe_last(posten, totalen, referentie):
    """De rechtstreeks gerapporteerde afschrijvingen, of None als niet vaststaat dat waardeverminderingen erbuiten vallen."""
    apart = any(_enkel(posten, t) is not None for t in _IFRS["waardeverminderingen_apart"])
    # Publicaties gebruiken de kaspost ook voor bedragen met waardeverminderingen; een eigen post daarvoor sluit dat uit.
    for tag in (_IFRS["afschrijvingen"], *([_IFRS["afschrijvingen_kas"]] if apart else ())):
        bedrag = _enkel(posten, tag)
        if bedrag is not None and bedrag >= 0 and bedrag not in totalen:
            return bedrag, [[tag, 1, {"referentie": referentie, "waarde": str(bedrag)}]]
    return None


def _leaselast(posten, regels, jaar, valuta, referentie):
    """De jaarlast op gebruiksrechten zonder bijzondere waardeverminderingen. Een directe post gaat voor."""
    tag = _IFRS["leaselast"]
    if (bedrag := _enkel(posten, tag)) is not None and bedrag >= 0:
        return bedrag, [[tag, -1, {"referentie": referentie, "waarde": str(bedrag)}]]
    kandidaten = [((begrip, blok), regel) for begrip, blok, tabel in regels for regel in tabel
                  if jaar in regel.bedragen and regel.valuta == valuta and not regel.deel]
    direct = [k for k in kandidaten if "directe_leaselast" in k[1].soort]
    staat = [k for k in kandidaten if k[1].in_leasetabel and {"jaarlast", "afschrijving"} <= k[1].soort]
    gekozen = direct or staat
    if not gekozen:
        raise _Open("De toelichting op leases noemt geen eenduidige jaarlast op gebruiksrechten voor dit boekjaar")
    if len({abs(r.bedragen[jaar][0]) for _, r in gekozen}) != 1:
        raise _Open("De toelichting op leases noemt verschillende jaarlasten op gebruiksrechten")
    plaats, regel = gekozen[0]
    bedrag = abs(regel.bedragen[jaar][0])
    bekend = [_tabelterm(plaats, regel, jaar, 0, bedrag, referentie)]
    noten = [r.noten.get(jaar) for _, r in gekozen]
    if any(n and n.correctie is None for n in noten):
        raise _Open("AIMM kan de voetnoot bij de jaarlast op gebruiksrechten niet eenduidig aan dit boekjaar koppelen",
                    bekend)
    if len({n and n.correctie for n in noten}) != 1:
        raise _Open("De voetnoten bij de jaarlast op gebruiksrechten verschillen", bekend)
    noot, = noten[:1]
    if "waardevermindering" in regel.soort and noot is None:
        raise _Open("De jaarlast op gebruiksrechten kan ook bijzondere waardeverminderingen bevatten. De publicatie "
                    "koppelt daar geen bedrag aan", bekend)
    verlies, terug = noot.correctie if noot else (Decimal(0), Decimal(0))
    termen = [_tabelterm(plaats, regel, jaar, -1, bedrag, referentie)]
    for waarde, teken in ((verlies, 1), (terug, -1)):
        if waarde:
            termen.append(_tabelterm(plaats, regel, jaar, teken, waarde, referentie, noot.tekst))
    return bedrag - verlies + terug, termen


class _Staat(NamedTuple):
    last: Decimal
    termen: list
    lease: Decimal
    leasetermen: list
    stap: Decimal

    def gelijk(self, eigen, bedrag, erbij=0):
        """Of het directe bedrag, met `erbij`, binnen de afronding van beide gelijk is aan dat van de staat."""
        korrel = next(Decimal(10) ** m for m in (6, 5, 4, 3, 2, 1, 0) if m == 0 or bedrag % 10 ** m == 0)
        return abs(eigen - bedrag - erbij) <= (korrel + self.stap) / 2


def _uit_mutatiestaten(staten, jaar, valuta, referentie):
    """De last uit sluitende staten van materiële én immateriële activa, of None."""
    per_soort = {}
    for begrip, blok, staat in staten:
        if staat.jaar == jaar and staat.valuta == valuta:
            per_soort.setdefault(staat.soort, []).append(((begrip, blok), staat))
    if set(per_soort) != {"materieel", "immaterieel"}:
        return None
    # Dezelfde staat kan in meer tekstblokken staan; een ander bedrag maakt de uitkomst onzeker.
    if any(len({(s.afschrijving[0], sum(g[0] for g in s.gebruiksrechten)) for _, s in lijst}) != 1
           for lijst in per_soort.values()):
        return None
    last, termen, lease, leasetermen = Decimal(0), [], Decimal(0), []
    for soort in ("materieel", "immaterieel"):
        plaats, staat = per_soort[soort][0]
        # Zonder eigen regel voor gebruiksrechten is onbekend of die in het materiële totaal zitten.
        if soort == "materieel" and not staat.gebruiksrechten:
            return None
        for teken, lijst, delen in ((1, termen, (staat.afschrijving,)), (-1, leasetermen, staat.gebruiksrechten)):
            for bedrag, gedrukt, regel in delen:
                lijst.append(_term(plaats, regel, f"{jaar} \u00b7 {staat.kolom}", staat.eenheid, {"gedrukt": gedrukt},
                                   teken, bedrag, referentie))
        last += staat.afschrijving[0]
        lease += sum(g[0] for g in staat.gebruiksrechten)
    return _Staat(last, termen, lease, leasetermen, sum(lijst[0][1].stap for lijst in per_soort.values()))


def _subsidie(regels, jaar, valuta):
    """(plaats, regel) van de subsidies die de toelichting op de afschrijvingen eenduidig noemt, of None."""
    gevonden = [((begrip, blok), r) for begrip, blok, tabel in regels for r in tabel if "subsidie" in r.soort
                and jaar in r.bedragen and r.valuta == valuta and not r.deel and jaar not in r.noten]
    return gevonden[0] if len({abs(r.bedragen[jaar][0]) for _, r in gevonden}) == 1 else None


def _last(posten, tabelregels, staat, jaar, valuta, ref):
    """De afschrijvingen: de directe post, anders een sluitende tabel, anders de mutatiestaat."""
    totalen = {_enkel(posten, t) for t in _IFRS["totaal_met_waardeverminderingen"] if t in posten}
    if direct := _directe_last(posten, totalen, ref):
        bedrag, termen = direct
        if not staat or staat.gelijk(staat.last, bedrag):
            return direct
        # Een verschil bewijst niets. Alleen als de genoemde subsidies het precies verklaren, betreffen beide dezelfde
        # groep en activa en is de staat de bruto last.
        if gevonden := _subsidie(tabelregels, jaar, valuta):
            plaats, regel = gevonden
            subsidie = abs(regel.bedragen[jaar][0])
            if staat.gelijk(staat.last, bedrag, subsidie):
                return staat.last, [*staat.termen, *([t, 0, extra] for t, _, extra in termen),
                                    _tabelterm(plaats, regel, jaar, 0, subsidie, ref)]
        raise _Open("De directe post en de mutatiestaat noemen verschillende afschrijvingen. De publicatie verklaart "
                    "dat verschil niet", [[t, 0, extra] for t, _, extra in termen + staat.termen])
    try:
        if len(totalen) != 1 or None in totalen:
            raise _Open("De publicatie meldt geen eenduidig XBRL-totaal aan afschrijvingen")
        return _totale_afschrijving(tabelregels, jaar, *totalen, valuta, ref)
    except _Open:
        if staat:
            return staat.last, staat.termen
        raise


def _uit_publicatie(pub, posten, lees, sleutel):
    """(afschrijvingen, termen, leaselast, termen, reden) uit één publicatie; wat ontbreekt is None."""
    _, eind, valuta = sleutel
    jaar, ref = boekjaar(date.fromisoformat(eind)), pub.referentie
    staat = _uit_mutatiestaten(lees(mutatiestaten, pub, _IFRS["mutatiestaten"]), jaar, valuta, ref)
    tabelregels = list(lees(tabellen, pub, _IFRS["toelichting_afschrijvingen"]))
    uitkomst, reden = [], None

    def lease():
        try:
            bedrag, termen = _leaselast(posten, lees(tabellen, pub, _IFRS["toelichting_leases"]), jaar, valuta, ref)
        except _Open as fout:
            # De staat vult de leaselast alleen aan als zij ook de gebruikte afschrijvingen bevestigt.
            if staat and not fout.bekend and uitkomst[0] is not None and staat.gelijk(staat.last, uitkomst[0]):
                return staat.lease, staat.leasetermen
            raise
        if staat and not staat.gelijk(staat.lease, bedrag):
            raise _Open("De mutatiestaat en de toelichting noemen verschillende jaarlasten op gebruiksrechten",
                        [[t, 0, extra] for t, _, extra in termen + staat.leasetermen])
        return bedrag, termen

    for deel in (lambda: _last(posten, tabelregels, staat, jaar, valuta, ref), lease):
        try:
            uitkomst.extend(deel())
        except _Open as fout:
            uitkomst.extend((None, fout.bekend))
            reden = reden or fout.reden
    return *uitkomst, reden


def _ifrs(kas, passend, bevestigd, lees):
    sleutel = kas["start"], kas["datum"], kas["valuta"]
    totaaltags = _IFRS["totaal_met_waardeverminderingen"]
    bekend = _bekende_totalen(passend, totaaltags)
    _toets_aankoop(kas, bekend)
    # Alleen een publicatie die zelf dezelfde aankoop meldt, betreft aantoonbaar dezelfde groep.
    gelezen = {pub: _uit_publicatie(pub, posten, lees, sleutel) for pub, posten in passend.items()
               if pub.referentie in bevestigd}
    volledig = laatste([pub for pub, (last, _, lease, _, _) in gelezen.items() if last is not None and lease is not None])
    if not volledig:
        # De publicatie die het verst komt, geeft de bruikbaarste reden.
        pub = max(laatste(gelezen), key=lambda p: gelezen[p][0] is not None)
        verder = [p for p in gelezen if gelezen[p][0] is not None and gelezen[p][3]]
        last, termen, _, leasetermen, reden = gelezen[verder[0] if verder else pub]
        raise _Open(reden, [[t, 0, extra] for t, _, extra in termen + leasetermen] or bekend)
    bron = volledig[0]
    last, termen, lease, leasetermen, _ = gelezen[bron]
    for pub, posten in passend.items():
        ander, _, anderelease, _, _ = gelezen.get(pub, (None,) * 5)
        if eerder(pub, bron):
            continue
        totaal, eigen = ({_enkel(f, t) for t in totaaltags if t in f} for f in (posten, passend[bron]))
        if (totaal and eigen and totaal != eigen) or ander not in (None, last) or anderelease not in (None, lease):
            raise _Open("Een andere actuele publicatie noemt een ander bedrag voor deze afschrijvingen", bekend)
    if not 0 <= lease <= last:
        raise _Open("De jaarlast op gebruiksrechten past niet binnen de totale afschrijvingen", bekend)
    kas["bedragen"].update(afschrijvingen=str(last), vervanging=str(last - lease))
    gedeeld = {"referentie": bron.referentie}
    kas["herkomst"]["afschrijvingen"] = {**gedeeld, "strategie": "afschrijvingen_zonder_waardeverminderingen", "termen": termen}
    kas["herkomst"]["vervanging"] = {**gedeeld, "strategie": "afschrijvingen_min_last_op_gebruiksrechten",
                                     "termen": termen + leasetermen}
    kas["uitleg"]["vervanging"] = (
        "Alle afschrijvingen zonder bijzondere waardeverminderingen en terugnemingen, min de last op gebruiksrechten. "
        "Die activa zijn niet met deze kasuitgave gekocht. De volledige bruto aankoop omvat ook immateriële activa; "
        "hun afschrijvingen tellen daarom mee.")
    kas["met_immaterieel"] = True
