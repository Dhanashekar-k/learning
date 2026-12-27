import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 7), rng.randint(1, 100))


EDGE = [(1, 1), (1, 3), (1, 4), (10, 1), (10, 100), (7, 96), (7, 97)]


def big():
    return [(10, 100), (10, 1)]


run(__file__, method="getHappyString", gen=gen, edge=EDGE, big=big)
