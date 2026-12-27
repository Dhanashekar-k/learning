import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = [rng.randint(1, 20) for _ in range(rng.randint(1, 12))]
    return (a, rng.randint(1, len(a)))


def big():
    import random
    r = random.Random(1423)
    a = [r.randint(1, 10 ** 4) for _ in range(10 ** 5)]
    return [(a, 50000), (a, 10 ** 5), (a, 1)]


run(__file__, method="maxScore", gen=gen, edge=[([5], 1), ([1, 1000, 1], 1), ([2, 2, 2], 3)], big=big)
