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
