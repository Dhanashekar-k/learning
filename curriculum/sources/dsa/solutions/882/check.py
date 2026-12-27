import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 5)
    pairs = {}
    for _ in range(rng.randint(0, 6)):
        if n > 1:
            a, b = sorted(rng.sample(range(n), 2))
            pairs.setdefault((a, b), rng.randint(0, 4))
    return ([[a, b, c] for (a, b), c in pairs.items()], rng.randint(0, 10), n)


def big():
    import random
    r = random.Random(882)
    n = 3000
    pairs = {}
    while len(pairs) < 10 ** 4:
        a, b = sorted(r.sample(range(n), 2))
        pairs.setdefault((a, b), r.randint(0, 10 ** 4))
    return [([[a, b, c] for (a, b), c in pairs.items()], 10 ** 9, n), ([[a, b, c] for (a, b), c in pairs.items()], 50000, n)]


run(__file__, method="reachableNodes", gen=gen, edge=[([], 0, 1)], big=big)
