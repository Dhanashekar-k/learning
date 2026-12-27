import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, n, calls):
    out = [("DisjointSet", [n])]
    for _ in range(calls):
        op = rng.choice(["union", "union", "connected", "size"])
        out.append((op, [rng.randrange(n)] if op == "size" else [rng.randrange(n), rng.randrange(n)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 7), rng.randint(1, 14))


def big():
    import random
    r = random.Random(516)
    n = 10 ** 5
    s = [("DisjointSet", [n])] + [("union", [i, i + 1]) for i in range(n - 1)]
    s += seq(r, n, 10 ** 5)[1:]
    return [s]


run(__file__, cls="DisjointSet", design=True, gen=gen, big=big, limit=3.0)
