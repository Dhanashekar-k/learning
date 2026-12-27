import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 50) for _ in range(rng.randint(1, 14))],)


def big():
    import random
    r = random.Random(288)
    return [([r.randint(0, 10 ** 4) for _ in range(10 ** 5)],)]


run(__file__, method="minCost", gen=gen, edge=[([10],), ([10, 20],)], big=big)
