from __future__ import annotations

import pytest

from runtime import hush
from runtime.fast import BRAIN, WAIT, Router, Step

APPS = {"notes": "/Example/Notes.app", "safari": "/Example/Safari.app"}
PAGE = "https://www.example.org/reader"


def _steps(text: str, site: str | None = None, **heard: object) -> list[Step]:
    router = Router(apps_index=lambda: APPS, apps_resolve=lambda *_, **__: None, is_folder=lambda _: True)

    return router.parse(text, "it", **{"final": True, "site": site, **heard})


def _lines(text: str, site: str | None = None) -> list[tuple[str, ...]]:
    return [step.recipe or ((step.line,) if step.line else ()) for step in _steps(text, site)]


@pytest.mark.parametrize(("text", "lines"), [
    ("nuova scheda", ("tab new",)),
    ("apri una nuova scheda", ("tab new",)),
    ("aprire nuova scheda", ("tab new",)),
    ("apri un'altra scheda", ("tab new",)),
    ("chiudi questa scheda", ("tab close",)),
    ("chiudi la scheda", ("tab close",)),
    ("puoi chiudere la scheda corrente per favore", ("tab close",)),
    ("scheda successiva", ("tab next",)),
    ("vai alla scheda successiva", ("tab next",)),
    ("passa alla prossima scheda", ("tab next",)),
    ("torna alla scheda precedente", ("tab previous",)),
    ("scheda a sinistra", ("tab previous",)),
    ("indietro", ("back",)),
    ("torna indietro", ("back",)),
    ("vai indietro", ("back",)),
    ("tornare indietro per favore", ("back",)),
    ("torna alla pagina precedente", ("back",)),
    ("avanti", ("forward",)),
    ("copia", ("copy",)),
    ("copiare", ("copy",)),
    ("copia il testo selezionato", ("copy",)),
    ("copia tutto", ("select all", "copy")),
    ("incolla", ("paste",)),
    ("incollare", ("paste",)),
    ("incolla dagli appunti", ("paste",)),
    ("incolla quello che ho copiato", ("paste",)),
    ("taglia la selezione", ("key cmd+x",)),
    ("seleziona tutto", ("select all",)),
    ("annulla l'ultima azione", ("key cmd+z",)),
    ("annulla l'ultima modifica", ("key cmd+z",)),
    ("annulla quello che ho appena fatto", ("key cmd+z",)),
    ("rifai l'ultima azione", ("key cmd+shift+z",)),
])
def test_an_everyday_command_is_known_with_the_courtesy_around_it(text: str, lines: tuple[str, ...]) -> None:
    assert _lines(text) == [lines]


@pytest.mark.parametrize("text", [
    "scheda", "apri la scheda", "chiudi la scheda di YouTube", "chiudi tutte le schede", "copia il secondo paragrafo",
    "taglia", "rifai", "ripeti", "vai alla scheda di Safari", "incolla nel campo in basso",
])
def test_a_command_with_anything_more_or_less_is_left_to_a_model(text: str) -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps(text))


def test_a_command_of_the_page_is_known_only_with_a_page_in_front() -> None:
    assert _lines("riapri l'ultima scheda chiusa", PAGE) == [("key cmd+shift+t",)]
    assert _lines("ripristina la scheda chiusa", PAGE) == [("key cmd+shift+t",)]
    assert _lines("riapri l'ultima scheda chiusa") == [()]
    assert _lines("ricarica la pagina", PAGE) == [("key cmd+r",)]
    assert _lines("aggiorna la pagina", PAGE) == [("key cmd+r",)]
    assert _lines("ricarica la pagina") == [()]


def test_words_that_scroll_or_stop_are_not_taken_for_a_command() -> None:
    assert _lines("pagina giù") == [("scroll down",)] and _lines("pagina in alto") == [("scroll up",)]
    assert hush.is_stop_phrase("annulla") and _lines("annulla") == [()]
    assert _lines("ripeti") == [()] and _lines("vai avanti") == [()]


def test_a_command_named_after_a_typing_verb_is_typed_and_not_run() -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps("scrivi incolla") + _steps("digita copia"))


def test_only_what_costs_nothing_to_take_back_runs_before_the_end() -> None:
    def is_early(text: str) -> bool:
        return _steps(text, final=False, quiet_ms=240)[0].is_early

    assert is_early("nuova scheda") and is_early("scheda successiva") and is_early("seleziona tutto")
    assert not is_early("chiudi la scheda") and not is_early("incolla") and not is_early("indietro")


def test_words_that_could_become_another_command_wait_for_a_longer_pause() -> None:
    assert [step.status for step in _steps("torna", final=False, quiet_ms=160)] == [WAIT]
    assert _lines("torna alla scheda precedente") == [("tab previous",)]
