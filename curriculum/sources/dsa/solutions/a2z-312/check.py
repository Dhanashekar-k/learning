import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(1, 12))),)


def big():
    import random
    r = random.Random(1312)
    return [("".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(500)),)]


run(__file__, method="minInsertions", gen=gen, edge=[("a",), ("zzazz",)], big=big)
