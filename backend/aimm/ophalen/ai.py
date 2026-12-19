"""De AI-modellen via hun eigen programma's, op Erwins abonnementen.

Elke vraag krijgt een lege werkmap en een omgeving zonder sleutels van AIMM. De modellen
krijgen geen gereedschap. Een vraag verbruikt abonnement: alleen op verzoek van de belegger.
"""

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

_PATH = "/usr/local/bin:/usr/bin:/bin"
_SECONDEN = 900


class AiFout(Exception):
    """Geen bruikbaar antwoord; de tekst is geschikt voor het scherm."""


def vraag_codex(vraag: str, schema: dict[str, Any], login: Path, model: str) -> Any:
    if not (login / "auth.json").is_file():
        raise AiFout("geen Codex-login")
    with tempfile.TemporaryDirectory() as map_:
        schemabestand, antwoord = Path(map_, "schema.json"), Path(map_, "antwoord.json")
        schemabestand.write_text(json.dumps(schema))
        _draai(
            ["codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
             "--sandbox", "read-only", "--disable", "shell_tool", "--model", model,
             "--output-schema", str(schemabestand), "--output-last-message", str(antwoord), "-"],
            vraag, map_, {"HOME": str(login), "CODEX_HOME": str(login)}, "Codex",
        )
        return _json(antwoord.read_text() if antwoord.is_file() else "", "Codex")


def vraag_claude(vraag: str, schema: dict[str, Any], token: str, model: str) -> Any:
    if not token:
        raise AiFout("geen Claude-login")
    with tempfile.TemporaryDirectory() as map_:
        uitvoer = _draai(
            ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(schema),
             "--tools", "", "--strict-mcp-config", "--no-session-persistence",
             "--setting-sources", "", "--model", model],
            vraag, map_, {"HOME": map_, "CLAUDE_CODE_OAUTH_TOKEN": token}, "Claude",
        )
    antwoord = _json(uitvoer, "Claude")
    if not isinstance(antwoord, dict) or antwoord.get("structured_output") is None:
        raise AiFout("Claude gaf geen antwoord in de gevraagde vorm")
    return antwoord["structured_output"]


def _draai(opdracht: list[str], vraag: str, map_: str, omgeving: dict[str, str], naam: str) -> str:
    try:
        klaar = subprocess.run(
            opdracht, input=vraag, capture_output=True, text=True, cwd=map_,
            env={"PATH": _PATH, **omgeving}, timeout=_SECONDEN, check=False,
        )
    except subprocess.TimeoutExpired:
        raise AiFout(f"{naam} antwoordde niet op tijd") from None
    except OSError:
        raise AiFout(f"{naam} start niet") from None
    if klaar.returncode != 0:
        raise AiFout(f"{naam} gaf een fout")
    return klaar.stdout


def _json(tekst: str, naam: str) -> Any:
    try:
        return json.loads(tekst)
    except ValueError:
        raise AiFout(f"{naam} gaf een onleesbaar antwoord") from None
