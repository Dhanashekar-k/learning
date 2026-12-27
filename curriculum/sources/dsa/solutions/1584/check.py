import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    pts = {(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(rng.randint(1, 8))}
    return ([list(p) for p in pts],)


EDGE = [([[0, 0]],), ([[0, 0], [1, 1]],), ([[0, 0], [0, 1], [0, 2], [0, 3]],), ([[-10 ** 6, -10 ** 6], [10 ** 6, 10 ** 6]],)]


def big():
    import random
    r = random.Random(1584)
    pts = {(r.randint(-10 ** 6, 10 ** 6), r.randint(-10 ** 6, 10 ** 6)) for _ in range(1000)}
    return [([list(p) for p in pts],), ([[i, 0] for i in range(1000)],)]


run(__file__, method="minCostConnectPoints", gen=gen, edge=EDGE, big=big, limit=2.0)
