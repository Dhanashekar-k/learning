import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    pts = []
    for _ in range(rng.randint(1, 7)):
        s = rng.randint(-5, 5)
        pts.append([s, s + rng.randint(0, 4)])
    return (pts,)


EDGE = [([[1, 2]],), ([[1, 2], [2, 3]],), ([[-2 ** 31, 2 ** 31 - 1]],), ([[1, 10], [2, 3], [4, 5]],), ([[0, 0], [0, 0]],)]


def big():
    import random
    r = random.Random(337)
    pts = []
    for _ in range(10 ** 5):
        s = r.randint(-2 ** 31, 2 ** 31 - 2)
        pts.append([s, min(2 ** 31 - 1, s + r.randint(0, 10 ** 6))])
    return [(pts,), ([[i, i + 1] for i in range(10 ** 5)],)]


run(__file__, method="findMinArrowShots", gen=gen, edge=EDGE, big=big)
