import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 5000),)


def big():
    return [(10 ** 9,), (999999999,), (1111111111 - 1,)]


run(__file__, method="countDigitOne", gen=gen, edge=[(0,), (100,)], big=big)
