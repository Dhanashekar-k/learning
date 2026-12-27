import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 5) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(20)
    return [([r.randint(0, 10 ** 18) for _ in range(10 ** 5)],), (list(range(10 ** 5, 0, -1)),)]


run(__file__, method="inversionCount", gen=gen, edge=[([10, 10, 10],), ([5, 4, 3, 2, 1],)], big=big, limit=3.0)
