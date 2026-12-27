import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, min(100, 15)),)


def big():
    return [(100,)]


run(__file__, method="pattern21", gen=gen, edge=[(1,), (2,), (100,)], big=big)
