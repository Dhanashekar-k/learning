import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, m, n, q, lo, hi):
    mat = [[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)]
    out = [("NumMatrix", [mat])]
    for _ in range(q):
        r1, r2 = sorted((rng.randrange(m), rng.randrange(m)))
        c1, c2 = sorted((rng.randrange(n), rng.randrange(n)))
        out.append(("sumRegion", [r1, c1, r2, c2]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 6), -5, 5)


def big():
    import random
    r = random.Random(304)
    return [seq(r, 200, 200, 10 ** 4, -10 ** 4, 10 ** 4)]


run(__file__, cls="NumMatrix", design=True, gen=gen, big=big, limit=3.0)
