import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    V = rng.randint(1, 7)
    pairs = set()
    for _ in range(rng.randint(0, 9)):
        if V > 1:
            a, b = sorted(rng.sample(range(V), 2))
            pairs.add((a, b))
    return (V, [list(p) for p in pairs])


def big():
    import random
    r = random.Random(496)
    V = 10 ** 5
    path = [[i, i + 1] for i in range(V - 1)]
    pairs = {(i, r.randrange(i)) for i in range(1, V)}
    return [(V, path), (V, [list(p) for p in pairs])]


run(__file__, method="articulationPoints", gen=gen, edge=[(1, []), (2, [[0, 1]])], big=big, limit=3.0)
