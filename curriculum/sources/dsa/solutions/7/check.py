import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([rng.randint(-2 ** 31, 2 ** 31 - 1), rng.randint(-999, 999), rng.randint(10 ** 9, 2 ** 31 - 1)]),)


EDGE = [(0,), (120,), (-2147483648,), (2147483647,), (1463847412,), (-1463847412,), (1563847412,), (-8463847412 // 4,)]

run(__file__, method="reverse", gen=gen, edge=EDGE, big=lambda: [(1534236469,), (-2147483412,)])
