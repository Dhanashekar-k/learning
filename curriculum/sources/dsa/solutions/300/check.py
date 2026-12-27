import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(300)
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(2500)],), (list(range(2500)),), (list(range(2500, 0, -1)),)]


run(__file__, method="lengthOfLIS", gen=gen, edge=[([5],), ([7, 7, 7, 7],), ([1, 5, 2, 3],), ([3, 2, 1],)], big=big, limit=2.0)
