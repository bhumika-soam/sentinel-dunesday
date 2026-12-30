"""Combine witnesses and behaviour into one snapshot."""
from sim.records import Record
from sim.topology import LINKS, NODES

from .clashes import WINDOW, disputed_pairs, find_clashes
from .model import AnomalyModel, features

RED_RISK = 55
YELLOW_P = 0.98
EVIDENCE_PER_PEER = 2
YELLOW_TICKS = 5  # unusual for this many ticks in a row before turning yellow


def risk_score(witnesses: int, p: float) -> tuple[float, float]:
    evidence = min(1.0, witnesses / 3)
    anomaly = max(0.0, 2 * p - 1)
    return 100 * (0.75 * evidence + 0.25 * anomaly), anomaly


class Detector:
    def __init__(self, model: AnomalyModel):
        self.model = model
        self.records: list[Record] = []
        self.tick = 0
        self.streak = {n: 0 for n in NODES}
        self.contained: dict[str, dict] = {}   # node -> verdict frozen at approval
        self.cut: set[frozenset] = set()
        self.last: dict = {}                   # latest scores, per node

    def contain(self, node: str) -> None:
        """Stop judging a node the operator has dealt with, keeping its verdict."""
        evidence = [e for e in self.last.get("evidence", []) if e["node"] == node]
        self.contained[node] = {**self.last["scores"][node], "evidence": evidence}

    def _judged(self) -> list[Record]:
        """Records that still count: not on cut links or involving contained nodes."""
        return [r for r in self.records
                if r.owner not in self.contained and r.peer not in self.contained
                and frozenset((r.owner, r.peer)) not in self.cut]

    def step(self, records: list[Record]) -> dict:
        """Take one tick of records and return a snapshot."""
        self.tick += 1
        self.records += records
        self.records = [r for r in self.records if r.tick > self.tick - WINDOW]
        judged = self._judged()
        pairs = disputed_pairs(find_clashes(judged, self.tick), judged, self.tick)

        confirmed: dict[str, dict] = {}
        while True:
            scores = self._score(pairs, confirmed)
            suspects = [n for n, s in scores.items() if n not in confirmed
                        and len(s["witnesses"]) >= 2 and s["risk"] >= RED_RISK]
            if not suspects:
                break
            # Most witnesses first; once confirmed, its testimony stops counting.
            worst = max(suspects, key=lambda n: (len(scores[n]["witnesses"]), scores[n]["risk"]))
            confirmed[worst] = scores[worst]
        scores.update(confirmed)
        scores.update(self.contained)
        for n in NODES:
            self.streak[n] = self.streak[n] + 1 if scores[n]["p"] > YELLOW_P else 0
        return self._snapshot(scores, confirmed, pairs)

    def _score(self, pairs, confirmed) -> dict:
        # Ignore what confirmed nodes wrote when judging everyone else.
        trusted = [r for r in self._judged() if r.owner not in confirmed]
        ps = self.model.unusualness([features(trusted, n, self.tick) for n in NODES])
        scores = {}
        for node, p in zip(NODES, ps):
            witnesses = sorted(w for pair in pairs if node in pair
                               for w in pair - {node} if w not in confirmed)
            risk, anomaly = risk_score(len(witnesses), p)
            scores[node] = {"witnesses": witnesses, "risk": risk, "anomaly": anomaly, "p": p}
        return scores

    def _status(self, node, s, confirmed) -> str:
        if node in self.contained:
            return "contained"
        if node in confirmed:
            return "compromised"
        if len(s["witnesses"]) == 1:
            return "disputed"
        if not s["witnesses"] and self.streak[node] >= YELLOW_TICKS:
            return "unusual"
        return "healthy"

    def _snapshot(self, scores, confirmed, pairs) -> dict:
        nodes = [{"id": n, "status": self._status(n, s, confirmed),
                  "risk": round(s["risk"]), "witnesses": s["witnesses"],
                  "anomaly": round(s["anomaly"], 2)} for n, s in scores.items()]
        links = [{"a": a, "b": b,
                  "state": "cut" if frozenset((a, b)) in self.cut
                  else "disputed" if frozenset((a, b)) in pairs else "ok"}
                 for a, b in LINKS]
        evidence = {}
        for node in [*confirmed, *(n["id"] for n in nodes if n["status"] == "disputed")]:
            for peer in scores[node]["witnesses"]:
                for c in pairs[frozenset((node, peer))][-EVIDENCE_PER_PEER:]:
                    evidence.setdefault(c.record.msg_id, _evidence(c, node, peer))
        for s in self.contained.values():
            evidence.update({e["id"]: e for e in s["evidence"]})
        out = list(evidence.values())
        self.last = {"scores": scores, "evidence": out}
        return {"tick": self.tick, "nodes": nodes, "links": links, "evidence": out}


def _evidence(clash, node: str, peer: str) -> dict:
    r, kind = clash.record, clash.type_for(node)
    if kind == "GHOST":
        claim, counter = f"{node}: got {r.type} from {peer}", f"{peer}: never sent it"
    elif kind == "HIDDEN":
        claim, counter = f"{node}: no record of sending it", f"{peer}: got {r.type} from {node}"
    else:
        mine = r if r.owner == node else clash.other
        theirs = clash.other if r.owner == node else r
        claim = f"{node}: {mine.type}, size {mine.size}"
        counter = f"{peer}: {theirs.type}, size {theirs.size}"
    return {"id": f"E-{r.msg_id}", "node": node, "peer": peer, "type": kind,
            "msg_id": r.msg_id, "tick": r.tick, "claim": claim, "counter": counter}
