import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("0112223679") for _ in range(rng.randint(1, 16))),)


def big():
    import random
    r = random.Random(91)
    tokens = ["1", "2", "3", "9", "10", "20", "27", "26"]
    s = ""
    while len(s) < 98:
        s += r.choice(tokens)
    return [(s[:100],), ("1" * 100,), ("10" * 50,)]


run(__file__, method="numDecodings", gen=gen, edge=[("0",), ("10",), ("100",), ("27",), ("11106",)], big=big)
