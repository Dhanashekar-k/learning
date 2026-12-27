import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 12) for _ in range(rng.randint(1, 11))],)


def big():
    import random
    r = random.Random(1262)
    n = 4 * 10 ** 4
    return [([r.randint(1, 10 ** 4) for _ in range(n)],), ([3 * r.randint(1, 3000) + 1 for _ in range(n)],)]


run(__file__, method="maxSumDivThree", gen=gen, edge=[([4],), ([2, 2, 8],), ([1],)], big=big)
