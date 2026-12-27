import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 25),)


def big():
    return [(500,)]


run(__file__, method="factorial", gen=gen, edge=[(0,), (1,), (20,)], big=big)
