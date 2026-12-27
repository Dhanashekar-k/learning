import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-9, 9) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(38)
    return [([r.randint(-10 ** 9, 10 ** 9) for _ in range(10 ** 5)],)]


run(__file__, method="largestElement", gen=gen, edge=[([7],), ([-5, -2, -9],)], big=big)
