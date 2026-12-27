import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    T = rng.randint(1, 10)
    return ([rng.randint(1, T) for _ in range(rng.randint(1, 8))], T)


def big():
    import random
    r = random.Random(1986)
    return [([r.randint(1, 15) for _ in range(14)], 15), ([1] * 14, 15)]


run(__file__, method="minSessions", gen=gen, edge=[([5, 5, 5], 5), ([1], 1)], big=big, limit=5.0)
