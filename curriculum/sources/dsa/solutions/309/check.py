import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 13))],)


def big():
    import random
    r = random.Random(309)
    return [([r.randint(0, 1000) for _ in range(5000)],)]


run(__file__, method="maxProfit", gen=gen, edge=[([1],), ([2, 1],), ([1, 4, 2, 7],)], big=big)
