import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(map(tuple, out))


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 9))),)


EDGE = [("a",), ("ab",), ("aaaaaaa",), ("abcba",)]


def big():
    return [("a" * 16,), ("abababababababab",), ("abcdefghijklmnop",)]


run(__file__, method="partition", gen=gen, edge=EDGE, big=big, norm=norm)
