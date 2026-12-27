import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 10) for _ in range(rng.randint(1, 13))],)


def big():
    import random
    r = random.Random(122)
    return [([r.randint(0, 10 ** 4) for _ in range(3 * 10 ** 4)],)]


run(__file__, method="maxProfit", gen=gen, edge=[([5],), ([1, 2, 3, 4, 5],), ([2, 1, 2, 0, 1],)], big=big)
