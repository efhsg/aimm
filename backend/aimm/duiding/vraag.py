"""De vraag uit de editor als Markdown, met gecontroleerde verwijzingen.

Een citaat, een cijfer en een aanname houden in de modelinvoer hun afzender en status. Een citaat telt alleen als het
letterlijk in het antwoord van de genoemde beurt staat, een cijfer alleen bij de cijfers en periode van deze beurt.
"""

import re
from dataclasses import dataclass

from markdown_it import MarkdownIt


class Opdrachtfout(ValueError):
    """De beurt is zo niet te versturen; de tekst is geschikt voor het scherm."""


@dataclass(frozen=True)
class Bronnen:
    """Waarnaar een vraag mag verwijzen. `beurten`: per id de voltooide of afgebroken beurten van dit gesprek met `nummer`,
    `rol`, `antwoord` en `historie` (rust op andere cijfers of een andere periode). `cijfers`: per id de betekenis volgens
    Rapportage bij de cijfers met kenmerk `basis` over `periode` jaar."""
    beurten: dict
    cijfers: dict
    basis: str
    periode: int


def vraagtekst(inhoud, bronnen):
    """(tekst, of zij naar iets verwijst). Alleen wat de editor kent, telt; al het andere is een Opdrachtfout."""
    vertaling = _Vertaling(bronnen)
    try:
        if inhoud["type"] != "doc":
            raise Opdrachtfout("Het bericht heeft geen leesbare inhoud.")
        tekst = vertaling.blokken(inhoud).strip()
        if tekst and vertaling.gebruikt:
            tekst += "\n\n" + vertaling.toelichting()
        tekst.encode()  # een half teken uit de browser is niet op te slaan
    except (AttributeError, KeyError, TypeError, UnicodeEncodeError, RecursionError):
        raise Opdrachtfout("Het bericht heeft geen leesbare inhoud.") from None
    if not tekst or "\0" in tekst:
        raise Opdrachtfout("Schrijf eerst een vraag.")
    return tekst, vertaling.verwijst


_NADRUK = {"bold": "**", "italic": "*"}


def _onbekend(soort):
    return Opdrachtfout(f"Het bericht bevat een onderdeel dat AIMM niet kent: {soort}.")


def _aanhaling(tekst):
    return "\n".join(f"> {r}".rstrip() for r in tekst.split("\n"))


class _Vertaling:
    def __init__(self, bronnen):
        self.bronnen, self.gebruikt, self.verwijst = bronnen, [], False

    def blokken(self, knoop):
        return "\n\n".join(filter(None, map(self.blok, knoop.get("content", ()))))

    def blok(self, knoop):
        soort, kinderen = knoop["type"], knoop.get("content", ())
        if soort == "paragraph":
            return "".join(map(self.regel, kinderen))
        if soort == "blockquote":
            return _aanhaling(self.blokken(knoop))
        if soort in ("bulletList", "orderedList"):
            eerste = (knoop.get("attrs") or {}).get("start") or 1
            return "\n".join(self.punt("- " if soort == "bulletList" else f"{eerste + i}. ", k) for i, k in enumerate(kinderen))
        if soort == "aanname":
            tekst = self.blokken(knoop)
            self.verwijst |= bool(tekst.strip())
            return tekst.strip() and f"[Mijn aanname]\n{tekst}\n[Einde aanname]"
        if soort == "citaat":
            return self.citaat(knoop["attrs"])
        raise _onbekend(soort)

    def punt(self, teken, knoop):
        if knoop["type"] != "listItem":
            raise _onbekend(knoop["type"])
        return teken + "\n".join(map(self.blok, knoop.get("content", ()))).replace("\n", "\n" + " " * len(teken))

    def regel(self, knoop):
        if knoop["type"] == "hardBreak":
            return "\n"
        if knoop["type"] == "cijfer":
            return self.cijfer(knoop["attrs"])
        if knoop["type"] != "text":
            raise _onbekend(knoop["type"])
        tekst = knoop["text"]
        if not (kern := tekst.strip()):
            return tekst
        voor, na = tekst.split(kern, 1)
        for nadruk in knoop.get("marks", ()):
            if nadruk["type"] not in _NADRUK:
                raise _onbekend(nadruk["type"])
            kern = f"{_NADRUK[nadruk['type']]}{kern}{_NADRUK[nadruk['type']]}"
        return voor + kern + na

    def citaat(self, citaat):
        beurt = self.bronnen.beurten.get(citaat["beurt"])
        if not beurt or (beurt["nummer"], beurt["rol"]) != (citaat["nummer"], citaat["rol"]):
            raise Opdrachtfout("Een citaat verwijst naar een beurt die niet in dit gesprek staat. Verwijder het of citeer opnieuw.")
        if not _staat_in(citaat["passage"], beurt["antwoord"]):
            raise Opdrachtfout(f"Een citaat staat niet zo in het antwoord op vraag {beurt['nummer']}. Citeer opnieuw, met hele woorden en getallen en een teken als ≈ of −, of verwijder het.")
        self.verwijst = True
        historie = " Historie: dat antwoord berustte op andere cijfers of een andere periode dan dit bericht." if beurt["historie"] else ""
        return (f"[Citaat van AI-rol {beurt['rol']}, uit het antwoord op vraag {beurt['nummer']} in dit gesprek.{historie}]\n"
                + _aanhaling(citaat["passage"]))

    def cijfer(self, cijfer):
        naam = " ".join(filter(None, [cijfer["begrip"], cijfer["jaar"]]))
        if (cijfer["basis"], cijfer["periode"]) != (self.bronnen.basis, self.bronnen.periode):
            raise Opdrachtfout(f"Het cijfer “{naam}” hoort bij andere cijfers of een andere periode dan dit bericht. Kies het opnieuw of verwijder het.")
        betekenis = self.bronnen.cijfers.get(cijfer["id"])
        if not betekenis or any(betekenis[deel] != cijfer[deel] for deel in ("kaart", "begrip", "jaar", "tekst")):
            raise Opdrachtfout(f"Het cijfer “{naam}” komt niet overeen met de vastgelegde cijfers. Kies het opnieuw of verwijder het.")
        if betekenis not in self.gebruikt:
            self.gebruikt.append(betekenis)
        self.verwijst = True
        return f"[cijfer {self.gebruikt.index(betekenis) + 1}: {naam} · {betekenis['tekst']}]"

    def toelichting(self):
        """Per ingevoegd cijfer hoe het volgens de vastgelegde herkomst tot stand kwam."""
        return "[Herkomst van de ingevoegde cijfers, volgens AIMM]\n" + "\n".join(
            f"- cijfer {i}, kaart {c['kaart']}" + "".join(f"\n  - {regel}" for regel in c["toelichting"])
            for i, c in enumerate(self.gebruikt, 1))


# ------------------------------------------------------------ een passage in een antwoord

_MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])


def _gelezen(antwoord):
    """Het antwoord zoals de belegger het leest: zonder opmaak en zonder doorgehaalde tekst, met elk ander teken en een |
    tussen de cellen van een tabel. Een spatie staat binnen een alinea, punt of cel; daartussen staat een nieuwe regel."""
    delen = []
    for deel in _MARKDOWN.parse(antwoord):
        if deel.type == "inline":
            delen.append(_leesbaar(deel.children))
        elif deel.type in ("fence", "code_block"):
            delen.append(deel.content)
        elif deel.type in ("td_close", "th_close"):
            delen.append("|")
        elif deel.type == "tr_close":
            delen.pop()
    return "\n".join(" ".join(deel.split()) for deel in delen)


def _leesbaar(delen):
    tekst, doorgehaald = "", 0
    for deel in delen:
        if deel.tag == "s":
            doorgehaald += deel.nesting
        elif doorgehaald:
            continue
        elif deel.type == "image":  # het scherm toont de beschrijving als platte tekst, dus zonder doorhaling
            tekst += _leesbaar([d for d in deel.children if d.tag != "s"])
        else:
            tekst += " " if deel.type in ("softbreak", "hardbreak") else deel.content
    return tekst


# Een bedrag is een teken, een munt en een getal, met of zonder spatie ertussen. Een munt is een code van drie hoofdletters of een
# valutateken. Een min of plus telt alleen vóór een getal: anders is het een gedachtestreep. Een spatie in een getal scheidt
# duizendtallen: hoogstens drie cijfers en daarna groepen van precies drie. Een jaartal past daar niet in.
# De selectie in frontend/app/dialoog/antwoord.tsx volgt dezelfde regels.
_CODE = r"[A-Z]{3}"
_MUNT = rf"(?:[A-Z]{{0,3}}[$¢-¥₠-⃏]|{_CODE})"
_BEGRENST = re.compile(r"[\w+\-−–—‐‑~≈≤≥<>±]\Z|[~≈≤≥<>±] \Z|\d[.,'’]\Z")
_TEKEN = re.compile(rf"[+\-−–—‐‑~≈≤≥<>±] ?(?:{_MUNT} ?)?\Z")
_GETAL = re.compile(rf"{_MUNT}? ?[.,]?\d")
_VERVOLG = re.compile(r"\w|[.,'’]\d| ?%")
_GROEPEN = re.compile(rf"(?:(?<![\w.,'’])|(?<={_CODE}))[1-9]\d{{0,2}}(?: \d{{3}})*\Z")
_GROEP = re.compile(r" \d{3}(?!\d)")


def _in_getal(tekst, plek):
    """Of op deze plek een spatie staat die duizendtallen scheidt."""
    return bool(_GROEP.match(tekst, plek) and _GROEPEN.search(tekst[:plek])) if plek >= 0 else False


def _staat_in(passage, antwoord):
    """Of de passage woordelijk in het antwoord staat, met hele woorden en getallen en met het teken van een getal. Een regel die
    met een streepje begint, is een punt uit een lijst of een tekst waarin dat streepje zelf staat."""
    tekst = _gelezen(antwoord)
    for kern in (passage.split(), re.sub(r"^- ", "", passage, flags=re.M).split()):
        for plek in re.finditer(rf"(?=({r'\s+'.join(map(re.escape, kern))}))", tekst) if kern else ():
            begin, eind = plek.span(1)
            voor = tekst[:begin]
            if not (_BEGRENST.search(voor) or _GETAL.match(tekst, begin) and _TEKEN.search(voor) or _VERVOLG.match(tekst, eind)
                    or _in_getal(tekst, begin - 1) or _in_getal(tekst, eind)):
                return True
    return False
