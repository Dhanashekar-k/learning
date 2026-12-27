import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 10))]
    return (nums, rng.randint(1, len(nums)))


def big():
    import random
    r = random.Random(578)
    nums = [r.randint(-10 ** 9, 10 ** 9) for _ in range(10 ** 5)]
    return [(nums, 50000), ([5] * 10 ** 5, 7)]


run(__file__, method="kthLargestElement", gen=gen, edge=[([7], 1), ([1, 2, 3], 3)], big=big, limit=3.0)
