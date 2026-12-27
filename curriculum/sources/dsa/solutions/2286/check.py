import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, n, m, calls, kmax):
    out = [("BookMyShow", [n, m])]
    for _ in range(calls):
        out.append((rng.choice(["gather", "scatter"]), [rng.randint(1, kmax), rng.randrange(n)]))
    return out


def gen(rng):
    n, m = rng.randint(1, 5), rng.randint(1, 6)
    return seq(rng, n, m, rng.randint(1, 12), m + 2)


def big():
    import random
    r = random.Random(2286)
    return [seq(r, 5 * 10 ** 4, 10 ** 9, 5 * 10 ** 4, 10 ** 9)]


run(__file__, cls="BookMyShow", design=True, gen=gen, big=big, limit=3.0)
