import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    R, C = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.choice("011") for _ in range(C)] for _ in range(R)],)


def big():
    import random
    r = random.Random(85)
    return [([[r.choice("0111") for _ in range(200)] for _ in range(200)],), ([["1"] * 200 for _ in range(200)],)]


run(__file__, method="maximalRectangle", gen=gen, edge=[([["0"]],), ([["1"]],)], big=big, limit=2.0)
