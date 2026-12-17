"""De jaarreeks uit meerdere publicaties van dezelfde onderneming."""


def uit_publicaties(per_jaar, kies, lees):
    """Neem per boekjaar de gekozen publicatie.

    Wisselt de publicatie, bewaar dan ook wat de vorige over hetzelfde boekjaar meldt.
    Zo blijft een herziening zichtbaar.
    """
    jaren = []
    vorige = None
    for jaar, publicaties in sorted(per_jaar.items()):
        keuze = kies(publicaties)
        rij = lees(jaar, keuze, publicaties[keuze])
        if vorige != keuze and vorige in publicaties:
            rij["eerdere_opgave"] = lees(jaar, vorige, publicaties[vorige])
        jaren.append(rij)
        vorige = keuze
    return jaren
