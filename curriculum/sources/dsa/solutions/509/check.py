import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 20),)


EDGE = [(0,), (1,), (2,), (25,)]


def big():
    return [(30,)]


run(__file__, method="fib", gen=gen, edge=EDGE, big=big)
