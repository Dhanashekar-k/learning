import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(map(tuple, out))


def gen(rng):
    return (rng.randint(1, 7),)


EDGE = [(1,), (2,), (3,), (6,), (8,)]


def big():
    return [(9,)]


run(__file__, method="solveNQueens", gen=gen, edge=EDGE, big=big, norm=norm)
