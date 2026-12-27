import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    return (str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(n - 1)),)


def big():
    return [("2" * 10 ** 5,), ("1" + "2" * (10 ** 5 - 1),)]


run(__file__, method="largestOddNumber", gen=gen, edge=[("4206",), ("1000",)], big=big)
