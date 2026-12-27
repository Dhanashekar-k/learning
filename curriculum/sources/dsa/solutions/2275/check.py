import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 31) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(2275)
    return [([r.randint(1, 10 ** 7) for _ in range(10 ** 5)],)]


run(__file__, method="largestCombination", gen=gen, edge=[([1],), ([1, 2, 4],)], big=big)
