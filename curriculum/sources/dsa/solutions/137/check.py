import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, k, lo, hi):
    vals = rng.sample(range(lo, hi), k + 1)
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(3)]
    rng.shuffle(nums)
    return (nums,)


def gen(rng):
    return make(rng, rng.randint(0, 4), -8, 8)


def big():
    import random
    r = random.Random(137)
    return [make(r, 9999, -2 ** 31, 2 ** 31)]


run(__file__, method="singleNumber", gen=gen, edge=[([5],), ([-1, -1, -1, -2147483648],), ([2147483647, 0, 0, 0],)], big=big)
