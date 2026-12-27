import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls):
    out = [("SmallestInfiniteSet", [])]
    for _ in range(calls):
        out.append(("popSmallest", []) if rng.random() < 0.6 else ("addBack", [rng.randint(1, 8)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14))


def big():
    import random
    return [seq(random.Random(2336), 1000)]


run(__file__, cls="SmallestInfiniteSet", design=True, gen=gen, big=big)
