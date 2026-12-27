import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-4, 4) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(315)
    n = 10 ** 5
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(n)],), ([10 ** 4 - i * 20001 // n for i in range(n)],)]


run(__file__, method="countSmaller", gen=gen, edge=[([-1],), ([-1, -1],), ([10000, -10000],)], big=big, limit=2.0)
