import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def edges_for(rng, n, m):
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s.add((min(a, b), max(a, b)))
    return [list(e) for e in s]


def gen(rng):
    n = rng.randint(1, 8)
    return (n, edges_for(rng, n, rng.randint(0, n + 3)))


EDGE = [(1, []), (2, []), (2, [[0, 1]]), (3, [[0, 1], [1, 2]]), (4, [[0, 1], [0, 2], [1, 2]])]


def big():
    import random
    r = random.Random(1319)
    return [(100000, edges_for(r, 100000, 100000)), (100000, [[i, i + 1] for i in range(99999)]),
            (100000, edges_for(r, 1000, 100000))]


run(__file__, method="makeConnected", gen=gen, edge=EDGE, big=big)
