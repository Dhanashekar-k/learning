import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def disjoint(rng, count, lo=0, gap=4):
    out, x = [], lo
    for _ in range(count):
        s = x + rng.randint(1, gap)
        e = s + rng.randint(0, gap)
        out.append([s, e])
        x = e
    return out


def gen(rng):
    iv = disjoint(rng, rng.randint(0, 6), lo=-1)
    s = rng.randint(0, 30)
    return (iv, [s, s + rng.randint(0, 10)])


EDGE = [([], [5, 7]), ([[1, 5]], [5, 7]), ([[3, 5]], [1, 2]), ([[1, 2], [3, 4]], [0, 10]),
        ([[1, 2]], [3, 4]), ([[1, 2], [4, 5]], [3, 3]), ([[1, 2], [4, 5]], [2, 4])]


def big():
    import random
    r = random.Random(359)
    iv = [[10 * i, 10 * i + 5] for i in range(10 ** 4)]
    return [(iv, [r.randint(0, 50000), 50000 + r.randint(0, 49999)]), (iv, [0, 10 ** 5]), (iv, [10 ** 5, 10 ** 5])]


run(__file__, method="insert", gen=gen, edge=EDGE, big=big)
