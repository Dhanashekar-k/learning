import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(3, 8))],)


def big():
    import random
    r = random.Random(1039)
    return [([r.randint(1, 100) for _ in range(50)],)]


run(__file__, method="minScoreTriangulation", gen=gen, edge=[([1, 2, 3],), ([5, 5, 5],), ([2, 1, 2, 1],)], big=big)
