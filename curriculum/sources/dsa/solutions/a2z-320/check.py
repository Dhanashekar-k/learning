import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 5)
    return ([rng.randint(-20, 20) for _ in range(2 * n)],)


def big():
    import random
    r = random.Random(2035)
    return [([r.randint(-10 ** 7, 10 ** 7) for _ in range(30)],)]


run(__file__, method="minimumDifference", gen=gen, edge=[([-36, 36],), ([1, 1],)], big=big, limit=4.0)
