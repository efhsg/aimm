"""IFRS (ESEF): leases en rente staan los, en een eigen post telt alleen via de verankering of de rekenrelaties.

IAS 7 laat de plaats van betaalde rente en van ontvangen rente en dividend vrij. De opgave zelf wijst die plaats aan.
"""

from .... import koppeltabellen
from ....lezers.xbrl import IFRS, SRT, US_GAAP, voorvoegsel
from ...kasposten import (AANKOOP, ANDERS, KASSTROOM, ONTVANGEN, ONTVANGST, ONVERKLAARD, STRIJDIG, Begrippen,
                          Investeringen)

_IFRS, _KAS = koppeltabellen.ifrs("ondernemingen")["kasposten"], KASSTROOM[True]
_MATERIEEL, _IMMATERIEEL = _IFRS["materieel"], _IFRS["immaterieel"]
_BRUTO = {_MATERIEEL, _IMMATERIEEL}
_BREDE_AANKOOP = _IFRS["brede_aankoop"]
_OVERIGE_AANKOPEN, _FINANCIEEL = set(_IFRS["overige_aankopen"]), set(_IFRS["financiele_aankopen"])
# Deze kasstromen betreffen bedrijven of financiële beleggingen, geen bedrijfsmiddelen.
_ANDERE = _OVERIGE_AANKOPEN | _FINANCIEEL
_ONTVANGSTEN = set(_IFRS["ontvangsten"])
_VERKOOP_BEDRIJF, _SALDO = _IFRS["verkoop_bedrijf"], _IFRS["overig_investeringssaldo"]
_INSTROOM, _UITSTROOM = _IFRS["investeringsinstroom"], _IFRS["investeringsuitstroom"]
_AANKOPEN = _BRUTO | {_BREDE_AANKOOP}
_RENTE_EN_DIVIDEND = {*_IFRS["rente_ontvangen"], *_IFRS["dividend_ontvangen"]}
_STANDAARD = {IFRS, US_GAAP, SRT}
_BEGRIPPEN = Begrippen(frozenset(_AANKOPEN), frozenset(_ANDERE), frozenset(_ONTVANGSTEN), _SALDO)


def ifrs(opgave):
    opgave.neem("leases", _IFRS["leases"])
    _rente(opgave)
    opgave.neem_eerste("beloning", _IFRS["beloning"])
    investeringen = _investeringen(opgave)
    _ontvangen(opgave, investeringen.delen)
    # Pas nu staat vast welke rente en welk dividend al in de operationele kasstroom zitten.
    if "investeringen" in opgave.grenzen and (extra := _extra_ontvangsten(investeringen.onverklaard, opgave)):
        opgave.grenzen["investeringen"]["extra_ontvangsten"] = extra


def _rente(opgave):
    lease, financiering, operationeel = _IFRS["leases"], _IFRS["rente_financiering"], _IFRS["rente_operationeel"]
    if financiering not in opgave.posten and operationeel in opgave.posten:
        opgave.neem("rente", operationeel, verwerkt=True)
        return
    opgave.neem("rente", financiering)
    # Zonder afgetrokken leasebetaling kan leaserente in de betaalde rente niet dubbel tellen.
    if "rente" in opgave.bedragen and not all(opgave.financiering.get(t) == -1 for t in (
            (lease, financiering) if "leases" in opgave.bedragen else (financiering,))):
        del opgave.bedragen["rente"]
        opgave.ontbreekt["rente"] = "Leningrente niet afzonderlijk van de leasebetaling bevestigd"


def _investeringen(opgave):
    posten, ankers = opgave.posten, opgave.ankers
    inv = Investeringen(opgave, _BEGRIPPEN, _MATERIEEL, _IMMATERIEEL, _BRUTO, _kandidaten(posten, ankers))
    # Ook een gedeeltelijke of tegenstrijdige verankering is een melding.
    # Een tweede opgave mag haar niet stilzwijgend vervangen.
    if _SALDO in posten or _BREDE_AANKOOP in posten or any(t in posten and deel in _BRUTO for t, deel in ankers):
        opgave.gemeld.add("investeringen")
    inv.deel_in(lambda tag, gewicht, waarde: _soort(inv, tag, gewicht, waarde))
    if inv.aankopen and len(inv.aankopen) == 1 and _gecombineerd(inv.aankopen[0], ankers):
        opgave.gecombineerd = True
        inv.vereist = inv.aankopen

    if not inv.kandidaten and (aankoop := _kapitaaluitgave(inv.staat, ankers)):
        opgave.uitleg["investeringen"] = ("Kapitaaluitgaven volgens de XBRL-kasstroomstaat, exclusief financiële "
                                          "beleggingen.")
        inv.neem([aankoop])
    elif reden := inv.reden_open():
        inv.houd_open(_nadere_reden(inv) or reden, _materieel_bekend(inv.aankopen or (), ankers),
                      {_BREDE_AANKOOP} & posten.keys())
    else:
        inv.neem(inv.aankopen)
    return inv


def _nadere_reden(inv):
    """De reden voor een open totaal als de publicatie die zelf aanwijst, of None."""
    opgave, ankers = inv.opgave, inv.opgave.ankers
    # Een breed subtotaal voor voortgezette activiteiten mag nooit van
    # de groepskasstroom worden afgetrokken. Bewaar wel de vindplaats.
    if (_BREDE_AANKOOP in opgave.posten and not opgave.voortgezet and any(
            s.get(_KAS["investeringen_voortgezet"], {}).get(_BREDE_AANKOOP) == -1 for _, s in opgave.staten.values())):
        return "De aankooppost betreft voortgezette activiteiten, de operationele kasstroom de hele groep"
    # Volgens de verankering één post voor overnames en voor immateriële activa.
    if "materieel" in opgave.bedragen and any(
            {smal for breed, smal in ankers if breed == t} & _OVERIGE_AANKOPEN and (t, _IMMATERIEEL) in ankers
            for t in inv.delen or ()):
        return ("Overnames en aankopen van immateriële activa staan samen in één post. "
                "De afzonderlijke aankoop van materiële activa is wel bekend")


def _kandidaten(posten, ankers):
    """Zoek in de hele opgave, ook buiten de rekenstaat van het investeringssaldo."""
    tags = posten.keys() & _BRUTO
    tags.update(smal for breed, smal in ankers if breed in _BRUTO and smal in posten)
    tags.update(smal for breed, smal in ankers if breed == _BREDE_AANKOOP
                and smal in posten and _gecombineerd(smal, ankers))
    return tags


def _soort(inv, tag, gewicht, waarde):
    """Wat een post is: volgens de koppeltabel, en voor een eigen post volgens de verankering, niet op naam."""
    ankers = inv.opgave.ankers
    if tag == _VERKOOP_BEDRIJF and gewicht == 1:
        return ANDERS
    if soort := inv.standaardsoort(tag, gewicht, waarde):
        return soort
    boven = {breed for breed, smal in ankers if smal == tag}
    if tag in inv.kandidaten:
        eenduidig = inv.kandidaten == {tag} if _gecombineerd(tag, ankers) else tag in _BRUTO or boven <= _BRUTO
        return AANKOOP if eenduidig else STRIJDIG
    if _andere_kasstroom(tag, gewicht, waarde, ankers):
        return ANDERS
    # Alleen een ontvangst kan geen aankoop verbergen; een uitgaande betaling blijft onzeker.
    if _binnen_andere_kasstroom(tag, ankers):
        return ONTVANGST if boven & _RENTE_EN_DIVIDEND else ANDERS
    if (boven and boven <= {_SALDO, _INSTROOM} and not any(breed == tag for breed, _ in ankers)
            and gewicht * waarde >= 0):
        return ONTVANGST if gewicht * waarde > 0 else ANDERS
    # Ook een positief of nul eigen saldo kan aankopen en verkopen bevatten.
    return ONVERKLAARD


def _gecombineerd(tag, ankers):
    # De onderneming plaatst één betaling tussen het brede IFRS-begrip
    # en precies beide soorten bedrijfsmiddelen. Alleen de naam volstaat niet.
    return (voorvoegsel(tag) != IFRS
            and {breed for breed, smal in ankers if smal == tag} == {_BREDE_AANKOOP}
            and {smal for breed, smal in ankers if breed == tag} == _BRUTO)


def _materieel_bekend(aankopen, ankers):
    """De aankopen bevatten een herkenbare aankoop van materiële activa."""
    return any(t == _MATERIEEL or _gecombineerd(t, ankers) or (_MATERIEEL, t) in ankers for t in aankopen)


def _andere_kasstroom(tag, gewicht, waarde, ankers):
    delen = {smal for breed, smal in ankers if breed == tag}
    boven = {breed for breed, smal in ankers if smal == tag}
    saldo = _KAS["investeringen"]
    if not delen or not boven or voorvoegsel(tag) == IFRS:
        return False
    if gewicht == 1 and waarde >= 0 and boven <= {saldo, _INSTROOM, _IFRS["brede_verkoop"]}:
        return delen <= _ONTVANGSTEN | {_VERKOOP_BEDRIJF}
    if gewicht == -1 and boven <= {saldo, _UITSTROOM}:
        return delen <= _ANDERE
    return False


def _binnen_andere_kasstroom(tag, ankers):
    """Een eigen post die volgens de verankering geheel binnen een bekende andere kasstroom valt."""
    boven = {breed for breed, smal in ankers if smal == tag}
    andere = _ANDERE | _ONTVANGSTEN | {_VERKOOP_BEDRIJF}
    return bool(boven & andere) and boven <= andere | {_KAS["investeringen"], _INSTROOM, _UITSTROOM} and not any(
        breed == tag and smal in _AANKOPEN for breed, smal in ankers)


def _alleen_uitstroom(tag, ankers):
    """Een post die geen ontvangen rente of dividend kan bevatten: een standaardpost voor iets anders, of een eigen
    post die de verankering alleen aan betalingen koppelt."""
    if voorvoegsel(tag) in _STANDAARD:
        return True
    betalingen = _AANKOPEN | _ANDERE | {_IFRS["overige_vaste_activa"]}
    boven = {breed for breed, smal in ankers if smal == tag}
    onder = {smal for breed, smal in ankers if breed == tag}
    return bool(boven & (betalingen | {_UITSTROOM})) or bool(onder) and onder <= betalingen


def _extra_ontvangsten(onzeker, opgave):
    """Waarom een niet ingedeelde post nog extra ontvangen rente of dividend kan bevatten, of None."""
    mogelijk = [t for t in onzeker if not _alleen_uitstroom(t, opgave.ankers)]
    # Een ontvangst in de operationele kasstroom of een volledig gemelde post staat niet nog eens in een andere post.
    soorten = [naam for veld, naam in ONTVANGEN.items()
               if veld not in opgave.verwerkt and _IFRS[veld][0] not in opgave.posten]
    if mogelijk and soorten:
        return (f"Een niet ingedeelde investeringskasstroom kan ook {' of '.join(soorten)} bevatten")


def _kapitaaluitgave(staat, ankers):
    """Eén gecombineerde aankoopregel in de gecontroleerde IFRS-kasstroomstaat."""
    saldo = _KAS["investeringen"]
    activa = _IFRS["overige_vaste_activa"]
    bedrijfsmiddelen = _BREDE_AANKOOP
    financieel = set(_IFRS["financieel_naast_kapitaaluitgaven"])

    def aankoop(tag):
        delen = staat.get(tag)
        if not delen:
            # Een eigen begrip moet door de taxonomie aan aankopen van vaste activa zijn gekoppeld.
            inhoud = {smal for breed, smal in ankers if breed == tag}
            if (voorvoegsel(tag) != IFRS and (saldo, tag) in ankers and bedrijfsmiddelen in inhoud
                    and inhoud.isdisjoint(financieel | _OVERIGE_AANKOPEN)):
                return tag
        elif (activa in delen and len(delen) > 1 and delen.keys() - {activa} <= financieel
              and all(w == 1 for w in delen.values()) and activa not in staat):
            # Het bredere totaal bevat ook financiële beleggingen. Neem alleen de gerapporteerde aankoop.
            return activa

    # De rekenrelaties of de verankering wijzen de aankoopregel aan, niet de naam.
    uitgaven = [a for t, w in staat.get(saldo, {}).items() if w == -1 and (a := aankoop(t))]
    if len(uitgaven) == 1:
        return uitgaven[0]


def _ontvangen(opgave, delen):
    """Ontvangen rente en dividend: buiten de operationele kasstroom, erin, of onbekend.

    IAS 7.31 vraagt elk afzonderlijk te tonen. Een uitgesplitste investeringskasstroom zonder zo'n post
    toont dan dat er buiten de operationele kasstroom geen staat; een ontvangst in een niet in te delen
    post valt onder het voorbehoud van die posten.
    """
    for veld, naam in ONTVANGEN.items():
        buiten = [t for t in _IFRS[veld] if t in opgave.posten]
        binnen = [t for t in _IFRS[veld + "_operationeel"] if t in opgave.posten]
        if len(buiten) > 1 and not all(delen and delen.get(t) == 1 for t in buiten):
            opgave.ontbreekt[veld] = "Meer dan één post; onzeker of de ene de andere bevat"
        elif buiten:
            opgave.neem(veld, *buiten)
        elif binnen:
            opgave.neem(veld, *binnen, verwerkt=True)
        elif delen:
            opgave.bedragen[veld] = "0"
            opgave.uitleg[veld] = (f"Geen {naam} buiten de operationele kasstroom: de uitgesplitste "
                                   "investeringskasstroom toont geen afzonderlijke post.")
            opgave.herkomst[veld] = {"strategie": "niet_in_uitgesplitste_investeringskasstroom"}
        else:
            opgave.ontbreekt[veld] = f"Onbekend of {naam} al in de operationele kasstroom zit"
