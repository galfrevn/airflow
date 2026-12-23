from __future__ import annotations

import pytest

from runtime.actions import ParseError, parse_line


@pytest.mark.parametrize("line", ["wait", 'wait "Samir declines the request"', r'wait "it says \"ready\""'])
def test_a_wait_may_say_what_it_waits_for(line: str) -> None:
    action = parse_line(line)

    assert action is not None and action.verb == "wait" and action.line() == line


@pytest.mark.parametrize("line", ["wait #3", "wait until it ends", 'done "all"'])
def test_no_other_word_follows_a_wait(line: str) -> None:
    with pytest.raises(ParseError):
        parse_line(line)


@pytest.mark.parametrize("line", ['wait "2s"', 'wait "2 s"', 'wait "2"', "wait 2s"])
def test_a_quoted_timed_wait_is_the_same_as_a_bare_one(line: str) -> None:
    action = parse_line(line)

    assert action is not None and action.seconds == 2.0 and action.awaited == ""
    assert action.text == "2" and parse_line(action.line()).text == "2"


@pytest.mark.parametrize("line", ['wait "s"', 'wait " "', 'wait "."'])
def test_a_quoted_wait_without_digits_is_a_declared_wait(line: str) -> None:
    action = parse_line(line)

    assert action is not None and action.seconds is None
    assert action.awaited == action.text
    assert parse_line(action.line()).text == action.text
