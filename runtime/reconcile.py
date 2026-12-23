from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .counted import remainder
from .fast import Step
from .lang import fold

_BRAIN_LINE = "@brain"


@dataclass(frozen=True)
class FiredClauses:
    lines: Mapping[int, str]
    texts: Mapping[int, str]
    acted: Mapping[int, bool]


@dataclass(frozen=True)
class Reconciliation:
    misfires: tuple[str, ...]
    released_clause: int | None = None
    should_halt: bool = False
    remainder: str = ""


def reconcile(steps: Sequence[Step], fired_clauses: FiredClauses) -> Reconciliation:
    """Compare what was acted on with the final transcript.

    Args:
        steps: Clauses of the final transcript.
        fired_clauses: Lines already fired, the words they answered and whether the brain acted.

    Returns:
        The misfires and whether the latest clause is released or the command halts. A counted line that
        already ran in part is released with only what is left of it.
    """
    final = {step.index: step.outcome or _BRAIN_LINE for step in steps}
    words = {step.index: fold(step.text).split() for step in steps}
    repeats = {step.index for step in steps if step.repeat}
    indices = sorted(fired_clauses.lines)
    if not indices:
        return Reconciliation(())

    latest = indices[-1]
    for index in indices:
        line = fired_clauses.lines[index]
        changed = final.get(index) != line
        changed = changed or (line == _BRAIN_LINE and words.get(index) != fold(fired_clauses.texts[index]).split())
        changed = changed or index in repeats
        if not changed:
            continue

        left = remainder(line, final.get(index)) if index == latest else None
        if left:
            return Reconciliation((), released_clause=index, remainder=left)

        misfire = line if line != _BRAIN_LINE else f"{_BRAIN_LINE} {fired_clauses.texts[index]}"
        can_run_again = line != _BRAIN_LINE or not fired_clauses.acted.get(index, False)
        if can_run_again and index == latest and index in final:
            return Reconciliation((misfire,), released_clause=index)
        return Reconciliation((misfire,), should_halt=True)

    return Reconciliation(())


def settle(steps: Sequence[Step], fired_clauses: FiredClauses) -> Reconciliation:
    """Reconcile, and leave in the released clause only what is left of a count that already ran in part."""
    decision = reconcile(steps, fired_clauses)

    for step in steps:
        if decision.remainder and step.index == decision.released_clause:
            step.line = decision.remainder

    return decision
