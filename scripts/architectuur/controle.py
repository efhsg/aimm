"""Architectuurcontrole van AIMM: bewaakt de opbouw uit CLAUDE.md met regels A1 tot en met A6.

A1 en A2 gebruiken import-linter, A3 tot en met A5 de standaardmodules ast, json en tomllib.
A1 leest daarnaast met ast wie SQL uitvoert en of Opslag in SQL velden uit een uitkomst leest.
A6 leest de importregels van de schermcode als tekst.
De norm staat in regels.toml naast dit script. De controle leest alleen bestanden,
zonder database of netwerk, en voert de gecontroleerde code niet uit.
"""

import ast
import json
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

NORM = Path(__file__).with_name("regels.toml")

REGELS = {
    "A1": "Modulegrenzen",
    "A2": "Modellen en strategieën",
    "A3": "Taxonomiebegrippen",
    "A4": "Tekstinspectie",
    "A5": "Koppeltabellen",
    "A6": "Cijfers in Rapportage",
}


@dataclass(frozen=True)
class Melding:
    regel: str
    bestand: str
    regelnummer: int
    tekst: str
    uitleg: str


class Onvolledig(Exception):
    """Een regel kon niet volledig draaien; de telling blijft leeg."""


def main(argv):
    if len(argv) > 2:
        print("Gebruik: architectuur.sh [map]", file=sys.stderr)
        return 2
    map_ = Path(argv[1] if len(argv) == 2 else ".").resolve()
    norm = tomllib.loads(NORM.read_text(encoding="utf-8"))
    code = map_ / norm["productiecode"]
    print(f"Architectuurcontrole van {map_}")

    controles = {"A1": a1_modulegrenzen, "A2": a2_modellen, "A3": a3_begrippen,
                 "A4": a4_tekstinspectie, "A5": a5_koppeltabellen, "A6": a6_cijfers}
    meldingen, tellingen = [], {}
    for regel, controle in controles.items():
        try:
            if not (code / "__init__.py").is_file():
                raise Onvolledig(f"{norm['productiecode']}/__init__.py ontbreekt")
            gevonden = sorted(controle(map_, code, norm),
                              key=lambda m: (m.bestand, m.regelnummer, m.tekst))
        except Onvolledig as reden:
            tellingen[regel] = f"onvolledig: {reden}"
            continue
        meldingen += gevonden
        tellingen[regel] = len(gevonden)

    for m in meldingen:
        print(f"{m.regel} {m.bestand}:{m.regelnummer}  {m.tekst}\n    {m.uitleg}")
    for bestand in _van_de_lijst(map_, norm):
        print(f"A6 {bestand} benoemt geen cijfer meer zelf: haal het uit `nog_zelf` in regels.toml.")
    print("\nTelling per regel")
    for regel, naam in REGELS.items():
        print(f"  {regel} {naam:<25} {tellingen[regel]}")
    volledig = all(isinstance(t, int) for t in tellingen.values())
    schoon = volledig and not meldingen
    print("\nResultaat: " + ("geen schendingen" if schoon else
                             "schendingen gevonden" if volledig else "onvolledig"))
    return 0 if schoon else 1


# ---------------------------------------------------------------- A1 en A2: imports


def _importgraaf(map_, code, norm):
    """Bouw de importgraaf met import-linter (grimp), zonder cache en zonder code uit te voeren."""
    try:
        import grimp
        from importlinter import configuration
        from importlinter.contracts.forbidden import ForbiddenContract
        from importlinter.contracts.independence import IndependenceContract
    except ImportError as fout:
        raise Onvolledig(f"ontwikkelafhankelijkheid import-linter ontbreekt ({fout.name})")
    configuration.configure()
    sys.path.insert(0, str(code.parent))
    try:
        graaf = grimp.build_graph(norm["pakket"], cache_dir=None)
    except Exception as fout:  # noqa: BLE001 - elke fout maakt de regel onvolledig
        raise Onvolledig(f"importgraaf niet te bouwen: {fout}")
    finally:
        sys.path.remove(str(code.parent))
    return graaf, IndependenceContract, ForbiddenContract


def _bestand(map_, code, norm, module):
    pad = code.parent / Path(*module.split("."))
    pad = pad / "__init__.py" if pad.is_dir() else pad.with_suffix(".py")
    return pad.relative_to(map_).as_posix()


def _contract(graaf, soort, naam, opties, pakket):
    try:
        uitkomst = soort(naam, {"root_packages": [pakket]}, opties).check(graaf, verbose=False)
    except Exception as fout:  # noqa: BLE001 - bijvoorbeeld een module die ontbreekt
        raise Onvolledig(f"contract '{naam}' niet uit te voeren: {fout}")
    for groep in uitkomst.metadata["invalid_chains"]:
        for keten in groep["chains"]:
            yield keten["chain"] if isinstance(keten, dict) else keten


def _meldingen(regel, ketens, uitleg, map_, code, norm):
    for keten in ketens:
        eerste = keten[0]
        regels = [n for n in eerste["line_numbers"] if n] or [1]
        route = " -> ".join([eerste["importer"]] + [stap["imported"] for stap in keten])
        yield Melding(regel, _bestand(map_, code, norm, eerste["importer"]), min(regels), route, uitleg)


def a1_modulegrenzen(map_, code, norm):
    graaf, onafhankelijk, verboden = _importgraaf(map_, code, norm)
    modules = norm["modules"]
    yield from _meldingen("A1", _contract(graaf, onafhankelijk, "A1 modules", {
        "modules": modules["onafhankelijk"]}, norm["pakket"]),
        "Deze modules importeren elkaar niet, ook niet via een omweg; ze communiceren via de applicatie.",
        map_, code, norm)
    yield from _meldingen("A1", _contract(graaf, verboden, "A1 applicatie", {
        "source_modules": [m for m in modules["applicatie"] if m in graaf.modules],
        "forbidden_modules": [f"{m}.**" for m in modules["onafhankelijk"]],
        "allow_indirect_imports": "true", "as_packages": "false"}, norm["pakket"]),
        "De applicatie gebruikt alleen de publieke ingang van een module, het pakket zelf.",
        map_, code, norm)
    scripts = map_ / norm["modules"]["scripts"]
    bestanden = [(p, _module(p, code)) for p in _bronbestanden(code)]
    bestanden += [(p, None) for p in sorted(scripts.glob("*.py")) if p.is_file()]
    bomen = [(pad, module, *_boom(pad, map_)) for pad, module in bestanden]
    opslag = modules["opslag"]
    for pad, module, bron, boom in bomen:
        bestand = pad.relative_to(map_).as_posix()
        yield from _cachetoegang(boom, bron, bestand, module, norm)
        yield from _ophaalaanroepen(boom, bron, bestand, module, norm)
        if _hoort_bij(module, opslag):
            yield from _velden_in_opslag(boom, bron, bestand)
        elif module:
            yield from _sql_buiten_opslag(boom, bron, bestand)


def _module(pad, code):
    """De modulenaam zoals een relatieve import haar ziet; een pakket eindigt op `__init__`."""
    return ".".join(pad.relative_to(code.parent).with_suffix("").parts)


def _cachetoegang(boom, bron, bestand, module, norm):
    """A1: buiten Opslag geen letterlijke verwijzing naar de broncache en geen private opslagfunctie."""
    opslag = norm["modules"]["opslag"]
    if _hoort_bij(module, opslag):
        return
    verwijzingen = norm["cache"]["verwijzingen"]
    uitgezonderd = {id(d) for d in _docstrings(boom)}
    for knoop in ast.walk(boom):
        if (isinstance(knoop, ast.Constant) and isinstance(knoop.value, str) and id(knoop) not in uitgezonderd
                and any(v in knoop.value for v in verwijzingen)):
            yield Melding("A1", bestand, knoop.lineno, _fragment(bron, knoop),
                          "Alleen Opslag kent de broncache; vraag leveringen op via haar publieke API.")
    yield from _private_opslag(boom, bron, bestand, module, opslag)


def _herkomst(knoop, module):
    """De absolute module van een `from ... import`, ook als zij relatief is."""
    herkomst = knoop.module or ""
    if knoop.level and module:
        basis = module.split(".")[:-knoop.level]
        herkomst = ".".join(basis + ([herkomst] if herkomst else []))
    return herkomst


def _bindingen(boom, module):
    """Elke import bindt een lokale naam aan een module of een naam daarin."""
    bindingen = {}
    for knoop in ast.walk(boom):
        if isinstance(knoop, ast.ImportFrom):
            herkomst = _herkomst(knoop, module)
            for alias in knoop.names:
                bindingen[alias.asname or alias.name] = f"{herkomst}.{alias.name}"
        elif isinstance(knoop, ast.Import):
            for alias in knoop.names:
                # `import a.b` bindt a; `import a.b as c` bindt c aan a.b.
                lokaal = alias.asname or alias.name.partition(".")[0]
                bindingen[lokaal] = alias.name if alias.asname else lokaal
    return bindingen


def _doel(knoop, bindingen):
    """De volledige naam van een naam of attribuutketen via de bindingen, of None."""
    if isinstance(knoop, ast.Name):
        return bindingen.get(knoop.id)
    if isinstance(knoop, ast.Attribute):
        basis = _doel(knoop.value, bindingen)
        return basis and f"{basis}.{knoop.attr}"
    return None


def _private_opslag(boom, bron, bestand, module, opslag):
    """Imports van private namen uit Opslag en private attributen waarvan de ontvanger Opslag aanduidt.

    Elke import bindt een lokale naam aan een module; een attribuutketen zoals `aimm.opslag._lees` of
    `o._pad` wordt via die bindingen opgelost. Een object met de naam van de module telt ook mee.
    """
    uitleg = "Gebruik alleen de publieke API van Opslag, geen private functie."
    for knoop in ast.walk(boom):
        if isinstance(knoop, ast.ImportFrom) and _herkomst(knoop, module) == opslag:
            for alias in knoop.names:
                if alias.name.startswith("_"):
                    yield Melding("A1", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)
    bindingen = {opslag.rpartition(".")[2]: opslag, **_bindingen(boom, module)}
    for knoop in ast.walk(boom):
        if (isinstance(knoop, ast.Attribute) and knoop.attr.startswith("_") and not knoop.attr.startswith("__")
                and _doel(knoop.value, bindingen) == opslag):
            yield Melding("A1", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)


def _ophaalaanroepen(boom, bron, bestand, module, norm):
    """A1: alleen de centrale applicatiefunctie roept de ingangen voor financiële bronleveringen aan.

    Een aanroep telt via de importbindingen, ook met een alias of via het pakket. De controle leidt
    geen volgorde of voorwaarden af; die bewaakt de gedragstest.
    """
    regels = norm["ophalen"]
    eigenaar, _, functie = regels["functie"].rpartition(".")
    ingangen = set(regels["ingangen"])
    toegestaan = set()
    if module == eigenaar:
        for knoop in boom.body:
            if isinstance(knoop, (ast.FunctionDef, ast.AsyncFunctionDef)) and knoop.name == functie:
                toegestaan |= {id(n) for n in ast.walk(knoop)}
    bindingen = _bindingen(boom, module)
    for knoop in ast.walk(boom):
        if (isinstance(knoop, ast.Call) and id(knoop) not in toegestaan
                and _doel(knoop.func, bindingen) in ingangen):
            yield Melding("A1", bestand, knoop.lineno, _fragment(bron, knoop),
                          f"Financiële bronleveringen worden alleen via {regels['functie']} opgehaald; "
                          "die raadpleegt eerst Opslag.")


def _hoort_bij(module, opslag):
    return bool(module) and (module == opslag or module.startswith(opslag + "."))


SQL_AANROEPEN = {"execute", "executemany"}
JSONPAD = re.compile(r"->>?|#>>?|\[\s*'|\bjsonb?_(?:extract_path|path_query)\w*", re.I)


def _sql(boom):
    """Elke aanroep van `execute` of `executemany` met haar SQL.

    Van samengestelde SQL telt alle vaste tekst, met `?` op de plek van wat is ingevuld.
    SQL zonder vaste tekst, zoals een variabele, is niet te lezen: None.
    """
    for knoop in ast.walk(boom):
        if not (isinstance(knoop, ast.Call) and isinstance(knoop.func, ast.Attribute)
                and knoop.func.attr in SQL_AANROEPEN):
            continue
        eerste = knoop.args[0] if knoop.args else None
        vast = [d.value for d in ast.walk(eerste) if isinstance(d, ast.Constant) and isinstance(d.value, str)] if eerste else []
        yield knoop, " ? ".join(vast) if vast else None


def _sql_buiten_opslag(boom, bron, bestand):
    """A1: alleen Opslag voert SQL uit. Geen andere module beheert een eigen tabel."""
    for knoop, _ in _sql(boom):
        yield Melding("A1", bestand, knoop.lineno, _fragment(bron, knoop),
                      "Alleen Opslag voert SQL uit; lees en bewaar via haar publieke API.")


def _velden_in_opslag(boom, bron, bestand):
    """A1: Opslag bewaart de uitkomst van een andere module als geheel en leest er in SQL geen velden uit."""
    for knoop, tekst in _sql(boom):
        if tekst and JSONPAD.search(tekst):
            yield Melding("A1", bestand, knoop.lineno, _fragment(bron, knoop),
                          "Opslag geeft een opgeslagen uitkomst als geheel terug; haar eigenaar leest de velden.")


def a2_modellen(map_, code, norm):
    graaf, onafhankelijk, _ = _importgraaf(map_, code, norm)
    modules = norm["modules"]
    for module in modules["met_modellen"]:
        modellen = [f"{module}.{model}" for model in modules["modellen"]]
        yield from _meldingen("A2", _contract(graaf, onafhankelijk, f"A2 modellen in {module}", {
            "modules": modellen}, norm["pakket"]),
            "Modellen binnen een module importeren elkaar niet; deel alleen code zonder modelregels.",
            map_, code, norm)
        basis = code.parent / Path(*module.split("."))
        for map_strategieen in sorted(basis.rglob(norm["rollen"]["strategieen"])):
            if not map_strategieen.is_dir():
                continue
            naam = ".".join(map_strategieen.relative_to(code.parent).parts)
            strategieen = sorted(f"{naam}.{p.stem}" for p in _strategiemodules(map_strategieen))
            if len(strategieen) > 1:
                yield from _meldingen("A2", _contract(graaf, onafhankelijk, f"A2 strategieën in {naam}", {
                    "modules": strategieen}, norm["pakket"]),
                    "Strategieën importeren elkaar niet; gedeelde code zonder modelregels staat buiten de map.",
                    map_, code, norm)
    yield from _verplichte_strategieen(map_, code, norm)


def _strategiemodules(map_strategieen):
    """De strategiemodules in een map: elk .py-bestand behalve __init__.py, of een pakket."""
    return sorted(p for p in map_strategieen.iterdir()
                  if p.name != "__init__.py" and p.name != "__pycache__"
                  and (p.suffix == ".py" or (p / "__init__.py").is_file()))


def _ingang(pad, map_):
    """De parameters van de functie met de naam van de module, of None als die ontbreekt."""
    bestand = pad / "__init__.py" if pad.is_dir() else pad
    _, boom = _boom(bestand, map_)
    for knoop in boom.body:
        if isinstance(knoop, (ast.FunctionDef, ast.AsyncFunctionDef)) and knoop.name == pad.stem:
            a = knoop.args
            positioneel = [*a.posonlyargs, *a.args]
            verplicht = len(positioneel) - len(a.defaults)
            return (tuple((p.arg, i < verplicht) for i, p in enumerate(positioneel)),
                    tuple((p.arg, d is None) for p, d in zip(a.kwonlyargs, a.kw_defaults)),
                    a.vararg is not None, a.kwarg is not None), knoop.lineno
    return None, 1


def _verplichte_strategieen(map_, code, norm):
    """A2: elke verplichte strategiemap bestaat met genoeg strategieën en één gelijke ingang."""
    regels = norm["strategieen"]
    for relatief in regels["verplicht"]:
        map_strategieen = code / relatief
        plek = map_strategieen.relative_to(map_).as_posix()
        modules = _strategiemodules(map_strategieen) if map_strategieen.is_dir() else []
        if len(modules) < regels["minimaal"]:
            yield Melding("A2", plek, 1, f"{len(modules)} strategiemodules" if map_strategieen.is_dir()
                          else "strategiemap ontbreekt",
                          f"Deze strategiemap bestaat en bevat minstens {regels['minimaal']} "
                          "zelfstandige strategiemodules.")
            continue
        ingangen = {pad: _ingang(pad, map_) for pad in modules}
        handtekeningen = [h for h, _ in ingangen.values() if h is not None]
        # De handtekening van de meeste strategieën is de norm. Zonder zo'n meerderheid wijkt elke ingang af.
        aantallen = sorted((handtekeningen.count(h) for h in set(handtekeningen)), reverse=True)
        norm_ingang = (max(handtekeningen, key=handtekeningen.count)
                       if aantallen and (len(aantallen) == 1 or aantallen[0] > aantallen[1]) else None)
        for pad, (handtekening, regelnummer) in ingangen.items():
            bestand = (pad / "__init__.py" if pad.is_dir() else pad).relative_to(map_).as_posix()
            if handtekening is None:
                yield Melding("A2", bestand, regelnummer, f"ingang {pad.stem} ontbreekt",
                              "Elke strategie biedt een functie met de naam van de module als ingang.")
            elif handtekening != norm_ingang:
                yield Melding("A2", bestand, regelnummer, f"ingang {pad.stem} wijkt af",
                              "Alle strategieën in deze map zijn met dezelfde argumenten aan te roepen.")


# ---------------------------------------------------------------- A3 en A4: broncode


def _bronbestanden(code, onder=None, behalve=None):
    for pad in sorted((onder or code).rglob("*.py")):
        if "__pycache__" in pad.parts or (behalve and pad.is_relative_to(behalve)):
            continue
        yield pad


def _boom(pad, map_):
    try:
        bron = pad.read_text(encoding="utf-8")
        return bron, ast.parse(bron, filename=str(pad))
    except (OSError, UnicodeDecodeError, SyntaxError) as fout:
        raise Onvolledig(f"{pad.relative_to(map_).as_posix()} is niet te lezen: {fout}")


def _docstrings(boom):
    for knoop in ast.walk(boom):
        if isinstance(knoop, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            eerste = knoop.body[0] if knoop.body else None
            if (isinstance(eerste, ast.Expr) and isinstance(eerste.value, ast.Constant)
                    and isinstance(eerste.value.value, str)):
                yield eerste.value


def _begrippatronen(norm):
    voorvoegsels = "|".join(map(re.escape, norm["begrippen"]["voorvoegsels"]))
    met_voorvoegsel = re.compile(
        rf"(?<![\w-])(?:(?:{voorvoegsels}):[A-Za-z_]\w*|(?:{voorvoegsels}):|[a-z][\w.-]*:[A-Z]\w*)")
    return met_voorvoegsel, re.compile(r"[A-Za-z0-9]+")


def _delen(woord):
    """Delen van een woord die met een hoofdletter beginnen, zoals bij CamelCase."""
    return re.findall(r"[A-Z]+(?![a-z0-9])|[A-Z][a-z0-9]+", woord)


def a3_begrippen(map_, code, norm):
    met_voorvoegsel, woord = _begrippatronen(norm)
    minimaal = norm["begrippen"]["minimale_delen"]
    for pad in _bronbestanden(code):
        _, boom = _boom(pad, map_)
        uitgezonderd = {id(d) for d in _docstrings(boom)}
        bestand = pad.relative_to(map_).as_posix()
        for knoop in ast.walk(boom):
            if not (isinstance(knoop, ast.Constant) and isinstance(knoop.value, str)) or id(knoop) in uitgezonderd:
                continue
            tekst, bezet = knoop.value, []
            for treffer in met_voorvoegsel.finditer(tekst):
                bezet.append(treffer.span())
                yield Melding("A3", bestand, knoop.lineno, treffer.group(),
                              "Een taxonomiebegrip hoort in een koppeltabel, niet in de code.")
            for treffer in woord.finditer(tekst):
                if any(a <= treffer.start() < b for a, b in bezet):
                    continue
                kandidaat = treffer.group()
                if (kandidaat[0].isupper() and any(c.islower() for c in kandidaat)
                        and "".join(_delen(kandidaat)) == kandidaat and len(_delen(kandidaat)) >= minimaal):
                    yield Melding("A3", bestand, knoop.lineno, kandidaat,
                                  "Een losse begripsnaam hoort in een koppeltabel, niet in de code.")


def _fragment(bron, knoop, lengte=100):
    tekst = " ".join((ast.get_source_segment(bron, knoop) or "").split())
    return tekst if len(tekst) <= lengte else tekst[:lengte - 1] + "…"


def a4_tekstinspectie(map_, code, norm):
    rollen, tekstregels = norm["rollen"], norm["tekst"]
    modules, methoden = set(tekstregels["modules"]), set(tekstregels["methoden"])
    normalisatie = code / rollen["normalisatie"]
    if not normalisatie.is_dir():
        raise Onvolledig(f"{rollen['normalisatie']} ontbreekt")
    uitleg = "Buiten de lezers leidt normalisatie niets af uit tekst; gebruik gestructureerde gegevens."
    for pad in _bronbestanden(code, onder=normalisatie, behalve=code / rollen["lezers"]):
        bron, boom = _boom(pad, map_)
        bestand = pad.relative_to(map_).as_posix()
        namen = set()  # lokale namen van re en fnmatch, ook met alias
        functies = set()  # lokale namen uit `from re import ...`, ook met alias
        for knoop in ast.walk(boom):
            if isinstance(knoop, ast.Import):
                for alias in knoop.names:
                    if alias.name in modules:
                        namen.add(alias.asname or alias.name)
                        yield Melding("A4", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)
            elif isinstance(knoop, ast.ImportFrom) and knoop.level == 0 and knoop.module in modules:
                functies |= {alias.asname or alias.name for alias in knoop.names}
                yield Melding("A4", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)

        def is_module(n):
            return isinstance(n, ast.Name) and n.id in namen

        gemeld = set()
        for knoop in ast.walk(boom):
            # Een methodeaanroep x.naam(...) of een aanroep in re/fnmatch telt één keer,
            # inclusief de verwijzingen naar die module in de argumenten (zoals re.I).
            if isinstance(knoop, ast.Call) and isinstance(knoop.func, ast.Attribute) and (
                    knoop.func.attr in methoden or is_module(knoop.func.value)):
                if is_module(knoop.func.value):
                    gemeld |= {id(n) for n in ast.walk(knoop) if is_module(n)}
                yield Melding("A4", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)
            elif isinstance(knoop, ast.Call) and isinstance(knoop.func, ast.Name) and knoop.func.id in functies:
                yield Melding("A4", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)
        ontvangers = {id(k.value) for k in ast.walk(boom) if isinstance(k, ast.Attribute)}
        for knoop in ast.walk(boom):
            if isinstance(knoop, ast.Attribute) and is_module(knoop.value) and id(knoop.value) not in gemeld:
                yield Melding("A4", bestand, knoop.lineno, _fragment(bron, knoop), uitleg)
            elif is_module(knoop) and id(knoop) not in gemeld and id(knoop) not in ontvangers:
                yield Melding("A4", bestand, knoop.lineno, knoop.id, uitleg)


# ---------------------------------------------------------------- A5: koppeltabellen


def _teksten(waarde):
    """Alle sleutels en tekstwaarden op elk niveau, in documentvolgorde."""
    if isinstance(waarde, dict):
        for sleutel, inhoud in waarde.items():
            yield sleutel
            yield from _teksten(inhoud)
    elif isinstance(waarde, list):
        for inhoud in waarde:
            yield from _teksten(inhoud)
    elif isinstance(waarde, str):
        yield waarde


def a5_koppeltabellen(map_, code, norm):
    tabellen = code / norm["rollen"]["tabellen"]
    if not tabellen.exists():
        return
    voorvoegsels = set(norm["begrippen"]["voorvoegsels"])
    extensies = set(norm["tabellen"]["extensies"])
    begrip = re.compile(r"([A-Za-z][\w.-]*):([A-Za-z_]\w*)")
    losse_naam = re.compile(r"[A-Z]\w*")
    onleesbaar, meldingen = [], []
    for pad in sorted(p for p in tabellen.rglob("*") if p.is_file()):
        bestand = pad.relative_to(map_).as_posix()
        if pad.suffix not in extensies:
            meldingen.append(Melding("A5", bestand, 1, pad.name,
                                     "Een koppeltabel is een JSON- of TOML-bestand, geen code."))
            continue
        try:
            inhoud = pad.read_text(encoding="utf-8")
            gegevens = json.loads(inhoud) if pad.suffix == ".json" else tomllib.loads(inhoud)
        except (OSError, UnicodeDecodeError, ValueError) as fout:
            onleesbaar.append(f"{bestand} is niet leesbaar: {fout}")
            continue
        regels, positie = inhoud.splitlines(), {}
        for tekst in _teksten(gegevens):
            # Regelnummer: het eerstvolgende voorkomen van deze tekst als geheel, dus niet als deel van
            # een langere naam zoals Revenue in ifrs-full:Revenue.
            los = re.compile(r"(?<![\w:.-])" + re.escape(tekst) + r"(?![\w:.-])")
            start = positie.get(tekst, 0)
            nummer = next((i for i in range(start, len(regels)) if los.search(regels[i])), start)
            positie[tekst] = nummer + 1
            treffer = begrip.fullmatch(tekst)
            if treffer and treffer.group(1) in voorvoegsels and not treffer.group(2)[0].isupper():
                uitleg = "Een XBRL-begrip staat voluit als prefix:Begrip, met de naam uit de taxonomie."
            elif treffer and treffer.group(1) not in voorvoegsels:
                uitleg = f"Voorvoegsel '{treffer.group(1)}' is geen standaardtaxonomie; " \
                         "een extensiebegrip telt alleen via verankering of rekenrelaties."
            elif not treffer and losse_naam.fullmatch(tekst):
                uitleg = "Een XBRL-begrip staat voluit als prefix:Begrip, ook binnen een groep."
            else:
                continue
            meldingen.append(Melding("A5", bestand, nummer + 1, tekst, uitleg))
    if onleesbaar:
        raise Onvolledig("; ".join(onleesbaar))
    yield from meldingen


# ---------------------------------------------------------------- A6: cijfers in Rapportage


def _benoemers(map_, norm):
    """Elk schermbestand dat een cijfer zelf benoemt: (pad binnen de schermcode, regelnummer, importregel)."""
    norm = norm["rapportage"]
    scherm = map_ / norm["schermcode"]
    patroon = re.compile(r'import\s+(?:type\s+)?\{([^}]*)\}\s*from\s*"(?:\.{1,2}/)+' + re.escape(norm["module"]) + '"')
    for pad in sorted(p for p in scherm.rglob("*.ts*") if p.suffix in (".ts", ".tsx")) if scherm.is_dir() else ():
        try:
            bron = pad.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as fout:
            raise Onvolledig(f"{pad.relative_to(map_).as_posix()} is niet te lezen: {fout}")
        for gevonden in patroon.finditer(bron):
            namen = {deel.strip().removeprefix("type ").split(" as ")[0].strip() for deel in gevonden[1].split(",")}
            if norm["naam"] in namen:
                yield pad.relative_to(scherm).as_posix(), bron.count("\n", 0, gevonden.start()) + 1, " ".join(gevonden[0].split())


def a6_cijfers(map_, code, norm):
    """A6: een schermbestand benoemt een cijfer niet zelf, behalve de bestanden die de norm nog noemt."""
    nog_zelf = set(norm["rapportage"]["nog_zelf"])
    for bestand, regelnummer, tekst in _benoemers(map_, norm):
        if bestand not in nog_zelf:
            yield Melding("A6", f"{norm['rapportage']['schermcode']}/{bestand}", regelnummer, tekst[:100],
                          "Rapportage toont het cijfer dat Analyse levert en wijst het alleen aan; naam, status en reden staan in de uitkomst.")


def _van_de_lijst(map_, norm):
    """De bestaande bestanden in de norm die geen cijfer meer zelf benoemen. Dat is geen schending: de lijst mag vooruitlopen."""
    scherm = map_ / norm["rapportage"]["schermcode"]
    try:
        benoemers = {bestand for bestand, *_ in _benoemers(map_, norm)}
    except Onvolledig:
        return []
    return sorted(b for b in set(norm["rapportage"]["nog_zelf"]) - benoemers if (scherm / b).is_file())


if __name__ == "__main__":
    sys.exit(main(sys.argv))
