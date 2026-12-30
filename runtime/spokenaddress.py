from __future__ import annotations

import re

from . import routing
from .pack import _Pack
from .playback import TOKEN
from .site_catalog import config
from .site_urls import _TLDS


def address_of(pack: _Pack, tokens: list[str]) -> str | None:
    """The address these words spell out whole ("bbc dot co dot uk"), or None when they spell none."""
    parts, dots = tokens[::2], tokens[1::2]
    if len(parts) < 2 or len(parts) != len(dots) + 1 or not all(dot in pack.spoken_dots for dot in dots):
        return None

    host = ".".join(parts)
    known = config()["host_sites"].get(host)
    if known is None and parts[-1] not in _TLDS:
        return None

    return known or f"https://{host}"


def may_continue(pack: _Pack, tokens: list[str]) -> bool:
    """Whether a spoken or written name could still become a longer catalogued host."""
    host = ".".join(token for token in tokens if token not in pack.spoken_dots)

    return host in config()["host_prefixes"]


_HIGHEST_PORT = 65535
_MAX_HOST_LENGTH = 253
_LOCAL_HOST = "localhost"
_ADDRESS = re.compile(
    r"(?P<scheme>https?://)?"
    r"(?P<host>(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?P<tld>[a-z]{2,})|localhost)"
    r"(?::(?P<port>[0-9]{1,5}))?"
    r"(?P<rest>[/?#](?:[a-z0-9._~+\-/?=&#]|%[0-9a-f]{2})*)?",
    re.IGNORECASE | re.ASCII,
)
_AMBIGUOUS_ESCAPE = re.compile(r"%(?:0.|1.|7f|2e|2f|5c)", re.IGNORECASE)
# Keep the entire word, including invalid addresses. A path segment can itself look like a command.
_CANDIDATE = re.compile(
    r"(?<!\S)(?:[a-zA-Z][\w+.-]*:(?=\S)|(?i:localhost):|//|"
    r"(?=\S*\.)(?=\S*[/@\\:?#%])|[.+-](?=\S*\.)|(?=[^\s.]*\.\S*\s+[/\\?#]))"
    r"\S*(?:\s+[/\\?#]\S*)?"
)
CLAUSE_TOKEN = re.compile(rf"{_CANDIDATE.pattern}|{TOKEN.pattern}")
Clause = tuple[str, int, list[str], list[str], str]


def has_address(text: str) -> bool:
    """Whether a word needs validation as a single typed address."""
    return _CANDIDATE.search(text) is not None


def split_activity(text: str, code: str) -> tuple[str, str] | None:
    """Find an activity outside addresses, keeping both clauses exactly as written."""
    masked = _CANDIDATE.sub(lambda match: "x" * len(match[0]), text)
    parts = routing.split_open_and_activity(masked, code)
    if not parts or masked == text:
        return parts

    opening, activity = parts
    start = masked.index(opening)
    tail = masked.rindex(activity)

    return text[start:start + len(opening)], text[tail:tail + len(activity)]


def typed_targets(clauses: list[Clause]) -> dict[int, str | None]:
    """Validate complete opening targets before any clause can run."""
    return {
        index: typed_address(after)
        for index, (intent, _, _, _, after) in enumerate(clauses)
        if intent in ("open", "want") and has_address(after)
    }


def _is_ambiguous(rest: str) -> bool:
    path = re.split(r"[?#]", rest, maxsplit=1)[0]
    if rest.endswith((".", "?", "#")) or "//" in path or {".", ".."}.intersection(path.split("/")):
        return True

    return _AMBIGUOUS_ESCAPE.search(rest) is not None


def typed_address(text: str) -> str | None:
    """The web address these typed words are, or None when they are anything else.

    Only http and https and a bare host are taken, with an optional port and path. A bare host with
    nothing more is left to the plain domain rule, and `localhost` needs its port.

    Args:
        text: What follows the verb, exactly as it was written.
    """
    found = _ADDRESS.fullmatch(text)
    if found is None or _is_ambiguous(found["rest"] or ""):
        return None

    host = found["host"].lower()
    is_local = host == _LOCAL_HOST
    if len(host) > _MAX_HOST_LENGTH or (not is_local and found["tld"].lower() not in _TLDS):
        return None

    port = found["port"]
    if port is not None and not 0 < int(port) <= _HIGHEST_PORT:
        return None

    if is_local and port is None:
        return None

    if found["scheme"] is None and port is None and found["rest"] is None:
        return None

    scheme = (found["scheme"] or ("http://" if is_local else "https://")).lower()

    return f"{scheme}{host}{':' + port if port else ''}{found['rest'] or ''}"
