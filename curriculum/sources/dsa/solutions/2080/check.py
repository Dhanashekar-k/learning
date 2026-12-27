import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, n, calls, vmax):
    arr = [rng.randint(1, vmax) for _ in range(n)]
    out = [("RangeFreqQuery", [arr])]
    for _ in range(calls):
        a, b = sorted((rng.randrange(n), rng.randrange(n)))
        out.append(("query", [a, b, rng.randint(1, vmax + 1)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 8), rng.randint(1, 8), 4)


def big():
    import random
    r = random.Random(2080)
    return [seq(r, 10 ** 5, 10 ** 5, 10 ** 4), seq(r, 10 ** 5, 10 ** 5, 2)]


run(__file__, cls="RangeFreqQuery", design=True, gen=gen, big=big)
