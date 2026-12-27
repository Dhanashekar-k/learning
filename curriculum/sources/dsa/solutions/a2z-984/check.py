import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    words = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))]
    s = ""
    for w in words:
        s += " " * rng.randint(0, 2) + w
    return (s + " " * rng.randint(0, 2),)


def big():
    return [(" ".join("w%d" % i for i in range(2000)),)]


run(__file__, method="reverseWords", gen=gen, edge=[("one",), ("  hello world  ",)], big=big)
