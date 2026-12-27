import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(map(tuple, out))


def dag(rng, n, p):
    return [sorted(v for v in range(u + 1, n) if rng.random() < p) for u in range(n)]


def gen(rng):
    return (dag(rng, rng.randint(2, 7), rng.random()),)


EDGE = [([[1], []],), ([[], []],), ([[1, 2], [2], []],), ([[v for v in range(u + 1, 7)] for u in range(7)],)]


def big():
    import random
    r = random.Random(797)
    return [([[v for v in range(u + 1, 15)] for u in range(15)],), (dag(r, 15, 0.5),)]


run(__file__, method="allPathsSourceTarget", gen=gen, edge=EDGE, big=big, norm=norm)
