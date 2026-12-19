from aimm.jaarcijfers import ondernemingen, sec_xbrl


def test_alleen_herindeling_van_een_eerder_bevestigd_boekjaar(monkeypatch):
    begin, eind = "2021-01-01", "2021-12-31"
    jaar = dict(start=begin, end=eind, form="10-K", accn="oud", filed="2022-02-01", val=10)
    later = dict(end=eind, form="8-K", accn="nieuw", filed="2022-04-01")
    kas = "NetCashProvidedByUsedInOperatingActivities"
    winst = [jaar, dict(later, start=begin, val=10)]
    feiten = {
        "NetIncomeLoss": {"units": {"USD": winst}},
        kas: {"units": {"USD": [dict(later, start=begin, val=11),
                                dict(later, start="2021-10-01", accn="kwartaal", val=3)]}},
        "Assets": {"units": {"USD": [dict(later, val=100)]}},
    }
    assert set(sec_xbrl.dossiers(feiten, True)) == {"oud", "nieuw"}
    instantie = {
        (begin, eind, "USD"): {"us-gaap:NetIncomeLoss": (10, 0), "us-gaap:" + kas: (11, 0)},
        (None, eind, "USD"): {"us-gaap:Assets": (100, 0)},
    }
    staten = {kop: ({"us-gaap:" + kop: [("us-gaap:" + tag, 1, None)]}, {}) for kop, tag in (
        ("StatementOfFinancialPositionAbstract", "Assets"),
        ("IncomeStatementAbstract", "NetIncomeLoss"),
        ("StatementOfCashFlowsAbstract", kas),
    )}
    monkeypatch.setattr(sec_xbrl, "indiening", lambda bestanden, *_: (instantie, staten) if bestanden else ({}, {}))

    reeks = {}
    assert not sec_xbrl.herzieningen(feiten, {}, 123, reeks)
    assert "nieuw" in reeks["waarschuwing"]

    def geldig():
        return sec_xbrl.herzieningen(feiten, {"nieuw_htm.xml": b"", "nieuw_pre.xml": b""}, 123, {})

    assert ("nieuw", later["filed"]) in geldig()
    staten["ProForma"] = staten.pop("IncomeStatementAbstract")
    assert not geldig()
    staten["IncomeStatementAbstract"] = staten.pop("ProForma")
    winst.append(dict(jaar, form="10-K/A", accn="correctie", filed="2022-03-01", val=8))
    assert not geldig()


def test_pensioen_verklaart_alleen_een_eenduidige_verschuiving():
    def opgave(*waarden):
        return dict(status="afgeleid", posten=dict(zip(ondernemingen._ROUTE, waarden, strict=True)))

    oud, nieuw = opgave(100, 70, 25, -5), opgave(100, 73, 25, -2)
    feiten = {"us-gaap:NetIncomeLoss": (20, 0), "us-gaap:DefinedBenefitPlanServiceCost": (4, 0),
              "us-gaap:DefinedBenefitPlanNetPeriodicBenefitCost": (1, 0)}
    assert ondernemingen._pensioen(oud, nieuw, feiten, feiten)
    assert not ondernemingen._pensioen(oud, opgave(100, 73, 26, -1), feiten, feiten)
    feiten["us-gaap:DefinedBenefitPlanServiceCost"] = (4, 5)
    assert not ondernemingen._pensioen(oud, nieuw, feiten, feiten)


def test_voortgezet_vergt_twee_bevestigde_standen_en_eenzelfde_leasegrondslag():
    from aimm.jaarcijfers import voortgezet
    from aimm.verdienkracht.ondernemingen import _kapitaal

    def stand(dag, activa, kort):
        af = {"activa": str(activa), "kortlopend": str(kort)}
        bron = dict(referentie="jaar", publicatie="2024-02-01", afgestoten=af)
        return dict(datum=dag, activa="200", kortlopend="100", opgaven=[bron])

    def jaar():
        return dict(valuta="USD", bronnen={"begin": ["jaar"], "eind": ["jaar", "later"]},
                    begin=stand("2022-12-31", 50, 10), eind=stand("2023-12-31", 0, 0))

    def toets(rij, bewijs=lambda ref: ({}, {})):
        voortgezet.pas_toe(rij, {"jaar", "later"}, bewijs)

    rij = jaar()
    toets(rij)
    assert _kapitaal(rij["begin"])[0] == 60 and _kapitaal(rij["eind"])[0] == 100
    assert "balansbeperking" not in rij

    rij = jaar()
    rij["eind"]["opgaven"].clear()
    toets(rij)
    assert "2023-12-31" in rij["balansbeperking"] and _kapitaal(rij["eind"])[0] is None

    rij = jaar()
    rij["eind"]["opgaven"].append(dict(rij["eind"]["opgaven"][0], referentie="later", publicatie="2025-02-01"))
    feiten = {(None, "2022-12-31", "USD"): {voortgezet._MINIMUM: (40, 0), voortgezet._RECHT: (0, 0)},
              (None, "2023-12-31", "USD"): {voortgezet._RECHT: (35, 0)}}
    toets(rij, lambda ref: (feiten if ref == "jaar" else {}, {}))
    assert "lease" in rij["balansbeperking"]


def test_kwartaalbalans_is_alleen_bewijs_voor_de_eigen_datum():
    from aimm.jaarcijfers.voortgezet import _kwartaal

    vorig, start, eind = "2021-06-30", "2021-07-01", "2021-09-30"
    rij = dict(start=start, valuta="USD", begin=dict(datum=vorig, activa="150", kortlopend="80"))
    bron = dict(form="10-Q", fp="Q1", accn="eerste", filed="2021-11-04")
    winst = dict(bron, start=start, end=eind, val=7)
    later = dict(winst, accn="herhaling", filed="2022-11-02")
    feiten = {"NetIncomeLoss": {"units": {"USD": [winst, later]}}}
    for t, oud, nieuw in (("Assets", 150, 200), ("LiabilitiesCurrent", 80, 90),
                          ("OperatingLeaseRightOfUseAsset", 0, 40), ("OperatingLeaseLiabilityCurrent", None, 10)):
        regels = [dict(bron, end=eind, val=nieuw)]
        if oud is not None:
            regels.append(dict(bron, end=vorig, val=oud))
        feiten[t] = {"units": {"USD": regels}}
    controle = _kwartaal(rij, feiten, "2022-12-31")
    assert controle["referentie"] == "eerste" and controle["datum"] == eind
    assert _kwartaal(rij, feiten, "2021-10-31") is None
    regels = feiten["OperatingLeaseLiabilityCurrent"]["units"]["USD"]
    regels.append(dict(bron, end=start, val=12))
    assert _kwartaal(rij, feiten, "2022-12-31") is None
    regels[-1] = dict(bron, end=eind, val=12, accn="correctie", form="10-Q/A", filed="2021-12-01")
    assert _kwartaal(rij, feiten, "2022-12-31") is None
