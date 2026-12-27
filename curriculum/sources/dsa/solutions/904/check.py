import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 3) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(904)
    return [([r.randint(0, 3) for _ in range(10 ** 5)],), ([i % 2 for i in range(10 ** 5)],)]


run(__file__, method="totalFruit", gen=gen, edge=[([5],), ([1, 2, 3, 2, 2],)], big=big)
