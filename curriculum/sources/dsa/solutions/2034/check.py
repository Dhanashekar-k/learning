import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, tmax, pmax):
    out = [("StockPrice", []), ("update", [rng.randint(1, tmax), rng.randint(1, pmax)])]
    for _ in range(calls):
        if rng.random() < 0.5:
            out.append(("update", [rng.randint(1, tmax), rng.randint(1, pmax)]))
        else:
            out.append((rng.choice(["current", "maximum", "minimum"]), []))
    return out


def gen(rng):
    return seq(rng, rng.randint(0, 14), 5, 6)


def big():
    import random
    r = random.Random(2034)
    return [seq(r, 10 ** 5, 10 ** 9, 10 ** 9), seq(r, 10 ** 5, 100, 10 ** 9)]


run(__file__, cls="StockPrice", design=True, gen=gen, big=big)
