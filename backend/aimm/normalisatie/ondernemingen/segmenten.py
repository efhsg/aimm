"""Welke SEC-contexten per segment tellen: de consolidatie-uitsplitsing en de segmentstroom."""

_SEGMENT = "StatementBusinessSegmentsAxis"
_GEBIED = "StatementGeographicalAxis"
_CONSOLIDATIE = "ConsolidationItemsAxis"
_OVERIG = ("CorporateNonSegmentMember", "MaterialReconcilingItemsMember", "SegmentDiscontinuedOperationsMember")


def lid(leden, stroom):
    # De gewone bedrijfssegmenten kunnen een andere verdeling van bijvoorbeeld
    # goodwill hebben. Alleen de expliciete consolidatie-uitsplitsing telt.
    if leden is None or len(leden) not in (1, 2):
        return None
    assen = {}
    toegestaan = {_SEGMENT, _GEBIED if stroom else _CONSOLIDATIE}
    for gegeven in leden:
        if gegeven.as_ not in toegestaan or gegeven.as_ in assen:
            return None
        assen[gegeven.as_] = gegeven
    if stroom:
        if _SEGMENT not in assen:
            return None
        uitkomst = []
        for asnaam in (_SEGMENT, _GEBIED):
            if asnaam in assen:
                if assen[asnaam].lid is None:
                    return None
                uitkomst.append(assen[asnaam].lid)
        return tuple(uitkomst)
    soort = assen[_CONSOLIDATIE].standaardlid if _CONSOLIDATIE in assen else None
    if soort == "OperatingSegmentsMember":
        if _SEGMENT in assen and assen[_SEGMENT].lid:
            return soort, assen[_SEGMENT].lid
    elif len(assen) == 1 and soort in _OVERIG:
        return soort, ""


def telt(tag, stroom):
    """Per segment telt alleen de aankoop van materiële activa en de stand van activa en kortlopende schulden."""
    if stroom:
        return tag == "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment"
    return tag in ("us-gaap:Assets", "us-gaap:LiabilitiesCurrent")


REGELS = lid, telt
