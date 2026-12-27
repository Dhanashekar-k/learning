import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 4) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(345)
    return [([r.randint(1, 1000) for _ in range(10 ** 5)],)]


run(__file__, method="secondMostFrequentElement", gen=gen, edge=[([7],), ([4, 4, 5, 5],)], big=big)
