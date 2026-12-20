"""Eén melding per oorzaak: welke invoer open blijft, wat daardoor wegvalt en wat vaststaat.

De technische reden per bedrag blijft in de herkomst. Elders verwijst een open maat kort naar
de open invoer; de melding zegt het één keer in beleggerstaal.
"""

# Per invoer: naam, wat het jaarverslag dan niet eenduidig vermeldt en de maten die wegvallen.
INVOER = {
    "resultaat": ("Bedrijfsresultaat", "eenduidig bedrijfsresultaat", ("marge", "rendement")),
    "omzet": ("Netto-omzet", "eenduidige netto-omzet", ("marge", "omloop")),
}
NAMEN = {"marge": "operationele marge", "rendement": "rendement op aangewend kapitaal", "omloop": "omloop"}


def verwijzing(naam):
    return f"{naam} niet vast te stellen"


def open_invoer(rij, maat=None):
    """De open invoer van een jaar met jaarverslag; een ontbrekend boekjaar heeft een eigen reden."""
    if not rij.get("verslag"):
        return []
    return [veld for veld, (_, _, maten) in INVOER.items()
            if rij.get(veld) is None and (maat is None or maat in maten)]


def reden(rij, maat=None):
    """De korte verwijzing voor een maat die door open invoer wegvalt, anders None."""
    return ". ".join(verwijzing(INVOER[veld][0]) for veld in open_invoer(rij, maat)) or None


def _jaren(jaren):
    """Opeenvolgende boekjaren als bereik: 2017–2019 en 2021."""
    delen, reeks = [], sorted(jaren)
    for jaar in reeks:
        if delen and delen[-1][1] == jaar - 1:
            delen[-1][1] = jaar
        else:
            delen.append([jaar, jaar])
    teksten = [str(a) if a == b else f"{a}–{b}" for a, b in delen]
    return _opsomming(teksten)


def _opsomming(delen):
    return delen[0] if len(delen) == 1 else ", ".join(delen[:-1]) + " en " + delen[-1]


def _vast(rijen, veld, maten):
    """Wat in alle getroffen jaren wel vaststaat."""
    kandidaten = [
        ("omzet", "omzet", lambda r: r.get("omzet") is not None),
        ("resultaat", "bedrijfsresultaat", lambda r: r.get("resultaat") is not None),
        ("omloop", "omloop", lambda r: "waarde" in r.get("kapitaal", {}).get("omloop", {})),
        ("kas", "kasstromen", lambda r: r.get("kas", {}).get("bedragen", {}).get("na_investeringen") is not None),
    ]
    return [naam for sleutel, naam, staat in kandidaten
            if sleutel != veld and sleutel not in maten and all(staat(r) for r in rijen)]


def meldingen(reeks):
    """Per open invoer één zin: wat ontbreekt, waarom, welke maten en jaren wegvallen en wat vaststaat."""
    uitkomst = []
    for veld, (_, omschrijving, maten) in INVOER.items():
        rijen = [r for r in reeks if veld in open_invoer(r)]
        if not rijen:
            continue
        jaren = [r["jaar"] for r in rijen]
        onderwerp = ("Het jaarverslag over " if len(jaren) == 1 else "De jaarverslagen over ") + _jaren(jaren)
        werkwoord = "vermeldt" if len(jaren) == 1 else "vermelden"
        tekst = (f"{onderwerp} {werkwoord} geen {omschrijving}. Daardoor ontbreken "
                 f"{_opsomming([NAMEN[m] for m in maten])} voor {'dat jaar' if len(jaren) == 1 else 'die jaren'}.")
        if vast := _vast(rijen, veld, maten):
            tekst += f" {_opsomming(vast).capitalize()} {'staat' if len(vast) == 1 else 'staan'} vast."
        uitkomst.append({"invoer": veld, "jaren": jaren, "maten": list(maten), "tekst": tekst})
    return uitkomst
