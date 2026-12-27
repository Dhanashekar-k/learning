import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    nums = [rng.randint(1, 30) for _ in range(rng.randint(1, 6))]
    return (nums, rng.randint(len(nums), len(nums) + 40))


def big():
    import random
    r = random.Random(1283)
    nums = [r.randint(1, 10 ** 6) for _ in range(5 * 10 ** 4)]
    return [(nums, 5 * 10 ** 4), (nums, 10 ** 6)]


run(__file__, method="smallestDivisor", gen=gen, edge=[([19], 5), ([2, 3], 10)], big=big, limit=3.0)
