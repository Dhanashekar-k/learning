import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(1, n))


def big():
    import random
    r = random.Random(1043)
    a = [r.randint(0, 10 ** 9) for _ in range(500)]
    return [(a, 500), (a, 250)]


run(__file__, method="maxSumAfterPartitioning", gen=gen, edge=[([1], 1), ([3, 1, 2], 3), ([5, 0, 5], 1)], big=big)
