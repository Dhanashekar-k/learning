import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))),)


def big():
    import random
    r = random.Random(2223)
    return [("a" * 10 ** 5,), ("".join(r.choice("ab") for _ in range(10 ** 5)),)]


run(__file__, method="sumScores", gen=gen, edge=[("a",), ("aaa",)], big=big)
