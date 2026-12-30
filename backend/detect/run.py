"""Try a scenario from the terminal:  python -m detect.run stealth N5"""
import argparse

from sim.scenarios import SCENARIOS, Simulation

from .model import AnomalyModel
from .verdict import Detector


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", choices=SCENARIOS)
    ap.add_argument("target", nargs="?")
    ap.add_argument("other", nargs="?")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    sim = Simulation(args.scenario, args.target, args.seed, other=args.other)
    detector = Detector(AnomalyModel())
    for _ in range(45):
        snap = detector.step(sim.step())
    for n in snap["nodes"]:
        print(f"{n['id']}  {n['status']:12} risk {n['risk']:3}  witnesses {', '.join(n['witnesses'])}")
    for e in snap["evidence"][:6]:
        print(f"  {e['type']:7} {e['claim']}  |  {e['counter']}")


if __name__ == "__main__":
    main()
