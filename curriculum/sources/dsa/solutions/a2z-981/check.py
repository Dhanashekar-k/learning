import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))), "".join(rng.choice("ab") for _ in range(rng.randint(1, 3))))


def big():
    import random
    r = random.Random(981)
    return [("a" * 10 ** 5, "a" * 1000), ("".join(r.choice("ab") for _ in range(10 ** 5)), "abba")]


run(__file__, method="search", gen=gen, edge=[("abc", "d"), ("a", "ab")], big=big)
