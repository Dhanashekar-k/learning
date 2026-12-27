import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-4, 4) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(2104)
    return [([r.randint(-10 ** 9, 10 ** 9) for _ in range(1000)],), ([3] * 1000,)]


run(__file__, method="subArrayRanges", gen=gen, edge=[([5],), ([2, 2, 2],), ([1, 3, 3],)], big=big)
