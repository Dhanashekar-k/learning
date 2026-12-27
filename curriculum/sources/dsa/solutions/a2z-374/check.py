import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    k = rng.randint(1, 9)
    half = str(rng.randint(10 ** (k - 1), 10 ** k - 1))
    pal = int(half + half[::-1][rng.randint(0, 1):])
    return (rng.choice([pal, -pal, rng.randint(-10 ** 9, 10 ** 9), rng.randint(0, 100)]),)


def big():
    return [(2 ** 31 - 1,), (2147447412,)]


run(__file__, method="isPalindrome", gen=gen, edge=[(0,), (10,), (-121,), (1221,)], big=big)
