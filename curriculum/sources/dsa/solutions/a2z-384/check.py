import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-9, 9) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(384)
    return [([r.randint(-100, 100) for _ in range(900)],)]


run(__file__, method="arraySum", gen=gen, edge=[([5],), ([0, 0],)], big=big)
