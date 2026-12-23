import pytest

from runtime import apps, fast
from runtime.actions import parse_line
from runtime.fast import BRAIN, READY, WAIT, Router
from runtime.safety import classify


@pytest.fixture(autouse=True)
def fake_apps(monkeypatch):
    monkeypatch.setattr(apps, "index", lambda: {"notes": "/System/Applications/Notes.app"})
    monkeypatch.setattr(apps, "resolve", lambda name, cutoff=0.72, prefix=True: None)
    monkeypatch.setattr(fast, "default_browser", lambda: "/Applications/Safari.app")


def lines(text, code, **kw):
    return [(s.status, s.line or s.recipe) for s in Router().parse(text, code, **kw)]


@pytest.mark.parametrize("text,code,line", [
    ("scroll down three times", "en", "scroll down x3"),
    ("scroll up 5 times", "en", "scroll up x5"),
    ("scroll down twice", "en", "scroll down x2"),
    ("scroll down twenty five times", "en", "scroll down x25"),
    ("scroll down three times please", "en", "scroll down x3"),
    ("bajá tres veces", "es", "scroll down x3"),
    ("bajá treinta y cinco veces", "es", "scroll down x35"),
    ("bajá veinticinco veces", "es", "scroll down x25"),
    ("scrolleá hacia arriba dos veces", "es", "scroll up x2"),
])
def test_a_scroll_said_with_its_count_is_one_counted_line(text, code, line):
    assert lines(text, code, final=True) == [(READY, line)]
    assert lines(text, code) == [(READY, line)]


@pytest.mark.parametrize("text,code,line", [
    ("press tab 3 times", "en", "key tab x3"),
    ("undo twice", "en", "key cmd+z x2"),
    ("press the down arrow four times", "en", "key down x4"),
    ("deshacé dos veces", "es", "key cmd+z x2"),
    ("rehacé tres veces", "es", "key cmd+shift+z x3"),
])
def test_a_key_said_with_its_count_is_one_counted_line(text, code, line):
    assert lines(text, code, final=True) == [(READY, (line,))]


@pytest.mark.parametrize("text,code,line", [
    ("scroll down once", "en", "scroll down"),
    ("scroll down one time", "en", "scroll down"),
    ("bajá una vez", "es", "scroll down"),
])
def test_a_count_of_one_is_the_plain_line(text, code, line):
    assert lines(text, code, final=True) == [(READY, line)]


def test_a_count_runs_from_one_to_ninety_nine():
    assert lines("scroll down 1 times", "en", final=True) == [(READY, "scroll down")]
    assert lines("scroll down 99 times", "en", final=True) == [(READY, "scroll down x99")]
    assert lines("scroll down ninety nine times", "en", final=True) == [(READY, "scroll down x99")]


@pytest.mark.parametrize("text,code", [
    ("scroll down 0 times", "en"),
    ("scroll down zero times", "en"),
    ("scroll down 100 times", "en"),
    ("scroll down 105 times", "en"),
    ("scroll down a hundred times", "en"),
    ("scroll down several times", "en"),
    ("scroll down banana times", "en"),
    ("bajá cero veces", "es"),
    ("bajá cien veces", "es"),
    ("bajá varias veces", "es"),
    ("undo 100 times", "en"),
])
def test_a_count_the_rules_cannot_run_goes_to_the_planner(text, code):
    assert lines(text, code, final=True) == [(BRAIN, ())]
    assert lines(text, code) == [(WAIT, ())]


@pytest.mark.parametrize("text", ["press enter 3 times", "press escape twice", "delete three times", "press space 3 times",
                                  "open notes twice", "send it twice"])
def test_a_line_that_may_not_be_counted_is_left_to_the_planner(text):
    assert lines(text, "en", final=True) == [(BRAIN, ())]


def test_a_number_still_being_said_waits_for_its_unit():
    assert lines("scroll down three", "en") == [(WAIT, ())]
    assert lines("scroll down twenty", "en") == [(WAIT, ())]
    assert lines("press tab 3", "en") == [(WAIT, ())]


def test_a_counted_clause_among_others_keeps_its_own_count():
    assert lines("scroll down three times and press tab twice", "en", final=True) == [
        (READY, "scroll down x3"), (READY, ("key tab x2",))]


def test_a_command_with_no_count_is_read_as_before():
    assert lines("scroll down", "en") == [(WAIT, ())]
    assert lines("scroll down", "en", quiet_ms=240) == [(READY, "scroll down")]
    assert lines("scroll down", "en", final=True) == [(READY, "scroll down")]
    assert lines("undo", "en", final=True) == [(READY, ("key cmd+z",))]
    assert lines("press enter", "en", final=True) == [(READY, ("key enter",))]


@pytest.mark.parametrize("keys", ["cmd+z", "tab", "delete", "enter", "cmd+q", "escape"])
def test_a_counted_key_is_classified_like_the_same_key_said_once(keys):
    assert classify(parse_line(f"key {keys} x3"), None) == classify(parse_line(f"key {keys}"), None)
