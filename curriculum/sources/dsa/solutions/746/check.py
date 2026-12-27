import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(2, 16))],)


def big():
    import random
    r = random.Random(746)
    return [([r.randint(0, 999) for _ in range(1000)],)]


run(__file__, method="minCostClimbingStairs", gen=gen, edge=[([0, 0],), ([5, 3],), ([3, 5],)], big=big)
