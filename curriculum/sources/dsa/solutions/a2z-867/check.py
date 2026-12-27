import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 8))],)


def big():
    import random
    r = random.Random(867)
    return [([r.randint(0, 10 ** 4) for _ in range(15)],)]


run(__file__, method="subsetSums", gen=gen, edge=[([1],), ([1, 1],)], big=big)
