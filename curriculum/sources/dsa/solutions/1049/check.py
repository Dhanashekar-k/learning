import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 6))],)


def big():
    import random
    r = random.Random(1049)
    return [([r.randint(1, 100) for _ in range(30)],)]


run(__file__, method="lastStoneWeightII", gen=gen, edge=[([1],), ([1, 1],)], big=big)
