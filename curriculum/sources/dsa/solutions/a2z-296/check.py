import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    return ([[rng.randint(0, 9) for _ in range(cols)] for _ in range(rows)],)


def big():
    import random
    r = random.Random(1463)
    return [([[r.randint(0, 100) for _ in range(70)] for _ in range(70)],)]


run(__file__, method="cherryPickup", gen=gen, edge=[([[5], [7]],), ([[1, 1], [1, 1]],)], big=big, limit=6.0)
