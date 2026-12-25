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
    """De bron van deze rente met haar soort en identificaties, de nieuwste eerst, of niets als AIMM er geen heeft."""
    valuta = _valuta(reeks)
    # De Treasury levert per maand. Aan het begin van een maand staat de nieuwste rente nog in de vorige.
    maanden = [f"{dag:%Y%m}" for dag in (vandaag, vandaag - timedelta(days=vandaag.day))] if valuta == "USD" else [None]
    return {f"{SOORT} {valuta}": (SOORT, [(valuta, maand) for maand in maanden])} if valuta in _BRONNEN else {}


def is_rente(bron):
    return bron in {f"{SOORT} {valuta}" for valuta in _BRONNEN}


def controleer(bestand, valuta, vorige):
    """ValueError als een zojuist opgehaald bestand geen rente noemt, of een oudere dan het bewaarde."""
    dag, _ = laatste(bestand.inhoud, valuta)
    try:
        bewaard = laatste(vorige.inhoud, valuta)[0] if vorige else ""
    except ValueError:
        bewaard = ""
    if dag < bewaard:
        raise ValueError("De bron levert alleen een oudere rente dan de bewaarde.")


def normaliseer(reeks, bestanden):
    if (valuta := _valuta(reeks)) is None:
        return None
    if valuta not in _BRONNEN:
        return {"valuta": valuta, "reden": f"AIMM heeft geen bron voor de rente op tienjaars staatsleningen in {valuta}."}
    if (bestand := bestanden.get(f"{SOORT} {valuta}")) is None:
        return {"valuta": valuta, "reden": f"De rente op tienjaars staatsleningen in {valuta} is nog niet opgehaald."}
    try:
        dag, waarde = laatste(bestand.inhoud, valuta)
    except ValueError as fout:
        # De rente is alleen een grens: zonder haar gelden de koers en de percentages nog.
        return {"valuta": valuta, "reden": str(fout)}
    naam, meting, link = _BRONNEN[valuta]
    return {"valuta": valuta, "waarde": str(waarde), "datum": dag, "bron": naam, "meting": meting,
            "link": f"{link}{dag[:4]}{dag[5:7]}" if valuta == "USD" else link, "opgehaald_op": bestand.opgehaald_op.isoformat()}
