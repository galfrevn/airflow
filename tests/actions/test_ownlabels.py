from __future__ import annotations

import pytest

from runtime import surface
from runtime.actions import parse_line
from runtime.cursor import Cursor
from runtime.describe import description
from runtime.lang import available, load
from tests.actions.test_cursor import RecordingOverlay

FRAME = [0.0, 0.0, 1440.0, 900.0]
OWN_LABELS = (surface.window_label(FRAME), surface.surface_label(FRAME))


@pytest.mark.parametrize("label", OWN_LABELS)
def test_the_size_a_planner_reads_is_never_drawn_beside_the_cursor(label: str) -> None:
    overlay = RecordingOverlay()
    cursor = Cursor(object(), overlay, lambda: None, lambda: False)

    cursor.show_point(100, 100, label)

    assert [shown for _, shown in overlay.rings] == [""]


@pytest.mark.parametrize("label", OWN_LABELS)
def test_a_press_on_a_picture_is_told_as_a_press_on_the_screen(label: str) -> None:
    assert description(parse_line("press #280 830 388"), "es", label) == "Apretando «la pantalla»"
    assert description(parse_line("press #280 830 388"), "en", label) == "Pressing “the screen”"


@pytest.mark.parametrize("code", available())
def test_every_language_names_the_screen(code: str) -> None:
    assert load(code).fast["action_descriptions"]["screen"]


def test_a_control_that_mentions_a_size_keeps_its_own_name() -> None:
    assert not surface.is_own_label("Banner 300 wide 250 high")
    assert description(parse_line("press #1"), "en", "Banner 300 wide") == "Pressing “Banner 300 wide”"
