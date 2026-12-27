import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    nums = [rng.choice([0, 0, 1, 2, 3, 5]) for _ in range(rng.randint(1, 12))]
    return (nums, rng.randint(-sum(nums) - 2, sum(nums) + 2))


def big():
    import random
    r = random.Random(494)
    nums = [50] * 20
    return [(nums, 0), ([r.randint(0, 50) for _ in range(20)], 7), ([0] * 19 + [1000], -1000)]


run(__file__, method="findTargetSumWays", gen=gen, edge=[([0], 0), ([1], -1), ([1, 0], 1), ([100], -200)], big=big)
