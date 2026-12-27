import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 3), rng.randint(1, 3))


def big():
    return [(1, 2)]


run(__file__, method="uniqueBinaryTree", gen=gen, edge=[(1, 3), (3, 1), (2, 2)], big=big, n=300)
