import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(list(x) for x in out)


def gen(rng):
    iv = []
    for _ in range(rng.randint(1, 6)):
        s = rng.randint(0, 10)
        iv.append([s, s + rng.randint(0, 4)])
    return (iv,)


EDGE = [([[1, 4]],), ([[2, 2]],), ([[1, 4], [4, 5]],), ([[1, 2], [3, 4]],), ([[0, 10000], [5, 5]],), ([[10000, 10000], [0, 0]],)]


def big():
    import random
    r = random.Random(317)
    iv = []
    for _ in range(10 ** 4):
        s = r.randint(0, 10 ** 4)
        iv.append([s, min(10 ** 4, s + r.randint(0, 3))])
    return [(iv,), ([[i, i] for i in range(10 ** 4)],), ([[0, 10 ** 4]] * 10 ** 4,)]


run(__file__, method="merge", gen=gen, edge=EDGE, big=big, norm=norm)
