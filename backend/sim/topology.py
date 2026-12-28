"""The 8-node grid, as plain data."""

NODES = ["N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8"]

RING = ["N1", "N2", "N3", "N4", "N6", "N7"]

LINKS = (
    [(RING[i], RING[(i + 1) % len(RING)]) for i in range(len(RING))]
    + [("N5", n) for n in RING]
    + [("N6", "N8")]
)

CRITICAL_SERVICES = [("N1", "N4"), ("N2", "N7"), ("N3", "N7"), ("N1", "N8"), ("N4", "N8")]


def neighbours(node: str) -> list[str]:
    found = [b for a, b in LINKS if a == node] + [a for a, b in LINKS if b == node]
    return sorted(found)
