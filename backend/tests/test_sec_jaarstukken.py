from aimm.normalisatie import gedeeld
from aimm.normalisatie.ondernemingen.bedrijfsresultaat import _ROUTE
from aimm.normalisatie.ondernemingen.herzieningen import _pensioen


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
    assert set(gedeeld.dossiers(feiten, True)) == {"oud", "nieuw"}
    instantie = {
        (begin, eind, "USD"): {"us-gaap:NetIncomeLoss": (10, 0), "us-gaap:" + kas: (11, 0)},
        (None, eind, "USD"): {"us-gaap:Assets": (100, 0)},
    }
    staten = {kop: ({"us-gaap:" + kop: [("us-gaap:" + tag, 1, None)]}, {}) for kop, tag in (
        ("StatementOfFinancialPositionAbstract", "Assets"),
        ("IncomeStatementAbstract", "NetIncomeLoss"),
        ("StatementOfCashFlowsAbstract", kas),
    )}
    monkeypatch.setattr(gedeeld, "indiening", lambda bestanden, *_: (instantie, staten) if bestanden else ({}, {}))

    reeks = {}
    assert not gedeeld.herzieningen(feiten, {}, 123, reeks)
    assert "nieuw" in reeks["waarschuwing"]

    def geldig():
        return gedeeld.herzieningen(feiten, {"nieuw_htm.xml": b"", "nieuw_pre.xml": b""}, 123, {})

    assert ("nieuw", later["filed"]) in geldig()
    # Zonder standaardkop is een rol geen primaire staat, wat haar naam ook is.
    staat = staten["IncomeStatementAbstract"]
    staten["IncomeStatementAbstract"] = ({"ext:ProFormaAbstract": [("us-gaap:NetIncomeLoss", 1, None)]}, {})
    assert not geldig()
    staten["IncomeStatementAbstract"] = staat
    winst.append(dict(jaar, form="10-K/A", accn="correctie", filed="2022-03-01", val=8))
    assert not geldig()


def test_pensioen_verklaart_alleen_een_eenduidige_verschuiving():
    def opgave(*waarden):
        return dict(status="afgeleid", posten=dict(zip(_ROUTE, waarden, strict=True)))

    oud, nieuw = opgave(100, 70, 25, -5), opgave(100, 73, 25, -2)
    feiten = {"us-gaap:NetIncomeLoss": (20, 0), "us-gaap:DefinedBenefitPlanServiceCost": (4, 0),
              "us-gaap:DefinedBenefitPlanNetPeriodicBenefitCost": (1, 0)}
    assert _pensioen(oud, nieuw, feiten, feiten)
    assert not _pensioen(oud, opgave(100, 73, 26, -1), feiten, feiten)
    feiten["us-gaap:DefinedBenefitPlanServiceCost"] = (4, 5)
    assert not _pensioen(oud, nieuw, feiten, feiten)


def test_voortgezet_vergt_twee_bevestigde_standen_en_eenzelfde_leasegrondslag():
    from aimm.normalisatie.ondernemingen import voortgezet
    from aimm.analyse.ondernemingen import _kapitaal

    def stand(dag, activa, kort):
        af = {"activa": str(activa), "kortlopend": str(kort)}
        bron = dict(referentie="jaar", valuta="USD", publicatie="2024-02-01", afgestoten=af)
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
    from aimm.normalisatie.ondernemingen.voortgezet import _kwartaal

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


def test_segmentactiva_zonder_kortlopende_verplichtingen_zijn_geen_kapitaal():
    from aimm.normalisatie.ondernemingen import voortgezet as v
    from aimm.analyse.ondernemingen import _kapitaal

    def bereken(kort=None, correctie=None):
        controle = {}
        rij = dict(valuta="USD", bronnen={"begin": ["jaar"], "eind": ["jaar"]})
        for kant, dag in (("begin", "2021-12-31"), ("eind", "2022-12-31")):
            stand = dict(datum=dag, valuta="USD", activa="200", kortlopend="100",
                         referentie="jaar", publicatie="2023-02-01")
            feiten = {v._ACTIVA: (200, 0), v._KORT: (100, 0)}
            segmenten = {}
            for tag, af in ((v._ACTIVA, 20), (v._KORT, kort)):
                if af is not None:
                    segmenten[dag, "USD", tag] = {
                        ("us-gaap:OperatingSegmentsMember", "A"): feiten[tag][0] - af,
                        ("us-gaap:SegmentDiscontinuedOperationsMember", ""): af,
                    }
            v.segmentbalans(stand, feiten, segmenten, {}, controle)
            rij[kant] = {**stand, "opgaven": [stand]}
            if correctie:
                v.segmentbalans(dict(datum=dag, valuta="USD"), {}, {}, correctie, controle)
        v.pas_toe(rij, {"jaar"}, lambda ref: ({}, {}), controle=controle)
        return rij

    deel = bereken()
    assert deel["eind"]["segmentactiva"]["voortgezet"] == "180"
    assert _kapitaal(deel["eind"])[0] is None and "balansbeperking" in deel
    assert _kapitaal(bereken(0)["eind"])[0] == 80
    assert _kapitaal(bereken(5)["eind"])[0] == 85
    assert "balansbeperking" in bereken(5, {v._AF_KORT: {10}})
    assert "segmentactiva" not in bereken(None, {v._AF_ACTIVA: {25}})["begin"]
    assert "segmentactiva" not in bereken(None, {v._AF_VAST: {15}, v._AF_VLOTTEND: {10}})["begin"]


def test_leaseovergang_ook_bij_afzonderlijk_bevestigde_opening():
    from aimm.normalisatie.ondernemingen import voortgezet

    rij = dict(valuta="USD", bronnen={"begin": ["oud"], "eind": ["nieuw"]},
               begin={"datum": "2022-12-31"}, eind={"datum": "2023-12-31"})
    oud = {voortgezet._MINIMUM: (40, 0)}
    standen = {"oud": {(None, "2022-12-31", "USD"): oud},
               "nieuw": {(None, "2023-12-31", "USD"): {voortgezet._RECHT: (35, 0)}}}

    def bewijs(ref):
        return standen[ref], {}

    vorig_slot = rij["begin"]
    voortgezet.toets_leases(rij, bewijs)
    assert "lease" in rij.pop("balansbeperking") and "leaseverschil" not in vorig_slot
    oud[voortgezet._RECHT] = (32, 0)
    rij["begin"] = vorig_slot
    voortgezet.toets_leases(rij, bewijs)
    assert "balansbeperking" not in rij
