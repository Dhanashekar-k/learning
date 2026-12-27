import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collections import Counter
from harness import *


def accept(args, out, ref):
    points, k = args
    if not isinstance(out, list) or len(out) != k:
        return False
    pool = Counter(map(tuple, points))
    got = Counter(map(tuple, out))
    if any(got[p] > pool[p] for p in got):
        return False
    d = lambda p: p[0] * p[0] + p[1] * p[1]
    rest = pool - got
    return not rest or max(map(d, got)) <= min(map(d, rest))


def gen(rng):
    n = rng.randint(1, 9)
    return ([[rng.randint(-3, 3), rng.randint(-3, 3)] for _ in range(n)], rng.randint(1, n))


EDGE = [([[0, 0]], 1), ([[1, 0], [0, 1], [-1, 0], [0, -1]], 2), ([[1, 1], [1, 1]], 1), ([[10 ** 4, 10 ** 4], [-10 ** 4, -10 ** 4]], 1)]


def big():
    import random
    r = random.Random(973)
    pts = [[r.randint(-10 ** 4, 10 ** 4), r.randint(-10 ** 4, 10 ** 4)] for _ in range(10 ** 4)]
    return [(pts, 1), (pts, 5000), (pts, 10 ** 4), ([[1, 1]] * 10 ** 4, 77)]


run(__file__, method="kClosest", gen=gen, edge=EDGE, big=big, validate=accept)
