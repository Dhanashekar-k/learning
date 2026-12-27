import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(1, 12))], rng.randint(1, 4))


def big():
    import random
    r = random.Random(2407)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 5) for _ in range(n)], 1000), (list(range(1, n + 1)), 1), ([r.randint(1, 10 ** 5) for _ in range(n)], 10 ** 5)]


run(__file__, method="lengthOfLIS", gen=gen, edge=[([1], 1), ([2, 2, 2], 5), ([1, 5], 1)], big=big, limit=2.0)
