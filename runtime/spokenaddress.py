from __future__ import annotations

import re

from .pack import _Pack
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


_HIGHEST_PORT = 65535
_LOCAL_HOST = "localhost"
_ADDRESS = re.compile(
    r"(?P<scheme>https?://)?"
    r"(?P<host>(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?P<tld>[a-z]{2,})|localhost)"
    r"(?::(?P<port>[0-9]{1,5}))?"
    r"(?P<rest>[/?#][A-Za-z0-9._~%+\-/?=&#:,;@]*)?",
    re.IGNORECASE,
)
_TRAILING_PUNCTUATION = ".,;:!?"
_ADDRESS_CONTINUERS = "/:?#"


def is_cut_short(text: str) -> bool:
    """Whether the words so far stop where an address goes on (a slash or a colon), so more is coming."""
    return text.rstrip()[-1:] in tuple(_ADDRESS_CONTINUERS)


def typed_address(text: str) -> str | None:
    """The web address these typed words are, or None when they are anything else.

    Only http and https and a bare host are taken, with an optional port and path. A bare host with
    nothing more is left to the plain domain rule, and `localhost` needs its port.

    Args:
        text: What follows the verb, exactly as it was written.
    """
    found = _ADDRESS.fullmatch(text.strip().rstrip(_TRAILING_PUNCTUATION))
    if found is None:
        return None

    host = found["host"].lower()
    is_local = host == _LOCAL_HOST
    if not is_local and found["tld"].lower() not in _TLDS:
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
