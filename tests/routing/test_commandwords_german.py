from __future__ import annotations

import pytest

from runtime import hush
from runtime.fast import BRAIN, WAIT, Router, Step

APPS = {"notes": "/Example/Notes.app", "safari": "/Example/Safari.app"}
PAGE = "https://www.example.org/reader"


def _steps(text: str, site: str | None = None, **heard: object) -> list[Step]:
    router = Router(apps_index=lambda: APPS, apps_resolve=lambda *_, **__: None, is_folder=lambda _: True)

    return router.parse(text, "de", **{"final": True, "site": site, **heard})


def _lines(text: str, site: str | None = None) -> list[tuple[str, ...]]:
    return [step.recipe or ((step.line,) if step.line else ()) for step in _steps(text, site)]


@pytest.mark.parametrize(("text", "lines"), [
    ("neuer Tab", ("tab new",)),
    ("öffne einen neuen Tab", ("tab new",)),
    ("neuen Tab öffnen", ("tab new",)),
    ("mach einen neuen Tab auf", ("tab new",)),
    ("schließe diesen Tab", ("tab close",)),
    ("Tab schließen", ("tab close",)),
    ("kannst du bitte den aktuellen Tab schließen", ("tab close",)),
    ("mach den Tab zu", ("tab close",)),
    ("nächster Tab", ("tab next",)),
    ("gehe zum nächsten Tab", ("tab next",)),
    ("zum nächsten Tab wechseln", ("tab next",)),
    ("zurück zum vorherigen Tab", ("tab previous",)),
    ("wechsle zum vorherigen Tab", ("tab previous",)),
    ("zurück", ("back",)),
    ("geh zurück", ("back",)),
    ("gehe eine Seite zurück", ("back",)),
    ("zurück bitte", ("back",)),
    ("vorwärts", ("forward",)),
    ("gehe eine Seite vor", ("forward",)),
    ("kopieren", ("copy",)),
    ("kopiere das", ("copy",)),
    ("kopiere den markierten Text", ("copy",)),
    ("Auswahl kopieren", ("copy",)),
    ("kopiere alles", ("select all", "copy")),
    ("einfügen", ("paste",)),
    ("füge ein", ("paste",)),
    ("füge den Inhalt der Zwischenablage ein", ("paste",)),
    ("ausschneiden", ("key cmd+x",)),
    ("schneide es aus", ("key cmd+x",)),
    ("alles auswählen", ("select all",)),
    ("wähle alles aus", ("select all",)),
    ("rückgängig", ("key cmd+z",)),
    ("mach das rückgängig", ("key cmd+z",)),
    ("letzte Aktion rückgängig machen", ("key cmd+z",)),
    ("stelle die letzte Änderung wieder her", ("key cmd+shift+z",)),
])
def test_an_everyday_command_is_known_with_the_courtesy_around_it(text: str, lines: tuple[str, ...]) -> None:
    assert _lines(text) == [lines]


@pytest.mark.parametrize("text", [
    "schließe den Tab von YouTube", "schließe alle Tabs", "kopiere den zweiten Absatz", "geh vor", "wiederherstellen",
    "füge den Text in das untere Feld ein", "wechsle zum Tab von Safari",
])
def test_a_command_with_anything_more_or_less_is_left_to_a_model(text: str) -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps(text))


def test_a_command_of_the_page_is_known_only_with_a_page_in_front() -> None:
    assert _lines("öffne den zuletzt geschlossenen Tab wieder", PAGE) == [("key cmd+shift+t",)]
    assert _lines("geschlossenen Tab wiederherstellen", PAGE) == [("key cmd+shift+t",)]
    assert _lines("geschlossenen Tab wiederherstellen") == [()]
    assert _lines("lade die Seite neu", PAGE) == [("key cmd+r",)]
    assert _lines("Seite aktualisieren", PAGE) == [("key cmd+r",)]
    assert _lines("lade die Seite neu") == [()]


def test_words_that_scroll_or_stop_are_not_taken_for_a_command() -> None:
    assert _lines("seite runter") == [("scroll down",)] and _lines("ganz nach oben") == [("scroll top",)]
    assert hush.is_stop_phrase("abbrechen") and _lines("abbrechen") == [()]
    assert _lines("wiederhole das") == [()]


def test_a_command_named_after_a_typing_verb_is_typed_and_not_run() -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps("schreibe kopieren") + _steps("tippe einfügen"))


def test_only_what_costs_nothing_to_take_back_runs_before_the_end() -> None:
    def is_early(text: str) -> bool:
        return _steps(text, final=False, quiet_ms=240)[0].is_early

    assert is_early("neuer Tab") and is_early("nächster Tab") and is_early("alles auswählen")
    assert not is_early("Tab schließen") and not is_early("einfügen") and not is_early("zurück")


def test_words_that_could_become_another_command_wait_for_a_longer_pause() -> None:
    assert [step.status for step in _steps("zurück", final=False, quiet_ms=160)] == [WAIT]
    assert _lines("zurück zum vorherigen Tab") == [("tab previous",)]
