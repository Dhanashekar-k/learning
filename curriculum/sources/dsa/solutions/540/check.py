import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, pairs, hi):
    vals = sorted(rng.sample(range(0, hi + 1), pairs + 1))
    single = rng.choice(vals)
    out = []
    for v in vals:
        out += [v] if v == single else [v, v]
    return out


def gen(rng):
    return (make(rng, rng.randint(0, 6), 20),)


EDGE = [([1],), ([1, 1, 2],), ([0, 1, 1],), ([1, 1, 2, 2, 3],), ([5, 6, 6],), ([100000],)]


def big():
    import random
    r = random.Random(401)
    return [(make(r, 49999, 10 ** 5),), (make(r, 49999, 10 ** 5),), ([0] + [v for i in range(1, 50000) for v in (i, i)],)]


run(__file__, method="singleNonDuplicate", gen=gen, edge=EDGE, big=big)
