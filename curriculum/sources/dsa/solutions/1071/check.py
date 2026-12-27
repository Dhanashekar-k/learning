import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    w = "".join(rng.choice("AB") for _ in range(rng.randint(1, 3)))
    if rng.random() < 0.6:
        return (w * rng.randint(1, 4), w * rng.randint(1, 4))
    return ("".join(rng.choice("AB") for _ in range(rng.randint(1, 8))), "".join(rng.choice("AB") for _ in range(rng.randint(1, 8))))


def big():
    return [("AB" * 500, "AB" * 300), ("A" * 1000, "A" * 999 + "B")]


run(__file__, method="gcdOfStrings", gen=gen, edge=[("LEET", "CODE"), ("A", "A")], big=big)
