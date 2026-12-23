"""Classificeer en controleer de kasuitgaven binnen één publicatie."""

from decimal import Decimal

from .. import koppeltabellen
from ..gedeeld import segmentstaat
from ..lezers.xbrl import IFRS, SRT, US_GAAP, voorvoegsel
from ..xbrl import controleer_bedragen, verslagnaam

_IFRS = koppeltabellen.ifrs("ondernemingen")["kasposten"]
_US = koppeltabellen.us_gaap("ondernemingen")["kasposten"]
_IFRS_KAS = koppeltabellen.ifrs("ondernemingen")["kasstroom"]
_US_KAS = koppeltabellen.us_gaap("ondernemingen")["kasstroom"]
_OVERIG_US = _US["overige_investeringen"]


# Deze kasstromen betreffen bedrijven of financiële beleggingen, geen bedrijfsmiddelen.
_OVERIGE_AANKOPEN = {*_IFRS["overige_aankopen"], *_US["overige_aankopen"]}
_ONTVANGSTEN = {*_IFRS["ontvangsten"], *_US["ontvangsten"]}
_VERKOOP_BEDRIJF = _IFRS["verkoop_bedrijf"]
_OVERIG_SALDO = _IFRS["overig_investeringssaldo"]
# Een algemeen saldo van overige investeringskasstromen telt niet mee en blokkeert niet.
_ALGEMEEN_SALDO = {_OVERIG_SALDO, _OVERIG_US}


_MATERIEEL = _IFRS["materieel"]
_IMMATERIEEL = _IFRS["immaterieel"]
_IFRS_BRUTO = {_MATERIEEL, _IMMATERIEEL}
_BREDE_AANKOOP = _IFRS["brede_aankoop"]
_FINANCIEEL = set(_IFRS["financiele_aankopen"])
_INSTROOM, _UITSTROOM = _IFRS["investeringsinstroom"], _IFRS["investeringsuitstroom"]
_BEDRIJFSMIDDELEN_US = _US["bedrijfsmiddelen"]
_AANKOPEN = _IFRS_BRUTO | {_BREDE_AANKOOP, _US["materieel"], _US["immaterieel"], _BEDRIJFSMIDDELEN_US}
_RENTE_EN_DIVIDEND = {*_IFRS["rente_ontvangen"], *_IFRS["dividend_ontvangen"]}
_STANDAARD = {IFRS, US_GAAP, SRT}

_KAN_AANKOOP_ZIJN = "Een andere investeringskasstroom kan aankopen van bedrijfsmiddelen bevatten"
_GEEN_AANKOOP = "De publicatie meldt geen afzonderlijke aankoop van bedrijfsmiddelen"
_NIET_INGEDEELD = ("De publicatie laat niet zien welk deel van deze post een aankoop van bedrijfsmiddelen is. "
                   "Daarom telt zij niet mee")


def _gecombineerd(tag, bruto, ankers):
    # De onderneming plaatst één betaling tussen het brede IFRS-begrip
    # en precies beide soorten bedrijfsmiddelen. Alleen de naam volstaat niet.
    return (bruto == _IFRS_BRUTO and voorvoegsel(tag) != IFRS
            and {breed for breed, smal in ankers if smal == tag} == {_BREDE_AANKOOP}
            and {smal for breed, smal in ankers if breed == tag} == bruto)


def _bevestigd_in_segmentstaat(staten, aankoop, waarden, delen):
    # Dezelfde standaardpost voor de groep moet ook de kapitaaluitgaven
    # in de afzonderlijke toelichting dragen. De som is alleen een tegenproef.
    if not delen or len({lid[0] for lid in delen}) < 2:
        return False
    if any(v is None or v < 0 or (len(lid) > 1 and lid[:1] in delen) for lid, v in delen.items()):
        return False
    totaal = sum(delen.values())
    if totaal <= 0 or waarden != {totaal}:
        return False
    # Een toelichting per segment: de presentatie toont de segmentas.
    for presentatie, _ in staten.values():
        if segmentstaat(presentatie):
            for kinderen in presentatie.values():
                regels = {t for t, _, _ in kinderen}
                if aankoop in regels and _US["afschrijving"] in regels:
                    return True
    return False


def _andere_kasstroom(tag, gewicht, waarde, ankers):
    delen = {smal for breed, smal in ankers if breed == tag}
    boven = {breed for breed, smal in ankers if smal == tag}
    saldo = _IFRS_KAS["investeringen"]
    if not delen or not boven or voorvoegsel(tag) == IFRS:
        return False
    if gewicht == 1 and waarde >= 0 and boven <= {saldo, _INSTROOM, _IFRS["brede_verkoop"]}:
        return delen <= _ONTVANGSTEN | {_VERKOOP_BEDRIJF}
    if gewicht == -1 and boven <= {saldo, _UITSTROOM}:
        return delen <= _OVERIGE_AANKOPEN | _FINANCIEEL
    return False


def _binnen_andere_kasstroom(tag, ankers):
    """Een eigen post die volgens de verankering geheel binnen een bekende andere kasstroom valt."""
    boven = {breed for breed, smal in ankers if smal == tag}
    andere = _OVERIGE_AANKOPEN | _FINANCIEEL | _ONTVANGSTEN | {_VERKOOP_BEDRIJF}
    return bool(boven & andere) and boven <= andere | {_IFRS_KAS["investeringen"], _INSTROOM, _UITSTROOM} and not any(
        breed == tag and smal in _AANKOPEN for breed, smal in ankers)


def _alleen_uitstroom(tag, ankers):
    """Een post die geen ontvangen rente of dividend kan bevatten: een standaardpost voor iets anders, of een eigen
    post die de verankering alleen aan betalingen koppelt."""
    if voorvoegsel(tag) in _STANDAARD:
        return True
    betalingen = _AANKOPEN | _OVERIGE_AANKOPEN | _FINANCIEEL | {_IFRS["overige_vaste_activa"]}
    boven = {breed for breed, smal in ankers if smal == tag}
    onder = {smal for breed, smal in ankers if breed == tag}
    return bool(boven & (betalingen | {_UITSTROOM})) or bool(onder) and onder <= betalingen


def _extra_ontvangsten(onzeker, posten, verwerkt, ankers):
    """Waarom een niet ingedeelde post nog extra ontvangen rente of dividend kan bevatten, of None."""
    mogelijk = [t for t in onzeker if not _alleen_uitstroom(t, ankers)]
    # Een ontvangst in de operationele kasstroom of een volledig gemelde post staat niet nog eens in een andere post.
    soorten = [naam for veld, naam in _ONTVANGEN.items() if veld not in verwerkt and _IFRS[veld][0] not in posten]
    if mogelijk and soorten:
        return (f"Een niet ingedeelde investeringskasstroom kan ook {' of '.join(soorten)} bevatten")


def _investeringsposten(posten, bruto, ankers):
    """Zoek in de hele opgave, ook buiten de rekenstaat van het investeringssaldo."""
    tags = posten.keys() & bruto
    tags.update(smal for breed, smal in ankers if breed in bruto and smal in posten)
    tags.update(smal for breed, smal in ankers if breed == _BREDE_AANKOOP
                and smal in posten and _gecombineerd(smal, bruto, ankers))
    return tags


def _investeringen(delen, posten, bruto, kandidaten, ankers):
    """Onderscheid aankopen, aantoonbaar andere kasstromen en onverklaarde posten.

    Geeft (aankopen of None, onverklaarde posten, niet in te delen ontvangsten); None betekent:
    niet eenduidig ingedeeld. Elke post wordt beoordeeld, zodat de onverklaarde posten ook bij
    een open totaal en in elke volgorde vindbaar blijven. Een niet in te delen ontvangst is een
    ontvangst die alleen onder het algemene saldo valt, of het positieve algemene saldo zelf.
    """
    aankopen = []
    # De posten die het totaal onzeker maken; ze tellen niet mee maar blijven vindbaar.
    onverklaard = []
    ontvangsten = {}
    eenduidig = True
    for tag, gewicht in delen.items():
        if tag in _ALGEMEEN_SALDO and gewicht * next(iter(posten[tag])) > 0:
            ontvangsten[tag] = gewicht
        if (tag in _OVERIGE_AANKOPEN | _FINANCIEEL | _ALGEMEEN_SALDO
                or (tag == _VERKOOP_BEDRIJF and gewicht == 1)):
            continue
        if tag in _ONTVANGSTEN and tag not in kandidaten:
            if gewicht != 1:
                eenduidig = False
            elif next(iter(posten[tag])) < 0:
                # Een negatieve ontvangst is per saldo een betaling.
                onverklaard.append(tag)
            continue
        if tag not in kandidaten:
            if _andere_kasstroom(tag, gewicht, next(iter(posten[tag])), ankers):
                continue
            # Volgens de verankering een deel van het algemene saldo, niet op naam. Alleen een
            # ontvangst kan geen aankoop verbergen; een uitgaande betaling blijft onzeker.
            boven = {breed for breed, smal in ankers if smal == tag}
            if _binnen_andere_kasstroom(tag, ankers):
                if boven & _RENTE_EN_DIVIDEND:
                    ontvangsten[tag] = gewicht
                continue
            if (boven and boven <= _ALGEMEEN_SALDO | {_INSTROOM} and not any(breed == tag for breed, _ in ankers)
                    and gewicht * next(iter(posten[tag])) >= 0):
                if gewicht * next(iter(posten[tag])) > 0:
                    ontvangsten[tag] = gewicht
                continue
            # Ook een positief of nul eigen saldo kan aankopen en verkopen bevatten.
            onverklaard.append(tag)
        elif gewicht != -1:
            eenduidig = False
        elif _gecombineerd(tag, bruto, ankers):
            if kandidaten != {tag}:
                eenduidig = False
            aankopen.append(tag)
        elif tag not in bruto and any(breed not in bruto for breed, smal in ankers if smal == tag):
            eenduidig = False
        else:
            aankopen.append(tag)
    return (aankopen if eenduidig else None), onverklaard, ontvangsten


def vaste_aankoop(kas):
    """De volledige bruto aankopen of anders hun ondergrens, of None."""
    bedrag = kas["bedragen"].get("investeringen") or kas["grenzen"].get("investeringen", {}).get("bedrag")
    return None if bedrag is None else Decimal(bedrag)


def _materieel_bekend(aankopen, bruto, ankers):
    """De aankopen bevatten een herkenbare aankoop van materiële activa."""
    materieel = {_MATERIEEL, _US["materieel"], _BEDRIJFSMIDDELEN_US}
    return any(t in materieel or _gecombineerd(t, bruto, ankers)
               or any(breed in materieel and smal == t for breed, smal in ankers) for t in aankopen)


def _kapitaaluitgave(staat, ankers):
    """Eén gecombineerde aankoopregel in de gecontroleerde IFRS-kasstroomstaat."""
    saldo = _IFRS_KAS["investeringen"]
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


def _kasstaat(posten, staten, feiten, stromen, soort, bruto=(), voortgezet=False):
    """De uitsplitsing van een van de kasstromen, of None als haar opbouw niet vaststaat."""
    totaal, vervolg = stromen[soort], stromen[soort + "_voortgezet"]
    # Een apart subtotaal voor voortgezette activiteiten moet zelf de aftrekken dragen.
    if any(vervolg in staat for _, staat in staten.values()):
        if not voortgezet and posten.get(vervolg) != posten.get(totaal):
            return None
        totaal = vervolg
    elif voortgezet:
        return None
    return _uitsplitsing(posten, staten, feiten, totaal, bruto)


def _uitsplitsing(posten, staten, feiten, totaal, bruto):
    # Alleen de rekenrelaties van de publicatie tonen de uitsplitsing van een kastotaal.
    rollen = [staat for _, staat in staten.values() if totaal in staat]
    if not rollen and totaal not in posten:
        return {}, (), {}
    if not rollen:
        return None

    # Volg bij investeringen ook saldi die per saldo nul of positief zijn.
    # Controleer elke tak, maar tel onder een gerapporteerde bruto-aankoop
    # de specificatie niet opnieuw mee.
    staat, geordend, regels = {}, {}, {}
    stapel = [(totaal, 1, False)]
    while stapel:
        tag, teken, gedekt = stapel.pop()
        waarden = posten.get(tag, ())
        if tag in geordend or len(waarden) != 1 or None in waarden:
            # Ook een kring of twee routes naar dezelfde betaling zijn onzeker.
            return None
        geordend[tag] = feiten.get(tag, (next(iter(waarden)), 0))
        delen = None
        if bruto or tag == totaal:
            delen = rollen[0].get(tag)
            if any(rol.get(tag) != delen for rol in rollen[1:]):
                return None
            if not delen and tag not in bruto and any(tag in s for _, s in staten.values()):
                # Een losse specificatie in een andere rol hoort niet vanzelf bij deze staat.
                return None
        if not gedekt and (not delen or tag in bruto):
            regels[tag] = teken
        if delen:
            staat[tag] = delen
            for deel, gewicht in delen.items():
                if gewicht not in (-1, 1):
                    return None
                stapel.append((deel, teken * gewicht, gedekt or tag in bruto))

    if not controleer_bedragen(staat, geordend.keys(), posten, geordend):
        # Ook een specificatie onder een brutopost is al verantwoord.
        return regels, geordend.keys(), staat


def _niet_opgeteld(gemeld, aankopen, reden, ankers):
    """De herkomst bij een open bedrag of een ondergrens: wat telt en waarom de overige posten niet.

    Bij een open bedrag staan hier alleen standaardposten en eigen posten die de publicatie eraan verankert. Een
    andere post die het bedrag onzeker maakt, blijft als bronpost zonder teken vindbaar. Een ondergrens noemt elke
    post die niet is opgeteld.
    """
    niet = []
    for tag, waarde in gemeld.items():
        verankerd = tag in _AANKOPEN or any(tag in paar and not _AANKOPEN.isdisjoint(paar) for paar in ankers)
        if tag not in aankopen and (aankopen or verankerd):
            niet.append([tag, 0, {"waarde": waarde, "reden": reden if tag in _AANKOPEN and not aankopen
                                  else _NIET_INGEDEELD}])
    return {**({"termen": [[t, 1] for t in aankopen]} if aankopen else {}), "niet_gebruikt": niet}


_NIET_NEGATIEF = {"investeringen", "leases", "rente", "rente_ontvangen", "dividend_ontvangen"}
_ONTVANGEN = {"rente_ontvangen": "ontvangen rente", "dividend_ontvangen": "ontvangen dividend"}


def _ontvangen(neem, posten, delen, bedragen, ontbreekt, uitleg, herkomst, verwerkt):
    """Ontvangen rente en dividend onder IFRS: buiten de operationele kasstroom, erin, of onbekend.

    IAS 7.31 vraagt elk afzonderlijk te tonen. Een uitgesplitste investeringskasstroom zonder zo'n post
    toont dan dat er buiten de operationele kasstroom geen staat; een ontvangst in een niet in te delen
    post valt onder het voorbehoud van die posten.
    """
    for veld, naam in _ONTVANGEN.items():
        buiten = [t for t in _IFRS[veld] if t in posten]
        binnen = [t for t in _IFRS[veld + "_operationeel"] if t in posten]
        if len(buiten) > 1 and not all(delen and delen.get(t) == 1 for t in buiten):
            ontbreekt[veld] = "Meer dan één post; onzeker of de ene de andere bevat"
        elif buiten:
            neem(veld, *buiten)
        elif binnen:
            neem(veld, *binnen, verwerkt=True)
            verwerkt.add(veld)
        elif delen:
            bedragen[veld] = "0"
            uitleg[veld] = (f"Geen {naam} buiten de operationele kasstroom: de uitgesplitste "
                            "investeringskasstroom toont geen afzonderlijke post.")
            herkomst[veld] = {"strategie": "niet_in_uitgesplitste_investeringskasstroom"}
        else:
            ontbreekt[veld] = f"Onbekend of {naam} al in de operationele kasstroom zit"


def _niet_in_te_delen(ontvangsten, posten, bedragen, bronnen, ontbreekt, herkomst):
    """Ontvangsten die de indeling niet kan toewijzen. Ze tellen niet mee, maar begrenzen de conclusie."""
    veld = "overige_ontvangsten"
    if ontvangsten is None:
        ontbreekt[veld] = "De investeringskasstroom is niet eenduidig uitgesplitst"
        return
    waarden = {t: next(iter(posten[t])) for t in ontvangsten}
    bedragen[veld] = str(sum(w * waarden[t] for t, w in ontvangsten.items()))
    bronnen[veld] = {t: str(v) for t, v in waarden.items()}
    # Het gewicht is een XBRL-rekengewicht van ±1; als teken in de herkomst is het een int (JSON).
    herkomst[veld] = {"strategie": "niet_in_te_delen_ontvangsten",
                      "termen": [[t, int(w)] for t, w in ontvangsten.items()]}


def _kas(pub, sleutel, opties, ankers_per_publicatie, segmenten_per_publicatie):
    start, datum, valuta = sleutel
    posten, staten, feiten = opties[pub, sleutel]
    ankers = (ankers_per_publicatie or {}).get(pub, ())
    ifrs = bool(pub.verslagperiode)
    stromen = _IFRS_KAS if ifrs else _US_KAS
    kas = stromen["operationeel"]
    voortgezet = kas not in posten and stromen["operationeel_voortgezet"] in posten
    basis = "Voortgezette activiteiten" if voortgezet else "Hele groep"
    bedragen, bronnen, ontbreekt, uitleg, herkomst = {}, {}, {}, {}, {}
    # De posten die al in de operationele kasstroom zitten en daarom als nul meetellen.
    verwerkt = set()

    gemeld = set()

    def neem(veld, *tags, verwerkt=False):
        if not all(t in posten for t in tags):
            ontbreekt[veld] = "Geen afzonderlijke XBRL-post"
            return
        gemeld.add(veld)
        waarden = [next(iter(posten[t])) if len(posten[t]) == 1 else None for t in tags]
        if any(v is None or (veld in _NIET_NEGATIEF and v < 0) for v in waarden):
            ontbreekt[veld] = "Tegenstrijdig of ongeldig bedrag"
            return
        bronnen[veld] = {t: str(v) for t, v in zip(tags, waarden)}
        bedragen[veld] = "0" if verwerkt else str(sum(waarden))
        if verwerkt:
            uitleg[veld] = "Al betaald uit de operationele kasstroom."
            # Het feit verklaart de nul; het telt niet mee.
            herkomst[veld] = {"strategie": "al_in_operationele_kasstroom", "termen": [[t, 0] for t in tags]}
        elif len(tags) > 1:
            herkomst[veld] = {"strategie": "som_van_posten", "termen": [[t, 1] for t in tags]}

    if voortgezet:
        kas = stromen["operationeel_voortgezet"]
    neem("operationeel", kas)

    def controle(soort, bruto=()):
        return _kasstaat(posten, staten, feiten, stromen, soort, bruto, voortgezet)

    financieringsposten, _, _ = controle("financiering") or ({}, (), {})
    if ifrs:
        materieel, immaterieel = _MATERIEEL, _IMMATERIEEL
        lease = _IFRS["leases"]
        neem("leases", lease)
        financiering = _IFRS["rente_financiering"]
        operationeel = _IFRS["rente_operationeel"]
        if financiering in posten or operationeel not in posten:
            neem("rente", financiering)
            # Zonder afgetrokken leasebetaling kan leaserente in de betaalde rente niet dubbel tellen.
            if "rente" in bedragen and not all(financieringsposten.get(t) == -1 for t in
                                               ((lease, financiering) if "leases" in bedragen else (financiering,))):
                del bedragen["rente"]
                ontbreekt["rente"] = "Leningrente niet afzonderlijk van de leasebetaling bevestigd"
        else:
            neem("rente", operationeel, verwerkt=True)
            verwerkt.add("rente")
    else:
        materieel, immaterieel = _US["materieel"], _US["immaterieel"]
        neem("leases", _US["leases"])
        # US GAAP verwerkt betaalde rente en operationele leases al in de bedrijfsvoering.
        bedragen["rente"] = "0"
        uitleg["rente"] = "Onder US GAAP valt betaalde rente in de operationele kasstroom."
        herkomst["rente"] = {"strategie": "rente_in_operationele_kasstroom"}
        # ASC 230-10-45-16(b): ontvangen rente en dividend horen bij de operationele kasstroom.
        for veld, naam in _ONTVANGEN.items():
            bedragen[veld] = "0"
            uitleg[veld] = f"Onder US GAAP valt {naam} in de operationele kasstroom (ASC 230-10-45-16)."
            herkomst[veld] = {"strategie": "ontvangst_in_operationele_kasstroom"}
        verwerkt.update(("rente", *_ONTVANGEN))
    # De eerste gemelde post in de volgorde van de tabel, anders de laatste als ontbrekend.
    beloning = (_IFRS if ifrs else _US)["beloning"]
    neem("beloning", next((t for t in beloning if t in posten), beloning[-1]))
    bruto = {materieel, immaterieel}
    if not ifrs and _BEDRIJFSMIDDELEN_US in posten:
        # Dit begrip omvat materiële activa, software en andere immateriële activa.
        bruto.add(_BEDRIJFSMIDDELEN_US)
        if materieel not in posten:
            materieel = _BEDRIJFSMIDDELEN_US
    kandidaten = _investeringsposten(posten, bruto, ankers)
    # Ook een gedeeltelijke of tegenstrijdige verankering is een melding.
    # Een tweede opgave mag haar niet stilzwijgend vervangen.
    if (kandidaten or _OVERIG_SALDO in posten or _BREDE_AANKOOP in posten
            or any(t in posten and deel in bruto for t, deel in ankers)):
        gemeld.add("investeringen")
    delen, verantwoord, staat = controle("investeringen", bruto) or (None, (), {})
    direct = [materieel, immaterieel] if immaterieel in posten else [materieel]
    investeringen, onverklaard, ontvangsten = None, [], None
    grenzen = {}
    if delen:
        beleggingen = _US["beleggingen"]
        if (not ifrs and delen.get(beleggingen) == -1 and kandidaten == {materieel}
                and segmenten_per_publicatie and _bevestigd_in_segmentstaat(
                    staten, materieel, posten[materieel], segmenten_per_publicatie(pub).get((sleutel, materieel)))):
            delen = {t: w for t, w in delen.items() if t != beleggingen}
            uitleg["investeringen"] = ("De toelichting over kapitaaluitgaven per segment bevestigt de aankooppost. "
                                      "Het saldo van beleggingen is niet meegeteld.")
        investeringen, onverklaard, ontvangsten = _investeringen(delen, posten, bruto, kandidaten, ankers)
    elif delen == {} and not voortgezet and immaterieel in posten:
        # Zonder investeringsstaat blijven twee rechtstreeks gerapporteerde standaardposten bruikbaar.
        investeringen = direct
        verantwoord = direct
    if ifrs and not kandidaten and (aankoop := _kapitaaluitgave(staat, ankers)):
        investeringen = [aankoop]
        uitleg["investeringen"] = "Kapitaaluitgaven volgens de XBRL-kasstroomstaat, exclusief financiële beleggingen."
    elif onverklaard and investeringen is not None:
        ontbreekt["investeringen"] = _KAN_AANKOOP_ZIJN if investeringen else _GEEN_AANKOOP
    elif not investeringen or (not set(direct).issubset(investeringen)
                               and not (len(investeringen) == 1 and _gecombineerd(investeringen[0], bruto, ankers))):
        ontbreekt["investeringen"] = ("Investeringen voor voortgezette activiteiten niet bevestigd"
                                      if voortgezet else "Niet alle investeringsuitgaven zijn eenduidig ingedeeld")
    elif any(posten[tag] != {0} for tag in kandidaten.difference(verantwoord)):
        ontbreekt["investeringen"] = "Onzeker of afzonderlijk gemelde investeringen al zijn inbegrepen"
    if "investeringen" in ontbreekt and delen and investeringen:
        # De eenduidige aankopen staan vast. Wat daarnaast nog een aankoop kan zijn, maakt ze een ondergrens.
        buiten = {t for t in kandidaten.difference(verantwoord) if posten[t] != {0}}
        onzeker = sorted({*onverklaard, *buiten})
        bedragen_ = [next(iter(posten[t])) for t in investeringen]
        if onzeker and _materieel_bekend(investeringen, bruto, ankers) and min(bedragen_) >= 0:
            grenzen["investeringen"] = {"soort": "minstens", "bedrag": str(sum(bedragen_)), "posten": onzeker,
                                        "reden": ontbreekt["investeringen"]}
    if materieel in posten:
        gemeld.add("materieel")
        if (delen and delen.get(materieel) == -1 and next(iter(posten[materieel])) >= 0
                and materieel in feiten):
            neem("materieel", materieel)
    if "investeringen" in ontbreekt:
        # Een breed subtotaal voor voortgezette activiteiten mag nooit van
        # de groepskasstroom worden afgetrokken. Bewaar wel de vindplaats.
        vervolg = _IFRS_KAS["investeringen_voortgezet"]
        if "materieel" in bedragen:
            # Volgens de verankering één post voor overnames en voor immateriële activa.
            if any({smal for breed, smal in ankers if breed == t} & _OVERIGE_AANKOPEN
                   and (t, _IMMATERIEEL) in ankers for t in delen or ()):
                ontbreekt["investeringen"] = ("Overnames en aankopen van immateriële activa staan samen in één post. "
                                              "De afzonderlijke aankoop van materiële activa is wel bekend")
        if not ifrs and _US["investeringen_beeindigd"] in posten and not voortgezet:
            uitleg["investeringen"] = ("De kasstroom betreft de hele groep. Trek de investeringen van beëindigde "
                                      "activiteiten niet afzonderlijk af van dit groepsbedrag.")
        if ifrs and _BREDE_AANKOOP in posten:
            kandidaten.add(_BREDE_AANKOOP)
            if not voortgezet and any(s.get(vervolg, {}).get(_BREDE_AANKOOP) == -1 for _, s in staten.values()):
                ontbreekt["investeringen"] = ("De aankooppost betreft voortgezette activiteiten, "
                                              "de operationele kasstroom de hele groep")
        # Bewaar de bedragen voor de bronweergave zonder een onzeker totaal te vormen.
        # Ook de posten die het totaal onzeker maken, zonder ze af te trekken.
        bronnen["investeringen"] = {t: str(next(iter(posten[t]))) for t in sorted(kandidaten | set(onverklaard))
                                    if len(posten[t]) == 1 and None not in posten[t]}
        herkomst["investeringen"] = _niet_opgeteld(
            bronnen["investeringen"], investeringen if "investeringen" in grenzen else (), ontbreekt["investeringen"], ankers)
        if "investeringen" in grenzen:
            grenzen["investeringen"]["reden"] = ontbreekt["investeringen"]
    else:
        neem("investeringen", *investeringen)
        if any(t in verantwoord for t in _ALGEMEEN_SALDO) and "investeringen" in bedragen:
            uitleg["investeringen"] = (uitleg.get("investeringen", "Alleen gerapporteerde aankopen.")
                                       + " Overige investeringskasstromen zijn niet meegeteld.")
    if voortgezet and "leases" in bedragen and any(financieringsposten.get(t) != -1 for t in bronnen["leases"]):
        del bedragen["leases"]
        ontbreekt["leases"] = "De groepsbetaling is niet uitgesplitst naar voortgezette activiteiten"
    if ifrs:
        _ontvangen(neem, posten, delen, bedragen, ontbreekt, uitleg, herkomst, verwerkt)
    # Pas nu staat vast welke rente en welk dividend al in de operationele kasstroom zitten.
    if "investeringen" in grenzen and (extra := _extra_ontvangsten(onverklaard, posten, verwerkt, ankers)):
        grenzen["investeringen"]["extra_ontvangsten"] = extra
    _niet_in_te_delen(ontvangsten, posten, bedragen, bronnen, ontbreekt, herkomst)
    namen = {} if ifrs else {"leases": "Aflossing van financiële leases"}
    return dict(gemeld=gemeld, verwerkt=sorted(verwerkt), namen=namen, start=start, datum=datum, valuta=valuta,
                publicatie=pub.gepubliceerd, referentie=pub.referentie, verslag=verslagnaam(pub), basis=basis,
                bedragen=bedragen, bronnen=bronnen, ontbreekt=ontbreekt, uitleg=uitleg, herkomst=herkomst, grenzen=grenzen)
