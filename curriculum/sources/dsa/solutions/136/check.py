import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, k, lo, hi):
    vals = rng.sample(range(lo, hi), k + 1)
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(2)]
    rng.shuffle(nums)
    return (nums,)


def gen(rng):
    return make(rng, rng.randint(0, 5), -6, 6)


def big():
    import random
    r = random.Random(136)
    return [make(r, 14999, -3 * 10 ** 4, 3 * 10 ** 4)]


run(__file__, method="singleNumber", gen=gen, edge=[([1],), ([0, 5, 5],), ([-1, -1, -2],)], big=big)
