import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    r = rng.randint(1, 30)
    return (r, rng.randint(1, r))


def big():
    return [(30, 15), (1000, 500)]


run(__file__, method="pascalTriangleIII", gen=gen, edge=[(1, 1), (4, 4), (6, 2)], big=big)
