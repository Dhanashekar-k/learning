import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-3, 3) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(673)
    return [([r.randint(-10 ** 6, 10 ** 6) for _ in range(2000)],), ([7] * 2000,), ([i // 2 for i in range(2000)],)]


run(__file__, method="findNumberOfLIS", gen=gen, edge=[([1],), ([2, 2, 2],), ([3, 2, 1],)], big=big, limit=2.0)
