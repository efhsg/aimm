"""De afschrijvingen op dezelfde activasoorten als de bruto kasinvesteringen.

US GAAP: de aankoop betreft materiële activa, dus telt alleen de afschrijving daarop. IFRS: het volledige
brutototaal omvat materiële en immateriële activa. Dan tellen alle afschrijvingen zonder bijzondere
waardeverminderingen, min de last op gebruiksrechten, want die activa zijn niet met deze kasuitgave gekocht.
Een directe XBRL-post gaat voor. De tabellezer is hier een uitdrukkelijke uitzondering van stap 09
voor de afschrijvingen en de leaselast. Zo'n bedrag heet overal "afgeleid uit tabel". Buiten deze module mag alleen
`leasebetalingen` (stap 09j) een bedrag uit tekst gebruiken. Een tabelbedrag telt alleen als de tabel zelf boekjaar, groep en betekenis bewijst
en het aansluit: op het gerapporteerde XBRL-totaal, of binnen een mutatiestaat die in elke richting sluit.
Elk bedrag houdt de afrondingsmarge van zijn eigen bron. Verklaart die een verschil niet, dan vult geen andere tabel of
eerdere publicatie het bedrag aan, ook niet als er daarnaast onvolledig bewijs is; alleen een aantoonbaar latere, volledige publicatie heft de tegenspraak op.
"""

from datetime import date
from decimal import Decimal
from itertools import combinations
from typing import NamedTuple

from .. import koppeltabellen
from ..lezers.toelichting import mutatiestaten, tabellen
from ..lezers.xbrl import beste_feit, boekjaar, zelfde_bedrag
from ..per_aandeel import _getal
from ..publicaties import eerder, laatste
from .kasposten import vaste_aankoop
from .leasetoelichting import ALLEEN_OPERATIONEEL

_IFRS = koppeltabellen.ifrs("ondernemingen")["vervanging"]
_US = koppeltabellen.us_gaap("ondernemingen")["vervanging"]
_US_KAS = koppeltabellen.us_gaap("ondernemingen")["kasposten"]
TOELICHTINGEN = (*_IFRS["toelichting_afschrijvingen"], *_IFRS["toelichting_leases"], *_IFRS["mutatiestaten"])

_UIT_TABEL = "afgeleid uit tabel"
_SLUIT_NIET = ("Geen tabelregel met afschrijvingen zonder bijzondere waardeverminderingen sluit eenduidig aan op het "
               "gerapporteerde totaal")


class _Open(Exception):
    """Het bedrag blijft open. `bekend` zijn de termen die wel vaststaan."""

    def __init__(self, reden, bekend=()):
        super().__init__(reden)
        self.reden, self.bekend = reden, list(bekend)


class _Tegenspraak(_Open):
    """De publicatie noemt voor dit bedrag waarden die hun afronding niet verklaart. Ander bewijs vult het niet aan."""


class _Bedrag(NamedTuple):
    waarde: Decimal
    marge: Decimal   # hoeveel het bedrag volgens zijn eigen bron door afronding kan afwijken
    termen: list

    def gelijk(self, ander):
        return zelfde_bedrag(self.waarde, self.marge, ander.waarde, ander.marge)


class _Deel(NamedTuple):
    """De afschrijvingen of de leaselast volgens één publicatie: een bedrag, of de fout waardoor het open blijft."""
    bedrag: Decimal | None
    termen: list
    fout: _Open | None

    @property
    def strijdig(self):
        return isinstance(self.fout, _Tegenspraak)


def _per_bedrag(paren):
    """Per bedrag het eerste bewijs, in de volgorde van de publicatie: hetzelfde bedrag kan in meer tabellen staan."""
    eerste = {}
    for bedrag, bewijs in paren:
        eerste.setdefault(bedrag, bewijs)
    return list(eerste.values())


def _eens(opgaven):
    """De nauwkeurigste van de opgaven, of None als twee ervan elkaar tegenspreken."""
    if all(a.gelijk(b) for a, b in combinations(opgaven, 2)):
        return min(opgaven, key=lambda o: o.marge)


def _herhaald(posten, marges, feiten, sleutel):
    """De posten en marges, met herhalingen die elkaars afronding verklaren als hun nauwkeurigste bedrag."""
    dubbel = {tag: [] for tag, waarden in posten.items() if len(waarden) > 1}
    for feit in feiten if dubbel else ():
        if feit.begrip in dubbel and feit.periode and (
                feit.periode[0], feit.periode[1].isoformat(), feit.valuta) == sleutel:
            dubbel[feit.begrip].append((_getal(feit.waarde), feit.marge))
    beste = {tag: beste_feit(opgaven) for tag, opgaven in dubbel.items() if opgaven}
    beste = {tag: b for tag, b in beste.items() if b[0] is not None}
    return ({**posten, **{tag: {waarde} for tag, (waarde, _) in beste.items()}},
            {**marges, **{tag: marge for tag, (_, marge) in beste.items()}})


def vergelijkbaar(jaren, opties, toelichtingen, feiten, zonder_financiele_leases=()):
    """Vul elke kasopgave aan met de vergelijkbare afschrijvingen, een bovengrens daarvan of de reden.
    `feiten`: per ESEF-publicatie de feiten zonder uitsplitsing, met elke herhaling.
    `zonder_financiele_leases`: de boekjaren waarvoor `leasetoelichting` dat vaststelt."""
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
        gemeld = {pub: gegevens for (pub, s), gegevens in opties[rij["jaar"]].items() if s == sleutel}
        passend = {pub: posten for pub, (posten, _, _) in gemeld.items()}
        try:
            if any(pub.verslagperiode for pub in passend):
                gewogen = {pub: _herhaald(posten, {tag: marge for tag, (_, marge) in bedragen.items()},
                                          feiten.get(pub, ()), sleutel) for pub, (posten, _, bedragen) in gemeld.items()}
                _ifrs(kas, {pub: posten for pub, (posten, _) in gewogen.items()},
                      {pub: marges for pub, (_, marges) in gewogen.items()}, bevestigd, lees)
            else:
                _us_gaap(kas, passend, rij["jaar"] in zonder_financiele_leases)
        except _Open as fout:
            kas["ontbreekt"]["vervanging"] = fout.reden
            kas["herkomst"]["vervanging"] = {"bekend": fout.bekend}


def _enkel(posten, tag):
    waarden = posten.get(tag, ())
    return next(iter(waarden)) if len(waarden) == 1 and None not in waarden else None


def _direct(posten, marges, tag, teken, referentie):
    """Het rechtstreekse feit met de opgegeven nauwkeurigheid, of None. Zonder opgave is er geen afrondingsruimte."""
    if len(waarden := set(posten.get(tag, ())) - {None}) > 1:
        raise _Tegenspraak("De publicatie noemt verschillende bedragen voor hetzelfde XBRL-begrip",
                           [[tag, 0, {"referentie": referentie, "waarde": str(w)}] for w in sorted(waarden)])
    if (bedrag := _enkel(posten, tag)) is not None and bedrag >= 0:
        return _Bedrag(bedrag, marges.get(tag) or Decimal(0),
                       [[tag, teken, {"referentie": referentie, "waarde": str(bedrag)}]])


def _bekende_totalen(posten_per_publicatie, tags):
    """Gerapporteerde totalen die niet meetellen, uit de laatste publicatie die er een noemt."""
    for pub in laatste([p for p, posten in posten_per_publicatie.items()
                        if any(_enkel(posten, t) is not None for t in tags)])[:1]:
        posten = posten_per_publicatie[pub]
        tag = next(t for t in tags if _enkel(posten, t) is not None)
        return [[tag, 0, {"referentie": pub.referentie, "waarde": str(_enkel(posten, tag))}]]
    return []


def _toets_aankoop(kas, bekend):
    if vaste_aankoop(kas) is None:
        raise _Open("De bruto kasinvesteringen staan niet volledig vast. Daardoor is onbekend op welke activa de "
                    "afschrijvingen moeten slaan", bekend)
    if kas["basis"] != "Hele groep":
        raise _Open("De aankopen betreffen alleen voortgezette activiteiten. Voor de afschrijvingen is dat niet "
                    "bevestigd", bekend)


# ---- US GAAP

def _us_gaap(kas, passend, zonder_financiele_leases):
    materieel, totaal = _US_KAS["afschrijving"], _US["totaal"]
    _toets_aankoop(kas, _bekende_totalen(passend, (materieel, totaal)))
    referentie = kas["herkomst"]["investeringen"]["referentie"]
    # Een latere publicatie kan een post anders indelen; alleen die van de kasopgave zelf telt.
    pub, posten = next((p, f) for p, f in passend.items() if p.referentie == referentie)
    bekend = _bekende_totalen({pub: posten}, (materieel, totaal))
    if "investeringen" in kas["grenzen"]:
        # De materiële afschrijving dekt niet de soorten die in de niet ingedeelde post kunnen zitten.
        raise _Open("Een niet ingedeelde betaling kan ook andere activa dan materiële omvatten, zoals immateriële. "
                    "Passende afschrijvingen op al die activa zijn niet bevestigd", bekend)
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
    if zonder_financiele_leases:
        kas["uitleg"]["vervanging"] += f" {ALLEEN_OPERATIONEEL}"
    elif lease != 0:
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
    _, cel, kolom, _ = regel.bedragen[jaar]
    uit_mutatiestaat = "jaarlast" in regel.soort and regel.kop
    tekst = f"{regel.kop} \u203a {regel.tekst}" if uit_mutatiestaat else regel.tekst
    return _term(plaats, tekst, kolom, regel.eenheid, {"voetnoot": voetnoot} if voetnoot else {"gedrukt": cel},
                 teken, waarde, referentie)


def _term(plaats, regel, kolom, eenheid, bewijs, teken, waarde, referentie):
    begrip, blok = plaats
    return [begrip, teken, {"referentie": referentie, "waarde": str(waarde), "tabel": {
        "blok": blok, "regel": regel, "kolom": kolom, "eenheid": eenheid,
        "status": _UIT_TABEL, **bewijs}}]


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
    """(delen, reden): de waardeverminderingen direct onder een totaal, met de reden als zij niet elk eenmaal meetellen."""
    delen, reden = [], None
    for regel in tabel[i + 1:]:
        if not regel.soort & {"waardevermindering", "terugneming"}:
            if "apart" not in regel.soort:
                reden = reden or (f"De regel \u2018{regel.tekst or regel.kop}\u2019 onder het totaal aan afschrijvingen is "
                                  "niet eenduidig te verklaren")
            break
        # Een onderdeel met eigen onderdelen of met ook afschrijvingen telt niet eenduidig mee.
        if regel.soort & {"waarvan", "afschrijving"} or not _telt(regel, jaar):
            reden = reden or _waarom(regel, jaar)
        delen.append(regel)
    if reden:
        return delen, reden
    delen = _eenmaal(delen, jaar)
    terug = ["terugneming" in d.soort for d in delen]
    # Zonder sluitend subtotaal kunnen twee verliezen of een nettoregel elkaar overlappen.
    if len(delen) > 1 and (len(set(terug)) != len(terug) or any("netto" in d.soort for d in delen)):
        reden = "De bijzondere waardeverminderingen onder het totaal aan afschrijvingen kunnen elkaar overlappen"
    return delen, reden


def _telt(regel, jaar):
    return jaar in regel.bedragen and jaar not in regel.open and jaar not in regel.correcties


def _waarom(regel, jaar):
    if jaar in regel.correcties:
        return f"De voetnoot bij \u2018{regel.tekst}\u2019 noemt bijzondere waardeverminderingen in dit bedrag"
    return regel.open.get(jaar) or f"AIMM kan de regel \u2018{regel.tekst or regel.kop}\u2019 niet eenduidig lezen"


def _som(regels, jaar, termen=()):
    """De som van deze regels, elk met de marge van zijn eigen cel."""
    return _Bedrag(sum(r.bedragen[jaar][0] for r in regels), sum(r.bedragen[jaar][3] for r in regels), termen)


def _uitsplitsing(tabel, i, jaar, totaal):
    """(delen, teken, sluit, reden) voor de afschrijvingen in regel i. Met een reden telt de uitsplitsing niet mee."""
    regel = tabel[i]
    if "waarvan" in regel.soort:
        (delen, reden), teken, gelezen = _onderdelen(tabel, i, jaar), -1, [regel]
    else:
        delen, teken = [r for r in tabel if r.soort & {"waardevermindering", "terugneming"}
                        and "afschrijving" not in r.soort], 0
        reden = next((_waarom(r, jaar) for r in delen if not _telt(r, jaar)), None)
        delen = delen if reden else _eenmaal(delen, jaar)
        gelezen = [regel, *(r for r in delen if jaar in r.bedragen)]
    sluit = _som(gelezen, jaar).gelijk(totaal)
    if not delen:
        reden = ("Het gerapporteerde totaal bevat ook bijzondere waardeverminderingen, zonder bruikbare uitsplitsing"
                 if sluit else _SLUIT_NIET)
    elif not reden and not sluit:
        reden = _SLUIT_NIET
    elif not reden and not _telt(regel, jaar):
        reden = _waarom(regel, jaar)
    elif not reden and not teken and "waardevermindering" in regel.soort:
        reden = f"De kop boven \u2018{regel.tekst}\u2019 noemt ook bijzondere waardeverminderingen"
    # Een terugneming verlaagt de last en een verlies verhoogt haar; anders is het teken onduidelijk.
    elif not reden and teken and any((r.bedragen[jaar][0] > 0) if "terugneming" in r.soort else (r.bedragen[jaar][0] < 0)
                                     for r in delen):
        reden = "Het teken van een bijzondere waardevermindering is niet eenduidig"
    return delen, teken, sluit, reden


def _totale_afschrijving(regels, jaar, totaal, valuta, referentie):
    """De afschrijvingen zonder bijzondere waardeverminderingen, aansluitend op het XBRL-totaal dat ze wel omvat.

    Een publicatie meldt het totaal met de waardeverminderingen eronder ("of which"), of beide naast elkaar.
    """
    gevonden, afgewezen, strijdig = [], [], []
    toelichting = False
    for begrip, blok, tabel in regels:
        plaats, toelichting = (begrip, blok), True
        for i, regel in enumerate(tabel):
            if ("afschrijving" not in regel.soort or "gebruiksrecht" in regel.soort
                    or jaar not in regel.bedragen or regel.valuta != valuta):
                continue
            bedrag, _, _, marge = regel.bedragen[jaar]
            delen, teken, sluit, reden = _uitsplitsing(tabel, i, jaar, totaal)
            termen = [_tabelterm(plaats, regel, jaar, 1, bedrag, referentie)]
            for deel in delen:
                if jaar in deel.bedragen:
                    b = deel.bedragen[jaar][0]
                    termen.append(_tabelterm(plaats, deel, jaar, teken * (-1 if b < 0 else 1), abs(b), referentie))
            # Deze regel noemt zelf het totaal voor de groep, ook als haar onderdelen niet leesbaar zijn.
            if teken and not sluit and _telt(regel, jaar) and not regel.deel:
                strijdig += termen
            if reden:
                afgewezen.append((sluit, reden, termen if delen or sluit else []))
            else:
                if bedrag == totaal.waarde:
                    marge = min(marge, totaal.marge)
                af = _som(delen if teken else (), jaar)
                gevonden.append(_Bedrag(bedrag - af.waarde, marge + af.marge, termen))
    # Elk groepstotaal wordt vergeleken, ook als een andere tabel wel aansluit.
    if strijdig:
        raise _Tegenspraak("De toelichting noemt een ander totaal aan afschrijvingen dan het XBRL-totaal",
                           totaal.termen + strijdig)
    if gevonden:
        if keuze := _eens(gevonden):
            return keuze
        raise _Tegenspraak("De toelichting noemt verschillende bedragen aan afschrijvingen",
                           [t for termen in _per_bedrag((b.waarde, b.termen) for b in gevonden) for t in termen])
    # Een uitsplitsing die wel op het totaal aansluit, geeft de bruikbaarste reden en bekende bedragen.
    _, reden, termen = max(afgewezen, key=lambda a: (a[0], bool(a[2])), default=(False, _SLUIT_NIET, []))
    raise _Open(reden if toelichting else "De publicatie bevat geen leesbare tabel over de afschrijvingen in een "
                "XBRL-tekstblok", termen)


def _groepstotaal(posten, marges, referentie):
    """Het ene XBRL-totaal met waardeverminderingen, nadat alle waarden en begrippen ervoor zijn vergeleken."""
    totalen = [_direct(posten, marges, t, 0, referentie) for t in _IFRS["totaal_met_waardeverminderingen"] if t in posten]
    if not totalen or None in totalen:
        raise _Open("De publicatie meldt geen eenduidig XBRL-totaal aan afschrijvingen")
    if not (totaal := _eens(totalen)):
        raise _Tegenspraak("De publicatie noemt verschillende XBRL-totalen aan afschrijvingen",
                           [t for b in totalen for t in b.termen])
    return totaal


def _directe_last(posten, marges, referentie):
    """De rechtstreeks gerapporteerde afschrijvingen, of None als niet vaststaat dat waardeverminderingen erbuiten vallen."""
    apart = any(_enkel(posten, t) is not None for t in _IFRS["waardeverminderingen_apart"])
    # Publicaties gebruiken de kaspost ook voor bedragen met waardeverminderingen; een eigen post daarvoor sluit dat uit.
    # Alleen exact hetzelfde bedrag wekt twijfel. Afronding bewijst niet dat een ander bedrag het totaal is.
    totalen = {w for t in _IFRS["totaal_met_waardeverminderingen"] for w in posten.get(t, ())}
    for tag in (_IFRS["afschrijvingen"], *([_IFRS["afschrijvingen_kas"]] if apart else ())):
        if (direct := _direct(posten, marges, tag, 1, referentie)) and direct.waarde not in totalen:
            return direct
    return None


def _leaselast(posten, marges, regels, staat, jaar, valuta, referentie):
    """De jaarlast op gebruiksrechten zonder bijzondere waardeverminderingen. Een directe post gaat voor.
    Elk bruikbaar bedrag wordt getoetst voordat een onbruikbare regel de last openlaat."""
    strijdig = "De mutatiestaat en de toelichting noemen verschillende jaarlasten op gebruiksrechten"
    if direct := _direct(posten, marges, _IFRS["leaselast"], -1, referentie):
        return _getoetst(direct, staat, strijdig)
    kandidaten = [((begrip, blok), regel) for begrip, blok, tabel in regels for regel in tabel
                  if (jaar in regel.bedragen or jaar in regel.open) and regel.valuta == valuta]
    uitdrukkelijk = [k for k in kandidaten if "directe_leaselast" in k[1].soort]
    in_leasetabel = [k for k in kandidaten if k[1].in_leasetabel and {"jaarlast", "afschrijving"} <= k[1].soort]
    # De voorrang van een regel bepaalt pas de keuze nadat alle bruikbare bedragen zijn vergeleken.
    bruikbaar = [b for plaats, r in uitdrukkelijk + in_leasetabel
                 if (b := _leaseregel(plaats, r, jaar, referentie)[0])]
    if bruikbaar:
        if not (keuze := _eens(bruikbaar)):
            raise _Tegenspraak("De toelichting op leases noemt verschillende jaarlasten op gebruiksrechten",
                               [t for termen in _per_bedrag((b.waarde, b.termen) for b in bruikbaar) for t in termen])
        _getoetst(keuze, staat, strijdig)
    gekozen = uitdrukkelijk or in_leasetabel
    if not gekozen:
        raise _Open("De toelichting op leases noemt geen eenduidige jaarlast op gebruiksrechten voor dit boekjaar")
    # Een regel onder de kop van een deel is een uitsplitsing als dezelfde last ook zonder zo'n kop staat.
    gekozen = [k for k in gekozen if not k[1].deel] or gekozen
    opgaven = [_leaseregel(plaats, r, jaar, referentie) for plaats, r in gekozen]
    if redenen := [reden for _, reden in opgaven if reden]:
        raise _Open(redenen[0], [_tabelterm(plaats, r, jaar, 0, abs(r.bedragen[jaar][0]), referentie)
                                 for plaats, r in gekozen if jaar in r.bedragen][:1])
    return _eens([b for b, _ in opgaven])


def _leaseregel(plaats, regel, jaar, referentie):
    """(de jaarlast uit één tabelregel, None), of (None, de reden waarom zij niet telt)."""
    if reden := regel.deel or regel.open.get(jaar):
        return None, f"De jaarlast op gebruiksrechten telt niet mee. {reden}"
    if "waardevermindering" in regel.soort and jaar not in regel.correcties:
        return None, ("De jaarlast op gebruiksrechten kan ook bijzondere waardeverminderingen bevatten. De publicatie "
                      "koppelt daar geen bedrag aan")
    bedrag, marge = abs(regel.bedragen[jaar][0]), regel.bedragen[jaar][3]
    verlies, terug, correctiemarge, voetnoot = regel.correcties.get(jaar) or (Decimal(0), Decimal(0), Decimal(0), None)
    termen = [_tabelterm(plaats, regel, jaar, -1, bedrag, referentie),
              *(_tabelterm(plaats, regel, jaar, teken, waarde, referentie, voetnoot)
                for waarde, teken in ((verlies, 1), (terug, -1)) if waarde)]
    return _Bedrag(bedrag - verlies + terug, marge + correctiemarge, termen), None


class _Staat(NamedTuple):
    last: _Bedrag
    lease: _Bedrag


def _uit_mutatiestaten(staten, jaar, valuta, referentie):
    """De last uit sluitende staten van materiële én immateriële activa, of None."""
    per_soort = {}
    for begrip, blok, staat in staten:
        if staat.jaar == jaar and staat.valuta == valuta:
            per_soort.setdefault(staat.soort, []).append(((begrip, blok), staat))

    def som(plaats, staat, teken, regels):
        # Alleen de opgetelde regels bepalen de marge; de leaselast heeft dus een andere dan de totale last.
        return _Bedrag(sum(r[0] for r in regels), sum(r[3] for r in regels), [
            _term(plaats, regel, f"{jaar} \u00b7 {staat.kolom}", staat.eenheid, {"gedrukt": gedrukt}, teken, bedrag, referentie)
            for bedrag, gedrukt, regel, _ in regels])

    def totaal(teken, regels_van):
        delen = []
        for soort in ("materieel", "immaterieel"):
            # Dezelfde staat kan in meer tekstblokken staan.
            if opgaven := [som(plaats, s, teken, regels) for plaats, s in per_soort.get(soort, ()) if (regels := regels_van(s))]:
                if not (keuze := _eens(opgaven)):
                    raise _Tegenspraak("De mutatiestaten noemen verschillende bedragen voor hetzelfde boekjaar",
                                       [[t, 0, extra] for termen in _per_bedrag((o.waarde, o.termen) for o in opgaven)
                                        for t, _, extra in termen])
                delen.append(keuze)
        return _Bedrag(sum(d.waarde for d in delen), sum(d.marge for d in delen), [t for d in delen for t in d.termen])

    # Ook staten die samen onvolledig zijn, kunnen elkaar tegenspreken.
    staat = _Staat(totaal(1, lambda s: (s.afschrijving,)), totaal(-1, lambda s: s.gebruiksrechten))
    # Zonder eigen regel voor gebruiksrechten is onbekend of die in het materiële totaal zitten.
    if len(per_soort) == 2 and any(s.gebruiksrechten for _, s in per_soort["materieel"]):
        return staat


def _getoetst(eigen, staat, reden):
    """Het gemelde bedrag, mits een sluitende mutatiestaat het niet tegenspreekt."""
    if staat and not eigen.gelijk(staat):
        raise _Tegenspraak(reden, [[t, 0, extra] for t, _, extra in eigen.termen + staat.termen])
    return eigen


def _last(posten, marges, tabelregels, staat, jaar, valuta, ref):
    """De afschrijvingen: de directe post, anders een sluitende tabel. De mutatiestaat vult alleen aan wat ontbreekt."""
    try:
        last = _directe_last(posten, marges, ref) or _totale_afschrijving(
            tabelregels, jaar, _groepstotaal(posten, marges, ref), valuta, ref)
    except _Tegenspraak:
        raise
    except _Open:
        if staat:
            return staat.last
        raise
    return _getoetst(last, staat and staat.last, "De gemelde afschrijvingen en de mutatiestaat spreken elkaar tegen. De "
                     "publicatie verklaart dat verschil niet")


def _uit_publicatie(pub, posten, marges, lees, sleutel):
    """(afschrijvingen, leaselast) uit één publicatie, elk als `_Deel`."""
    _, eind, valuta = sleutel
    jaar, ref = boekjaar(date.fromisoformat(eind)), pub.referentie
    try:
        staat = _uit_mutatiestaten(lees(mutatiestaten, pub, _IFRS["mutatiestaten"]), jaar, valuta, ref)
    except _Tegenspraak as fout:
        # Een direct bedrag past hooguit bij één van beide staten; de tegenspraak met de andere blijft dan staan.
        return _Deel(None, fout.bekend, fout), _Deel(None, [], fout)
    tabelregels = list(lees(tabellen, pub, _IFRS["toelichting_afschrijvingen"]))

    def deel(bepaal):
        try:
            bedrag = bepaal()
        except _Open as fout:
            return None, _Deel(None, fout.bekend, fout)
        return bedrag, _Deel(bedrag.waarde, bedrag.termen, None)

    def lease():
        try:
            return _leaselast(posten, marges, lees(tabellen, pub, _IFRS["toelichting_leases"]), staat and staat.lease, jaar,
                              valuta, ref)
        except _Open as fout:
            # De staat vult de leaselast alleen aan als zij ook de gebruikte afschrijvingen bevestigt.
            if staat and not fout.bekend and last and last.gelijk(staat.last):
                return staat.lease
            raise

    last, lastdeel = deel(lambda: _last(posten, marges, tabelregels, staat, jaar, valuta, ref))
    return lastdeel, deel(lease)[1]


def _ifrs(kas, passend, marges, bevestigd, lees):
    sleutel = kas["start"], kas["datum"], kas["valuta"]
    totaaltags = _IFRS["totaal_met_waardeverminderingen"]
    bekend = _bekende_totalen(passend, totaaltags)
    _toets_aankoop(kas, bekend)
    # Alleen een publicatie die zelf dezelfde aankoop meldt, betreft aantoonbaar dezelfde groep.
    gelezen = {pub: _uit_publicatie(pub, posten, marges[pub], lees, sleutel) for pub, posten in passend.items()
               if pub.referentie in bevestigd}
    volledig = laatste([pub for pub, delen in gelezen.items() if all(d.bedrag is not None for d in delen)])
    strijdig = [pub for pub, delen in gelezen.items() if any(d.strijdig for d in delen)]
    # Een tegenspraak vervalt alleen door een volledige publicatie die er aantoonbaar later is.
    bron = next((v for v in volledig if all(eerder(pub, v) for pub in strijdig)), None)
    if bron is None:
        # Per deel geeft de laatste publicatie met een tegenspraak, of anders met het meeste houvast, de reden.
        opties = [gelezen[pub] for pub in laatste(strijdig or gelezen)]
        last, lease = (max((delen[n] for delen in opties), key=lambda d: (d.strijdig, d.bedrag is not None, bool(d.termen)))
                       for n in (0, 1))
        fouten = sorted((d.fout for d in (last, lease) if d.fout), key=lambda f: not isinstance(f, _Tegenspraak))
        raise _Open(fouten[0].reden if fouten else
                    "Geen publicatie noemt zowel de afschrijvingen als de jaarlast op gebruiksrechten",
                    [[t, 0, extra] for t, _, extra in (last.termen or bekend) + lease.termen])
    (last, termen, _), (lease, leasetermen, _) = gelezen[bron]
    for pub, posten in passend.items():
        ander, anderelease = (d.bedrag for d in gelezen.get(pub, (_Deel(None, [], None),) * 2))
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
    if any(teken and "tabel" in extra for _, teken, extra in termen + leasetermen):
        kas["herkomst"]["vervanging"]["status"] = _UIT_TABEL
    kas["uitleg"]["vervanging"] = (
        "Alle afschrijvingen zonder bijzondere waardeverminderingen en terugnemingen, min de last op gebruiksrechten. "
        "Die activa zijn niet met deze kasuitgave gekocht. De volledige bruto aankoop omvat ook immateriële activa; "
        "hun afschrijvingen tellen daarom mee.")
    kas["met_immaterieel"] = True
