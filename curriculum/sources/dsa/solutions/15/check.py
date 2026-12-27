import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(sorted(t) for t in out)


def gen(rng):
    n = rng.randint(3, 10)
    return ([rng.randint(-4, 4) for _ in range(n)],)


EDGE = [([0, 0, 0],), ([0, 0, 0, 0],), ([0, 1, 1],), ([-1, -1, 2],), ([-2, 0, 1, 1, 2],), ([1, 2, 3],),
        ([-10 ** 5, 0, 10 ** 5],), ([3, -2, 1, 0],)]


def big():
    import random
    r = random.Random(61)
    n = 3000
    return [([r.randint(-10 ** 5, 10 ** 5) for _ in range(n)],), ([0] * n,), ([-1, 0, 1] * (n // 3),),
            (list(range(-1500, 1500)),)]


run(__file__, method="threeSum", gen=gen, edge=EDGE, big=big, norm=norm, limit=2.5)
