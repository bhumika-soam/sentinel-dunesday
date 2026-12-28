"""Messages and the two records each one leaves behind."""
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    msg_id: str
    tick: int
    src: str
    dst: str
    type: str  # status, data, command, login_ok, login_fail
    size: int


@dataclass(frozen=True)
class Record:
    owner: str      # node that wrote this record
    peer: str       # node at the other end
    direction: str  # "sent" or "received"
    msg_id: str
    tick: int
    type: str
    size: int


def sent_record(m: Message) -> Record:
    return Record(m.src, m.dst, "sent", m.msg_id, m.tick, m.type, m.size)


def received_record(m: Message) -> Record:
    return Record(m.dst, m.src, "received", m.msg_id, m.tick, m.type, m.size)


def drop_some(records: list[Record], loss: float, rng: random.Random) -> list[Record]:
    """Lose each record independently with probability `loss`."""
    return [r for r in records if rng.random() >= loss]
