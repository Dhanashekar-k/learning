import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    h = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
    s = h + rng.choice(["", "x"]) + h[::-1]
    if rng.random() < 0.4 or not s:
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 8)))
    return (s,)


def big():
    return [("ab" * 25000 + "ba" * 25000,), ("a" * 99999 + "b",)]


run(__file__, method="isPalindrome", gen=gen, edge=[("a",), ("abxya",)], big=big)
