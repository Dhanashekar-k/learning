import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 15)
    cuts = rng.sample(range(1, n), rng.randint(1, min(n - 1, 5)))
    return (n, cuts)


def big():
    import random
    r = random.Random(1547)
    return [(10 ** 6, r.sample(range(1, 10 ** 6), 100)), (101, list(range(1, 101)))]


run(__file__, method="minCost", gen=gen, edge=[(2, [1]), (10, [5]), (5, [4, 3, 2, 1])], big=big)
