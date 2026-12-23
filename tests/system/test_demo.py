import pytest

from runtime.lang import available
from tools.checks import demo


def test_english_open_notes_prints_a_simulated_action_line(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "en", "open Notes"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        'open_app "Notes"',
    ]


def test_spanish_open_notas_prints_the_fixture_app_action(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "es", "abrí Notas"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        'open_app "Notes"',
    ]


def test_browser_alias_uses_the_injected_fixture_browser(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "en", "open the browser"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        'open_app "Safari"',
    ]


def test_folder_alias_uses_a_fixture_path(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "en", "open the downloads folder"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        'open_path "/fixture/folders/downloads"',
    ]


def test_unresolved_clause_prints_the_planner_fallback(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "en", "close the window"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        "planner fallback: close the window",
    ]


def test_recipe_prints_each_validated_action_line(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "en", "write a note that says hello"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        'open_app "Notes"',
        "key cmd+n",
        'type "hello"',
    ]


def test_recipe_with_an_internal_directive_falls_back_without_printing_it(
    capsys: pytest.CaptureFixture,
) -> None:
    exit_code = demo.main(["--lang", "en", "that was wrong"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        "planner fallback: that was wrong",
    ]


def test_fixture_router_rejects_an_unknown_language() -> None:
    with pytest.raises(ValueError, match="unsupported language"):
        demo.build_router("xx")


def test_cli_rejects_an_empty_command() -> None:
    with pytest.raises(SystemExit) as error:
        demo.main(["--lang", "en", "   "])

    assert error.value.code == 2


def test_french_uses_the_base_fixture_application_names(capsys: pytest.CaptureFixture) -> None:
    exit_code = demo.main(["--lang", "fr", "ouvre Notes"])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == [
        demo.SIMULATED_LABEL,
        'open_app "Notes"',
    ]


@pytest.mark.parametrize("language", available())
def test_every_installed_language_builds_a_fixture_router(language: str) -> None:
    assert demo.build_router(language) is not None


def test_cli_rejects_a_language_without_a_pack() -> None:
    with pytest.raises(SystemExit) as error:
        demo.main(["--lang", "xx", "open Notes"])

    assert error.value.code == 2
