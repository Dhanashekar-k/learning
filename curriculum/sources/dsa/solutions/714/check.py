import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 12) for _ in range(rng.randint(1, 13))], rng.randint(0, 5))


def big():
    import random
    r = random.Random(714)
    return [([r.randint(1, 5 * 10 ** 4 - 1) for _ in range(5 * 10 ** 4)], 1000)]


run(__file__, method="maxProfit", gen=gen, edge=[([5], 1), ([1, 2], 0), ([1, 5], 10)], big=big)
