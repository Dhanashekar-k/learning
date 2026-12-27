import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, hi, span):
    out = [("CountIntervals", [])]
    for _ in range(calls):
        if rng.random() < 0.6:
            l = rng.randint(1, hi)
            out.append(("add", [l, min(10 ** 9, l + rng.randint(0, span))]))
        else:
            out.append(("count", []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 12), 20, 6)


def big():
    import random
    r = random.Random(2276)
    return [seq(r, 10 ** 5, 10 ** 9, 10 ** 4), seq(r, 10 ** 5, 10 ** 6, 10)]


run(__file__, cls="CountIntervals", design=True, gen=gen, big=big, limit=3.0)
