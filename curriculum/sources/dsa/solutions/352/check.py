import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, vmax, get_p):
    out = [("SummaryRanges", [])]
    for _ in range(calls):
        out.append(("getIntervals", []) if rng.random() < get_p else ("addNum", [rng.randint(0, vmax)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), 15, 0.3)


def big():
    import random
    return [seq(random.Random(352), 3 * 10 ** 4, 10 ** 4, 0.003)]


run(__file__, cls="SummaryRanges", design=True, gen=gen, big=big)
