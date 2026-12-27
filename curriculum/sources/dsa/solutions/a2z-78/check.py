import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def close(args, out, ref):
    return abs(out - ref) <= 1e-6


def gen(rng):
    st = sorted(rng.sample(range(0, 60), rng.randint(2, 6)))
    return (st, rng.randint(1, 8))


def big():
    import random
    r = random.Random(774)
    return [(sorted(r.sample(range(10 ** 8), 2000)), 10 ** 6)]


run(__file__, method="minmaxGasDist", gen=gen, edge=[([0, 10], 1), ([0, 9], 2)], big=big, validate=close)
