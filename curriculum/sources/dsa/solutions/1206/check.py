import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, vmax):
    out = [("Skiplist", [])]
    for _ in range(calls):
        out.append((rng.choice(["add", "add", "search", "erase"]), [rng.randint(0, vmax)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 16), 9)


def big():
    import random
    return [seq(random.Random(1206), 5 * 10 ** 4, 2 * 10 ** 4)]


run(__file__, cls="Skiplist", design=True, gen=gen, big=big, limit=3.0)
