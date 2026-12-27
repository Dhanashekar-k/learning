import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    m = args[0]
    assert sol.setZeroes(m) is None
    return m


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[0 if rng.random() < 0.15 else rng.randint(-3, 3) or 1 for _ in range(n)] for _ in range(m)],)


EDGE = [([[1]],), ([[0]],), ([[1, 0]],), ([[1], [0]],), ([[0, 1], [1, 1]],), ([[1, 1], [1, 0]],), ([[2 ** 31 - 1, -2 ** 31], [0, 5]],)]


def big():
    import random
    r = random.Random(179)
    g = [[r.randint(1, 9) for _ in range(200)] for _ in range(200)]
    for _ in range(50):
        g[r.randrange(200)][r.randrange(200)] = 0
    return [(g,), ([[0] * 200 for _ in range(200)],), ([[1] * 200 for _ in range(200)],)]


run(__file__, method="setZeroes", gen=gen, edge=EDGE, big=big, call=call)
