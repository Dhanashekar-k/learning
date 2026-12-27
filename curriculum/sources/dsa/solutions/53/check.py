import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-10, 10) for _ in range(rng.randint(1, 15))],)


def big():
    import random
    r = random.Random(53)
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(10 ** 5)],), ([-r.randint(1, 10 ** 4) for _ in range(10 ** 5)],)]


run(__file__, method="maxSubArray", gen=gen, edge=[([1],), ([-3, -1, -2],), ([-1, 0, -2],), ([0],)], big=big)
