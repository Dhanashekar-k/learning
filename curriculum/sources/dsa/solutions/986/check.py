import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def disjoint(rng, count, gap=4):
    out, x = [], -1
    for _ in range(count):
        s = x + rng.randint(1, gap)
        e = s + rng.randint(0, gap)
        out.append([s, e])
        x = e
    return out


def gen(rng):
    return (disjoint(rng, rng.randint(0, 5)), disjoint(rng, rng.randint(0, 5)))


EDGE = [([], []), ([[1, 3]], []), ([[1, 2]], [[2, 3]]), ([[0, 10]], [[1, 2], [3, 4], [5, 6]]), ([[5, 5]], [[5, 5]]),
        ([[0, 10 ** 9]], [[0, 10 ** 9]])]


def big():
    a = [[10 * i, 10 * i + 6] for i in range(1000)]
    b = [[10 * i + 5, 10 * i + 11] for i in range(1000)]
    return [(a, b), (a, [[0, 10 ** 9]])]


run(__file__, method="intervalIntersection", gen=gen, edge=EDGE, big=big)
