import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-20, 20) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(343)
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(10 ** 5)],)]


run(__file__, method="arraySum", gen=gen, edge=[([5],), ([-1, 1],)], big=big)
