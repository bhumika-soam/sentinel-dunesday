import json
from pathlib import Path

import jsonschema
import pytest

from detect.clashes import find_clashes
from detect.model import AnomalyModel
from detect.verdict import Detector
from sim.records import Record
from sim.scenarios import Simulation

SCHEMA = json.loads((Path(__file__).parents[2] / "contracts/snapshot.schema.json").read_text())


@pytest.fixture(scope="module")
def model():
    return AnomalyModel()


def play(model, *args, ticks=45, **kwargs):
    sim, detector = Simulation(*args, **kwargs), Detector(model)
    snaps = [detector.step(sim.step()) for _ in range(ticks)]
    jsonschema.validate(snaps[-1], SCHEMA)
    return snaps


def with_status(snap, status):
    return {n["id"] for n in snap["nodes"] if n["status"] == status}


def test_clash_types():
    got = Record("N5", "N2", "received", "m1", 5, "command", 100)
    ghost = find_clashes([got], now=10)[0]
    assert ghost.type_for("N5") == "GHOST"
    assert ghost.type_for("N2") == "HIDDEN"
    sent = Record("N2", "N5", "sent", "m1", 5, "data", 100)
    assert find_clashes([got, sent], now=10)[0].type_for("N5") == "ALTERED"
    assert find_clashes([sent], now=10) == []   # lost on the way: ignored
    assert find_clashes([got], now=6) == []     # too recent to judge


def test_clean_never_red(model):
    for seed in range(5):
        for snap in play(model, "clean", seed=seed, ticks=100):
            assert not with_status(snap, "compromised")


@pytest.mark.parametrize("target", ["N1", "N2", "N3", "N4", "N5", "N6", "N7"])
def test_stealth_finds_only_the_target(model, target):
    snap = play(model, "stealth", target, seed=2)[-1]
    assert with_status(snap, "compromised") == {target}
    assert snap["evidence"]


def test_leaf_cannot_be_convicted(model):
    snap = play(model, "stealth", "N8", seed=2)[-1]
    assert not with_status(snap, "compromised")


def test_loud_is_unusual_not_compromised(model):
    snap = play(model, "loud", "N3", seed=2)[-1]
    assert "N3" in with_status(snap, "unusual")
    assert not with_status(snap, "compromised")


def test_framing_accuses_nobody(model):
    snaps = play(model, "framing", "N5", seed=2, other="N2")
    assert all(not with_status(s, "compromised") for s in snaps)
    assert {"N2", "N5"} <= with_status(snaps[-1], "disputed")


def test_collusion_finds_both(model):
    snap = play(model, "collusion", "N5", seed=2, other="N2")[-1]
    assert with_status(snap, "compromised") == {"N2", "N5"}
