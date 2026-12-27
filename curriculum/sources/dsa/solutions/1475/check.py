import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 6) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(1475)
    return [([r.randint(1, 1000) for _ in range(500)],)]


run(__file__, method="finalPrices", gen=gen, edge=[([5],), ([10, 1, 1, 6],)], big=big)
