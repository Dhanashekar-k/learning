import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 20) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(322)
    return [([r.randint(1, 10 ** 5) for _ in range(1000)],)]


run(__file__, method="cutRod", gen=gen, edge=[([3],), ([1, 10],)], big=big)
