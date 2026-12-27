import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    iv = []
    for _ in range(rng.randint(1, 8)):
        s = rng.randint(-5, 5)
        iv.append([s, s + rng.randint(1, 4)])
    return (iv,)


EDGE = [([[0, 1]],), ([[1, 2], [2, 3]],), ([[1, 2], [1, 2], [1, 2]],), ([[-50000, 50000], [0, 1], [1, 2]],)]


def big():
    import random
    r = random.Random(331)
    iv = []
    for _ in range(10 ** 5):
        s = r.randint(-5 * 10 ** 4, 5 * 10 ** 4 - 1)
        iv.append([s, min(5 * 10 ** 4, s + r.randint(1, 100))])
    return [(iv,), ([[i, i + 1] for i in range(10 ** 5)],)]


run(__file__, method="eraseOverlapIntervals", gen=gen, edge=EDGE, big=big)
