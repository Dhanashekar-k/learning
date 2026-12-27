import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 6) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(30)
    return [([r.randint(0, 10 ** 9) for _ in range(10 ** 5)],), (list(range(10 ** 5, 0, -1)),)]


run(__file__, method="leaders", gen=gen, edge=[([7],), ([10, 4, 2, 4, 1],)], big=big)
