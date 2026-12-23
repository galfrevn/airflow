from __future__ import annotations

import pytest

from runtime.fast import BRAIN, READY, WAIT, Router, Step
from runtime.spokenaddress import typed_address


def _router() -> Router:
    return Router(apps_index=lambda: {}, apps_resolve=lambda *_, **__: None, is_folder=lambda _: True)


def _step(text: str, code: str, final: bool = True, quiet_ms: float = 0.0) -> Step:
    return _router().parse(text, code, final=final, quiet_ms=quiet_ms)[0]


@pytest.mark.parametrize(("text", "code", "line"), [
    ("open github.com/galfrevn/airflow", "en", 'open_url "https://github.com/galfrevn/airflow"'),
    ("abrí github.com/galfrevn/airflow", "es", 'open_url "https://github.com/galfrevn/airflow"'),
    ("open localhost:3000", "en", 'open_url "http://localhost:3000"'),
    ("abrime localhost:3000", "es", 'open_url "http://localhost:3000"'),
    ("open example.com:8080/docs?page=2", "en", 'open_url "https://example.com:8080/docs?page=2"'),
    ("open http://localhost:3000/Admin", "en", 'open_url "http://localhost:3000/Admin"'),
    ("open https://example.org/a/b.", "en", 'open_url "https://example.org/a/b"'),
])
def test_a_typed_address_with_a_path_or_a_port_opens_without_a_model(text: str, code: str, line: str) -> None:
    step = _step(text, code)

    assert (step.status, step.line) == (READY, line)


@pytest.mark.parametrize("text", [
    "open github.com/galf", "open github.com/", "open localhost:30", "open localhost:", "open example.com:80",
])
def test_the_start_of_a_longer_address_is_not_opened_before_the_speech_ends(text: str) -> None:
    for quiet_ms in (0.0, 160.0, 600.0):
        assert _step(text, "en", final=False, quiet_ms=quiet_ms).status == WAIT


def test_a_typed_address_is_opened_once_its_clause_is_closed_by_what_follows() -> None:
    first, = _router().parse("open localhost:3000 and then open youtube", "en", final=False)[:1]

    assert (first.status, first.line) == (READY, 'open_url "http://localhost:3000"')


@pytest.mark.parametrize("text", [
    "file:///etc/passwd", "file://localhost:3000/etc/passwd", "javascript:alert(1)", "data:text/html,hello",
    "vbscript:run", "ftp://example.com/file", "mailto:me@example.com", "about:blank", "chrome://settings",
])
def test_an_address_of_another_kind_is_never_taken(text: str) -> None:
    assert typed_address(text) is None
    assert _step(f"open {text}", "en").line is None


@pytest.mark.parametrize("text", [
    "https://user@example.com/a", "https://user:secret@example.com/a", "user@example.com/a",
    "example.com:80@evil.com", "https://example.com:80@evil.com/a", "localhost:3000@evil.com",
])
def test_an_address_with_credentials_is_never_taken(text: str) -> None:
    assert typed_address(text) is None


@pytest.mark.parametrize("text", [
    "3.5", "3.5/2", "version 3.5", "10:30", "10:30/11", "notes.txt", "report.pdf/1", "main.py:3000", "127.0.0.1:8000",
    "localhost", "localhost:0", "localhost:70000", "example.com:99999/a", "example", "example.com/a b",
    "example.com/<a>", "example.com/a\\b", "http://", "https:///a", "-a.com/x", "a..com/x", "example.com", "",
])
def test_ordinary_speech_numbers_and_file_names_are_not_addresses(text: str) -> None:
    assert typed_address(text) is None


@pytest.mark.parametrize("text", ["open 3.5", "open 10:30", "open notes.txt", "open localhost", "abrí 3.5 por 2"])
def test_a_request_with_no_address_still_goes_to_the_planner(text: str) -> None:
    assert _step(text, "es" if "abrí" in text else "en").status == BRAIN


def test_a_bare_domain_keeps_opening_as_it_did() -> None:
    step = _step("open youtube.com", "en")

    assert (step.status, step.line) == (READY, 'open_url "https://youtube.com"')
