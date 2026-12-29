from collections import defaultdict

from sim.scenarios import Simulation
from sim.topology import LINKS, neighbours


def run(sim, ticks=40):
    return [r for _ in range(ticks) for r in sim.step()]


def by_message(records):
    grouped = defaultdict(list)
    for r in records:
        grouped[r.msg_id].append(r)
    return grouped


def test_topology():
    assert len(LINKS) == 13
    assert neighbours("N8") == ["N6"]
    assert len(neighbours("N5")) == 6


def test_clean_messages_have_two_matching_records():
    for pair in by_message(run(Simulation("clean", seed=1, loss=0))).values():
        assert sorted(r.direction for r in pair) == ["received", "sent"]
        a, b = pair
        assert (a.owner, a.peer) == (b.peer, b.owner)
        assert (a.tick, a.type, a.size) == (b.tick, b.type, b.size)


def test_same_seed_same_run():
    assert run(Simulation("stealth", "N5", seed=7)) == run(Simulation("stealth", "N5", seed=7))


def test_stealth_leaves_one_sided_records_involving_target():
    lone = [g[0] for g in by_message(run(Simulation("stealth", "N5", seed=2, loss=0))).values()
            if len(g) == 1]
    assert lone
    assert all("N5" in (r.owner, r.peer) for r in lone)
    assert any(r.owner == "N5" for r in lone)   # ghost orders
    assert any(r.peer == "N5" for r in lone)    # hidden commands


def test_loud_keeps_honest_logs():
    loud = run(Simulation("loud", "N3", seed=3, loss=0))
    assert all(len(g) == 2 for g in by_message(loud).values())
    assert len(loud) > len(run(Simulation("clean", seed=3, loss=0)))


def test_loss_is_about_one_percent():
    full = len(run(Simulation("clean", seed=4, loss=0), 500))
    lossy = len(run(Simulation("clean", seed=4), 500))
    assert 0.005 < 1 - lossy / full < 0.015
