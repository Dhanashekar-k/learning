import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(1, n))


def big():
    import random
    r = random.Random(410)
    return [([r.randint(0, 10 ** 6) for _ in range(1000)], 50), ([r.randint(0, 10 ** 6) for _ in range(1000)], 1)]


run(__file__, method="splitArray", gen=gen, edge=[([1, 4, 4], 3), ([5, 0, 0], 1)], big=big, limit=6.0)
