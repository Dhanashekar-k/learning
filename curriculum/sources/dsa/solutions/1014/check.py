import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(2, 12))],)


def big():
    import random
    r = random.Random(1014)
    n = 5 * 10 ** 4
    return [([r.randint(1, 1000) for _ in range(n)],), ([1000] + [1] * (n - 2) + [1000],)]


run(__file__, method="maxScoreSightseeingPair", gen=gen, edge=[([1, 2],), ([1, 1],), ([2, 2, 2],)], big=big)
