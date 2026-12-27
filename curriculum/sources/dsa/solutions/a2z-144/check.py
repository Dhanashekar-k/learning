import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    vals = rng.sample(range(-20, 21), rng.randint(1, 5))
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(3)]
    rng.shuffle(nums)
    return (nums,)


def big():
    import random
    r = random.Random(137)
    vals = r.sample(range(-2 ** 31, 2 ** 31), 10 ** 4)
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(3)]
    r.shuffle(nums)
    return [(nums,)]


run(__file__, method="singleNumber", gen=gen, edge=[([5],), ([-2, -2, -2, -7],)], big=big)
