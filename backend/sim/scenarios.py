"""Run a scenario one tick at a time.

Only the simulator knows the target. The detector gets records and nothing else.
"""
import random

from .records import Record, drop_some, received_record, sent_record
from .topology import NODES, neighbours
from .traffic import Traffic

SCENARIOS = ("clean", "stealth", "loud")


class Simulation:
    def __init__(self, scenario: str = "clean", target: str | None = None,
                 seed: int = 0, loss: float = 0.01, start_tick: int = 10):
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown scenario: {scenario}")
        if scenario != "clean" and target not in NODES:
            raise ValueError("attack scenarios need a target node")
        self.scenario = scenario
        self.target = target
        self.loss = loss
        self.start_tick = start_tick
        self.tick = 0
        self.traffic = Traffic(seed)
        # Separate generators, so changing the loss or attack does not change normal traffic.
        self.loss_rng = random.Random(f"loss-{seed}")
        self.attack_rng = random.Random(f"attack-{seed}")

    def step(self) -> list[Record]:
        """Advance one tick and return the records written during it."""
        self.tick += 1
        records = []
        for m in self.traffic.normal(self.tick):
            records += [sent_record(m), received_record(m)]
        if self.tick >= self.start_tick:
            if self.scenario == "stealth":
                records += self._stealth()
            elif self.scenario == "loud":
                records += self._loud()
        return drop_some(records, self.loss, self.loss_rng)

    def _message(self, src: str, dst: str, type_: str):
        return self.traffic.message(self.tick, src, dst, type_, self.attack_rng)

    def _stealth(self) -> list[Record]:
        peers = neighbours(self.target)
        chosen = self.attack_rng.sample(peers, min(3, len(peers)))
        records = []
        for peer in chosen:
            # Real command, hidden from the target's own log: only the peer records it.
            records.append(received_record(self._message(self.target, peer, "command")))
            # Invented order: only the target records it.
            records.append(received_record(self._message(peer, self.target, "command")))
        return records

    def _loud(self) -> list[Record]:
        records = []
        for _ in range(15):
            peer = self.attack_rng.choice(neighbours(self.target))
            type_ = self.attack_rng.choice(["command", "data", "login_fail"])
            m = self._message(self.target, peer, type_)
            records += [sent_record(m), received_record(m)]
        return records
