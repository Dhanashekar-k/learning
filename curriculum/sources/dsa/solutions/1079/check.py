import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ABC") for _ in range(rng.randint(1, 6))),)


EDGE = [("V",), ("AAAA",), ("ABCDEFG",), ("AAAAAAA",), ("AABBCCD",)]


def big():
    return [("ABCDEFG",), ("AAABBCD",)]


run(__file__, method="numTilePossibilities", gen=gen, edge=EDGE, big=big)
