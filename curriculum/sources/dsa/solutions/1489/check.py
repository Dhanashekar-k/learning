import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def connected(rng, n, extra, wmax):
    s = {}
    for v in range(1, n):
        s[(rng.randrange(v), v)] = rng.randint(1, wmax)
    for _ in range(extra):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s[(min(a, b), max(a, b))] = rng.randint(1, wmax)
    return [[a, b, w] for (a, b), w in s.items()]


def gen(rng):
    n = rng.randint(2, 5)
    return (n, connected(rng, n, rng.randint(0, 4), 3))


def norm(r):
    return [sorted(r[0]), sorted(r[1])]


def big():
    import random
    r = random.Random(1489)
    return [(100, connected(r, 100, 150, 1000)), (100, connected(r, 100, 150, 3))]


run(__file__, method="findCriticalAndPseudoCriticalEdges", gen=gen, edge=[(2, [[0, 1, 5]]), (3, [[0, 1, 1], [1, 2, 1], [0, 2, 1]])],
    big=big, norm=norm)
