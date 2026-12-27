import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    iv = []
    for _ in range(rng.randint(1, 7)):
        l = rng.randint(1, 10)
        iv.append([l, l + rng.randint(0, 4)])
    return (iv,)


EDGE = [([[1, 1]],), ([[1, 5], [5, 8]],), ([[1, 2], [1, 2], [1, 2]],), ([[1, 10 ** 6], [10 ** 6, 10 ** 6]],), ([[1, 2], [3, 4]],)]


def big():
    import random
    r = random.Random(347)
    iv = []
    for _ in range(10 ** 5):
        l = r.randint(1, 10 ** 6)
        iv.append([l, min(10 ** 6, l + r.randint(0, 1000))])
    return [(iv,), ([[1, 10 ** 6]] * 10 ** 5,), ([[i, i] for i in range(1, 10 ** 5 + 1)],)]


run(__file__, method="minGroups", gen=gen, edge=EDGE, big=big)
