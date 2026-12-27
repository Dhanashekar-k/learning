import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 1) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(2134)
    n = 10 ** 5
    return [([r.randint(0, 1) for _ in range(n)],), ([1, 0] * (n // 2),)]


run(__file__, method="minSwaps", gen=gen, edge=[([1],), ([0],), ([1, 1, 0, 0, 1],)], big=big)
