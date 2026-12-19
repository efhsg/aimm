"""Eén geconsolideerde kasopgave per boekjaar, inclusief de bron van elke aftrek."""

import re
from decimal import Decimal

from .publicaties import actuele_opgaven
from .sec_xbrl import VOOR_BELASTING, VOOR_BELASTING_OUD, groepsstaten
from .xbrl import boekjaar, controleer_bedragen, tabelregels, verslagnaam

_IFRS = "ifrs-full:"
_US = "us-gaap:"
_KAS = _IFRS + "CashFlowsFromUsedInOperatingActivities"
_US_KAS = _US + "NetCashProvidedByUsedInOperatingActivities"
_NETTO = _US + "NetIncomeLoss"
_MINDERHEID = _US + "NetIncomeLossAttributableToNoncontrollingInterest"
_OVERIG_US = _US + "PaymentsForProceedsFromOtherInvestingActivities"
_KASPOSTEN = {_KAS, _KAS + "ContinuingOperations", _US_KAS, _US_KAS + "ContinuingOperations"}

_WINST = {
    _IFRS: (_IFRS + "ProfitLoss", _IFRS + "ProfitLossFromContinuingOperations"),
    _US: (_US + "ProfitLoss", _US + "IncomeLossFromContinuingOperationsIncludingPortionAttributableToNoncontrollingInterest"),
}
KAS_EN_WINST = _KASPOSTEN.union(*_WINST.values())


def _indeling(posten, activiteit):
    """Zonder linkbase alleen herkenbare kasposten met een controleerbaar teken."""
    positief = ("OtherInflowsOutflowsOfCash", "ProceedsFrom", "CashFlowsFromLosingControl",
                "DividendsReceived", "InterestReceived")
    negatief = ("PurchaseOf", "CashFlowsUsedInObtainingControl", "OtherCashPayments", "InterestPaid",
                "RepaymentsOf", "PaymentsOf", "DividendsPaid")
    indeling = {}
    for tag in posten:
        prefix, _, naam = tag.partition(":")
        if prefix == "ifrs-full" and naam.endswith("ClassifiedAs" + activiteit):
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


def bruto_kasuitgaven(pakket, ids):
    """Het verslag kan de aankoopregel zelf expliciet als bruto kasinvestering definiëren."""
    bruto = r"gross (?:cash )?(?:capex|capital expenditures?)"
    definities, regels, aankopen, totalen = {}, {}, {}, {}
    for titel, cellen, feiten in tabelregels(pakket, ids):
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
    return (bruto == _IFRS_BRUTO and not tag.startswith(_IFRS)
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
        titel = rol.rsplit("/", 1)[-1].lower()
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
    if not delen or not boven or tag.startswith(_IFRS):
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
    tags.update(t for t in posten if _SOFTWARE.fullmatch(t.partition(":")[2]))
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
                if w == -1 and re.fullmatch(naam, t.partition(":")[2], re.I)]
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


def kasopgave(opties, ankers_per_publicatie=None, bruto_per_publicatie=None):
    # Companyfacts bevat geen eigen begrippen. Gebruik voor alle controles
    # dezelfde bijlage van dit dossier, deze periode en deze munt. Vervang
    # nooit een al gemeld (ook tegenstrijdig) bedrag.
    opties = {k: (posten if k[0].verslagperiode else
                  {**posten, **{t: {v} for t, (v, _) in feiten.items() if t not in posten}}, staten, feiten)
              for k, (posten, staten, feiten) in opties.items()}
    # Meng geen herzien resultaat met betalingen uit een oudere publicatie.
    kasopties = [k for k, (posten, _, _) in opties.items() if posten.keys() & _KASPOSTEN]
    if not kasopties:
        kasopties = [k for k, (f, _, _) in opties.items() if f.keys() & KAS_EN_WINST]
    kandidaten = actuele_opgaven(kasopties)
    if len({(sleutel, bool(pub.verslagperiode)) for pub, sleutel in kandidaten}) != 1:
        return {"reden": "Geen eenduidige periode, valuta of grondslag voor de kasstromen."}
    opgaven = {k: _kas(*k, opties, ankers_per_publicatie, bruto_per_publicatie)
               for k in opties}
    kas = [opgaven[k] for k in kandidaten]
    rij = kas[0].copy()
    del rij["gemeld"]
    for naam in ("bronnen", "bedragen", "ontbreekt", "uitleg"):
        rij[naam] = rij[naam].copy()
    if any(r["basis"] != rij["basis"] for r in kas):
        return {"reden": "De kasopgaven betreffen verschillende activiteiten."}

    rij.update(_herkomst(kandidaten))
    _groepswinst(rij, opties, kandidaten)
    # Een deelopgave kan een aftrek tegenspreken, maar bewijst op zichzelf
    # niet dat die aftrek bij de operationele kasstroom hoort.
    kasbronnen = set(kandidaten)
    gezamenlijk = kasbronnen
    for veld in ("operationeel", "investeringen", "materieel", "leases", "rente", "beloning"):
        gemeld = [k for k, r in opgaven.items() if veld in r["gemeld"]]
        actueel = actuele_opgaven(gemeld)
        if not actueel:
            continue
        bevestigd = kasbronnen.intersection(gemeld)
        extra = [k for k in actueel if k not in kandidaten]
        sleutels = [k for k in kandidaten if k in bevestigd] + extra
        if sleutels == kandidaten and len(kandidaten) == 1:
            continue
        rijen = [opgaven[k] for k in sleutels]
        for naam in ("bronnen", "bedragen", "ontbreekt", "uitleg"):
            rij[naam].pop(veld, None)
            if veld in rijen[0][naam]:
                rij[naam][veld] = rijen[0][naam][veld]
        bronnen = [{t: Decimal(v) for t, v in r["bronnen"].get(veld, {}).items()} for r in rijen]
        passend = all(s == kandidaten[0][1] and bool(p.verslagperiode) == bool(kandidaten[0][0].verslagperiode)
                      and opgaven[p, s]["basis"] == rij["basis"] for p, s in extra)
        gelijk = passend and all(b == bronnen[0] for b in bronnen)
        waarden = {Decimal(r["bedragen"][veld]) if veld in r["bedragen"] else None for r in rijen}
        # Twee volledige opgaven kunnen hetzelfde gecombineerde IFRS-begrip
        # in verschillende talen benoemen. Bewaar de vindplaats van beide.
        andere_naam = (veld == "investeringen" and passend and not gelijk and len(waarden) == 1 and None not in waarden
                and all(len(b) == 1 and _gecombineerd(next(iter(b)), _IFRS_BRUTO, (ankers_per_publicatie or {}).get(p, ()))
                        for (p, _), b in zip(sleutels, bronnen)))
        if andere_naam:
            gelijk = True
            rij["bronnen"][veld], rij["uitleg"][veld] = _aankoopbronnen(sleutels, bronnen, opties)
            rij["uitleg"][veld] += " Dezelfde aankoop onder verschillende namen, één keer meegeteld."
        samen = gezamenlijk & bevestigd
        if not gelijk or len(waarden) > 1 or not samen:
            rij["bedragen"].pop(veld, None)
            onderwerp = "De volledige investeringsuitgaven" if veld == "investeringen" else "De bedragen"
            reden = (f"{onderwerp} staan bij onzekere publicatievolgorde niet vast" if len(actueel) > 1 and samen
                     else "Geen gezamenlijke bevestiging met de operationele kasstroom")
            rij["ontbreekt"][veld] = reden
            rij["uitleg"].pop(veld, None)
        else:
            if veld in rij["bedragen"] and veld not in ("beloning", "materieel"):
                gezamenlijk = samen
            if not andere_naam and any(r["uitleg"].get(veld) != rij["uitleg"].get(veld) for r in rijen):
                rij["uitleg"].pop(veld, None)
        if not gelijk:
            if veld == "investeringen" and passend:
                rij["bronnen"][veld], rij["uitleg"][veld] = _aankoopbronnen(sleutels, bronnen, opties)
                continue
            rij["bronnen"][veld] = {}
        if extra or bevestigd != kasbronnen:
            refs = _herkomst(sleutels)["referentie"]
            rij["uitleg"][veld] = (rij["uitleg"].get(veld, "") + f" Gemeld in {refs}.").strip()
    # Geen deeluitkomst uit een selectie van de actuele kasopgaven.
    if ("investeringen" in rij["bedragen"] or "materieel" not in rij["bedragen"]
            or not all("materieel" in opgaven[k]["bedragen"] for k in kandidaten)):
        for naam in ("bronnen", "bedragen", "ontbreekt", "uitleg"):
            rij[naam].pop("materieel", None)
    return rij


def _aankoopbronnen(sleutels, bronnen, opties):
    """Behoud bij een onzeker totaal elke onbetwiste aankoop met de eigen vindplaatsen."""
    posten, uitleg = {}, []
    for tag in sorted(set().union(*bronnen)):
        # Een ongeldige melding telt wel mee, een ontbrekende post niet.
        meldingen = {k: b.get(tag) for k, b in zip(sleutels, bronnen)
                     if tag in b or tag in opties[k][0]}
        bedragen = set(meldingen.values())
        refs = _herkomst(meldingen)["referentie"]
        if len(bedragen) == 1 and None not in bedragen:
            posten[tag] = str(bedragen.pop())
            uitleg.append(f"{tag} gemeld in {refs}.")
        else:
            uitleg.append(f"{tag} onzeker in {refs}.")
    return posten, " ".join(uitleg)


def _herkomst(kandidaten):
    pubs = sorted({p for p, _ in kandidaten}, key=lambda p: p.referentie)
    return dict(referentie=", ".join(p.referentie for p in pubs),
                publicatie=pubs[0].gepubliceerd if len(pubs) == 1 else None)


def _bevestigt_netto(posten, staten, feiten):
    """NetIncomeLoss kan alleen bij aansluiting op beide groepsstaten de groepswinst vervangen."""
    staten = groepsstaten(staten)
    belasting = _US + "IncomeTaxExpenseBenefit"
    if _NETTO not in posten or (_MINDERHEID in posten and posten[_MINDERHEID] != {0}):
        return False
    if _MINDERHEID in feiten and feiten[_MINDERHEID][0] != 0:
        return False
    # Ook het oudere begrip is alleen passend als de winststaat zelf
    # rechtstreeks van dat subtotaal via belasting naar nettowinst loopt.
    routes = {t for t in (VOOR_BELASTING, VOOR_BELASTING_OUD) for _, staat in staten.values()
              if staat.get(_NETTO) == {t: 1, belasting: -1}}
    if len(routes) != 1:
        return False
    voor, = routes
    som = {voor: 1, belasting: -1}
    if any(_NETTO in cal and cal[_NETTO] != som for _, cal in staten.values()):
        return False
    if controleer_bedragen({_NETTO: som}, [_NETTO, voor, belasting], posten, feiten):
        return False
    delen, _, _ = _uitsplitsing(posten, staten, feiten, _US_KAS, {}, ()) or ({}, (), {})
    return delen.get(_NETTO) == 1


def _groepswinst(rij, opties, kasbronnen):
    pub, sleutel = kasbronnen[0]
    winst, vervolg = _WINST[_IFRS if pub.verslagperiode else _US]
    voorkeur = (vervolg, winst) if rij["basis"] == "Voortgezette activiteiten" else (winst, vervolg)
    tag = next((t for t in voorkeur if any(t in f for f, _, _ in opties.values())), voorkeur[0])
    rij["winstbasis"] = "Voortgezette activiteiten" if tag == vervolg else "Hele groep"
    rij["afwijking"] = rij["winstbron"] = None
    opgaven = {k: f[tag] for k, (f, _, _) in opties.items() if tag in f}
    if not opgaven and not pub.verslagperiode and rij["basis"] == "Hele groep":
        tag = _NETTO
        opgaven = {k: f[tag] for k, (f, staten, feiten) in opties.items()
                   if _bevestigt_netto(f, staten, feiten)}
    actueel = actuele_opgaven(opgaven)
    if not actueel:
        rij["ontbreekt"]["groepswinst"] = (
            "De nettowinst sluit niet aantoonbaar aan op de winststaat en de operationele kasstroom"
            if tag == _NETTO and any(tag in f for f, _, _ in opties.values()) else "Geen afzonderlijke XBRL-post")
        return
    _, periode = actueel[0]
    waarden = opgaven[actueel[0]]
    if any(s != periode or opgaven[p, s] != waarden for p, s in actueel):
        rij["ontbreekt"]["groepswinst"] = "Geen eenduidige groepswinst, periode of valuta"
        return
    if len(waarden) != 1 or None in waarden:
        rij["ontbreekt"]["groepswinst"] = "Tegenstrijdig of ongeldig bedrag"
        return
    if tag == _NETTO:
        # Een latere deelopgave zonder eigen kasstaat kan wel tegenspreken.
        for post, verwacht in ((_NETTO, waarden), (_MINDERHEID, {0})):
            gemeld = [k for k, (f, _, _) in opties.items() if post in f]
            for k in actuele_opgaven(gemeld):
                f, _, feiten = opties[k]
                if (k[1] != periode or f[post] != verwacht
                        or (post in feiten and {feiten[post][0]} != verwacht)):
                    rij["ontbreekt"]["groepswinst"] = "Een andere opgave bevestigt de groepswinst niet"
                    return
    bedrag = str(next(iter(waarden)))
    rij["bedragen"]["groepswinst"] = bedrag
    rij["bronnen"]["groepswinst"] = {tag: bedrag}
    if tag == _NETTO:
        rij["uitleg"]["groepswinst"] = ("De nettowinst sluit aan op de groepswinst vóór belasting min "
                                        "belasting en op de operationele kasstroom.")
    if set(actueel) != set(kasbronnen):
        rij["winstbron"] = dict(**_herkomst(actueel), start=periode[0], datum=periode[1], valuta=periode[2])

    # Een losse herhaling van de kasstroom doet niets af aan een gezamenlijke
    # bevestiging. Toets iedere winst die de kasbronnen wél vermelden.
    samen = [opgaven[k] for k in kasbronnen if k in opgaven]
    if periode != sleutel:
        rij["afwijking"] = "Winst en kasstroom hebben een andere periode of valuta"
    elif not samen:
        rij["afwijking"] = "Geen gezamenlijke bevestiging van winst en kasstroom in dezelfde publicatie"
    elif any(w != waarden for w in samen):
        rij["afwijking"] = "De herziene groepswinst wijkt af van de winst in de kasopgave"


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
