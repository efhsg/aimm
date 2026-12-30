"""De opdracht van één beurt: rol, regels, vraag en cijferpakket in één tekst.

De teksten staan in de map `duiding` van het project. Dezelfde rollen en hetzelfde sjabloon dienen voor het kopiëren
(frontend/app/duiding.tsx); `dialoog.md` voegt toe wat alleen in een gesprek binnen AIMM geldt.
"""

import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from . import verwijzing
from .vraag import Opdrachtfout, vraagtekst

TEKSTEN = Path("/duiding")
SCHEMAVERSIE = 2  # van de Tiptap-inhoud die `vraagtekst` leest; 2 kent ook citaten, cijfers en aannames


@dataclass(frozen=True)
class Opdracht:
    tekst: str
    vraag: str
    instructieversie: str
    verwijzingen: dict  # per link die de specialist kreeg het cijfer of de passage die zij aanwijst


def _lees(pad):
    return (TEKSTEN / pad).read_text(encoding="utf-8").replace("\r\n", "\n").strip()


def standaarddenktijd():
    """De denktijd zolang de belegger er geen koos. Het scherm leest hetzelfde bestand; het standaardmodel kiest de dienst zelf."""
    return _lees("denktijd.md")


def _rol(naam):
    for pad in sorted((TEKSTEN / "rollen").iterdir()):
        tekst = _lees(pad)
        if tekst.partition("\n")[0] == f"# {naam}":
            return tekst
    raise Opdrachtfout("Kies een van de beschikbare specialisten.")


def rolvragen():
    """Per rol de vraag die zij beantwoordt: de vette regel onder haar naam. Het scherm leest dezelfde regel."""
    teksten = (_lees(pad) for pad in sorted((TEKSTEN / "rollen").iterdir()))
    return dict(re.match(r"# (.+)\n\n\*\*Jouw vraag\*\* — (.+)", tekst).groups() for tekst in teksten)


def _delen(tekst):
    """De inhoud per kop van het eerste niveau."""
    stukken = re.split(r"^# (.+)$", tekst, flags=re.M)[1:]
    return {kop.strip(): inhoud.strip() for kop, inhoud in zip(stukken[::2], stukken[1::2])}


def _vul(sjabloon, **velden):
    """Alles in één keer: een veld of scheiding in een ingevulde tekst blijft gewone tekst."""
    return re.sub(r"\{\{(\w+)\}\}", lambda veld: velden[veld[1]], sjabloon)


def stel_op(*, bedrijf, rol, cijferpakket, inhoud, kaarten=(), bronnen, verslag=None, oordeel=False, eerste, vorige_rol=None, nieuwe_basis=False, tegenvraag=None):
    """De volledige tekst voor de specialist. `inhoud` is de vraag uit de editor, `kaarten` noemt per kaart id en naam.
    `bronnen` zijn de beurten en cijfers waarnaar die vraag mag verwijzen.
    `verslag`: de passages uit het jaarverslag die meegaan, of de reden waarom ze ontbreken.
    `oordeel`: de belegger vraagt een kwaliteitsoordeel; zonder dat geeft een gesprek over de klant geen eindoordeel.

    `eerste`: de specialist gaf in dit gesprek nog geen antwoord. `vorige_rol`: de rol van de vorige beurt.
    `tegenvraag`: de open vraag van de specialist waarop dit bericht antwoordt."""
    vraag, verwijst = vraagtekst(inhoud, bronnen)
    roltekst, sjabloon, dialoog = _rol(rol), _lees("sjabloon.md"), _lees("dialoog.md")
    delen = _delen(dialoog)
    gesprek = [delen["Gesprek"]]
    if kaarten:
        gesprek.append(_vul(delen["Kaarten"], kaarten="\n".join(f"- [{k['naam']}](aimm:{k['id']})" for k in kaarten)))
    if verwijzingen := verwijzing.kies(bronnen.cijfers.values()):
        gesprek.append(_vul(delen["Cijfers aanwijzen"], cijfers=verwijzing.lijst(verwijzingen)))
    if verslag:
        teksten = verwijzing.passages(verslag)
        verwijzingen |= teksten
        gesprek.append(_vul(delen["Verslagtekst"], passages=verwijzing.passagelijst(teksten), naam=verslag["naam"], jaar=str(verslag["jaar"]),
                            publicatie=f"gepubliceerd op {verslag['publicatie']}" if verslag.get("publicatie") else "publicatiedatum onbekend",
                            beperking=verslag["beperking"])
                       if teksten else _vul(delen["Geen verslagtekst"], reden=verslag.get("reden") or "Bij deze cijfers is geen verslagtekst vastgelegd."))
        if teksten and not oordeel:
            gesprek.append(delen["Klantvraag"])
    if oordeel:
        gesprek.append(delen["Kwaliteitsoordeel"])
    if verwijst:
        gesprek.append(delen["Verwijzingen"])
    gesprek.append(delen["Vervolg" if not eerste else "Eerste kwaliteitsoordeel" if oordeel else "Eerste antwoord"])
    if vorige_rol not in (None, rol):
        gesprek.append(_vul(delen["Andere rol"], vorige_rol=vorige_rol))
    if nieuwe_basis:
        gesprek.append(delen["Nieuwe basis"])
    if tegenvraag:
        gesprek.append(_vul(delen["Antwoord op je tegenvraag"], tegenvraag=tegenvraag))
    gesprek += [_vul(delen["Vervolgvragen"], rollen="\n".join(f"- {naam}: {vraag}" for naam, vraag in rolvragen().items())),
                delen["Herkomst"], delen["Tegenvraag"]]
    opdracht = _vul(_delen(sjabloon)["Opdracht"], bedrijf=bedrijf, rol=roltekst, cijferpakket=cijferpakket, vraag=vraag)
    return Opdracht("\n\n".join([opdracht, "===== DIT GESPREK =====", *gesprek]), vraag,
                    sha256("\0".join([sjabloon, dialoog, roltekst]).encode()).hexdigest()[:12], verwijzingen)
