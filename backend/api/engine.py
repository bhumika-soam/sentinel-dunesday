"""One running network: simulator plus detector. No web code here."""
from detect.verdict import Detector
from sim.scenarios import Simulation
from sim.topology import LINKS, neighbours


def second_node(target: str) -> str:
    """The victim (framing) or accomplice (collusion). N5 pairs with N2."""
    near = neighbours(target)
    return next((n for n in ("N2", "N5") if n in near), near[0])


class Engine:
    def __init__(self, model, store=None):
        self.model, self.store = model, store
        self.run()

    def run(self, scenario: str = "clean", target: str | None = None, seed: int = 0):
        if scenario == "risky":          # a stealth hijack where isolating is costly
            scenario, target = "stealth", target or "N6"
        other = second_node(target) if scenario in ("framing", "collusion") and target else None
        self.sim = Simulation(scenario, target, seed, other=other)
        self.detector = Detector(self.model)
        self.run_id = self.store.new_run(scenario, target, seed) if self.store else 0

    def tick(self) -> dict:
        records = self.sim.step()
        if self.store:
            self.store.add_records(self.run_id, records)
        return self.detector.step(records)

    def approve(self, action: str, node: str):
        if not self.detector.last:
            raise ValueError("nothing to approve yet")
        links = [frozenset(l) for l in LINKS if node in l]
        if action == "isolate":
            self.detector.contain(node)
            self._cut(links)
        elif action == "block_commands":
            self.detector.contain(node)
            self.sim.blocked.add(node)
        elif action == "cut_links":      # node is still judged on its other links
            self._cut([l for l in links if self._disputed(l)])
        if self.store:
            self.store.add_approval(self.run_id, self.sim.tick, action, node)

    def _disputed(self, link: frozenset) -> bool:
        return any(link == frozenset((node, w))
                   for node, s in self.detector.last["scores"].items() for w in s["witnesses"])

    def _cut(self, links):
        self.sim.cut.update(links)
        self.detector.cut.update(links)
