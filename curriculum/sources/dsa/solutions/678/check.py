import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("()**") for _ in range(rng.randint(1, 9))),)


def big():
    import random
    r = random.Random(678)
    return [("".join(r.choice("()*") for _ in range(100)),), ("(" * 50 + "*" * 50,), ("*" * 50 + "(" * 50,)]


run(__file__, method="checkValidString", gen=gen, edge=[("*",), (")",), ("*(",), ("((*)",)], big=big)
