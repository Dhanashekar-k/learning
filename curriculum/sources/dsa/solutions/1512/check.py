import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(1, 4) for _ in range(n)],)


EDGE = [([5],), ([2, 2],), ([1, 2, 3],), ([1] * 100,), ([100, 1, 100],), ([1, 1, 1],)]


def big():
    import random
    r = random.Random(31)
    return [([r.randint(1, 100) for _ in range(100)],), ([7] * 100,), (list(range(1, 101)),)]


run(__file__, method="numIdenticalPairs", gen=gen, edge=EDGE, big=big)
