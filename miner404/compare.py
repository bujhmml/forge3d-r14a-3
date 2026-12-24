from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Verdict:
    gaps: tuple[float, ...]
    notes: tuple[tuple[str, bool, str], ...] = ()

    @property
    def gap(self) -> float:
        return sum(self.gaps) / len(self.gaps) if self.gaps else 0.0


Comparer = Callable[[bytes, Sequence[bytes], Sequence[bytes]], Verdict]
COMPARER: Comparer | None = None
KEEP_FROM = 0.0
