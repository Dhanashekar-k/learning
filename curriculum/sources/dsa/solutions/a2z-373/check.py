import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 300), rng.randint(1, 300))


def big():
    return [(10 ** 9, 999999999), (999999937, 999999929)]


run(__file__, method="lcm", gen=gen, edge=[(1, 1), (7, 13)], big=big)
