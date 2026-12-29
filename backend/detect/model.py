"""Isolation Forest that learns what normal behaviour looks like."""
import numpy as np
from sklearn.ensemble import IsolationForest

from sim.records import Record
from sim.scenarios import Simulation
from sim.topology import NODES

SPAN = 10  # ticks per behaviour window


def features(records: list[Record], node: str, now: int) -> list[float]:
    """Messages sent, peers contacted, command share, average size, failed logins.

    A message counts as sent by `node` if either end recorded it, so a node
    cannot hide its behaviour just by not logging it.
    """
    sent = {}
    for r in records:
        if now - SPAN < r.tick <= now:
            sender, receiver = (r.owner, r.peer) if r.direction == "sent" else (r.peer, r.owner)
            if sender == node:
                sent[r.msg_id] = (receiver, r.type, r.size)
    if not sent:
        return [0, 0, 0, 0, 0]
    values = list(sent.values())
    n = len(values)
    return [n,
            len({v[0] for v in values}),
            sum(v[1] == "command" for v in values) / n,
            sum(v[2] for v in values) / n,
            sum(v[1] == "login_fail" for v in values)]


class AnomalyModel:
    def __init__(self, seeds=range(9000, 9030), ticks: int = 100):
        rows = []
        for seed in seeds:
            sim, records = Simulation("clean", seed=seed), []
            for _ in range(ticks):
                records += sim.step()
                records = [r for r in records if r.tick > sim.tick - SPAN]
                if sim.tick >= SPAN and sim.tick % SPAN == 0:
                    rows += [features(records, n, sim.tick) for n in NODES]
        self.forest = IsolationForest(n_estimators=100, random_state=0).fit(rows)
        self.clean_scores = np.sort(-self.forest.score_samples(rows))

    def unusualness(self, rows: list[list[float]]) -> list[float]:
        """p: share of clean windows that look less unusual than each row."""
        scores = -self.forest.score_samples(rows)
        return [float(np.searchsorted(self.clean_scores, s) / len(self.clean_scores))
                for s in scores]
