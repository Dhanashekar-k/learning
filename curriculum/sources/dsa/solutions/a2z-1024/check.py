import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 63) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(421)
    return [([r.randrange(2 ** 31) for _ in range(2 * 10 ** 5)],)]


run(__file__, method="findMaximumXOR", gen=gen, edge=[([0],), ([1, 2],)], big=big, limit=6.0)
