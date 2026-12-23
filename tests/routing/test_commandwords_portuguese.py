from __future__ import annotations

import pytest

from runtime import hush
from runtime.fast import BRAIN, WAIT, Router, Step

APPS = {"notes": "/Example/Notes.app", "safari": "/Example/Safari.app"}
PAGE = "https://www.example.org/reader"


def _steps(text: str, site: str | None = None, **heard: object) -> list[Step]:
    router = Router(apps_index=lambda: APPS, apps_resolve=lambda *_, **__: None, is_folder=lambda _: True)

    return router.parse(text, "pt", **{"final": True, "site": site, **heard})


def _lines(text: str, site: str | None = None) -> list[tuple[str, ...]]:
    return [step.recipe or ((step.line,) if step.line else ()) for step in _steps(text, site)]


@pytest.mark.parametrize(("text", "lines"), [
    ("nova aba", ("tab new",)),
    ("abrir nova aba", ("tab new",)),
    ("abra uma nova aba", ("tab new",)),
    ("abre um novo separador", ("tab new",)),
    ("fechar aba", ("tab close",)),
    ("feche esta aba", ("tab close",)),
    ("fecha o separador", ("tab close",)),
    ("por favor, fechar a aba atual", ("tab close",)),
    ("próxima aba", ("tab next",)),
    ("vai para a próxima aba", ("tab next",)),
    ("separador seguinte", ("tab next",)),
    ("aba anterior", ("tab previous",)),
    ("volta para a aba anterior", ("tab previous",)),
    ("voltar", ("back",)),
    ("volta", ("back",)),
    ("voltar atrás", ("back",)),
    ("ir para trás", ("back",)),
    ("voltar uma página", ("back",)),
    ("voltar para a página anterior por favor", ("back",)),
    ("avançar uma página", ("forward",)),
    ("ir para frente", ("forward",)),
    ("copiar", ("copy",)),
    ("copia", ("copy",)),
    ("copie isso", ("copy",)),
    ("copiar o texto selecionado", ("copy",)),
    ("copiar tudo", ("select all", "copy")),
    ("colar", ("paste",)),
    ("cola", ("paste",)),
    ("cole aqui", ("paste",)),
    ("colar da área de transferência", ("paste",)),
    ("recortar a seleção", ("key cmd+x",)),
    ("selecionar tudo", ("select all",)),
    ("seleciona tudo", ("select all",)),
    ("desfazer", ("key cmd+z",)),
    ("desfaz", ("key cmd+z",)),
    ("desfaça isso", ("key cmd+z",)),
    ("desfazer a última ação", ("key cmd+z",)),
    ("refaz a última alteração", ("key cmd+shift+z",)),
])
def test_an_everyday_command_is_known_with_the_courtesy_around_it(text: str, lines: tuple[str, ...]) -> None:
    assert _lines(text) == [lines]


@pytest.mark.parametrize("text", [
    "aba", "abre a aba", "fecha a aba do YouTube", "fecha todas as abas", "copia o segundo parágrafo", "recortar",
    "avançar", "refazer", "refaz isso", "cola no campo de baixo",
])
def test_a_command_with_anything_more_or_less_is_left_to_a_model(text: str) -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps(text))


def test_a_command_of_the_page_is_known_only_with_a_page_in_front() -> None:
    assert _lines("reabrir a última aba fechada", PAGE) == [("key cmd+shift+t",)]
    assert _lines("reabre o último separador fechado", PAGE) == [("key cmd+shift+t",)]
    assert _lines("reabrir a última aba fechada") == [()]
    assert _lines("recarrega a página", PAGE) == [("key cmd+r",)]
    assert _lines("atualizar a página", PAGE) == [("key cmd+r",)]
    assert _lines("recarrega a página") == [()]


def test_words_that_scroll_or_stop_are_not_taken_for_a_command() -> None:
    assert _lines("descer") == [("scroll down",)] and _lines("voltar ao topo") == [("scroll top",)]
    assert hush.is_stop_phrase("cancelar") and _lines("cancelar") == [()]


def test_a_command_named_after_a_typing_verb_is_typed_and_not_run() -> None:
    assert all(step.status == BRAIN and not step.recipe for step in _steps("escreve colar") + _steps("digita copiar"))


def test_only_what_costs_nothing_to_take_back_runs_before_the_end() -> None:
    def is_early(text: str) -> bool:
        return _steps(text, final=False, quiet_ms=240)[0].is_early

    assert is_early("nova aba") and is_early("próxima aba") and is_early("selecionar tudo")
    assert not is_early("fechar aba") and not is_early("colar") and not is_early("voltar")


def test_words_that_could_become_another_command_wait_for_a_longer_pause() -> None:
    assert [step.status for step in _steps("voltar", final=False, quiet_ms=160)] == [WAIT]
    assert _lines("volta para a aba anterior") == [("tab previous",)]
