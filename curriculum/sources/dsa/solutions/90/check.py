import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(tuple(sorted(s)) for s in out)


def gen(rng):
    return ([rng.randint(-2, 2) for _ in range(rng.randint(1, 8))],)


EDGE = [([0],), ([2, 2, 2],), ([4, 4, 1],), ([10, -10, 10, -10],)]


def big():
    return [([1, 1, 2, 2, 3, 3, 4, 4, 5, 5],), (list(range(10)),), ([7] * 10,)]


run(__file__, method="subsetsWithDup", gen=gen, edge=EDGE, big=big, norm=norm)
