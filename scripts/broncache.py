"""Vul voor één rapporterende onderneming de gedeelde broncache aan of ververs haar levering.

Buiten de Loop en zonder database (zie broncache.sh). De centrale functie `lever` van de applicatie
beslist over hergebruik of ophalen; Opslag leest, controleert en schrijft de cache. Het resultaat is
een nieuwe lijst: de gekozen lijst met alleen de levering van deze onderneming aangevuld of vervangen.
De gekozen lijst en alle eerdere lijsten blijven ongewijzigd.

    broncache.py <cache> aanvullen|verversen <ISIN> <noteringscode> <lijst> <sha256> <nieuwe lijst> [<lokale cache>]

Een lokale cache heeft dezelfde opbouw als de gedeelde; haar levering wordt met de oorspronkelijke
ophaaltijden overgenomen. Status 0 bij een gebruikte of gepubliceerde levering, anders 1.
"""

import sys
from datetime import datetime

from aimm.bronlevering import lever
from aimm.opslag import Broncache, Ontbreekt, Vermelding


class Gedeeld:
    """De gedeelde broncache als opslag van `lever`. De lijst volgt pas na afloop, na controle."""

    def __init__(self, cache, lijst, verwacht, lokaal=None):
        self.cache, self.lijst, self.verwacht, self.lokaal = cache, lijst, verwacht, lokaal
        self.registratie = None

    def beschikbaar(self, isin, code):
        self.registratie, bestaand = self.cache.beschikbaar(isin, code, self.lijst, self.verwacht, self.lokaal)
        return self.registratie, bestaand

    def onderneming(self, sleutel, vervangt):
        return self.cache.onderneming(sleutel, vervangt, self.lijst, self.verwacht, self.lokaal)

    def bevestigingen(self):
        return self.cache.bevestigingen(self.lijst, self.verwacht, self.lokaal)

    @staticmethod
    def bevestiging(kenmerk):
        # Een lijst legt alleen de overgang vast, niet het verzoek dat haar bevestigde.
        raise ValueError(f"Deze notering levert alleen een CIK op. Ververs de notering van {kenmerk}.")

    def deel(self, sleutel, isin, code, bestanden, kenmerken, bevestiging=None):
        # Een levering voor alleen identificatie volstaat niet; alleen een volledige levering telt.
        return self.cache.van(sleutel, self.lijst, self.verwacht, self.lokaal)

    def bewaar_bestand(self, naam, bestand):
        return self.cache.bewaar_bestand(naam, bestand)

    def bewaar(self, sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging=None):
        return {"onderneming": sleutel, "isin": isin, "code": code,
                "bestanden": [self.cache.bewaar_bestand(naam, b) for naam, b in bestanden.items()] + bijlagen}


def _zelfstandig(cache, isin, code, lijst, verwacht, sleutel, voorgangers):
    """Of de gedeelde cache, zonder lokale cache en zonder de zojuist bevestigde koppelingen, deze
    onderneming bij het verzoek al vindt (of het verzoek nog niet kent) met dezelfde voorgangers."""
    try:
        return (cache.beschikbaar(isin, code, lijst, verwacht)[0] in (sleutel, None)
                and cache.voorgangers(sleutel, lijst, verwacht) == voorgangers)
    except ValueError:
        return False


def _ophaaltijden(bestanden):
    tijden = sorted(datetime.fromisoformat(b["opgehaald_op"]) for b in bestanden)
    return f"{tijden[0].isoformat()} t/m {tijden[-1].isoformat()}, {len(tijden)} bestanden"


def main(map_, opdracht, isin, code, lijst, verwacht, naar, lokaal=None):
    if opdracht not in ("aanvullen", "verversen"):
        raise SystemExit("Kies aanvullen of verversen.")
    cache = Broncache(map_)
    opslag = Gedeeld(cache, lijst, verwacht, Broncache(lokaal) if lokaal else None)
    print(f"Broncache {map_}{f', lokaal {lokaal}' if lokaal else ''}")
    print(f"{opdracht.capitalize()} {isin} {code} op lijst {lijst}, SHA-256 {verwacht}", flush=True)
    try:
        uitkomst = lever(opslag, isin, code, ververs=opdracht == "verversen")
        levering = uitkomst.levering
        if isinstance(levering, Vermelding):
            herkomst = f"{levering.kenmerk}{' (lokaal)' if levering.cache is not cache else ''}"
            hoe = "hergebruikt" if uitkomst.soort == "hergebruikt" else "gedeeld na identificatie"
            item = levering.item
            print(f"Levering: {item['onderneming']} · {item['isin']} {item['code']} · {hoe} uit {herkomst}")
            print(f"Opgehaald: {_ophaaltijden(item['bestanden'])}")
        else:
            print(f"Levering: {levering['onderneming']} · {isin} {code} · nieuw opgehaald")
            print(f"Opgehaald: {_ophaaltijden(levering['bestanden'])}")
        print(f"Opvragen bij bronnen: {', '.join(uitkomst.opgevraagd) or 'geen'}")
        # De voorgangers horen bij de uiteindelijke sleutel, ook als die pas na identificatie bekend is;
        # Opslag beoordeelt de zojuist bevestigde koppelingen samen met de bestaande.
        sleutel = levering.item["onderneming"] if isinstance(levering, Vermelding) else levering["onderneming"]
        voorgangers = cache.voorgangers(sleutel, lijst, verwacht, opslag.lokaal, uitkomst.vervangt)
        if isinstance(levering, Vermelding):
            if levering.cache is cache and levering.lijst == lijst:
                if _zelfstandig(cache, isin, code, lijst, verwacht, sleutel, voorgangers):
                    print(f"Geen nieuwe lijst: {lijst} bevat deze levering al.")
                    return 0
                print("Een bevestigde koppeling van sleutels staat nog niet in de gedeelde cache; "
                      "de nieuwe lijst legt haar vast.")
            levering = {**{k: v for k, v in levering.item.items() if k not in ("id", "volledig")},
                        "bestanden": cache.neem_over(levering), "herkomst": herkomst}
        digest = cache.publiceer(naar, lijst, verwacht, levering, vervang={opslag.registratie} - {None},
                                 vervangt=voorgangers)
        leveringen, basis = cache.selectie(naar, digest), cache.selectie(lijst, verwacht)
        print(f"Nieuwe lijst {naar}, SHA-256 {digest}")
        print(f"Leveringen: {len(leveringen)}, waarvan {sum(item in basis for item in leveringen)} "
              f"ongewijzigd uit {lijst}")
        print(f"Vergelijk met: sh scripts/vergelijk.sh <commit> {naar} {digest}")
        return 0
    except (Ontbreekt, OSError, ValueError) as fout:
        notities = " ".join(getattr(fout, "__notes__", []))
        print(f"Gestopt: {fout} {notities + ' ' if notities else ''}De lijst {lijst} blijft ongewijzigd.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    if len(sys.argv) not in (8, 9):
        raise SystemExit(__doc__)
    sys.exit(main(*sys.argv[1:]))
