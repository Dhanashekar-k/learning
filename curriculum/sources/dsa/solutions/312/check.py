import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 6))],)


def big():
    import random
    r = random.Random(312)
    return [([r.randint(0, 100) for _ in range(300)],)]


run(__file__, method="maxCoins", gen=gen, edge=[([7],), ([0],), ([0, 9, 0],)], big=big, limit=6.0)
