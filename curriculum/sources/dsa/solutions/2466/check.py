import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    low = rng.randint(1, 10)
    high = rng.randint(low, 14)
    return (low, high, rng.randint(1, low), rng.randint(1, low))


run(__file__, method="countGoodStrings", gen=gen, edge=[(1, 1, 1, 1), (5, 5, 2, 2), (4, 4, 2, 2)],
    big=lambda: [(1, 10 ** 5, 1, 1), (10 ** 5, 10 ** 5, 7, 13)])
