import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("aAbB") for _ in range(rng.randint(1, 10))),)


def big():
    return [("abBA" * 25,)]


run(__file__, method="makeGood", gen=gen, edge=[("s",), ("aa",), ("abBAcC",)], big=big)
