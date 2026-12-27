import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    bs = []
    for _ in range(rng.randint(1, 7)):
        l = rng.randint(0, 10)
        bs.append([l, l + rng.randint(1, 6), rng.randint(1, 5)])
    bs.sort()
    return (bs,)


def big():
    import random
    r = random.Random(218)
    bs = []
    for _ in range(10 ** 4):
        l = r.randint(0, 2 ** 31 - 2 - 10 ** 6)
        bs.append([l, l + r.randint(1, 10 ** 6), r.randint(1, 2 ** 31 - 1)])
    bs.sort()
    nested = [[i, 2 * 10 ** 4 - i, i + 1] for i in range(10 ** 4)]
    return [(bs,), (nested,)]


EDGE = [([[1, 2, 1]],), ([[0, 2, 3], [2, 5, 3]],), ([[1, 5, 3], [1, 5, 3]],), ([[1, 2, 1], [1, 2, 2], [1, 2, 3]],)]

run(__file__, method="getSkyline", gen=gen, edge=EDGE, big=big)
