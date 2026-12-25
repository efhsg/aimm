"""De rente op tienjaars staatsleningen in de valuta van de kas. Zij hoort bij een valuta, niet bij een notering of onderneming."""

from datetime import timedelta

from .lezers.rente import laatste

SOORT = "rente"
# Per valuta de bron, wat zij meet en waar de belegger haar terugvindt.
_BRONNEN = {
    "EUR": ("Eurostat", "spotrente op staatsleningen met AAA in het eurogebied",
            "https://ec.europa.eu/eurostat/databrowser/view/irt_euryld_d/default/table?lang=en"),
    "USD": ("US Treasury", "rente op pari van Amerikaanse staatsleningen",
            "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month="),
}


def _valuta(reeks):
    """De valuta van de kas van het laatste boekjaar, alleen bij een onderneming: een ander model rekent niet met die kas."""
    jaren = reeks.get("jaren") if reeks and reeks["model"] == "onderneming" else ()
    return (jaren[-1].get("kas") or {}).get("valuta") if jaren else None


def bron(reeks, vandaag):
    """De bron van deze rente met haar soort en identificatie, of niets als AIMM er geen heeft."""
    valuta = _valuta(reeks)
    # Een nieuwe maand is bij de Treasury nog leeg; na vijf dagen staat er zeker een handelsdag in.
    return {f"{SOORT} {valuta}": (SOORT, (valuta, f"{vandaag - timedelta(days=5):%Y%m}"))} if valuta in _BRONNEN else {}


def is_rente(bron):
    return bron in {f"{SOORT} {valuta}" for valuta in _BRONNEN}


def controleer(bestand, valuta):
    """ValueError als een zojuist opgehaald bestand geen rente noemt."""
    laatste(bestand.inhoud, valuta)


def normaliseer(reeks, bestanden):
    if (valuta := _valuta(reeks)) is None:
        return None
    if valuta not in _BRONNEN:
        return {"valuta": valuta, "reden": f"AIMM heeft geen bron voor de rente op tienjaars staatsleningen in {valuta}."}
    if (bestand := bestanden.get(f"{SOORT} {valuta}")) is None:
        return {"valuta": valuta, "reden": f"De rente op tienjaars staatsleningen in {valuta} is nog niet opgehaald."}
    dag, waarde = laatste(bestand.inhoud, valuta)
    naam, meting, link = _BRONNEN[valuta]
    return {"valuta": valuta, "waarde": str(waarde), "datum": dag, "bron": naam, "meting": meting,
            "link": f"{link}{dag[:4]}{dag[5:7]}" if valuta == "USD" else link, "opgehaald_op": bestand.opgehaald_op.isoformat()}
