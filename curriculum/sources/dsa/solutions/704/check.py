import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    nums = sorted(rng.sample(range(-15, 16), n))
    return (nums, rng.randint(-16, 16))


EDGE = [([5], 5), ([5], -5), ([5], 6), ([1, 3], 1), ([1, 3], 3), ([1, 3], 2), ([-10 ** 4, 10 ** 4], 10 ** 4)]


def big():
    nums = list(range(-10 ** 4, 10 ** 4, 2))
    return [(nums, nums[0]), (nums, nums[-1]), (nums, 1), (nums, 10 ** 5)]


run(__file__, method="search", gen=gen, edge=EDGE, big=big)
