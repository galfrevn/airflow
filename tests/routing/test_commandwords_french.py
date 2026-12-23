from __future__ import annotations

import pytest

from runtime import hush
from runtime.fast import BRAIN, WAIT, Router, Step

APPS = {"notes": "/Example/Notes.app", "safari": "/Example/Safari.app"}
PAGE = "https://www.example.org/reader"


def _steps(text: str, site: str | None = None, **heard: object) -> list[Step]:
    router = Router(apps_index=lambda: APPS, apps_resolve=lambda *_, **__: None, is_folder=lambda _: True)

    return router.parse(text, "fr", **{"final": True, "site": site, **heard})


def _lines(text: str, site: str | None = None) -> list[tuple[str, ...]]:
    return [step.recipe or ((step.line,) if step.line else ()) for step in _steps(text, site)]


@pytest.mark.parametrize(("text", "lines"), [
    ("ferme cet onglet", ("tab close",)),
    ("fermer l'onglet", ("tab close",)),
    ("peux-tu fermer l'onglet actuel s'il te plaît", ("tab close",)),
    ("nouvel onglet", ("tab new",)),
    ("ouvre un nouvel onglet", ("tab new",)),
    ("ouvrir un onglet", ("tab new",)),
    ("onglet suivant", ("tab next",)),
    ("va à l'onglet suivant", ("tab next",)),
    ("passe à l'onglet précédent", ("tab previous",)),
    ("reviens à l'onglet précédent", ("tab previous",)),
    ("retour en arrière", ("back",)),
    ("reviens en arrière", ("back",)),
    ("retourner en arrière s'il te plaît", ("back",)),
    ("va en avant", ("forward",)),
    ("avance d'une page", ("forward",)),
    ("copie", ("copy",)),
    ("copier", ("copy",)),
    ("copie la sélection", ("copy",)),
    ("copie tout", ("select all", "copy")),
    ("colle", ("paste",)),
    ("coller", ("paste",)),
    ("colle ce que j'ai copié", ("paste",)),
    ("coupe la sélection", ("key cmd+x",)),
    ("sélectionne tout", ("select all",)),
    ("tout sélectionner", ("select all",)),
    ("annule la dernière action", ("key cmd+z",)),
    ("défais ça", ("key cmd+z",)),
    ("défaire", ("key cmd+z",)),
    ("rétablis", ("key cmd+shift+z",)),
    ("rétablir la dernière action", ("key cmd+shift+z",)),
])
def test_an_everyday_command_is_known_with_the_courtesy_around_it(text: str, lines: tuple[str, ...]) -> None:
    assert _lines(text) == [lines]


@pytest.mark.parametrize("text", [
    "ferme l'onglet YouTube", "ferme tous les onglets", "copie le deuxième paragraphe", "colle dans le champ du bas",
    "coupe", "reviens", "va à l'onglet de Safari", "annule la commande que j'ai lancée", "rétablis le mot de passe",
    "rétablis le son", "coupe le son", "reviens un peu en arrière",
])
def test_a_command_with_anything_more_or_less_is_left_to_a_model(text: str) -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps(text))


def test_a_command_of_the_page_is_known_only_with_a_page_in_front() -> None:
    assert _lines("rouvre le dernier onglet fermé", PAGE) == [("key cmd+shift+t",)]
    assert _lines("rouvre l'onglet que j'ai fermé", PAGE) == [("key cmd+shift+t",)]
    assert _lines("rouvre le dernier onglet fermé") == [()]
    assert _lines("recharge la page", PAGE) == [("key cmd+r",)]
    assert _lines("actualise la page", PAGE) == [("key cmd+r",)]
    assert _lines("recharge la page") == [()]


def test_words_that_scroll_or_stop_are_not_taken_for_a_command() -> None:
    assert _lines("page suivante") == [("scroll down",)] and _lines("page précédente") == [("scroll up",)]
    assert hush.is_stop_phrase("annule") and hush.is_stop_phrase("annule tout")
    assert _lines("annule") == [()] and _lines("refais ça") == [()]


def test_a_command_named_after_a_typing_verb_is_typed_and_not_run() -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps("écris colle") + _steps("tape copie"))


def test_only_what_costs_nothing_to_take_back_runs_before_the_end() -> None:
    def is_early(text: str) -> bool:
        return _steps(text, final=False, quiet_ms=240)[0].is_early

    assert is_early("nouvel onglet") and is_early("onglet suivant") and is_early("sélectionne tout")
    assert not is_early("ferme l'onglet") and not is_early("colle") and not is_early("retour en arrière")


def test_words_that_could_become_another_command_wait_for_a_longer_pause() -> None:
    assert [step.status for step in _steps("reviens", final=False)] == [WAIT]
    assert [step.status for step in _steps("copie", final=False, quiet_ms=160)] == [WAIT]
    assert _lines("reviens à l'onglet précédent") == [("tab previous",)]
