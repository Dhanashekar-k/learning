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
    n = rng.randint(1, 9)
    return (n, edges_for(rng, n, rng.randint(0, n)))


EDGE = [(1, []), (3, []), (4, [[2, 3]]), (5, [[0, 1], [1, 2], [2, 3], [3, 4]])]


def big():
    import random
    r = random.Random(323)
    return [(2000, edges_for(r, 2000, 5000)), (2000, [[i, i + 1] for i in range(1999)]), (2000, [])]


run(__file__, method="countComponents", gen=gen, edge=EDGE, big=big)
