import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 14))),)


def big():
    import random
    r = random.Random(1392)
    return [("a" * 10 ** 5,), ("ab" * 50000,), ("".join(r.choice("ab") for _ in range(10 ** 5)),), ("a" * 99999 + "b",)]


run(__file__, method="longestPrefix", gen=gen, edge=[("a",), ("aa",), ("abc",), ("aabaa",)], big=big)
