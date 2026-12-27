import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.choice([0, rng.randint(0, 9), rng.randint(10, 99), rng.randint(100, 999)]) for _ in range(rng.randint(1, 6))],)


def big():
    import random
    r = random.Random(179)
    return [([r.randint(0, 10 ** 9) for _ in range(100)],), ([0] * 100,)]


run(__file__, method="largestNumber", gen=gen, edge=[([0, 0],), ([1],), ([121, 12],)], big=big)
