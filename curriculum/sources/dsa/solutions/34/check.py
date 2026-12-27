import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(0, 10)
    return (sorted(rng.randint(-3, 3) for _ in range(n)), rng.randint(-4, 4))


EDGE = [([], 0), ([1], 1), ([1], 0), ([2, 2, 2, 2], 2), ([1, 3], 3), ([10 ** 9], 10 ** 9), ([-10 ** 9, -10 ** 9], -10 ** 9)]


def big():
    n = 10 ** 5
    return [([8] * n, 8), (list(range(n)), n // 2), ([1] * (n // 2) + [2] * (n // 2), 2)]


run(__file__, method="searchRange", gen=gen, edge=EDGE, big=big)
