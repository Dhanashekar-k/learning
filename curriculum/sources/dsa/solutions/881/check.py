import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    limit = rng.randint(1, 8)
    return ([rng.randint(1, limit) for _ in range(rng.randint(1, 8))], limit)


def big():
    import random
    r = random.Random(881)
    return [([r.randint(1, 3 * 10 ** 4) for _ in range(5 * 10 ** 4)], 3 * 10 ** 4)]


run(__file__, method="numRescueBoats", gen=gen, edge=[([2], 5), ([5, 5], 5)], big=big)
