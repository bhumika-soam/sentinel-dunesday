"""Measure Sentinel against the model alone:  python eval/run.py"""
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from detect.model import AnomalyModel, features  # noqa: E402
from detect.verdict import YELLOW_P, Detector  # noqa: E402
from sim.scenarios import Simulation  # noqa: E402
from sim.topology import NODES, neighbours  # noqa: E402

RUNS_PER_SCENARIO = 60
TICKS, START = 45, 10
SCENARIOS = ["clean", "stealth", "loud", "framing", "collusion"]


def one_run(model, scenario, seed):
    pick = random.Random(f"eval-{scenario}-{seed}")
    target = pick.choice(NODES)
    other = pick.choice(neighbours(target))
    sim = Simulation(scenario, None if scenario == "clean" else target, seed,
                     start_tick=START, other=other if scenario in ("framing", "collusion") else None)
    detector, records = Detector(model), []
    # Nodes that should be flagged. In clean and framing runs nobody should be:
    # the framer does lie, but one dispute is not enough to act on.
    attackers = {"stealth": {target}, "loud": {target}, "collusion": {target, other}}.get(scenario, set())
    liars = attackers | ({target} if scenario == "framing" else set())
    first = {"sentinel": {}, "model": {}}
    ever = {"sentinel": set(), "model": set()}
    for tick in range(1, TICKS + 1):
        new = sim.step()
        records = [r for r in records if r.tick > tick - 10] + new
        snap = detector.step(new)
        wanted = {"compromised", "unusual"} if scenario == "loud" else {"compromised"}
        flags = {
            "sentinel": {n["id"] for n in snap["nodes"] if n["status"] in wanted},
            "model": {n for n, p in zip(NODES, model.unusualness(
                [features(records, n, tick) for n in NODES])) if p > YELLOW_P},
        }
        for who, found in flags.items():
            ever[who] |= found - liars
            if tick >= START:
                for node in found & attackers:
                    first[who].setdefault(node, tick - START + 1)
    result = {}
    for who, found in flags.items():
        result[who] = {"attackers": len(attackers), "caught": len(found & attackers),
                       "wrong_end": len(found - liars), "wrong_ever": bool(ever[who]),
                       "ticks": list(first[who].values())}
    return result


def main():
    model = AnomalyModel()
    lines = ["# Results", "",
             f"{RUNS_PER_SCENARIO} runs per scenario, random targets (including N8), seeds 1000 and up "
             f"(not used for tuning), judged at tick {TICKS}.", "",
             "| Scenario | Method | Attackers caught | Honest nodes flagged at end | "
             "Runs with any honest node ever flagged | Median ticks to first flag |",
             "| --- | --- | --- | --- | --- | --- |"]
    for scenario in SCENARIOS:
        results = [one_run(model, scenario, 1000 + i) for i in range(RUNS_PER_SCENARIO)]
        for who, label in (("sentinel", "Sentinel"), ("model", "Model alone")):
            r = [x[who] for x in results]
            total, caught = sum(x["attackers"] for x in r), sum(x["caught"] for x in r)
            ticks = [t for x in r for t in x["ticks"]]
            share = f"{caught}/{total} ({100 * caught / total:.0f}%)" if total else "n/a"
            lines.append(f"| {scenario} | {label} | {share} | {sum(x['wrong_end'] for x in r)} | "
                         f"{sum(x['wrong_ever'] for x in r)}/{len(r)} | "
                         f"{statistics.median(ticks) if ticks else 'n/a'} |")
    text = "\n".join(lines) + "\n"
    Path(__file__).with_name("results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
