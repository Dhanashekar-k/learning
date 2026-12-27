import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(123)
    return [([r.randint(0, 10 ** 5) for _ in range(10 ** 5)],)]


run(__file__, method="maxProfit", gen=gen, edge=[([1],), ([7, 6, 4, 3, 1],)], big=big)
