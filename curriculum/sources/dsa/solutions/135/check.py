import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 4) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(135)
    return [(list(range(2 * 10 ** 4, 0, -1)),), ([r.randint(0, 10) for _ in range(2 * 10 ** 4)],)]


run(__file__, method="candy", gen=gen, edge=[([1],), ([1, 2, 2],)], big=big)
