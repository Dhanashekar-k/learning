import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.sample(range(1, 8), rng.randint(1, 4)), rng.randint(1, 12))


def big():
    import random
    r = random.Random(377)
    # values chosen so the count stays small; the work is target·len(nums) either way
    return [(r.sample(range(300, 1001), 200), 1000), ([7, 11, 13], 1000)]


run(__file__, method="combinationSum4", gen=gen, edge=[([9], 3), ([1], 1), ([2, 1], 3)], big=big)
