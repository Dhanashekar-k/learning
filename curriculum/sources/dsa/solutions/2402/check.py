import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def meetings_for(rng, m, hi, span):
    starts = rng.sample(range(hi), m)
    return [[s, s + rng.randint(1, span)] for s in starts]


def gen(rng):
    return (rng.randint(1, 4), meetings_for(rng, rng.randint(1, 9), 20, 8))


def big():
    import random
    r = random.Random(2402)
    return [(100, meetings_for(r, 10 ** 5, 5 * 10 ** 5, 5 * 10 ** 5)), (3, meetings_for(r, 10 ** 5, 5 * 10 ** 5, 1000))]


run(__file__, method="mostBooked", gen=gen, edge=[(1, [[0, 1]]), (2, [[0, 1], [1, 2]]), (2, [[0, 5], [1, 2], [2, 3]])], big=big)
