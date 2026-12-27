import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 6),)


EDGE = [(1,), (5,), (7,)]


def big():
    return [(8,)]


run(__file__, method="generateParenthesis", gen=gen, edge=EDGE, big=big, norm=sorted)
