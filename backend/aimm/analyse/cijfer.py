"""De ene vorm van een getoond cijfer. Analyse vult haar; het scherm, het cijferpakket, het gesprek en de openingsvraag lezen haar en
kiezen er niets bij. De vorm kent geen kaart en geen rekenmodel."""


def cijfer(*, begrip=None, voluit=None, periode=None, peildatum=None, basis=None, waarde=None, bereik=None, eenheid=None, per=None, woorden=None,
           grens=None, reden=None, status=None, geschat=None, opbouw=None, betekenis=None, herkomst=None, voorbehoud=None, eis=None, toets=None,
           kort=None, inbegrepen=None, buiten=None, vergelijking=None, eerder=None):
    """Alleen wat bekend is, staat erin.

    `begrip`: de naam op de kaart; `voluit`: de naam waar de kaart er niet omheen staat.
    `periode`: `jaar` met `start` en `eind`, alleen `start` en `eind` van dag tot dag, `jaren` bij een gemiddelde, of `van` en `tot` met elk
    een periode bij een verandering tussen boekjaren.
    `peildatum`: de dag waarop het cijfer geldt, zoals een koersdag. Daarnaast noemt `periode` dan het boekjaar van bijvoorbeeld de winst. `basis`: over welke activiteiten het gaat.
    `waarde` met `eenheid` en zo nodig `per` (jaar of aandeel), onafgerond, of een uitkomst in `woorden`. Zonder een van deze is het cijfer open.
    `bereik`: de laagste en hoogste waarde als het cijfer daartussen ligt; een lezer noemt altijd beide.
    `grens`: minstens of hoogstens. `reden`: waarom het een grens is, openblijft of geen getal heeft.
    `status`: hoe het is vastgesteld. `geschat`: het woord dat erbij hoort als het een schatting is. Zegt alleen dat iets, dan ontbreekt de status.
    `opbouw`: hoe AIMM het bedrag uit posten samenstelde; `True` als de status dat al zegt.
    `betekenis`: wat de waarde bewijst. `voorbehoud`: de zinnen die haar begrenzen, ook die van de cijfers waaruit het volgt.
    `eis`: de rendementseis in procenten waarbij de waarde geldt. `toets`: wat vaststaat als de waarde naast een andere ligt, in `woorden`
    met in `uitleg` wat dat betekent.
    `kort`: hetzelfde voorbehoud of dezelfde uitkomst in enkele woorden, voor een regel naast het getal of in een grafiek; ook waarom een post in
    een totaal niet elk jaar meetelt.
    `inbegrepen`: in welk ander bedrag dit al zit; de waarde is dan nul, omdat zij niet nog eens telt.
    `buiten`: de velden van dezelfde kaart die niet in de waarde tellen, maar haar of de conclusie nog kunnen raken.
    `vergelijking`: de zinnen die de vergelijking met andere jaren of de som begrenzen, los van het bedrag zelf.
    `eerder`: wat oudere verslagen voor hetzelfde bedrag meldden, als zin. Dat is geen voorbehoud: het bedrag geldt.
    `herkomst`: het `pad` naar de herkomst in de jaarrij als die daar al staat, of zelf de bronposten, met in `groepen` hun rol, of de formule met in `invoer` de cijfers waaruit het volgt (zie `herkomst.py`), en de bronnen.
    Een status of opbouw in dat blok gaat over de bronposten; wat voor het cijfer zelf geldt, staat alleen hier."""
    return {naam: deel for naam, deel in locals().items() if deel is not None}


def reeks(*, begrip, voluit=None, eenheid=None, per=None, status=None, formule=None, reden=None, voorbehoud=None, herkomst=None, punten=None):
    """Wat voor elk punt van een reeks geldt; `status` zegt het over de reeks als geheel en `reden` waarom zij geen punten heeft. Elk punt
    is een `cijfer` zonder wat hier al staat. Een reeks van duizenden dagen schrijft een punt als `[dag, waarde]`."""
    return {naam: deel for naam, deel in locals().items() if deel is not None}
