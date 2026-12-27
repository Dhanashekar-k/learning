import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    return ([rng.randint(1, 9) for _ in range(n)], rng.randint(1, n + 2))


def big():
    import random
    r = random.Random(805)
    return [([r.randint(1, 10 ** 5) for _ in range(10 ** 5)], 1000)]


run(__file__, method="minTime", gen=gen, edge=[([7], 5), ([1, 2, 3], 1)], big=big, limit=3.0)
