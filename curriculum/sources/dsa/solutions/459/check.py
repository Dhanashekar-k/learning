import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    if rng.random() < 0.5:
        block = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        s = block * rng.randint(1, 4)
        if rng.random() < 0.3:
            s += rng.choice("ab")
    else:
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 12)))
    return (s,)


def big():
    return [("abc" * 3333 + "a",), ("ab" * 5000,), ("a" * 9999 + "b",)]


run(__file__, method="repeatedSubstringPattern", gen=gen, edge=[("a",), ("aa",), ("abcab",), ("abaaba",)], big=big)
