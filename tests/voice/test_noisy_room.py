from __future__ import annotations

import threading
from collections.abc import Iterator

import numpy as np
import pytest

from runtime.audio import CHUNK, Endpointer
from runtime.listening import listen
from runtime.replay_gap import ReplayGap
from runtime.utterance import WordStall
from tests.support.live_audio import SaidStream
from tests.voice.test_listening_interrupt import FakeLive

ROOM_NOISE = 0.03
SPEECH = 0.2
CHUNKS_TO_LEARN_THE_ROOM = 80
STALL_CHUNKS = 15


def chunks(level: float, count: int) -> list[np.ndarray]:
    return [np.full(CHUNK, level, dtype=np.float32)] * count


def events(endpointer: Endpointer, audio: list[np.ndarray]) -> list[str]:
    return [event for chunk in audio if (event := endpointer.feed(chunk)) is not None]


class NoticingLive(FakeLive):
    def __init__(self) -> None:
        super().__init__()
        self.notices: list[tuple[str, dict]] = []

    def notify(self, kind: str, **fields) -> None:
        self.notices.append((kind, fields))

    def errors(self) -> list[dict]:
        return [fields for kind, fields in self.notices if kind == "error"]


class SameWords:
    """A backend whose every sentence is the same words, decoded again on each chunk."""

    def __init__(self, text: str) -> None:
        self.text = text

    def stream(self) -> SaidStream:
        return SaidStream(self.text)


class Always:
    mode, open, cancelled, current_press = "always", True, False, None

    def text(self, text: str, lang: str) -> str:
        return text


class Hold(Always):
    mode = "hold"


def test_a_steady_noise_above_the_first_threshold_ends_the_utterance_it_opened() -> None:
    endpointer = Endpointer()

    heard = events(endpointer, chunks(ROOM_NOISE, CHUNKS_TO_LEARN_THE_ROOM))

    assert heard == ["start", "end"]
    assert not endpointer.in_speech


def test_a_sentence_over_a_learned_noise_starts_and_ends_on_its_own() -> None:
    endpointer = Endpointer()
    events(endpointer, chunks(ROOM_NOISE, CHUNKS_TO_LEARN_THE_ROOM))

    heard = events(endpointer, chunks(SPEECH, 5) + chunks(ROOM_NOISE, 5))

    assert heard == ["start", "end"]


def test_a_sentence_closed_by_the_caller_teaches_the_noise_left_after_it() -> None:
    endpointer = Endpointer()
    events(endpointer, chunks(SPEECH, 5) + chunks(ROOM_NOISE, STALL_CHUNKS))

    endpointer.close()

    assert events(endpointer, chunks(ROOM_NOISE, 20)) == []
    assert events(endpointer, chunks(SPEECH, 5)) == ["start"]


def test_a_key_held_while_talking_never_raises_the_noise() -> None:
    endpointer = Endpointer(learns_in_speech=False)

    events(endpointer, chunks(SPEECH, CHUNKS_TO_LEARN_THE_ROOM))

    assert endpointer.noise == endpointer.floor


def test_a_gap_in_a_noisy_room_closes_when_the_noise_is_known() -> None:
    room = Endpointer()
    events(room, chunks(ROOM_NOISE, CHUNKS_TO_LEARN_THE_ROOM))
    gap = ReplayGap(is_hold=False, endpointer=room)

    closed = [gap.is_safe_boundary(chunk, None) for chunk in chunks(ROOM_NOISE, room.silence_chunks)]

    assert closed == [False] * (room.silence_chunks - 1) + [True]


def test_always_listening_sends_a_sentence_whose_words_stopped_though_the_room_is_loud() -> None:
    live = NoticingLive()

    reports = list(listen(chunks(ROOM_NOISE, 25), SameWords("abrí notas"), live, "es", activation=Always()))

    assert live.finished[0] == "abrí notas"
    assert reports[0].error == ""


def test_a_held_key_is_the_only_end_of_its_sentence() -> None:
    live = NoticingLive()

    list(listen(chunks(ROOM_NOISE, 25), SameWords("abrí notas"), live, "es", activation=Hold()))

    assert len(live.finished) == 1
    assert live.errors() != []


@pytest.mark.parametrize("said", [["abrí", "abrí notas"], ["Abrí notas", "abrí notas."]])
def test_words_stall_only_after_the_whole_pause_without_a_new_word(said: list[str]) -> None:
    stall = WordStall(STALL_CHUNKS)

    early = [stall.has_stalled(text) for text in said + [said[-1]] * (STALL_CHUNKS - 2)]

    assert not any(early)
    assert any(stall.has_stalled(said[-1]) for _ in range(2))


def test_a_new_word_starts_the_pause_again() -> None:
    stall = WordStall(STALL_CHUNKS)
    for _ in range(STALL_CHUNKS):
        stall.has_stalled("abrí")

    assert not stall.has_stalled("abrí notas")


def test_no_words_never_count_as_a_stall() -> None:
    stall = WordStall(STALL_CHUNKS)

    assert not any(stall.has_stalled("") for _ in range(3 * STALL_CHUNKS))


def test_turning_listening_off_drops_the_open_sentence_without_an_error_or_a_command() -> None:
    live, turned_off = NoticingLive(), threading.Event()

    def until_turned_off() -> Iterator[np.ndarray]:
        yield from chunks(SPEECH, 6)
        turned_off.set()

    list(listen(until_turned_off(), SameWords("abrí notas"), live, "es", activation=Always(),
                should_stop=turned_off.is_set))

    assert live.errors() == []
    assert live.finished == []
    assert live.cancelled == 1
