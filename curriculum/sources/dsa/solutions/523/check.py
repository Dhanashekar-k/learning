import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.choice([0, rng.randint(0, 9)]) for _ in range(n)], rng.randint(1, 12))


EDGE = [([0], 1), ([0, 0], 1), ([0, 0], 7), ([5, 0, 0, 0], 3), ([1, 0], 2), ([6], 6), ([1, 2, 12], 6), ([10 ** 9, 10 ** 9], 2 ** 31 - 1)]


def big():
    import random
    r = random.Random(227)
    n = 10 ** 5
    return [([r.randint(0, 10 ** 4) for _ in range(n)], 2 ** 31 - 1), ([1] * n, 2 ** 31 - 1), ([1] * n, 100003)]


run(__file__, method="checkSubarraySum", gen=gen, edge=EDGE, big=big)
