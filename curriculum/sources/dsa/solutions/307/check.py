import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, n, calls, lo, hi):
    out = [("NumArray", [[rng.randint(lo, hi) for _ in range(n)]])]
    for _ in range(calls):
        if rng.random() < 0.5:
            out.append(("update", [rng.randrange(n), rng.randint(lo, hi)]))
        else:
            a, b = sorted((rng.randrange(n), rng.randrange(n)))
            out.append(("sumRange", [a, b]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 8), rng.randint(1, 12), -5, 5)


def big():
    import random
    r = random.Random(307)
    return [seq(r, 3 * 10 ** 4, 3 * 10 ** 4, -100, 100)]


run(__file__, cls="NumArray", design=True, gen=gen, big=big)
