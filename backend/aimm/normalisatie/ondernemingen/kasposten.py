"""Classificeer en controleer de kasuitgaven binnen één publicatie."""

import os
import re
from collections import OrderedDict
from concurrent.futures import InterpreterPoolExecutor
from concurrent.interpreters import NotShareableError
from functools import cache
from threading import Lock

from ..lezers.esef import tabelregels
from ..lezers.xbrl import IFRS, boekjaar, laatste_paddeel, lokale_naam, voorvoegsel
from ..xbrl import controleer_bedragen, verslagnaam

_IFRS = "ifrs-full:"
_US = "us-gaap:"
_KAS = _IFRS + "CashFlowsFromUsedInOperatingActivities"
_US_KAS = _US + "NetCashProvidedByUsedInOperatingActivities"
_OVERIG_US = _US + "PaymentsForProceedsFromOtherInvestingActivities"


def _indeling(posten, activiteit):
    """Zonder linkbase alleen herkenbare kasposten met een controleerbaar teken."""
    positief = ("OtherInflowsOutflowsOfCash", "ProceedsFrom", "CashFlowsFromLosingControl",
                "DividendsReceived", "InterestReceived")
    negatief = ("PurchaseOf", "CashFlowsUsedInObtainingControl", "OtherCashPayments", "InterestPaid",
                "RepaymentsOf", "PaymentsOf", "DividendsPaid")
    indeling = {}
    for tag in posten:
        naam = lokale_naam(tag)
        if voorvoegsel(tag) == IFRS and naam.endswith("ClassifiedAs" + activiteit):
            if naam.startswith(positief):
                indeling[tag] = 1
            elif naam.startswith(negatief):
                indeling[tag] = -1
            else:
                return {}
        elif activiteit == "InvestingActivities" and naam == "LeasePaymentsReceivedOnLeaseReceivables":
            indeling[tag] = 1
        elif activiteit == "FinancingActivities":
            if tag == _IFRS + "CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings":
                indeling[tag] = 1
            if tag == _IFRS + "PaymentsToAcquireOrRedeemEntitysShares":
                indeling[tag] = -1
    return indeling


# Deze uitgaven kopen bedrijven of financiële beleggingen, geen bedrijfsmiddelen.
_OVERIGE_AANKOPEN = {
    _IFRS + "CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities",
    _IFRS + "OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities",
    _IFRS + "CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities",
    _US + "PaymentsToAcquireBusinessesNetOfCashAcquired",
    _US + "PaymentsToAcquireBusinessesAndInterestInAffiliates",
    _US + "PaymentsToAcquireEquityMethodInvestments",
    _US + "PaymentsToAcquireAvailableForSaleSecurities",
    _US + "PaymentsToAcquireAvailableForSaleSecuritiesDebt",
    _US + "PaymentsToAcquireOtherInvestments",
    _US + "PaymentsToAcquireInvestments",
}
_ONTVANGSTEN = {
    _IFRS + "ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",
    _IFRS + "ProceedsFromSalesOfIntangibleAssetsClassifiedAsInvestingActivities",
    _IFRS + "ProceedsFromOtherLongtermAssetsClassifiedAsInvestingActivities",
    _IFRS + "DividendsReceivedClassifiedAsInvestingActivities",
    _IFRS + "InterestReceivedClassifiedAsInvestingActivities",
    _US + "ProceedsFromSaleOfPropertyPlantAndEquipment",
    _US + "ProceedsFromSaleOfProductiveAssets",
    _US + "ProceedsFromSaleMaturityAndCollectionsOfInvestments",
    _IFRS + "DividendsReceivedFromInvestmentsAccountedForUsingEquityMethodClassifiedAsInvestingActivities",
    _IFRS + "ProceedsFromDisposalOfNoncurrentAssetsOrDisposalGroupsClassifiedAsHeldForSaleAndDiscontinuedOperations",
    _IFRS + "OtherCashReceiptsFromSalesOfEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities",
    _IFRS + "ProceedsFromSalesOrMaturityOfFinancialInstrumentsClassifiedAsInvestingActivities",
    _IFRS + "ProceedsFromSalesOfInvestmentsAccountedForUsingEquityMethod",
    _IFRS + "ProceedsFromSalesOfInvestmentsOtherThanInvestmentsAccountedForUsingEquityMethod",
    _IFRS + "CashReceiptsFromRepaymentOfAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities",
    _US + "ProceedsFromSaleOfAvailableForSaleSecurities",
    _US + "ProceedsFromSaleOfAvailableForSaleSecuritiesDebt",
    _US + "ProceedsFromSaleAndMaturityOfOtherInvestments",
    _US + "ProceedsFromMaturitiesPrepaymentsAndCallsOfAvailableForSaleSecurities",
}
_VERKOOP_BEDRIJF = _IFRS + "CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities"
_SOFTWARE = re.compile(r"(?:PaymentsFor|ExpendituresFor|CashPaidFor)?Capitali[sz]edSoftwareDevelopment(?:Costs)?"
                       r"(?:ClassifiedAsInvestingActivities)?", re.I)
_OVERIG_SALDO = _IFRS + "OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities"


# Bewaar alleen de uitkomst van de tabelcontrole. Een enkel pakket kan
# tientallen MB groot zijn. Houd geen documenten, feitentabellen of leveringen vast.
_tabelbewijs = OrderedDict()
_tabelslot = Lock()


def _lees_tabel(inhoud, velden):
    regels = tabelregels(inhoud, dict(velden))
    return _bevestig_bruto(regels) if regels is not None else None


_AANTAL_LEZERS = min(5, os.process_cpu_count() or 1)


@cache
def _lezers():
    # Deel de werkers tussen aanvragen. In de werkers zelf is geen pool nodig.
    return InterpreterPoolExecutor(max_workers=_AANTAL_LEZERS)


def bruto_kasuitgaven(pakketten):
    """Lees alleen gevraagde tabellen. De hoofdinterpreter beheert het bewijs."""
    sleutels = {}
    bewijs = {}
    nodig = {}
    with _tabelslot:
        for publicatie, (pakket, ids, feitenbron) in pakketten.items():
            sleutel = pakket.digest, feitenbron
            sleutels[publicatie] = sleutel
            if sleutel in _tabelbewijs:
                _tabelbewijs.move_to_end(sleutel)
                bewijs[sleutel] = dict(_tabelbewijs[sleutel])
            else:
                nodig[sleutel] = pakket.buffer, ids

    # Kleine pakketten en een losse aanvraag rechtvaardigen geen extra interpreter.
    groot = [k for k, (inhoud, _) in nodig.items() if len(inhoud) >= 1024 * 1024]
    taken = {}
    if len(groot) > 1 and _AANTAL_LEZERS > 1:
        for k in sorted(groot, key=lambda k: len(nodig[k][0]), reverse=True):
            inhoud, ids = nodig[k]
            # Een alleen-lezen geheugenvenster deelt ook grote pakketten zonder kopie.
            # Afwijkende JSON-waarden kunnen ongeschikt zijn voor overdracht.
            if all(isinstance(waarde, str) for _, _, waarde in ids.values()):
                try:
                    taken[k] = _lezers().submit(_lees_tabel, memoryview(inhoud), tuple(ids.items()))
                except (RuntimeError, OSError, NotShareableError):
                    break

    for k, (inhoud, ids) in nodig.items():
        if k in taken:
            try:
                resultaat = taken[k].result()
            except (RuntimeError, OSError, NotShareableError):
                # Dezelfde controle blijft lokaal uitvoerbaar bij uitval van een werker.
                resultaat = _lees_tabel(inhoud, ids)
        else:
            resultaat = _lees_tabel(inhoud, ids)
        bewijs[k] = resultaat or {}
        if resultaat is not None:
            with _tabelslot:
                _tabelbewijs[k] = tuple(resultaat.items())
                if len(_tabelbewijs) > 64:
                    _tabelbewijs.popitem(last=False)
    return {pub: bewijs[k] for pub, k in sleutels.items()}


def _bevestig_bruto(tabel):
    """Het verslag kan de aankoopregel zelf expliciet als bruto kasinvestering definiëren."""
    bruto = r"gross (?:cash )?(?:capex|capital expenditures?)"
    definities, regels, aankopen, totalen = {}, {}, {}, {}
    for titel, cellen, feiten in tabel:
        definitie = re.fullmatch(bruto + r"\s*\(([^()]+)\)", titel, re.I)
        if definitie:
            definities.setdefault(definitie[1].casefold(), []).append((titel, cellen))
        omschrijving = re.fullmatch(r"(.+?) \((cash capital expenditures?)\)", titel.casefold())
        if omschrijving:
            naam, begrip = omschrijving.groups()
            if naam == "total cash capex":
                totalen.setdefault(begrip, []).append((titel, cellen))
            elif naam.startswith("purchase of "):
                aankopen.setdefault(naam, []).append((begrip, cellen))
        bedragen = tuple(waarde for _, waarde in feiten)
        for sleutel, _ in feiten:
            if sleutel:
                regels.setdefault(sleutel, set()).add((titel.casefold(), bedragen))

    def komt_overeen(cellen, bedragen, uitgaand=False):
        if len(cellen) < len(bedragen):
            return False
        for (kop, eenheid, tekst), (einde, bron_eenheid, waarde) in zip(cellen, bedragen):
            if not einde or not waarde or eenheid != bron_eenheid or kop not in (einde, boekjaar(einde)):
                return False
            if tekst != (f"({waarde})" if uitgaand else waarde):
                return False
        return True

    bevestigd = {}
    for sleutel, rijen in regels.items():
        if len(rijen) != 1:
            continue
        (naam, bedragen), = rijen
        bewijs = list(definities.get(naam, []))
        # Een tweede tabel kan de aankoopregel en het totaal met dezelfde
        # omschrijving verbinden. Controleer ook de uitgaande kasbedragen.
        if len(aankopen.get(naam, [])) == 1:
            (begrip, uitgaven), = aankopen[naam]
            if komt_overeen(uitgaven, bedragen, uitgaand=True):
                bewijs.extend(totalen.get(begrip, []))
        # Vergelijk ook de afgedrukte jaarbedragen in dezelfde volgorde.
        # Voor de berekening blijft uitsluitend het XBRL-feit leidend.
        if len(bewijs) == 1:
            titel, cellen = bewijs[0]
            if komt_overeen(cellen, bedragen):
                bevestigd[sleutel] = titel
    return bevestigd


_MATERIEEL = _IFRS + "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
_IMMATERIEEL = _IFRS + "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
_IFRS_BRUTO = {_MATERIEEL, _IMMATERIEEL}
_BREDE_AANKOOP = _IFRS + ("PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwill"
                          "InvestmentPropertyAndOtherNoncurrentAssets")
_FINANCIEEL = {
    _IFRS + "PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities",
    _IFRS + "PurchaseOfInterestsInInvestmentsAccountedForUsingEquityMethod",
    _IFRS + "PurchaseOfInvestmentsOtherThanInvestmentsAccountedForUsingEquityMethod",
    _IFRS + "OtherCashPaymentsToAcquireInterestsInJointVenturesClassifiedAsInvestingActivities",
}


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
    for rol, (presentatie, _) in staten.items():
        titel = laatste_paddeel(rol).lower()
        if "capitalexpenditure" in titel and "segment" in titel:
            for kinderen in presentatie.values():
                regels = {t for t, _, _ in kinderen}
                if aankoop in regels and _US + "Depreciation" in regels:
                    return True
    return False


def _andere_kasstroom(tag, gewicht, waarde, ankers):
    delen = {smal for breed, smal in ankers if breed == tag}
    boven = {breed for breed, smal in ankers if smal == tag}
    saldo = _IFRS + "CashFlowsFromUsedInInvestingActivities"
    if not delen or not boven or voorvoegsel(tag) == IFRS:
        return False
    if gewicht == 1 and waarde >= 0 and boven <= {
        saldo, _IFRS + "InflowsOfCashFromInvestingActivities",
        _BREDE_AANKOOP.replace("PurchaseOf", "ProceedsFromDisposalsOf"),
    }:
        return delen <= _ONTVANGSTEN | {_VERKOOP_BEDRIJF}
    if gewicht == -1 and boven <= {saldo, _IFRS + "OutflowsOfCashFromInvestingActivities"}:
        return delen <= _OVERIGE_AANKOPEN | _FINANCIEEL
    return False


def _investeringsposten(posten, bruto, ankers):
    """Zoek in de hele opgave, ook buiten de rekenstaat van het investeringssaldo."""
    tags = posten.keys() & bruto
    tags.update(smal for breed, smal in ankers if breed in bruto and smal in posten)
    tags.update(smal for breed, smal in ankers if breed == _BREDE_AANKOOP
                and smal in posten and _gecombineerd(smal, bruto, ankers))
    tags.update(t for t in posten if _SOFTWARE.fullmatch(lokale_naam(t)))
    return tags


def _investeringen(delen, posten, bruto, kandidaten, ankers):
    """Onderscheid aankopen, aantoonbaar andere kasstromen en onverklaarde posten."""
    aankopen = []
    onverklaard = False
    for tag, gewicht in delen.items():
        if tag in _OVERIGE_AANKOPEN or tag == _OVERIG_US or (tag == _VERKOOP_BEDRIJF and gewicht == 1):
            continue
        if tag in _ONTVANGSTEN and tag not in kandidaten:
            if gewicht != 1 or next(iter(posten[tag])) < 0:
                return None, False
            continue
        if tag not in kandidaten:
            if _andere_kasstroom(tag, gewicht, next(iter(posten[tag])), ankers):
                continue
            # Ook een positief of nul saldo kan aankopen en verkopen bevatten.
            onverklaard = True
            continue
        if gewicht != -1:
            return None, False
        if _gecombineerd(tag, bruto, ankers):
            if kandidaten != {tag}:
                return None, False
        elif tag not in bruto and any(breed not in bruto for breed, smal in ankers if smal == tag):
            return None, False
        aankopen.append(tag)
    return aankopen, onverklaard


def _kapitaaluitgave(staat, ankers):
    """Eén gecombineerde aankoopregel in de gecontroleerde IFRS-kasstroomstaat."""
    saldo = _IFRS + "CashFlowsFromUsedInInvestingActivities"
    activa = _IFRS + "PurchaseOfOtherLongtermAssetsClassifiedAsInvestingActivities"
    bedrijfsmiddelen = _BREDE_AANKOOP
    financieel = {_IFRS + "PurchaseOfInterestsInInvestmentsAccountedForUsingEquityMethod",
                  _IFRS + "PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities"}
    naam = r"(?:CashOutflowFor|PaymentsFor)?(?:Total)?(?:Cash)?(?:CapitalExpenditures?|Capex)"
    uitgaven = [t for t, w in staat.get(saldo, {}).items()
                if w == -1 and re.fullmatch(naam, lokale_naam(t), re.I)]
    if len(uitgaven) != 1:
        return None
    tag = uitgaven[0]
    delen = staat.get(tag)
    if not delen:
        # Een eigen begrip moet ook door de taxonomie aan aankopen van vaste activa zijn gekoppeld.
        inhoud = {smal for breed, smal in ankers if breed == tag}
        if ((saldo, tag) in ankers and bedrijfsmiddelen in inhoud
                and inhoud.isdisjoint(financieel | _OVERIGE_AANKOPEN)):
            return tag
    elif (activa in delen and len(delen) > 1 and delen.keys() - {activa} <= financieel
          and all(w == 1 for w in delen.values()) and activa not in staat):
        # Het bredere totaal bevat ook financiële beleggingen. Neem alleen de gerapporteerde aankoop.
        return activa


def _uitsplitsing(posten, staten, feiten, totaal, alternatief, bruto):
    rollen = [staat for _, staat in staten.values() if totaal in staat]
    if not rollen and totaal not in posten:
        return {}, (), {}
    if not rollen and len(alternatief) > 1:
        rollen = [{totaal: alternatief}]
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


def _kas(pub, sleutel, opties, ankers_per_publicatie, bruto_per_publicatie):
    start, datum, valuta = sleutel
    posten, staten, feiten = opties[pub, sleutel]
    ankers = (ankers_per_publicatie or {}).get(pub, ())
    ifrs = bool(pub.verslagperiode)
    kas = _KAS if ifrs else _US_KAS
    voortgezet = kas not in posten and kas + "ContinuingOperations" in posten
    basis = "Voortgezette activiteiten" if voortgezet else "Hele groep"
    bedragen, bronnen, ontbreekt, uitleg = {}, {}, {}, {}

    gemeld = set()

    def neem(veld, *tags, verwerkt=False):
        if not all(t in posten for t in tags):
            ontbreekt[veld] = "Geen afzonderlijke XBRL-post"
            return
        gemeld.add(veld)
        waarden = [next(iter(posten[t])) if len(posten[t]) == 1 else None for t in tags]
        if any(v is None or (veld in ("investeringen", "leases", "rente") and v < 0) for v in waarden):
            ontbreekt[veld] = "Tegenstrijdig of ongeldig bedrag"
            return
        bronnen[veld] = {t: str(v) for t, v in zip(tags, waarden)}
        bedragen[veld] = "0" if verwerkt else str(sum(waarden))
        if verwerkt:
            uitleg[veld] = "Al betaald uit de operationele kasstroom."

    if voortgezet:
        kas += "ContinuingOperations"
    neem("operationeel", kas)

    def controle(activiteit, bruto=()):
        totaal = (_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit
        vervolg = totaal + "ContinuingOperations"
        # Een apart subtotaal voor voortgezette activiteiten moet zelf de aftrekken dragen.
        if any(vervolg in staat for _, staat in staten.values()):
            if not voortgezet and posten.get(vervolg) != posten.get(totaal):
                return None
            totaal = vervolg
        elif voortgezet:
            return None
        alternatief = _indeling(posten, activiteit) if ifrs and not voortgezet else {}
        return _uitsplitsing(posten, staten, feiten, totaal, alternatief, bruto)

    financieringsposten, _, _ = controle("FinancingActivities") or ({}, (), {})
    if ifrs:
        materieel, immaterieel = _MATERIEEL, _IMMATERIEEL
        lease = _IFRS + "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"
        neem("leases", lease)
        financiering = _IFRS + "InterestPaidClassifiedAsFinancingActivities"
        operationeel = _IFRS + "InterestPaidClassifiedAsOperatingActivities"
        if financiering in posten or operationeel not in posten:
            neem("rente", financiering)
            if "rente" in bedragen and not all(financieringsposten.get(t) == -1 for t in (lease, financiering)):
                del bedragen["rente"]
                ontbreekt["rente"] = "Leningrente niet afzonderlijk van de leasebetaling bevestigd"
        else:
            neem("rente", operationeel, verwerkt=True)
        kosten = _IFRS + "ExpenseFromSharebasedPaymentTransactions"
        neem("beloning", kosten if kosten in posten else _IFRS + "AdjustmentsForSharebasedPayments")
    else:
        materieel = _US + "PaymentsToAcquirePropertyPlantAndEquipment"
        immaterieel = _US + "PaymentsToAcquireIntangibleAssets"
        neem("leases", _US + "FinanceLeasePrincipalPayments")
        # US GAAP verwerkt betaalde rente en operationele leases al in de bedrijfsvoering.
        bedragen["rente"] = "0"
        uitleg["rente"] = "Onder US GAAP valt betaalde rente in de operationele kasstroom."
        neem("beloning", _US + "ShareBasedCompensation")
    bruto = {materieel, immaterieel}
    kandidaten = _investeringsposten(posten, bruto, ankers)
    # Ook een gedeeltelijke of tegenstrijdige verankering is een melding.
    # Een tweede opgave mag haar niet stilzwijgend vervangen.
    if (kandidaten or _OVERIG_SALDO in posten or _BREDE_AANKOOP in posten
            or any(t in posten and deel in bruto for t, deel in ankers)):
        gemeld.add("investeringen")
    delen, verantwoord, staat = controle("InvestingActivities", bruto) or (None, (), {})
    direct = [materieel, immaterieel] if immaterieel in posten else [materieel]
    investeringen, onverklaard = None, False
    if delen:
        beleggingen = _US + "PaymentsForProceedsFromInvestments"
        if (not ifrs and delen.get(beleggingen) == -1 and kandidaten == {materieel}
                and bruto_per_publicatie and _bevestigd_in_segmentstaat(
                    staten, materieel, posten[materieel], bruto_per_publicatie(pub).get((sleutel, materieel)))):
            delen = {t: w for t, w in delen.items() if t != beleggingen}
            uitleg["investeringen"] = ("De toelichting over kapitaaluitgaven per segment bevestigt de aankooppost. "
                                      "Het saldo van beleggingen is niet meegeteld.")
        investeringen, onverklaard = _investeringen(delen, posten, bruto, kandidaten, ankers)
    elif delen == {} and not voortgezet and immaterieel in posten:
        # Zonder investeringsstaat blijven twee rechtstreeks gerapporteerde standaardposten bruikbaar.
        investeringen = direct
        verantwoord = direct
    # Een bevestigd brutototaal staat los van de samenstelling van andere saldi.
    bevestiging = None
    if ifrs and onverklaard and investeringen == [materieel] and kandidaten == {materieel} and bruto_per_publicatie:
        bevestiging = bruto_per_publicatie(pub).get((sleutel, materieel))
    if ifrs and not kandidaten and (aankoop := _kapitaaluitgave(staat, ankers)):
        investeringen = [aankoop]
        uitleg["investeringen"] = "Kapitaaluitgaven volgens de XBRL-kasstroomstaat, exclusief financiële beleggingen."
    elif (onverklaard and not bevestiging) or (_OVERIG_SALDO in posten and _OVERIG_SALDO not in verantwoord):
        ontbreekt["investeringen"] = "De overige investeringskasstromen zijn niet uitgesplitst"
    elif not investeringen or (not set(direct).issubset(investeringen)
                               and not (len(investeringen) == 1 and _gecombineerd(investeringen[0], bruto, ankers))):
        ontbreekt["investeringen"] = ("Investeringen voor voortgezette activiteiten niet bevestigd"
                                      if voortgezet else "Niet alle investeringsuitgaven zijn eenduidig ingedeeld")
    elif any(posten[tag] != {0} for tag in kandidaten.difference(verantwoord)):
        ontbreekt["investeringen"] = "Onzeker of afzonderlijk gemelde investeringen al zijn inbegrepen"
    if materieel in posten:
        gemeld.add("materieel")
        if (delen and delen.get(materieel) == -1 and next(iter(posten[materieel])) >= 0
                and materieel in feiten):
            neem("materieel", materieel)
    if "investeringen" in ontbreekt:
        # Een breed subtotaal voor voortgezette activiteiten mag nooit van
        # de groepskasstroom worden afgetrokken. Bewaar wel de vindplaats.
        vervolg = _IFRS + "CashFlowsFromUsedInInvestingActivitiesContinuingOperations"
        if "materieel" in bedragen:
            if any(re.search(r"Acquisitions?.*AndPurchases?OfIntangible", t, re.I) for t in delen):
                ontbreekt["investeringen"] = ("Overnames en aankopen van immateriële activa staan samen in één post. "
                                              "De afzonderlijke aankoop van materiële activa is wel bekend")
        if not ifrs and _US + "CapitalExpenditureDiscontinuedOperations" in posten and not voortgezet:
            uitleg["investeringen"] = ("De kasstroom betreft de hele groep. Trek de investeringen van beëindigde "
                                      "activiteiten niet afzonderlijk af van dit groepsbedrag.")
        if ifrs and _BREDE_AANKOOP in posten:
            kandidaten.add(_BREDE_AANKOOP)
            if not voortgezet and any(s.get(vervolg, {}).get(_BREDE_AANKOOP) == -1 for _, s in staten.values()):
                ontbreekt["investeringen"] = ("De aankooppost betreft voortgezette activiteiten, "
                                              "de operationele kasstroom de hele groep")
        # Bewaar de bedragen voor de bronweergave zonder een onzeker totaal te vormen.
        bronnen["investeringen"] = {t: str(next(iter(posten[t]))) for t in sorted(kandidaten)
                                    if len(posten[t]) == 1 and None not in posten[t]}
    else:
        neem("investeringen", *investeringen)
        if _OVERIG_US in verantwoord and "investeringen" in bedragen:
            uitleg["investeringen"] = (uitleg.get("investeringen", "Alleen gerapporteerde aankopen.")
                                       + " Overige investeringskasstromen zijn niet meegeteld.")
        if bevestiging:
            uitleg["investeringen"] = f"Het verslag bevestigt de bruto uitgaven met ‘{bevestiging}’."
    if voortgezet and "leases" in bedragen and any(financieringsposten.get(t) != -1 for t in bronnen["leases"]):
        del bedragen["leases"]
        ontbreekt["leases"] = "De groepsbetaling is niet uitgesplitst naar voortgezette activiteiten"
    return dict(gemeld=gemeld, start=start, datum=datum, valuta=valuta,
                publicatie=pub.gepubliceerd, referentie=pub.referentie, verslag=verslagnaam(pub), basis=basis,
                bedragen=bedragen, bronnen=bronnen, ontbreekt=ontbreekt, uitleg=uitleg)
