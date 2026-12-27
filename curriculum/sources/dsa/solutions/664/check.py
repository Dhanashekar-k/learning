import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab" if rng.random() < 0.7 else "abc") for _ in range(rng.randint(1, 5))),)


def big():
    import random
    r = random.Random(664)
    return [("".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(100)),), ("".join(r.choice("ab") for _ in range(100)),)]


run(__file__, method="strangePrinter", gen=gen, edge=[("a",), ("aaabbb",)], big=big)
