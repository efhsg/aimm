"""Van groepswinst naar historische vrije kasstroom."""

from decimal import Decimal

_REGELS = {
    "groepswinst": "Groepswinst",
    "operationeel": "Operationele kasstroom",
    "verschil": "Verschil vóór investeringen",
    "investeringen": "Bruto investeringen",
    "na_investeringen": "Kas na gerapporteerde investeringen",
    "leases": "Resterende leasebetalingen",
    "na_leases": "Na leases",
    "rente": "Resterende betaalde leningrente",
    "vrij": "Historische vrije kasstroom AIMM",
    "beloning": "Aandelenbeloning (toelichting)",
}


def _jaar(rij):
    kas = rij.get("kas", {})
    if not kas.get("bedragen"):
        return {"reden": kas.get("reden", "Geen bruikbare kasopgave voor dit boekjaar.")}
    bedragen = {k: Decimal(v) for k, v in kas["bedragen"].items()}
    gelijk = kas["basis"] == kas["winstbasis"]
    if gelijk and not kas.get("afwijking") and {"operationeel", "groepswinst"} <= bedragen.keys():
        bedragen["verschil"] = bedragen["operationeel"] - bedragen["groepswinst"]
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
    if stand in bedragen and stand != "vrij":
        redenen.append(f"Laatste bekende tussenstand ({_REGELS[stand].lower()})")
    if not gelijk:
        redenen.append("Winst en kasstroom betreffen verschillende activiteiten")
    return {**kas, "bedragen": {k: str(v) for k, v in bedragen.items()}, "reden": ". ".join(redenen)}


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
    if len(passend) >= 2:
        uitkomst["totalen"] = {k: str(sum(Decimal(r["kas"]["bedragen"][k]) for r in passend))
                               for k in ("groepswinst", maat)}
        uitkomst["valuta"] = passend[0]["kas"]["valuta"]
    return uitkomst


def winstkwaliteit(jaren):
    if not all("jaar" in rij for rij in jaren):
        return None
    for rij in jaren:
        rij["kas"] = _jaar(rij)
    perioden = {}
    for n in (5, 10):
        reeks = jaren[-n:]
        perioden[str(n)] = {**_periode(reeks, "vrij"), "na_investeringen": _periode(reeks, "na_investeringen")}
    return {"regels": list(_REGELS.items()), "perioden": perioden}
