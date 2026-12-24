"""US GAAP (SEC): de aankoop betreft materiële activa, dus telt alleen de afschrijving daarop.

Alleen XBRL-bedragen uit de publicatie van de kasopgave zelf tellen.
"""

from .... import koppeltabellen
from ...leasetoelichting import ALLEEN_OPERATIONEEL
from ..bewijs import Open, bekende_totalen, enkel, toets_aankoop

_US = koppeltabellen.us_gaap("ondernemingen")["vervanging"]
_US_KAS = koppeltabellen.us_gaap("ondernemingen")["kasposten"]


def us_gaap(opgave):
    kas, passend = opgave.kas, {pub: posten for pub, (posten, _, _) in opgave.gemeld.items()}
    materieel, totaal = _US_KAS["afschrijving"], _US["totaal"]
    toets_aankoop(kas, bekende_totalen(passend, (materieel, totaal)))
    referentie = kas["herkomst"]["investeringen"]["referentie"]
    # Een latere publicatie kan een post anders indelen; alleen die van de kasopgave zelf telt.
    pub, posten = next((p, f) for p, f in passend.items() if p.referentie == referentie)
    bekend = bekende_totalen({pub: posten}, (materieel, totaal))
    if "investeringen" in kas["grenzen"]:
        # De materiële afschrijving dekt niet de soorten die in de niet ingedeelde post kunnen zitten.
        raise Open("Een niet ingedeelde betaling kan ook andere activa dan materiële omvatten, zoals immateriële. "
                   "Passende afschrijvingen op al die activa zijn niet bevestigd", bekend)
    if set(kas["bronnen"]["investeringen"]) != {_US_KAS["materieel"]}:
        raise Open("De aankopen omvatten meer dan materiële activa. Een passende afschrijving daarop is niet "
                   "bevestigd", bekend)
    if any(posten.get(t, {0}) != {0} for t in (*_US["uitputting"], _US_KAS["investeringen_beeindigd"])):
        raise Open("Uitputting of beëindigde activiteiten staan apart. De aansluiting op de aankopen is niet "
                   "bevestigd", bekend)
    bedrag = enkel(posten, materieel)
    if bedrag is None or bedrag < 0:
        raise Open("De publicatie van de kasstroom vermeldt geen afzonderlijke afschrijving op materiële activa"
                   + (". Het gemelde totaal kan ook andere activa omvatten" if bekend else ""), bekend)
    lease = enkel(posten, _US["leaselast"])
    termen = [[materieel, 1, {"referentie": referentie, "waarde": str(bedrag)}]]
    herkomst = {"strategie": "afschrijving_op_materiele_activa", "termen": termen, "referentie": referentie}
    kas["bedragen"]["vervanging"] = str(bedrag)
    kas["herkomst"]["vervanging"] = herkomst
    kas["uitleg"]["vervanging"] = "Afschrijving op materiële activa, passend bij de aankoop van materiële activa."
    if opgave.zonder_financiele_leases:
        kas["uitleg"]["vervanging"] += f" {ALLEEN_OPERATIONEEL}"
    elif lease != 0:
        # Alleen de opname van de leaselast is onzeker; aftrek kan de schatting alleen verlagen.
        kas["bovengrens"] = (
            "De publicatie vermeldt geen afzonderlijke jaarlast op gebruiksrechten uit financiële leases"
            if lease is None else "De publicatie vermeldt een jaarlast op gebruiksrechten uit financiële leases, "
            "maar niet of die in de afschrijvingen zit")
        kas["uitleg"]["vervanging"] += f" {kas['bovengrens']}. Het bedrag is daarom een bovengrens."
        if lease is not None:
            termen.append([_US["leaselast"], 0, {"referentie": referentie, "waarde": str(lease)}])
