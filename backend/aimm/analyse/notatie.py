"""Getallen en opsommingen zoals zij in een Nederlandse zin staan. Rondt alleen af voor die zin; de uitkomst zelf houdt het hele bedrag."""

from decimal import ROUND_HALF_UP, Decimal


def getal(waarde, hoogstens, minstens=0):
    """Met zoveel decimalen als nodig, tussen `minstens` en `hoogstens`."""
    heel, _, deel = f"{Decimal(waarde).quantize(Decimal(1).scaleb(-hoogstens), ROUND_HALF_UP):,f}".partition(".")
    deel = deel.rstrip("0").ljust(minstens, "0")
    return heel.translate(str.maketrans(",-", ".−")) + (f",{deel}" if deel else "")


def miljoen(waarde):
    """Een bedrag in miljoenen, zo kort als de kaart het toont: onder de honderd met hoogstens één decimaal."""
    deel = Decimal(waarde) / 10**6
    return getal(deel, 1 if abs(deel) < 100 else 0)


def miljoenen(waarde, valuta):
    """Zoals het verslag het meldt, dus zonder af te ronden wat een bronpost zelf noemt."""
    return f"{getal(Decimal(waarde) / 10**6, 6)} miljoen {valuta}"


def klein(tekst):
    """De eerste letter klein, voor een zin binnen een zin."""
    return tekst[:1].lower() + tekst[1:]


def groot(tekst):
    """De eerste letter groot, voor een tekst aan het begin van een zin."""
    return tekst[:1].upper() + tekst[1:]


def zonder_punt(tekst):
    return tekst.removesuffix(".")


def per_aandeel(waarde, valuta, hoogstens=2):
    return f"{getal(waarde, hoogstens, 2)} {valuta}"


def winst_per_aandeel(waarde, valuta):
    """Een winst of verlies per aandeel, zo precies als de tabellen; een klein bedrag houdt genoeg decimalen om geen nul te worden."""
    return per_aandeel(waarde, valuta, max(4, -Decimal(waarde).adjusted()))


def gemeld(waarde, valuta):
    """Een bedrag zoals de bron het meldt: met al haar decimalen en minstens twee, ook als het als 1E-8 is geschreven."""
    return per_aandeel(waarde, valuta, max(2, -Decimal(waarde).as_tuple().exponent))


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


def per_tekst(regels):
    """Jaren met dezelfde tekst samen: (jarenreeks, tekst), in de volgorde van de teksten."""
    groepen = {}
    for jaar, tekst in regels:
        groepen.setdefault(tekst, []).append(int(jaar))
    return [(jarenreeks(jaren), tekst) for tekst, jaren in groepen.items()]


def samen_of_per_jaar(regels):
    """Eén tekst als zij voor elk jaar geldt; anders noemt elke tekst haar jaren."""
    delen = per_tekst([(jaar, tekst) for jaar, tekst in regels if tekst])
    if len(delen) == 1 and all(tekst for _, tekst in regels):
        return delen[0][1]
    return opsomming(f"{tekst} ({jaren})" for jaren, tekst in delen) if delen else None


def met_teken(waarde, tekst):
    """Een richting staat in tekens, niet alleen in kleur."""
    return f"{'+' if Decimal(waarde) > 0 else '−' if Decimal(waarde) < 0 else ''}{tekst}"
