"""De rente op tienjaars staatsleningen: Eurostat voor de euro en het Amerikaanse ministerie van Financiën voor de dollar."""

from aimm.ophalen.web import Antwoord, haal

_EUROSTAT = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_euryld_d"
             "?format=JSON&maturity=Y10&yld_curv=SPOT_RT&bonds=CGB_EA_AAA&lastTimePeriod=10")
_TREASURY = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
             "?data=daily_treasury_yield_curve&field_tdr_date_value_month=")


def rente(valuta: str, maand: str | None) -> Antwoord:
    """De laatste dagen in de euro, of alle dagen van deze maand (JJJJMM) in de dollar. Een maand zonder cijfers is leeg."""
    if valuta == "EUR":
        return haal(_EUROSTAT, "Eurostat", seconden=10)
    if valuta == "USD":
        antwoord = haal(_TREASURY + maand, "US Treasury", accept="application/xml", seconden=10)
        # De Treasury geeft 404 voor een maand waarin zij nog niets publiceerde. Dat is geen storing.
        return Antwoord(antwoord.opgehaald_op, b"") if antwoord.status == 404 else antwoord
    raise ValueError(f"Geen bron voor de rente in {valuta}.")
