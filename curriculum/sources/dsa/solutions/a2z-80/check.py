import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (sorted(rng.randint(0, 9) for _ in range(rng.randint(1, 10))), rng.randint(-1, 10))


def big():
    return [(list(range(0, 2 * 10 ** 5, 2)), 99999), (list(range(10 ** 5)), 10 ** 6)]


run(__file__, method="lowerBound", gen=gen, edge=[([3, 5], 1), ([3, 5], 9), ([2, 2], 2)], big=big)
