"""Van groepswinst naar historische vrije kasstroom."""

from decimal import Decimal

from .kerncijfers import hiaat

_REGELS = {
    "groepswinst": "Groepswinst",
    "operationeel": "Operationele kasstroom",
    "verschil": "Verschil vóór investeringen",
    "materieel": "Aankopen materiële vaste activa",
    "na_materieel": "Kas na alleen materiële aankopen",
    "investeringen": "Bruto investeringen",
    "na_investeringen": "Vrije kasstroom volgens Morningstar",
    "leases": "Resterende leasebetalingen",
    "na_leases": "Kas na leases",
    "rente": "Resterende betaalde leningrente",
    "vrij": "Kas na leases en rente",
    "beloning": "Aandelenbeloning (toelichting)",
}


def _jaar(rij):
    kas = rij.get("kas", {})
    if not kas.get("bedragen"):
        # Zonder verslag ontbreekt het boekjaar; anders noemt de reden het verslag zonder kasopgave.
        standaard = rij.get("reden") if not rij.get("verslag") else "Geen bruikbare kasopgave"
        return {"reden": hiaat(rij, kas.get("reden") or standaard or "Boekjaar ontbreekt", kas.get("verslag"))}
    bedragen = {k: Decimal(v) for k, v in kas["bedragen"].items()}
    gelijk = kas["basis"] == kas["winstbasis"]
    if gelijk and not kas.get("afwijking") and {"operationeel", "groepswinst"} <= bedragen.keys():
        bedragen["verschil"] = bedragen["operationeel"] - bedragen["groepswinst"]
    if {"operationeel", "materieel"} <= bedragen.keys() and "investeringen" not in bedragen:
        bedragen["na_materieel"] = bedragen["operationeel"] - bedragen["materieel"]
    stand = "operationeel"
    for post, na in (("investeringen", "na_investeringen"), ("leases", "na_leases"), ("rente", "vrij")):
        if post not in bedragen or stand not in bedragen:
            break
        bedragen[na] = bedragen[stand] - bedragen[post]
        stand = na
    redenen = [kas["afwijking"]] if kas.get("afwijking") else []
    for veld in ("groepswinst", "operationeel", "investeringen", "leases", "rente"):
        if veld not in bedragen:
            reden = kas.get("ontbreekt", {}).get(veld, "Bedrag ontbreekt")
            redenen.append(f"{_REGELS[veld]} ({reden})")
    if not gelijk:
        redenen.append("Winst en kasstroom betreffen verschillende activiteiten")
    reden = hiaat(rij, ". ".join(redenen), kas.get("verslag")) if redenen else ""
    return {**kas, "bedragen": {k: str(v) for k, v in bedragen.items()}, "reden": reden}


def _periode(jaren, maat):
    passend, uitgesloten = [], {}
    for rij in reversed(jaren):
        kas = rij["kas"]
        reden = kas["reden"]
        # Het verschil bewijst dat winst en operationele kasstroom vergelijkbaar zijn.
        if {"verschil", maat} <= kas.get("bedragen", {}).keys():
            reden = None
        if not reden and passend:
            anker = passend[0]["kas"]
            if kas["valuta"] != anker["valuta"]:
                reden = f'Andere valuta dan {anker["valuta"]}'
            elif kas["basis"] != anker["basis"]:
                reden = "Andere activiteiten dan in het recentste vergelijkbare jaar"
        if reden:
            uitgesloten[str(rij["jaar"])] = reden
        else:
            passend.append(rij)
    uitkomst = {"uitgesloten": uitgesloten, "jaren": [r["jaar"] for r in passend]}
    if passend:
        uitkomst["valuta"] = passend[0]["kas"]["valuta"]
    if len(passend) >= 2:
        uitkomst["totalen"] = {k: str(sum(Decimal(r["kas"]["bedragen"][k]) for r in passend))
                               for k in ("groepswinst", maat)}
    return uitkomst


def winstkwaliteit(jaren):
    if not all("jaar" in rij for rij in jaren):
        return None
    for rij in jaren:
        rij["kas"] = _jaar(rij)
    perioden = {}
    for n in (5, 10):
        reeks = jaren[-n:]
        perioden[str(n)] = {**_periode(reeks, "na_investeringen"), "aanvullend": _periode(reeks, "vrij"),
                            "operationeel": _periode(reeks, "operationeel")}
    regels = [(k, v) for k, v in _REGELS.items() if k not in ("materieel", "na_materieel")
              or any(k in r["kas"].get("bedragen", {}) for r in jaren)]
    return {"regels": regels, "perioden": perioden}
