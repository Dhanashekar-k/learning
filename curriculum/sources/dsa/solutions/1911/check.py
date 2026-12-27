import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 11))],)


def big():
    import random
    r = random.Random(1911)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 5) for _ in range(n)],), ([1, 10 ** 5] * (n // 2),)]


run(__file__, method="maxAlternatingSum", gen=gen, edge=[([3],), ([5, 6, 7, 8],), ([1, 5, 1, 5, 1],)], big=big)
