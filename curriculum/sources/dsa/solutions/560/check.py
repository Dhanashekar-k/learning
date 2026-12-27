import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(-3, 3) for _ in range(n)], rng.randint(-4, 4))


EDGE = [([1], 0), ([1], 1), ([0], 0), ([0, 0, 0], 0), ([1, -1, 1], 1), ([-1000, 1000], 0), ([1000] * 3, 10 ** 7)]


def big():
    import random
    r = random.Random(131)
    n = 2 * 10 ** 4
    return [([r.randint(-1000, 1000) for _ in range(n)], 0), ([0] * n, 0), ([1] * n, 100), ([1, -1] * (n // 2), 0)]


run(__file__, method="subarraySum", gen=gen, edge=EDGE, big=big)
