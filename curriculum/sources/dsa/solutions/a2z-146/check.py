import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    l = rng.randint(1, 200)
    return (l, rng.randint(l, l + 60))


def big():
    return [(1, 10 ** 9), (123456789, 987654321)]


run(__file__, method="findXOR", gen=gen, edge=[(1, 1), (4, 4)], big=big)
