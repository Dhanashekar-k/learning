import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(-3, 3) for _ in range(n)],)


EDGE = [([9],), ([0],), ([0, 0, 0],), ([2, 1, -1],), ([-1, -1, 0, 1, 1, 0],), ([1, 2, 3],), ([-1000, 1000, 0],)]


def big():
    import random
    r = random.Random(113)
    n = 10 ** 4
    no = [1] * n                                       # no pivot exists for an all-ones even-length array
    last = [1, -1] * (n // 2 - 1) + [0, 5]            # left of the 5 sums to 0, nothing right of it
    return [(no,), (last,), ([r.randint(-1000, 1000) for _ in range(n)],)]


run(__file__, method="pivotIndex", gen=gen, edge=EDGE, big=big)
