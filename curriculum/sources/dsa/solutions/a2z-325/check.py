import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 4)
    return ([rng.randint(1, 6) for _ in range(n)], [rng.randint(1, 9) for _ in range(n)], rng.randint(0, 14))


def big():
    import random
    r = random.Random(325)
    return [([r.randint(1, 1000) for _ in range(1000)], [r.randint(1, 1000) for _ in range(1000)], 1000)]


run(__file__, method="unboundedKnapsack", gen=gen, edge=[([5], [10], 4), ([1], [1], 3)], big=big, limit=3.0)
