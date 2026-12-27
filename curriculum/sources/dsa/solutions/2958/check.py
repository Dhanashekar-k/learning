import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = [rng.randint(1, 4) for _ in range(rng.randint(1, 14))]
    return (a, rng.randint(1, len(a)))


def big():
    import random
    r = random.Random(2958)
    n = 10 ** 5
    return [([r.randint(1, 1000) for _ in range(n)], 3), ([7] * n, 50000), (list(range(n)), 1)]


run(__file__, method="maxSubarrayLength", gen=gen, edge=[([1], 1), ([5, 5, 5], 1), ([1, 1, 2, 2, 3], 2)], big=big)
