import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, cmax):
    out = [("RangeModule", [])]
    for _ in range(calls):
        a = rng.randint(1, cmax - 1)
        b = rng.randint(a + 1, cmax)
        out.append((rng.choice(["addRange", "addRange", "removeRange", "queryRange"]), [a, b]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), 20)


def big():
    import random
    return [seq(random.Random(715), 10 ** 4, 10 ** 9)]


run(__file__, cls="RangeModule", design=True, gen=gen, big=big)
