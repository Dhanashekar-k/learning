import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abcde") for _ in range(rng.randint(1, 11))),)


def big():
    import random, string
    r = random.Random(763)
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(500)),),
            ("".join(c * 19 for c in string.ascii_lowercase)[:500],)]


run(__file__, method="partitionLabels", gen=gen, edge=[("a",), ("abc",), ("abca",), ("caedbdedda",)], big=big)
