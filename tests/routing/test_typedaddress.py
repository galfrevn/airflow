from __future__ import annotations

import pytest

from runtime.fast import BRAIN, READY, WAIT, Router, Step
from runtime.live import LiveCommand
from runtime.spokenaddress import typed_address
from tests.support.live_fakes import FakeExecutor, FakeSession, screen as screen


def _router() -> Router:
    return Router(apps_index=lambda: {}, apps_resolve=lambda *_, **__: None, is_folder=lambda _: True)


def _step(text: str, code: str) -> Step:
    step, = _router().parse(text, code, final=True)

    return step


@pytest.mark.parametrize(("text", "code", "line"), [
    ("open github.com/galfrevn/airflow", "en", 'open_url "https://github.com/galfrevn/airflow"'),
    ("abrí github.com/galfrevn/airflow", "es", 'open_url "https://github.com/galfrevn/airflow"'),
    ("open localhost:3000", "en", 'open_url "http://localhost:3000"'),
    ("abrime localhost:3000", "es", 'open_url "http://localhost:3000"'),
    ("open example.com:8080/docs?page=2", "en", 'open_url "https://example.com:8080/docs?page=2"'),
    ("open localhost:65535/", "en", 'open_url "http://localhost:65535/"'),
    ("open http://localhost:3000/Admin", "en", 'open_url "http://localhost:3000/Admin"'),
    ("open https://example.org/a/b", "en", 'open_url "https://example.org/a/b"'),
])
def test_a_typed_address_with_a_path_or_a_port_opens_without_a_model(text: str, code: str, line: str) -> None:
    step = _step(text, code)

    assert (step.status, step.line) == (READY, line)


@pytest.mark.parametrize("text", [
    "open github.com/galf", "open github.com/", "open localhost:30", "open localhost:", "open example.com:80",
])
def test_the_start_of_a_longer_address_is_not_opened_before_the_speech_ends(text: str) -> None:
    for quiet_ms in (0.0, 160.0, 600.0):
        step, = _router().parse(text, "en", final=False, quiet_ms=quiet_ms)

        assert (step.status, step.line) == (WAIT, None)


def test_a_typed_address_is_opened_once_its_clause_is_closed_by_what_follows() -> None:
    first, second = _router().parse("open localhost:3000 and then open youtube", "en", final=False)

    assert (first.status, first.line) == (READY, 'open_url "http://localhost:3000"')
    assert second.intent == "open"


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
    assert _step(f"open {text}", "en").line is None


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


@pytest.mark.parametrize("address", [
    "example.com/a/", "example.com/a?x=2&", "example.com/tags/C++", "example.com/a#topic-",
    "example.com/search?q=A%2BB&empty=", "example.com/q?open=1", "example.com/a/and/open/youtube",
    "example.com/path/and/draw/a/diagram", "example.com/a?x=2+3", "example.com/y/abrir/notas",
])
def test_a_route_or_query_is_one_literal_address(address: str) -> None:
    language, verb = ("es", "abrí") if "/y/" in address else ("en", "open")
    step, = _router().parse(f"{verb} {address}", language, final=True)

    assert (step.status, step.line) == (READY, f'open_url "https://{address}"')
    assert step.text == f"{verb} {address}"


@pytest.mark.parametrize("address", [
    "-example.com/a", "//example.com/a", "example.com/a\\", "example.com/a%", "example.com/a/../b",
    "example.com/a/%2e%2e/b", "example.com/a%0a", "example.com/a//b", "example.com:", "example.com/a.",
    "localhost:65536/a", "example.com/foo bar", "example.com/path<", "https://example.com/and/open/youtube|",
    "javascript:example.com/and/open/youtube", "file:///example.com/and/open/youtube",
])
def test_a_rejected_address_never_opens_part_of_it(address: str) -> None:
    for final, expected in ((False, WAIT), (True, BRAIN)):
        step, = _router().parse(f"open {address}", "en", final=final, quiet_ms=600)

        assert (step.status, step.line, step.recipe) == (expected, None, ())


def test_only_a_separate_conjunction_starts_a_second_command() -> None:
    command = "abrí example.com/y/abrir/notas/?q=1& y después abrí localhost:3000/"

    first, second = _router().parse(command, "es", final=True)

    assert first.line == 'open_url "https://example.com/y/abrir/notas/?q=1&"'
    assert second.line == 'open_url "http://localhost:3000/"'


@pytest.mark.parametrize("address", [
    "/example.com", "\\example.com", ".example.com", "@example.com", "example.com /", "example.com/path #!",
    "https://example.com/and/open/youtube?", "example.com/#", "example.com/and/open/youtube and open file:///etc",
])
def test_an_ambiguous_address_or_chain_is_left_whole_for_the_planner(address: str) -> None:
    command = f"open {address}"

    step, = _router().parse(command, "en", final=True)

    assert (step.status, step.line, step.text) == (BRAIN, None, command)


def test_an_email_in_a_writing_task_does_not_release_a_keypress() -> None:
    activity = "write to hi@example.com and press enter"

    _, writing = _router().parse(f"open notes and {activity}", "en", final=True)

    assert (writing.intent, writing.status, writing.text) == ("task", BRAIN, activity)
    assert not writing.line and not writing.recipe


def test_quotes_around_an_address_and_command_words_survive_the_split() -> None:
    instruction = "write “keep going and open example.com/path”"

    _, writing = _router().parse(f"open notes and {instruction}", "en", final=True)

    assert writing.text == instruction
    assert writing.status == BRAIN


def test_activity_split_keeps_the_full_address_and_ignores_its_internal_commands() -> None:
    address = "example.com/and/draw/a/diagram?q=1&"
    command = f"open {address} and then draw a diagram"

    opening, activity = _router().parse(command, "en", final=True)

    assert opening.line == f'open_url "https://{address}"'
    assert (activity.intent, activity.status, activity.text) == ("task", BRAIN, "draw a diagram")


def test_live_playback_does_not_forward_a_url_to_a_search_engine() -> None:
    executor = FakeExecutor()
    live = LiveCommand(FakeSession(), executor, router=_router(), log=lambda *_: None, decide=lambda *_: None)

    try:
        live.finish("open youtube and play https://example.org/private?ticket=FictionalCode", "en")
    finally:
        live.close()

    assert executor.ran == ['open_url "https://www.youtube.com"']


def test_opening_a_player_by_address_does_not_turn_a_second_address_into_a_query() -> None:
    command = "abrí www.youtube.com/path y reproducí https://example.com/private?ticket=FictionalCode"

    steps = _router().parse(command, "es", final=True)

    assert all(step.status == BRAIN and step.line is None and not step.recipe for step in steps)
