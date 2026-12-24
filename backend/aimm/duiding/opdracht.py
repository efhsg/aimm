"""De opdracht van één beurt: rol, regels, vraag en cijferpakket in één tekst.

De teksten staan in de map `duiding` van het project. Dezelfde rollen en hetzelfde sjabloon dienen voor het kopiëren
(frontend/app/duiding.tsx); `dialoog.md` voegt toe wat alleen in een gesprek binnen AIMM geldt.
"""

import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

TEKSTEN = Path("/duiding")
DIENST = "Codex"
SCHEMAVERSIE = 1  # van de Tiptap-inhoud die `vraagtekst` leest


class Opdrachtfout(ValueError):
    """De beurt is zo niet te versturen; de tekst is geschikt voor het scherm."""


@dataclass(frozen=True)
class Opdracht:
    tekst: str
    vraag: str
    instructieversie: str


def _lees(pad):
    return (TEKSTEN / pad).read_text(encoding="utf-8").replace("\r\n", "\n").strip()


def _rol(naam):
    for pad in sorted((TEKSTEN / "rollen").iterdir()):
        tekst = _lees(pad)
        if tekst.partition("\n")[0] == f"# {naam}":
            return tekst
    raise Opdrachtfout("Kies een van de beschikbare specialisten.")


def _delen(tekst):
    """De inhoud per kop van het eerste niveau."""
    stukken = re.split(r"^# (.+)$", tekst, flags=re.M)[1:]
    return {kop.strip(): inhoud.strip() for kop, inhoud in zip(stukken[::2], stukken[1::2])}


def _vul(sjabloon, **velden):
    """Alles in één keer: een veld of scheiding in een ingevulde tekst blijft gewone tekst."""
    return re.sub(r"\{\{(\w+)\}\}", lambda veld: velden[veld[1]], sjabloon)


def stel_op(*, bedrijf, rol, cijferpakket, inhoud, kaarten=(), eerste, vorige_rol=None, nieuwe_basis=False, tegenvraag=None):
    """De volledige tekst voor de specialist. `inhoud` is de vraag uit de editor, `kaarten` noemt per kaart id en naam.

    `eerste`: de specialist gaf in dit gesprek nog geen antwoord. `vorige_rol`: de rol van de vorige beurt.
    `tegenvraag`: de open vraag van de specialist waarop dit bericht antwoordt."""
    vraag = vraagtekst(inhoud)
    roltekst, sjabloon, dialoog = _rol(rol), _lees("sjabloon.md"), _lees("dialoog.md")
    delen = _delen(dialoog)
    gesprek = [delen["Gesprek"]]
    if kaarten:
        gesprek.append(_vul(delen["Kaarten"], kaarten="\n".join(f"- [{k['naam']}](aimm:{k['id']})" for k in kaarten)))
    gesprek.append(delen["Eerste antwoord" if eerste else "Vervolg"])
    if vorige_rol not in (None, rol):
        gesprek.append(_vul(delen["Andere rol"], vorige_rol=vorige_rol))
    if nieuwe_basis:
        gesprek.append(delen["Nieuwe basis"])
    if tegenvraag:
        gesprek.append(_vul(delen["Antwoord op je tegenvraag"], tegenvraag=tegenvraag))
    gesprek.append(delen["Tegenvraag"])
    opdracht = _vul(_delen(sjabloon)["Opdracht"], bedrijf=bedrijf, rol=roltekst, cijferpakket=cijferpakket, vraag=vraag)
    return Opdracht("\n\n".join([opdracht, "===== DIT GESPREK =====", *gesprek]), vraag,
                    sha256("\0".join([sjabloon, dialoog, roltekst]).encode()).hexdigest()[:12])


# ------------------------------------------------------------ de vraag uit de editor

_NADRUK = {"bold": "**", "italic": "*"}


def vraagtekst(inhoud):
    """De Tiptap-inhoud als Markdown. Alleen wat de editor kent, telt; al het andere is een Opdrachtfout."""
    try:
        if inhoud["type"] != "doc":
            raise Opdrachtfout("Het bericht heeft geen leesbare inhoud.")
        tekst = "\n\n".join(_blok(b) for b in inhoud.get("content", ())).strip()
        tekst.encode()  # een half teken uit de browser is niet op te slaan
    except (AttributeError, KeyError, TypeError, UnicodeEncodeError, RecursionError):
        raise Opdrachtfout("Het bericht heeft geen leesbare inhoud.") from None
    if not tekst or "\0" in tekst:
        raise Opdrachtfout("Schrijf eerst een vraag.")
    return tekst


def _onbekend(soort):
    return Opdrachtfout(f"Het bericht bevat een onderdeel dat AIMM niet kent: {soort}.")


def _blok(knoop):
    soort, kinderen = knoop["type"], knoop.get("content", ())
    if soort == "paragraph":
        return "".join(map(_regel, kinderen))
    if soort == "blockquote":
        return "\n".join(f"> {r}".rstrip() for r in "\n\n".join(map(_blok, kinderen)).split("\n"))
    if soort in ("bulletList", "orderedList"):
        eerste = (knoop.get("attrs") or {}).get("start") or 1
        return "\n".join(_punt("- " if soort == "bulletList" else f"{eerste + i}. ", k) for i, k in enumerate(kinderen))
    raise _onbekend(soort)


def _punt(teken, knoop):
    if knoop["type"] != "listItem":
        raise _onbekend(knoop["type"])
    return teken + "\n".join(map(_blok, knoop.get("content", ()))).replace("\n", "\n" + " " * len(teken))


def _regel(knoop):
    if knoop["type"] == "hardBreak":
        return "\n"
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
