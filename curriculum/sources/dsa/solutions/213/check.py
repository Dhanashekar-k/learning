import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(213)
    return [([r.randint(0, 1000) for _ in range(100)],)]


run(__file__, method="rob", gen=gen, edge=[([5],), ([1, 3],), ([3, 1],), ([0, 0, 0],)], big=big)
