import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = [rng.randint(-5, 5) for _ in range(rng.randint(1, 12))]
    lo = rng.randint(-8, 8)
    return (a, lo, lo + rng.randint(0, 6))


def big():
    import random
    r = random.Random(2563)
    n = 10 ** 5
    a = [r.randint(-10 ** 9, 10 ** 9) for _ in range(n)]
    return [(a, -10 ** 8, 10 ** 8), ([0] * n, 0, 0)]


run(__file__, method="countFairPairs", gen=gen, edge=[([1], 0, 5), ([0, 0], 0, 0), ([-1, 0, 1], -1, 1)], big=big)
