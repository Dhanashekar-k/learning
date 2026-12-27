import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))),)


def big():
    import random, string
    r = random.Random(1047)
    half = "".join(r.choice(string.ascii_lowercase) for _ in range(5 * 10 ** 4))
    return [(half + half[::-1],), ("".join(r.choice("ab") for _ in range(10 ** 5)),)]


run(__file__, method="removeDuplicates", gen=gen, edge=[("aa",), ("aaa",), ("abc",)], big=big)
