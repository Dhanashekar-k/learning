import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(1, min(10, n + 1)))


def big():
    import random
    r = random.Random(1335)
    a = [r.randint(0, 1000) for _ in range(300)]
    return [(a, 10), (sorted(a), 10), (a, 1)]


run(__file__, method="minDifficulty", gen=gen, edge=[([9, 9, 9], 4), ([1, 1, 1], 3), ([5], 1)], big=big)
