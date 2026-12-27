import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(1, 4) for _ in range(n)], rng.randint(1, 4))


def big():
    import random
    r = random.Random(992)
    n = 2 * 10 ** 4
    return [([r.randint(1, 50) for _ in range(n)], 10), ([r.randint(1, n) for _ in range(n)], 3)]


run(__file__, method="subarraysWithKDistinct", gen=gen, edge=[([1, 1, 1], 1), ([1, 2], 3)], big=big)
