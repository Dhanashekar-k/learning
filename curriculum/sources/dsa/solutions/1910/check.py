import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    part = "".join(rng.choice("ab") for _ in range(rng.randint(1, 3)))
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))), part)


def big():
    return [("ab" * 250 + "c" * 500, "abc"), ("a" * 500 + "b" * 500, "ab")]


run(__file__, method="removeOccurrences", gen=gen, edge=[("abc", "abc"), ("aaa", "b")], big=big)
