import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    vals = rng.sample(range(-20, 21), rng.randint(2, 6))
    nums = vals[:2] + [v for v in vals[2:] for _ in range(2)]
    rng.shuffle(nums)
    return (nums,)


def big():
    import random
    r = random.Random(260)
    vals = r.sample(range(-2 ** 31, 2 ** 31), 15001)
    nums = vals[:2] + [v for v in vals[2:] for _ in range(2)]
    r.shuffle(nums)
    return [(nums,)]


run(__file__, method="singleNumber", gen=gen, edge=[([-1, 0],), ([0, 1],)], big=big, norm=sorted)
