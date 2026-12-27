import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(740)
    return [([r.randint(1, 10 ** 4) for _ in range(2 * 10 ** 4)],), ([10 ** 4] * (2 * 10 ** 4),)]


run(__file__, method="deleteAndEarn", gen=gen, edge=[([1],), ([5, 5, 5],), ([1, 3, 5],)], big=big)
