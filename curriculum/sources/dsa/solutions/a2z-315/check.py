import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return (rng.randint(0, 15), [rng.randint(1, 9) for _ in range(n)], [rng.randint(1, 8) for _ in range(n)])


def big():
    import random
    r = random.Random(315)
    return [(1000, [r.randint(1, 1000) for _ in range(1000)], [r.randint(1, 1000) for _ in range(1000)])]


run(__file__, method="knapsack", gen=gen, edge=[(3, [1, 2, 3], [4, 5, 6])], big=big, limit=3.0)
