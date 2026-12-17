"""Zonder XBRL-publicatie zijn er geen bruikbare jaarbedragen."""


def normaliseer(groep, identificatie):
    reden = "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."
    if groep == "Insurance":
        reden = "Het model geldt niet voor verzekeraars."
    elif not groep:
        reden = "Bedrijfsgroep onbekend. Het is onzeker of het model van toepassing is."
    return {"model": "onderneming" if groep and groep != "Insurance" else None,
            "reden": reden, "jaren": [], "bron": "EODHD (alleen identificatie)",
            "opgehaald_op": identificatie.opgehaald_op.isoformat()}
