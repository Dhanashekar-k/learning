import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab c") for _ in range(rng.randint(1, 10))),)


def big():
    return [("xyz" * 33333,)]


run(__file__, method="reverseString", gen=gen, edge=[("a",), ("racecar",)], big=big, limit=3.0)
