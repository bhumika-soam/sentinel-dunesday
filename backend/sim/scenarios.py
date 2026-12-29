"""Run a scenario one tick at a time.

Only the simulator knows the target. The detector gets records and nothing else.
"""
import random

from .records import Record, drop_some, received_record, sent_record
from .topology import NODES, neighbours
from .traffic import Traffic

SCENARIOS = ("clean", "stealth", "loud", "framing", "collusion")


class Simulation:
    def __init__(self, scenario: str = "clean", target: str | None = None,
                 seed: int = 0, loss: float = 0.01, start_tick: int = 10,
                 other: str | None = None):
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown scenario: {scenario}")
        if scenario != "clean" and target not in NODES:
            raise ValueError("attack scenarios need a target node")
        if scenario in ("framing", "collusion") and (
                other not in NODES or other not in neighbours(target)):
            raise ValueError(f"{scenario} needs `other`, a neighbour of the target")
        self.scenario = scenario
        self.other = other  # framing: the victim. collusion: the second liar.
        self.target = target
        self.loss = loss
        self.start_tick = start_tick
        self.tick = 0
        self.blocked: set[str] = set()      # nodes whose commands are ignored
        self.cut: set[frozenset] = set()    # links that were removed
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
                records += self._stealth(self.target)
            elif self.scenario == "loud":
                records += self._loud()
            elif self.scenario == "framing":
                records += self._framing()
            elif self.scenario == "collusion":
                # Neither liar lies about the other, so their records agree.
                records += self._stealth(self.target, partner=self.other)
                records += self._stealth(self.other, partner=self.target)
        records = [r for r in records if self._delivered(r)]
        return drop_some(records, self.loss, self.loss_rng)

    def _delivered(self, r: Record) -> bool:
        if frozenset((r.owner, r.peer)) in self.cut:
            return False
        sender = r.owner if r.direction == "sent" else r.peer
        return not (r.type == "command" and sender in self.blocked)

    def _message(self, src: str, dst: str, type_: str):
        return self.traffic.message(self.tick, src, dst, type_, self.attack_rng)

    def _stealth(self, liar: str, partner: str | None = None) -> list[Record]:
        peers = [p for p in neighbours(liar)
                 if p != partner and frozenset((liar, p)) not in self.cut]
        chosen = self.attack_rng.sample(peers, min(3, len(peers)))
        records = []
        for peer in chosen:
            # Real command, hidden from the liar's own log: only the peer records it.
            records.append(received_record(self._message(liar, peer, "command")))
            # Invented order: only the liar records it.
            records.append(received_record(self._message(peer, liar, "command")))
        return records

    def _framing(self) -> list[Record]:
        # The target invents orders "from" one healthy neighbour.
        return [received_record(self._message(self.other, self.target, "command"))]

    def _loud(self) -> list[Record]:
        records = []
        for _ in range(15):
            peer = self.attack_rng.choice(neighbours(self.target))
            type_ = self.attack_rng.choice(["command", "data", "login_fail"])
            m = self._message(self.target, peer, type_)
            records += [sent_record(m), received_record(m)]
        return records
