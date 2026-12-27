import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return (sorted(rng.sample(range(-15, 16), n)), rng.randint(-16, 16))


EDGE = [([1], 0), ([1], 1), ([1], 2), ([1, 3, 5, 6], 7), ([1, 3, 5, 6], 0), ([-10 ** 4, 10 ** 4], 0)]


def big():
    nums = list(range(-10 ** 4, 10 ** 4, 2))
    return [(nums, -10 ** 4 - 1), (nums, 10 ** 4 + 1), (nums, 1)]


run(__file__, method="searchInsert", gen=gen, edge=EDGE, big=big)
