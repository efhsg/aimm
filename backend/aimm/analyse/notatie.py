"""Getallen en opsommingen zoals zij in een Nederlandse zin staan. Rondt alleen af voor die zin; de uitkomst zelf houdt het hele bedrag."""

from decimal import ROUND_HALF_UP, Decimal


def getal(waarde, hoogstens, minstens=0):
    """Met zoveel decimalen als nodig, tussen `minstens` en `hoogstens`."""
    heel, _, deel = f"{Decimal(waarde).quantize(Decimal(1).scaleb(-hoogstens), ROUND_HALF_UP):,f}".partition(".")
    deel = deel.rstrip("0").ljust(minstens, "0")
    return heel.translate(str.maketrans(",-", ".−")) + (f",{deel}" if deel else "")


def per_aandeel(waarde, valuta, hoogstens=2):
    return f"{getal(waarde, hoogstens, 2)} {valuta}"


def gemeld(waarde, valuta):
    """Een bedrag zoals de bron het meldt: met al haar decimalen en minstens twee."""
    return per_aandeel(waarde, valuta, max(2, len(waarde.partition(".")[2])))


def opsomming(delen):
    delen = list(delen)
    return delen[0] if len(delen) == 1 else ", ".join(delen[:-1]) + " en " + delen[-1]


def jarenreeks(jaren):
    """Opeenvolgende boekjaren als bereik: 2017–2019 en 2021."""
    delen = []
    for jaar in sorted(jaren):
        if delen and delen[-1][1] == jaar - 1:
            delen[-1][1] = jaar
        else:
            delen.append([jaar, jaar])
    return opsomming(str(a) if a == b else f"{a}–{b}" for a, b in delen)
