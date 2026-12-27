import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(-200, 200), rng.choice([x for x in range(-12, 13) if x]))


def big():
    return [(2 ** 31 - 1, 1), (-2 ** 31, 3), (-2 ** 31, -1)]


run(__file__, method="divide", gen=gen, edge=[(0, 5), (-7, 3)], big=big)
