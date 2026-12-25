"""Eén melding per oorzaak: welke invoer open blijft, wat daardoor wegvalt en wat vaststaat.

De technische reden per bedrag blijft in de herkomst. Elders verwijst een open maat kort naar
de open invoer; de melding zegt het één keer in beleggerstaal.
"""


def _gemiddeld_open(rij, maat):
    """Geen gemiddeld kapitaal: de begin- of eindbalans staat niet vast. De omloop kan een eigen basis hebben."""
    kapitaal = rij.get("kapitaal")
    if not kapitaal:
        return False
    basis = kapitaal.get("omloopbasis", kapitaal) if maat == "omloop" else kapitaal
    return "gemiddeld" not in basis


# Per invoer: naam voor de verwijzing, de zin over de oorzaak (één jaar, meer jaren),
# de maten die kunnen wegvallen en of de invoer in een jaar open is voor een maat.
INVOER = {
    "resultaat": ("Bedrijfsresultaat",
                  ("vermeldt het jaarverslag geen eenduidig bedrijfsresultaat",
                   "vermelden de jaarverslagen geen eenduidig bedrijfsresultaat"),
                  ("marge", "rendement"), lambda rij, maat: rij.get("resultaat") is None),
    "omzet": ("Netto-omzet",
              ("vermeldt het jaarverslag geen eenduidige netto-omzet",
               "vermelden de jaarverslagen geen eenduidige netto-omzet"),
              ("marge", "omloop"), lambda rij, maat: rij.get("omzet") is None),
    "kapitaal": ("Gemiddeld aangewend kapitaal",
                 ("staat de begin- of eindbalans niet eenduidig vast, en daarmee het gemiddeld aangewend kapitaal",
                  "staan de begin- of eindbalansen niet eenduidig vast, en daarmee het gemiddeld aangewend kapitaal"),
                 ("rendement", "omloop"), _gemiddeld_open),
}
NAMEN = {"marge": "operationele marge", "rendement": "rendement op aangewend kapitaal", "omloop": "omloop"}


def verwijzing(naam):
    return f"{naam} niet vast te stellen"


def ontbrekend_boekjaar(rij):
    """De reden waarom het hele boekjaar ontbreekt; None bij een jaar met jaarverslag."""
    return None if rij.get("verslag") else rij.get("reden")


def _open(rij, veld, maat):
    _, _, maten, open_ = INVOER[veld]
    return maat in maten and open_(rij, maat)


def open_invoer(rij, maat=None):
    """De open invoer van een jaar met jaarverslag; een ontbrekend boekjaar heeft een eigen reden."""
    if not rij.get("verslag"):
        return []
    return [veld for veld, (_, _, maten, _) in INVOER.items()
            if any(_open(rij, veld, m) for m in ((maat,) if maat else maten))]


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
    for veld, (_, (enkel, meer), alle, _) in INVOER.items():
        rijen = [r for r in reeks if veld in open_invoer(r)]
        if not rijen:
            continue
        jaren = [r["jaar"] for r in rijen]
        maten = [m for m in alle if any(_open(r, veld, m) for r in rijen)]
        tekst = (f"Voor {_jaren(jaren)} {enkel if len(jaren) == 1 else meer}. Daardoor ontbreken "
                 f"{_opsomming([NAMEN[m] for m in maten])} voor {'dat jaar' if len(jaren) == 1 else 'die jaren'}.")
        if vast := _vast(rijen, veld, maten):
            tekst += f" {_opsomming(vast).capitalize()} {'staat' if len(vast) == 1 else 'staan'} vast."
        uitkomst.append({"invoer": veld, "jaren": jaren, "maten": maten, "tekst": tekst})
    return uitkomst
