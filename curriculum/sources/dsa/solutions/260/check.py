import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, k, lo, hi):
    vals = rng.sample(range(lo, hi), k + 2)
    nums = vals[:2] + [v for v in vals[2:] for _ in range(2)]
    rng.shuffle(nums)
    return (nums,)


def gen(rng):
    return make(rng, rng.randint(0, 5), -8, 8)


def big():
    import random
    r = random.Random(260)
    return [make(r, 14999, -2 ** 31, 2 ** 31)]


run(__file__, method="singleNumber", gen=gen, edge=[([0, 1],), ([-1, 0],), ([2, 2, -2147483648, 2147483647],)], big=big, norm=sorted)
