import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, min(50, 15)),)


def big():
    return [(50,)]


run(__file__, method="pattern22", gen=gen, edge=[(1,), (2,), (50,)], big=big)
