"""Compare the two records of every message."""
from collections import defaultdict
from dataclasses import dataclass

from sim.records import Record

WINDOW = 30  # ticks of history to look at
WAIT = 3     # ticks to wait before judging a message
MIN_CLASHES = 3
MIN_SHARE = 0.10  # of the messages between the two nodes


@dataclass(frozen=True)
class Clash:
    record: Record                 # the received record that is in question
    other: Record | None = None    # the sender's record, if it exists

    @property
    def pair(self) -> frozenset:
        return frozenset((self.record.owner, self.record.peer))

    def type_for(self, node: str) -> str:
        """Name the clash from the point of view of the node being judged."""
        if self.other is not None:
            return "ALTERED"
        return "GHOST" if self.record.owner == node else "HIDDEN"


def find_clashes(records: list[Record], now: int) -> list[Clash]:
    by_msg = defaultdict(dict)
    for r in records:
        if now - WINDOW < r.tick <= now - WAIT:
            by_msg[r.msg_id][r.direction] = r
    clashes = []
    for sides in by_msg.values():
        got, sent = sides.get("received"), sides.get("sent")
        if got is None:
            continue  # sent but never received: weak noise, not used
        if sent is None:
            clashes.append(Clash(got))
        elif (got.type, got.size) != (sent.type, sent.size):
            clashes.append(Clash(got, sent))
    return clashes


def disputed_pairs(clashes: list[Clash], records: list[Record],
                   now: int) -> dict[frozenset, list[Clash]]:
    """Pairs whose clashes are too many to be explained by lost records.

    A count alone is not enough: a busy link loses more records.
    """
    messages = defaultdict(set)
    for r in records:
        if now - WINDOW < r.tick <= now - WAIT:
            messages[frozenset((r.owner, r.peer))].add(r.msg_id)
    grouped = defaultdict(list)
    for c in clashes:
        grouped[c.pair].append(c)
    return {pair: cs for pair, cs in grouped.items()
            if len(cs) >= MIN_CLASHES and len(cs) / len(messages[pair]) >= MIN_SHARE}
