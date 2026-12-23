from __future__ import annotations

from collections import deque

# Speech dips between its words well within this, so only the noise of a room is there all along.
WINDOW_IN_CHUNKS = 63  # 5 s


class SteadyNoise:
    def __init__(self) -> None:
        self._recent: deque[float] = deque(maxlen=WINDOW_IN_CHUNKS)

    def level_after(self, loudness: float) -> float:
        """The loudness that never went away in the last seconds, 0 until that long was heard."""
        self._recent.append(loudness)

        return self.level_of_last(WINDOW_IN_CHUNKS)

    def level_of_last(self, count: int) -> float:
        """The loudness that never went away in the last chunks, 0 when fewer were heard."""
        if len(self._recent) < count:
            return 0.0

        return min(list(self._recent)[-count:])
