"""Vergelijk per koppeling de begrippen in de code op een referentiecommit met die in de koppeltabellen.

Gebruik vanuit de projectmap: python3 .ai/features/09c-koppeltabellen/implementation/begrippen.py <commit>

De code op de referentiecommit wordt niet uitgevoerd. Het hulpmiddel leest de bron met `git show`,
controleert dat elke genoemde uitdrukking letterlijk in dat bestand staat en rekent haar uit met
alleen de constanten van dat bestand en de bestanden waaruit het importeert. De tabellen komen
uit de werkmap. Daarna volgt een volledigheidstoets over alle tekstconstanten van de oude modelcode.
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

WERKMAP = Path(__file__).resolve().parents[4]
NORMALISATIE = "backend/aimm/normalisatie/"
TABELLEN = {"ifrs": "ifrs.json", "us-gaap": "us-gaap.json"}

# (koppeling in de tabel, soort, bestand, functie of None, uitdrukking op de referentiecommit, bindingen)
# soort: begrip, lijst (volgorde telt), verzameling, gewichten (begrip -> teken, volgorde telt),
#        lokaal (de lezer levert de lokale naam), companyfacts (Companyfacts noemt de lokale naam).
# Een koppeling met meerdere tabelpaden vergelijkt de aaneenschakeling in die volgorde.
KOPPELINGEN = [
    # gedeeld.py
    (["ifrs.gedeeld.eigen_vermogen.totaal"], "begrip", "gedeeld.py", "eigen_vermogen", '"ifrs-full:Equity"', {}),
    (["ifrs.gedeeld.eigen_vermogen.aandeelhouders"], "begrip", "gedeeld.py", "eigen_vermogen", '"ifrs-full:EquityAttributableToOwnersOfParent"', {}),
    (["ifrs.gedeeld.eigen_vermogen.activa"], "begrip", "gedeeld.py", "eigen_vermogen", '"ifrs-full:Assets"', {}),
    (["ifrs.gedeeld.eigen_vermogen.verplichtingen"], "begrip", "gedeeld.py", "eigen_vermogen", '"ifrs-full:Liabilities"', {}),
    (["ifrs.gedeeld.eigen_vermogen.passiva"], "begrip", "gedeeld.py", "eigen_vermogen", '"ifrs-full:EquityAndLiabilities"', {}),
    (["ifrs.gedeeld.eigen_vermogen.minderheid"], "begrip", "gedeeld.py", "eigen_vermogen", '"ifrs-full:NoncontrollingInterests"', {}),
    (["us-gaap.gedeeld.eigen_vermogen.totaal"], "begrip", "gedeeld.py", "eigen_vermogen", '"us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"', {}),
    (["us-gaap.gedeeld.eigen_vermogen.aandeelhouders"], "begrip", "gedeeld.py", "eigen_vermogen", '"us-gaap:StockholdersEquity"', {}),
    (["us-gaap.gedeeld.eigen_vermogen.activa"], "begrip", "gedeeld.py", "eigen_vermogen", '"us-gaap:Assets"', {}),
    (["us-gaap.gedeeld.eigen_vermogen.verplichtingen"], "begrip", "gedeeld.py", "eigen_vermogen", '"us-gaap:Liabilities"', {}),
    (["us-gaap.gedeeld.eigen_vermogen.passiva"], "begrip", "gedeeld.py", "eigen_vermogen", '"us-gaap:LiabilitiesAndStockholdersEquity"', {}),
    (["us-gaap.gedeeld.eigen_vermogen.minderheid"], "begrip", "gedeeld.py", "eigen_vermogen", '"us-gaap:MinorityInterest"', {}),
    (["us-gaap.gedeeld.jaarwinst"], "companyfacts", "gedeeld.py", None, "_WINST", {}),
    (["us-gaap.gedeeld.operationele_kasstroom"], "companyfacts", "gedeeld.py", None, "_KAS", {}),
    (["us-gaap.gedeeld.balanstotaal"], "companyfacts", "gedeeld.py", "_jaarstaten", '{"Assets"}', {}),
    (["us-gaap.gedeeld.voor_belasting"], "begrip", "gedeeld.py", None, "VOOR_BELASTING", {}),
    (["us-gaap.gedeeld.voor_belasting_oud"], "begrip", "gedeeld.py", None, "VOOR_BELASTING_OUD", {}),
    (["us-gaap.gedeeld.balanskop"], "begrip", "gedeeld.py", "_jaarstaten", '"us-gaap:StatementOfFinancialPositionAbstract"', {}),
    (["us-gaap.gedeeld.kasstroomkop"], "begrip", "gedeeld.py", "_jaarstaten", '"us-gaap:StatementOfCashFlowsAbstract"', {}),
    # banken.py
    (["us-gaap.banken.posten"], "veldbegrip", "banken.py", None, "_POSTEN",
     {"_na": "lambda w: {v: 'us-gaap:' + t for t, v in w.items()}"}),
    (["ifrs.banken.inkomsten"], "verzameling", "banken.py", None, "_INKOMSTEN", {}),
    (["ifrs.banken.kosten"], "begrip", "banken.py", None, "_KOSTEN", {}),
    (["ifrs.banken.kredietverliezen"], "verzameling", "banken.py", None, "_KREDIETVERLIEZEN", {}),
    (["ifrs.banken.kredietverlies_leningen"], "begrip", "banken.py", None, '"ifrs-full:ImpairmentLossRecognisedInProfitOrLossLoansAndAdvances"', {}),
    (["ifrs.banken.nettorente"], "begrip", "banken.py", None, "_NETTORENTE", {}),
    (["ifrs.banken.voor_belasting"], "begrip", "banken.py", None, "_VOOR_BELASTING", {}),
    (["ifrs.banken.nettowinst"], "begrip", "banken.py", None, '"ifrs-full:ProfitLoss"', {}),
    (["ifrs.banken.brutobaten"], "begrip", "banken.py", None, "_BRUTO", {}),
    (["ifrs.banken.beheerskosten"], "begrip", "banken.py", None, "_BEHEER", {}),
    (["ifrs.banken.afschrijvingen"], "begrip", "banken.py", None, "_AFSCHRIJVING", {}),
    (["ifrs.banken.personeelskosten"], "begrip", "banken.py", None, "_PERSONEEL", {}),
    (["ifrs.banken.provisiebaten"], "begrip", "banken.py", "_brutobaten", '"ifrs-full:FeeAndCommissionIncome"', {}),
    (["ifrs.banken.provisielasten"], "begrip", "banken.py", "_brutobaten", '"ifrs-full:FeeAndCommissionExpense"', {}),
    (["ifrs.banken.badwill"], "begrip", "banken.py", "_brutobaten", '"ifrs-full:GainRecognisedInBargainPurchaseTransaction"', {}),
    (["ifrs.banken.extra_lasten"], "verzameling", "banken.py", "_afleiding", "uitzonderingen", {}),
    # verzekeraars.py
    (["ifrs.verzekeraars.groep"], "veldbegrip", "verzekeraars.py", None, "_IFRS_GROEP", {}),
    (["ifrs.verzekeraars.diensten"], "veldbegrip", "verzekeraars.py", None, "_DIENSTEN", {}),
    (["us-gaap.verzekeraars.groep"], "veldbegrip", "verzekeraars.py", None, "_US_GAAP", {}),
    # ondernemingen/balans.py
    (["us-gaap.ondernemingen.balans"], "veldbegrip", "ondernemingen/balans.py", None, "_BALANS",
     {"_na": "lambda w: {v: t[0] for v, t in w.items()}"}),
    (["ifrs.ondernemingen.balans"], "veldbegrip", "ondernemingen/balans.py", None, "_BALANS",
     {"_na": "lambda w: {v: t[1] for v, t in w.items()}"}),
    *[(["ifrs.ondernemingen.kortlopend." + pad], "begrip", "ondernemingen/balans.py", "_kortlopend", naam, {})
      for pad, naam in [("totaal", "kort"), ("zonder_verkoopgroepen", "deel"), ("verkoopgroepen", "verkoop"),
                        ("activa", "actief"), ("passiva", "passief"), ("eigen_vermogen", "eigen"),
                        ("verplichtingen", "vreemd"), ("langlopend", "lang"), ("balanskop", "kop"),
                        ("groepskop", "groep")]],
    # ondernemingen/segmenten.py: de SEC-lezer levert de lokale naam
    (["us-gaap.ondernemingen.segmenten.segmentas"], "lokaal", "ondernemingen/segmenten.py", None, "_SEGMENT", {}),
    (["us-gaap.ondernemingen.segmenten.gebiedsas"], "lokaal", "ondernemingen/segmenten.py", None, "_GEBIED", {}),
    (["us-gaap.ondernemingen.segmenten.consolidatieas"], "lokaal", "ondernemingen/segmenten.py", None, "_CONSOLIDATIE", {}),
    (["us-gaap.ondernemingen.segmenten.overige_leden"], "lokaal", "ondernemingen/segmenten.py", None, "_OVERIG", {}),
    (["us-gaap.ondernemingen.segmenten.bedrijfssegmenten"], "lokaal", "ondernemingen/segmenten.py", "lid", '"OperatingSegmentsMember"', {}),
    (["us-gaap.ondernemingen.segmenten.stroom"], "begrip", "ondernemingen/segmenten.py", "telt", '"us-gaap:PaymentsToAcquirePropertyPlantAndEquipment"', {}),
    (["us-gaap.ondernemingen.segmenten.standen"], "lijst", "ondernemingen/segmenten.py", "telt", '("us-gaap:Assets", "us-gaap:LiabilitiesCurrent")', {}),
    # ondernemingen/herzieningen.py
    (["us-gaap.ondernemingen.herzieningen.pensioenlast"], "begrip", "ondernemingen/herzieningen.py", None, "_PENSIOEN", {}),
    (["us-gaap.ondernemingen.herzieningen.diensttijdkosten"], "begrip", "ondernemingen/herzieningen.py", None, "_DIENSTTIJD", {}),
    (["us-gaap.ondernemingen.herzieningen.nettowinst"], "begrip", "ondernemingen/herzieningen.py", "_pensioen", "winst", {}),
    (["us-gaap.ondernemingen.herzieningen.nettowinst"], "begrip", "ondernemingen/herzieningen.py", "_kostenstaat", "winst", {}),
    (["us-gaap.ondernemingen.herzieningen.bedrijfsresultaat"], "begrip", "ondernemingen/herzieningen.py", "_kostenstaat", "bedrijfswinst", {}),
    (["us-gaap.ondernemingen.herzieningen.belasting"], "begrip", "ondernemingen/herzieningen.py", "_kostenstaat", "belasting", {}),
    # ondernemingen/kasstroom.py
    (["us-gaap.ondernemingen.kasstroom.nettowinst"], "begrip", "ondernemingen/kasstroom.py", None, "_NETTO", {}),
    (["us-gaap.ondernemingen.kasstroom.minderheid"], "begrip", "ondernemingen/kasstroom.py", None, "_MINDERHEID", {}),
    (["ifrs.ondernemingen.kasstroom.operationeel", "ifrs.ondernemingen.kasstroom.operationeel_voortgezet",
      "us-gaap.ondernemingen.kasstroom.operationeel", "us-gaap.ondernemingen.kasstroom.operationeel_voortgezet"],
     "verzameling", "ondernemingen/kasstroom.py", None, "_KASPOSTEN", {}),
    (["ifrs.ondernemingen.kasstroom.groepswinst", "ifrs.ondernemingen.kasstroom.groepswinst_voortgezet"],
     "lijst", "ondernemingen/kasstroom.py", None, "_WINST", {"_na": "lambda w: w[_IFRS]"}),
    (["us-gaap.ondernemingen.kasstroom.groepswinst", "us-gaap.ondernemingen.kasstroom.groepswinst_voortgezet"],
     "lijst", "ondernemingen/kasstroom.py", None, "_WINST", {"_na": "lambda w: w[_US]"}),
    (["us-gaap.ondernemingen.kasstroom.belasting"], "begrip", "ondernemingen/kasstroom.py", "_bevestigt_netto", "belasting", {}),
    # ondernemingen/kasposten.py
    (["ifrs.ondernemingen.kasstroom.operationeel"], "begrip", "ondernemingen/kasposten.py", None, "_KAS", {}),
    (["us-gaap.ondernemingen.kasstroom.operationeel"], "begrip", "ondernemingen/kasposten.py", None, "_US_KAS", {}),
    (["ifrs.ondernemingen.kasstroom.operationeel_voortgezet"], "begrip", "ondernemingen/kasposten.py", "_kas",
     'kas + "ContinuingOperations"', {"kas": "_KAS"}),
    (["us-gaap.ondernemingen.kasstroom.operationeel_voortgezet"], "begrip", "ondernemingen/kasposten.py", "_kas",
     'kas + "ContinuingOperations"', {"kas": "_US_KAS"}),
    *[([f"{g}.ondernemingen.kasstroom.{soort}{achter}"], "begrip", "ondernemingen/kasposten.py", "_kas",
       '(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit',
       {"ifrs": str(g == "ifrs"), "activiteit": repr(activiteit), "_na": f"lambda w: w{uitbreiding}"})
      for g in ("ifrs", "us-gaap")
      for soort, activiteit in (("investeringen", "InvestingActivities"), ("financiering", "FinancingActivities"))
      for achter, uitbreiding in (("", ""), ("_voortgezet", ' + "ContinuingOperations"'))],
    (["ifrs.ondernemingen.kasstroom.investeringen"], "begrip", "ondernemingen/kasposten.py", "_andere_kasstroom", "saldo", {}),
    (["ifrs.ondernemingen.kasstroom.investeringen"], "begrip", "ondernemingen/kasposten.py", "_kapitaaluitgave", "saldo", {}),
    (["ifrs.ondernemingen.kasstroom.investeringen_voortgezet"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_IFRS + "CashFlowsFromUsedInInvestingActivitiesContinuingOperations"', {}),
    (["us-gaap.ondernemingen.kasposten.overige_investeringen"], "begrip", "ondernemingen/kasposten.py", None, "_OVERIG_US", {}),
    (["ifrs.ondernemingen.kasposten.kortlopende_leningen"], "begrip", "ondernemingen/kasposten.py", "_indeling",
     '_IFRS + "CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings"', {}),
    (["ifrs.ondernemingen.kasposten.inkoop_eigen_aandelen"], "begrip", "ondernemingen/kasposten.py", "_indeling",
     '_IFRS + "PaymentsToAcquireOrRedeemEntitysShares"', {}),
    (["ifrs.ondernemingen.kasposten.overige_aankopen", "us-gaap.ondernemingen.kasposten.overige_aankopen"],
     "verzameling", "ondernemingen/kasposten.py", None, "_OVERIGE_AANKOPEN", {}),
    (["ifrs.ondernemingen.kasposten.ontvangsten", "us-gaap.ondernemingen.kasposten.ontvangsten"],
     "verzameling", "ondernemingen/kasposten.py", None, "_ONTVANGSTEN", {}),
    (["ifrs.ondernemingen.kasposten.verkoop_bedrijf"], "begrip", "ondernemingen/kasposten.py", None, "_VERKOOP_BEDRIJF", {}),
    (["ifrs.ondernemingen.kasposten.overig_investeringssaldo"], "begrip", "ondernemingen/kasposten.py", None, "_OVERIG_SALDO", {}),
    (["ifrs.ondernemingen.kasposten.materieel"], "begrip", "ondernemingen/kasposten.py", None, "_MATERIEEL", {}),
    (["ifrs.ondernemingen.kasposten.immaterieel"], "begrip", "ondernemingen/kasposten.py", None, "_IMMATERIEEL", {}),
    (["ifrs.ondernemingen.kasposten.brede_aankoop"], "begrip", "ondernemingen/kasposten.py", None, "_BREDE_AANKOOP", {}),
    (["ifrs.ondernemingen.kasposten.brede_verkoop"], "begrip", "ondernemingen/kasposten.py", "_andere_kasstroom",
     '_BREDE_AANKOOP.replace("PurchaseOf", "ProceedsFromDisposalsOf")', {}),
    (["ifrs.ondernemingen.kasposten.financiele_aankopen"], "verzameling", "ondernemingen/kasposten.py", None, "_FINANCIEEL", {}),
    (["us-gaap.ondernemingen.kasposten.afschrijving"], "begrip", "ondernemingen/kasposten.py", "_bevestigd_in_segmentstaat",
     '_US + "Depreciation"', {}),
    (["ifrs.ondernemingen.kasposten.investeringsinstroom"], "begrip", "ondernemingen/kasposten.py", "_andere_kasstroom",
     '_IFRS + "InflowsOfCashFromInvestingActivities"', {}),
    (["ifrs.ondernemingen.kasposten.investeringsuitstroom"], "begrip", "ondernemingen/kasposten.py", "_andere_kasstroom",
     '_IFRS + "OutflowsOfCashFromInvestingActivities"', {}),
    (["ifrs.ondernemingen.kasposten.overige_vaste_activa"], "begrip", "ondernemingen/kasposten.py", "_kapitaaluitgave", "activa", {}),
    (["ifrs.ondernemingen.kasposten.financieel_naast_kapitaaluitgaven"], "verzameling", "ondernemingen/kasposten.py",
     "_kapitaaluitgave", "financieel", {}),
    (["ifrs.ondernemingen.kasposten.leases"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_IFRS + "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"', {}),
    (["ifrs.ondernemingen.kasposten.rente_financiering"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_IFRS + "InterestPaidClassifiedAsFinancingActivities"', {}),
    (["ifrs.ondernemingen.kasposten.rente_operationeel"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_IFRS + "InterestPaidClassifiedAsOperatingActivities"', {}),
    (["ifrs.ondernemingen.kasposten.beloning"], "lijst", "ondernemingen/kasposten.py", "_kas",
     ["kosten", '_IFRS + "AdjustmentsForSharebasedPayments"'], {}),
    (["us-gaap.ondernemingen.kasposten.materieel"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_US + "PaymentsToAcquirePropertyPlantAndEquipment"', {}),
    (["us-gaap.ondernemingen.kasposten.immaterieel"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_US + "PaymentsToAcquireIntangibleAssets"', {}),
    (["us-gaap.ondernemingen.kasposten.leases"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_US + "FinanceLeasePrincipalPayments"', {}),
    (["us-gaap.ondernemingen.kasposten.beloning"], "lijst", "ondernemingen/kasposten.py", "_kas",
     ['_US + "ShareBasedCompensation"'], {}),
    (["us-gaap.ondernemingen.kasposten.beleggingen"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_US + "PaymentsForProceedsFromInvestments"', {}),
    (["us-gaap.ondernemingen.kasposten.investeringen_beeindigd"], "begrip", "ondernemingen/kasposten.py", "_kas",
     '_US + "CapitalExpenditureDiscontinuedOperations"', {}),
    # ondernemingen/bedrijfsresultaat.py
    (["ifrs.ondernemingen.omzet", "us-gaap.ondernemingen.omzet"], "lijst", "ondernemingen/bedrijfsresultaat.py", None, "_OMZET", {}),
    (["ifrs.ondernemingen.bedrijfsresultaat", "us-gaap.ondernemingen.bedrijfsresultaat"], "lijst",
     "ondernemingen/bedrijfsresultaat.py", None, "_RESULTAAT", {}),
    (["us-gaap.ondernemingen.kostprijs"], "lijst", "ondernemingen/bedrijfsresultaat.py", None, "_KOSTPRIJS_US", {}),
    (["ifrs.ondernemingen.kostprijs", "us-gaap.ondernemingen.kostprijs"], "lijst",
     "ondernemingen/bedrijfsresultaat.py", None, "_KOSTPRIJS", {}),
    (["us-gaap.ondernemingen.goederenomzet"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_GOEDEREN", {}),
    (["us-gaap.ondernemingen.goederenkostprijs"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_GOEDERENKOSTEN", {}),
    (["us-gaap.ondernemingen.brutowinst"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_BRUTO", {}),
    (["ifrs.ondernemingen.brutowinst"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_kosten", '"ifrs-full:GrossProfit"', {}),
    (["ifrs.ondernemingen.overige_belastingen"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_BELASTING", {}),
    (["us-gaap.ondernemingen.omzet_inclusief_belasting"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_INCLUSIEF", {}),
    (["ifrs.ondernemingen.kostprijs", "us-gaap.ondernemingen.kostprijs", "us-gaap.ondernemingen.brutowinst",
      "ifrs.ondernemingen.brutowinst"], "verzameling", "ondernemingen/bedrijfsresultaat.py", None, "_KOSTENPOSTEN", {}),
    (["ifrs.ondernemingen.omzet", "us-gaap.ondernemingen.omzet", "ifrs.ondernemingen.bedrijfsresultaat",
      "us-gaap.ondernemingen.bedrijfsresultaat", "us-gaap.ondernemingen.omzet_inclusief_belasting",
      "us-gaap.ondernemingen.brutowinst", "us-gaap.ondernemingen.nettowinst", "ifrs.ondernemingen.brutowinst"],
     "verzameling", "ondernemingen/bedrijfsresultaat.py", None, "_RESULTATENREKENING", {}),
    (["us-gaap.ondernemingen.bedrijfslasten"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_LASTEN", {}),
    (["us-gaap.ondernemingen.overige_baten_en_lasten"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_OVERIG", {}),
    (["us-gaap.ondernemingen.winsttotalen", "ifrs.ondernemingen.winsttotalen"], "verzameling",
     "ondernemingen/bedrijfsresultaat.py", None, "_WINST", {}),
    (["ifrs.ondernemingen.resultaatkop"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_volledige_staat",
     '"ifrs-full:IncomeStatementAbstract"', {}),
    (["ifrs.ondernemingen.winstkop"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_volledige_staat",
     '"ifrs-full:ProfitLossAbstract"', {}),
    (["ifrs.ondernemingen.nettowinst", "ifrs.ondernemingen.bedrijfsresultaat"], "lijst",
     "ondernemingen/bedrijfsresultaat.py", "_volledige_staat", ["winst", "bedrijf"], {}),
    (["ifrs.ondernemingen.bedrijfslasten"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_groepsrelaties",
     '"ifrs-full:OperatingExpense"', {}),
    (["us-gaap.ondernemingen.bedrijfsresultaat"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_groepsrelaties",
     '"us-gaap:OperatingIncomeLoss"', {}),
    (["ifrs.ondernemingen.voor_belasting"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_groepsrelaties",
     '"ifrs-full:ProfitLossBeforeTax"', {}),
    (["ifrs.ondernemingen.omzet"], "lijst", "ondernemingen/bedrijfsresultaat.py", None, ["_OMZET_IFRS"], {}),
    (["ifrs.ondernemingen.bedrijfslasten"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_LASTEN_IFRS", {}),
    (["ifrs.ondernemingen.rentelasten"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_RENTE", {}),
    (["ifrs.ondernemingen.voor_belasting"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_VOOR_IFRS", {}),
    (["ifrs.ondernemingen.deelnemingen"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_DEELNEMINGEN", {}),
    (["ifrs.ondernemingen.bedrijfskosten"], "verzameling", "ondernemingen/bedrijfsresultaat.py", None, "_BEDRIJFSKOSTEN", {}),
    (["us-gaap.ondernemingen.verkoopkosten"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_VERKOOP", {}),
    (["us-gaap.ondernemingen.kosten_en_lasten"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_KOSTEN", {}),
    (["us-gaap.ondernemingen.onderzoek"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_ONDERZOEK", {}),
    (["us-gaap.ondernemingen.bedrijfskosten"], "verzameling", "ondernemingen/bedrijfsresultaat.py", None, "_BEDRIJF", {}),
    (["us-gaap.ondernemingen.buiten_bedrijfsresultaat"], "gewichten", "ondernemingen/bedrijfsresultaat.py", None, "_BUITEN", {}),
    (["us-gaap.ondernemingen.omzetbasis"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_jaarposten", '"us-gaap:Revenues"', {}),
    (["us-gaap.ondernemingen.lopend_onderzoek"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_jaarposten",
     '"us-gaap:ResearchAndDevelopmentInProcess"', {}),
    (["us-gaap.ondernemingen.omzet"], "lijst", "ondernemingen/bedrijfsresultaat.py", None, "_OMZET[1:]", {}),
    (["us-gaap.ondernemingen.opbouw_kosten_en_lasten"], "gewichten", "ondernemingen/bedrijfsresultaat.py", "_jaarposten",
     '{"us-gaap:CostOfGoodsAndServicesSold": 1, _VERKOOP: 1, "us-gaap:DepreciationDepletionAndAmortization": 1}', {}),
    (["us-gaap.ondernemingen.kostprijs_goederen_en_diensten"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_jaarposten",
     "kostprijs", {}),
    (["ifrs.ondernemingen.contractomzet"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_CONTRACT", {}),
    (["ifrs.ondernemingen.nettowinst"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_NETTO", {}),
    (["ifrs.ondernemingen.financieel_resultaat"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_FINANCIEEL", {}),
    (["ifrs.ondernemingen.winstbelasting"], "begrip", "ondernemingen/bedrijfsresultaat.py", None, "_TAKS", {}),
    (["ifrs.ondernemingen.brutowinst"], "begrip", "ondernemingen/bedrijfsresultaat.py", "_voor_financiering", "bruto", {}),
    (["ifrs.ondernemingen.kostprijs"], "lijst", "ondernemingen/bedrijfsresultaat.py", "_voor_financiering",
     ['"ifrs-full:CostOfSales"'], {}),
    (["ifrs.ondernemingen.buiten_bedrijf_functioneel"], "gewichten", "ondernemingen/bedrijfsresultaat.py",
     "_voor_financiering", "buiten", {}),
    (["ifrs.ondernemingen.functionele_lasten"], "gewichten", "ondernemingen/bedrijfsresultaat.py",
     "_voor_financiering", "lasten", {}),
    (["ifrs.ondernemingen.buiten_bedrijf_naar_aard"], "gewichten", "ondernemingen/bedrijfsresultaat.py",
     "_netto_omzet", "buiten", {}),
    (["ifrs.ondernemingen.overige_bedrijfsposten"], "gewichten", "ondernemingen/bedrijfsresultaat.py", "_netto_omzet",
     '{"ifrs-full:OtherOperatingIncomeExpense": 1, "ifrs-full:MiscellaneousOtherOperatingIncome": 1, '
     '"ifrs-full:MiscellaneousOtherOperatingExpense": -1}', {}),
    (["ifrs.ondernemingen.winstverdeling"], "gewichten", "ondernemingen/bedrijfsresultaat.py", "_winstketen", "verdeling", {}),
    # ondernemingen/voortgezet.py
    *[(["us-gaap.ondernemingen.voortgezet." + pad], "begrip", "ondernemingen/voortgezet.py", None, naam, {})
      for pad, naam in [("afgestoten_omzet", "OMZET"), ("afgestoten_resultaat", "RESULTAAT"), ("activa", "_ACTIVA"),
                        ("vlottend", "_VLOTTEND"), ("kortlopend", "_KORT"), ("afgestoten_activa", "_AF_ACTIVA"),
                        ("afgestoten_vlottend", "_AF_VLOTTEND"), ("afgestoten_vast", "_AF_VAST"),
                        ("afgestoten_kortlopend", "_AF_KORT"), ("gebruiksrecht", "_RECHT"),
                        ("minimale_leasebetalingen", "_MINIMUM")]],
    (["us-gaap.ondernemingen.voortgezet.nettowinst"], "begrip", "ondernemingen/voortgezet.py", "afzonderlijk", "netto", {}),
    (["us-gaap.ondernemingen.voortgezet.voortgezette_winst"], "begrip", "ondernemingen/voortgezet.py", "afzonderlijk", "door", {}),
    (["us-gaap.ondernemingen.voortgezet.balanskop"], "begrip", "ondernemingen/voortgezet.py", "_groepsbalans", "kop", {}),
    (["us-gaap.ondernemingen.voortgezet.afgestoten_segment"], "lokaal", "ondernemingen/voortgezet.py", "segmentbalans",
     '"SegmentDiscontinuedOperationsMember"', {}),
    (["us-gaap.ondernemingen.voortgezet.bedrijfssegmenten"], "lokaal", "ondernemingen/voortgezet.py", "segmentbalans",
     '"OperatingSegmentsMember"', {}),
    (["us-gaap.ondernemingen.voortgezet.nettowinst", "us-gaap.ondernemingen.voortgezet.activa",
      "us-gaap.ondernemingen.voortgezet.kortlopend", "us-gaap.ondernemingen.voortgezet.gebruiksrecht",
      "us-gaap.ondernemingen.voortgezet.kortlopende_leaseverplichting"], "companyfacts",
     "ondernemingen/voortgezet.py", "_kwartaal", '("NetIncomeLoss", "Assets", "LiabilitiesCurrent", recht, schuld)', {}),
    (["us-gaap.ondernemingen.voortgezet.leaseposten"], "lijst", "ondernemingen/voortgezet.py", "_leasebreuk", "posten", {}),
    (["us-gaap.ondernemingen.voortgezet.leaselasten"], "companyfacts", "ondernemingen/voortgezet.py", "_leasebreuk",
     '("OperatingLeaseExpense", "OperatingLeasePayments")', {}),
    (["ifrs.ondernemingen.afstoting.verkoop"], "lijst", "ondernemingen/voortgezet.py", "toets_afstoting",
     "verkoop", {"_na": 'lambda w: tuple("ifrs-full:" + t for t in w)'}),
    *[(["ifrs.ondernemingen.afstoting." + pad], "begrip", "ondernemingen/voortgezet.py", "toets_afstoting",
       f'"{naam}"', {"_na": 'lambda w: "ifrs-full:" + w'})
      for pad, naam in [("operationeel", "CashFlowsFromUsedInOperatingActivitiesDiscontinuedOperations"),
                        ("financiering", "CashFlowsFromUsedInFinancingActivitiesDiscontinuedOperations"),
                        ("kasmutatie", "IncreaseDecreaseInCashAndCashEquivalentsDiscontinuedOperations"),
                        ("resultaat", "ProfitLossFromDiscontinuedOperations")]],
]

# Tekstconstanten die geen koppeling zijn, met de reden. De rest moet in een koppeling terugkomen.
NAAMREGELS = {
    "kasposten.py:_indeling": "begin- of eindtoets op de naam, of gelijkheid op alleen de lokale naam (ook extensies)",
}


def oude_bron(commit, bestand):
    return subprocess.run(["git", "-C", str(WERKMAP), "show", f"{commit}:{NORMALISATIE}{bestand}"],
                          capture_output=True, text=True, check=True).stdout


def _plat(tekst):
    return " ".join(tekst.split()).replace("( ", "(").replace(" )", ")").replace(", )", ",)")


class Module:
    """De constanten van één oud bestand, uitgerekend zonder de code uit te voeren."""

    def __init__(self, commit, bestand, modules):
        self.commit, self.bestand, self.bron = commit, bestand, oude_bron(commit, bestand)
        self.boom = ast.parse(self.bron)
        self.ns = {"re": re}
        for knoop in self.boom.body:
            if isinstance(knoop, ast.ImportFrom) and knoop.level:
                pad = self._pad(knoop)
                if pad:
                    andere = modules(pad)
                    for alias in knoop.names:
                        if alias.name in andere.ns:
                            self.ns[alias.asname or alias.name] = andere.ns[alias.name]
            elif isinstance(knoop, ast.Assign):
                self._toewijzing(knoop, self.ns)

    def _pad(self, knoop):
        """Het geïmporteerde bestand binnen normalisatie, of None (pakket, elders of geen bestand)."""
        delen = list(Path(self.bestand).parent.parts)
        if knoop.level - 1 > len(delen) or not knoop.module:
            return None
        delen = delen[:len(delen) - (knoop.level - 1)] + knoop.module.split(".")
        for kandidaat in ("/".join(delen) + ".py", "/".join(delen) + "/__init__.py"):
            if subprocess.run(["git", "-C", str(WERKMAP), "cat-file", "-e", f"{self.commit}:{NORMALISATIE}{kandidaat}"],
                              capture_output=True).returncode == 0:
                return kandidaat
        return None

    @staticmethod
    def _toewijzing(knoop, ns):
        try:
            waarde = eval(compile(ast.Expression(knoop.value), "<oud>", "eval"), dict(ns))
        except Exception:  # noqa: BLE001 - alleen constanten tellen
            return
        for doel in knoop.targets:
            if isinstance(doel, ast.Name):
                ns[doel.id] = waarde
            elif isinstance(doel, ast.Tuple) and all(isinstance(e, ast.Name) for e in doel.elts):
                try:
                    for e, w in zip(doel.elts, waarde, strict=True):
                        ns[e.id] = w
                except (TypeError, ValueError):
                    pass

    def waarde(self, functie, uitdrukking, bindingen):
        if isinstance(uitdrukking, list):
            return tuple(self.waarde(functie, u, bindingen) for u in uitdrukking)
        if _plat(uitdrukking) not in _plat(self.bron):
            raise SystemExit(f"{self.bestand}: uitdrukking niet gevonden: {uitdrukking}")
        ns = dict(self.ns)
        bindingen = dict(bindingen)
        na = bindingen.pop("_na", None)
        if functie:
            knoop = next(k for k in ast.walk(self.boom) if isinstance(k, ast.FunctionDef) and k.name == functie)
            for k in ast.walk(knoop):
                if isinstance(k, ast.Assign):
                    self._toewijzing(k, ns)
        for naam, tekst in bindingen.items():
            ns[naam] = eval(tekst, dict(ns))
        waarde = eval(uitdrukking, ns)
        return eval(na, ns)(waarde) if na else waarde


def tabelwaarde(tabellen, pad):
    grondslag, *delen = pad.split(".")
    waarde = tabellen[grondslag]
    for deel in delen:
        waarde = waarde[deel]
    return waarde


def lokale_naam(begrip):
    return begrip.partition(":")[2]


def vergelijk(soort, oud, nieuw_paden, tabellen):
    """Geef (begrippen op de referentiecommit, begrippen in de tabel, volgorde gelijk)."""
    nieuw = [tabelwaarde(tabellen, p) for p in nieuw_paden]
    if soort == "veldbegrip":
        (tabel,) = nieuw
        return [f"{v}={t}" for v, t in oud.items()], [f"{v}={t}" for v, t in tabel.items()], True
    if soort == "gewichten":
        (tabel,) = nieuw
        oud_l, nieuw_l = [f"{t} ({w:+d})" for t, w in oud.items()], [f"{t} ({w:+d})" for t, w in tabel.items()]
        return oud_l, nieuw_l, oud_l == nieuw_l
    plat = [b for w in nieuw for b in ([w] if isinstance(w, str) else w)]
    oud_l = [oud] if isinstance(oud, str) else list(oud)
    if soort == "lokaal":
        return oud_l, plat, [lokale_naam(b) for b in plat] == oud_l
    if soort == "companyfacts":
        oud_l = ["us-gaap:" + b for b in oud_l]
    if soort in ("verzameling", "companyfacts") and not isinstance(oud, (str, tuple, list)):
        oud_l = sorted(oud_l)
        return oud_l, sorted(plat), True
    return oud_l, plat, oud_l == plat


def _volgorde(soort, oud, gelijk):
    if not gelijk:
        return "ANDERS"
    if soort == "veldbegrip" or (soort in ("verzameling", "companyfacts") and isinstance(oud, (set, frozenset))):
        return "n.v.t."
    if isinstance(oud, str):
        return "n.v.t."
    return "gelijk"


def main(commit):
    tabellen = {g: json.loads((WERKMAP / NORMALISATIE / "tabellen" / b).read_text()) for g, b in TABELLEN.items()}
    cache = {}

    def module(bestand):
        if bestand not in cache:
            cache[bestand] = Module(commit, bestand, module)
        return cache[bestand]

    goed, gezien_oud, gebruikt = True, set(), set()
    print(f"Referentie {commit}; tabellen uit de werkmap.\n")
    print("| Koppeling in de tabel | Startcommit | Tabel | Alleen startcommit | Alleen tabel | Volgorde |")
    print("|---|---|---|---|---|---|")
    for paden, soort, bestand, functie, uitdrukking, bindingen in KOPPELINGEN:
        oud = module(bestand).waarde(functie, uitdrukking, bindingen)
        oud_l, nieuw_l, volgorde = vergelijk(soort, oud, paden, tabellen)
        vergelijkbaar = ([lokale_naam(b) for b in nieuw_l] if soort == "lokaal" else nieuw_l)
        alleen_oud = sorted(set(oud_l) - set(vergelijkbaar))
        alleen_nieuw = sorted(set(vergelijkbaar) - set(oud_l))
        goed &= not alleen_oud and not alleen_nieuw and volgorde
        gebruikt.update(paden)
        for b in oud_l:
            gezien_oud.add(b.split("=")[-1].split(" (")[0])
        plaats = f"{bestand}" + (f" `{functie}`" if functie else "")
        tekst = " ; ".join(uitdrukking) if isinstance(uitdrukking, list) else uitdrukking
        print(f"| {' + '.join(f'`{p}`' for p in paden)} | {plaats}: `{tekst}` = "
              f"{', '.join(oud_l)} | {', '.join(nieuw_l)} | {', '.join(alleen_oud) or '—'} | "
              f"{', '.join(alleen_nieuw) or '—'} | {_volgorde(soort, oud, volgorde)} |")

    # Elk tabelpad komt in een koppeling voor; anders bevat de tabel een begrip dat de code niet gebruikte.
    def bladeren(waarde, pad):
        if isinstance(waarde, dict) and not all(isinstance(v, int) for v in waarde.values()):
            for k, v in waarde.items():
                yield from bladeren(v, f"{pad}.{k}")
        else:
            yield pad
    alle = {p for g, t in tabellen.items() for p in bladeren(t, g)}
    los = sorted(p for p in alle if not any(p == g or p.startswith(g + ".") for g in gebruikt))
    print(f"\nTabelpaden zonder koppeling op de startcommit: {', '.join(los) or 'geen'}")
    goed &= not los

    # Volledigheid: elke tekstconstante in de oude modelcode met een begripsnaam komt in een koppeling
    # terug (ook als deel van een gevormde naam), of staat in een naamregel.
    print("\nTekstconstanten op de startcommit zonder koppeling (naamregels):")
    bestanden = subprocess.run(["git", "-C", str(WERKMAP), "ls-tree", "-r", "--name-only", commit, NORMALISATIE],
                               capture_output=True, text=True, check=True).stdout.split()
    begrip = re.compile(r"^(?:ifrs-full|us-gaap|srt|dei):\w*$|^[A-Z][a-z0-9]+[A-Z]\w*$|^[A-Z][a-z]+s?$")
    for pad in sorted(bestanden):
        relatief = pad.removeprefix(NORMALISATIE)
        if not pad.endswith(".py") or relatief.startswith("lezers/") or relatief == "identificatie.py":
            continue
        boom = ast.parse(oude_bron(commit, relatief))
        documentatie = {id(k.body[0].value) for k in ast.walk(boom)
                        if isinstance(k, (ast.Module, ast.FunctionDef, ast.ClassDef)) and k.body
                        and isinstance(k.body[0], ast.Expr)}
        for k in ast.walk(boom):
            if not (isinstance(k, ast.Constant) and isinstance(k.value, str)) or id(k) in documentatie:
                continue
            tekst = k.value
            if not begrip.match(tekst) or tekst in ("Details$",):
                continue
            gedekt = any(tekst == b or tekst in b for b in gezien_oud)
            if not gedekt:
                print(f"- {relatief}:{k.lineno} `{tekst}`")
    print("\nResultaat: " + ("alle koppelingen gelijk" if goed else "VERSCHIL"))
    return 0 if goed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "HEAD"))
