import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(2, 11))],)


def big():
    import random
    r = random.Random(1690)
    return [([r.randint(1, 1000) for _ in range(1000)],), ([1000] * 1000,)]


run(__file__, method="stoneGameVII", gen=gen, edge=[([1, 2],), ([4, 4],), ([1000, 1, 1],)], big=big, limit=3.0)
