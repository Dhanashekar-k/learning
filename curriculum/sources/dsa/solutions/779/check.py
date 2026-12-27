import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    return (n, rng.randint(1, 2 ** (n - 1)))


EDGE = [(1, 1), (2, 2), (15, 2 ** 14), (15, 1), (16, 12345)]


def big():
    return [(30, 2 ** 29), (30, 1), (30, 123456789)]


run(__file__, method="kthGrammar", gen=gen, edge=EDGE, big=big)
