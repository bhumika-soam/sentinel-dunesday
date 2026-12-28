"""Seeded normal traffic between neighbours."""
import itertools
import random

from .records import Message
from .topology import LINKS

TYPES = ["status", "data", "command", "login_ok", "login_fail"]
WEIGHTS = [45, 35, 14, 5, 1]


class Traffic:
    def __init__(self, seed: int, per_tick: int = 12):
        self.rng = random.Random(f"traffic-{seed}")
        self.per_tick = per_tick
        self._ids = itertools.count(1)

    def new_id(self) -> str:
        return f"m-{next(self._ids):06d}"

    def message(self, tick: int, src: str, dst: str, type_: str,
                rng: random.Random | None = None) -> Message:
        size = (rng or self.rng).randint(64, 512)
        return Message(self.new_id(), tick, src, dst, type_, size)

    def normal(self, tick: int) -> list[Message]:
        out = []
        for _ in range(self.per_tick):
            a, b = self.rng.choice(LINKS)
            if self.rng.random() < 0.5:
                a, b = b, a
            type_ = self.rng.choices(TYPES, WEIGHTS)[0]
            out.append(self.message(tick, a, b, type_))
        return out
