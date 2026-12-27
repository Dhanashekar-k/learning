import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    nums = [rng.randint(-5, 5) for _ in range(rng.randint(1, 10))]
    lo = rng.randint(-6, 6)
    return (nums, lo, lo + rng.randint(0, 6))


def big():
    import random
    r = random.Random(327)
    return [([r.randint(-2 ** 31, 2 ** 31 - 1) for _ in range(10 ** 5)], -10 ** 9, 10 ** 9)]


run(__file__, method="countRangeSum", gen=gen, edge=[([0], 0, 0), ([-1, 1], 0, 0)], big=big, limit=4.0)
