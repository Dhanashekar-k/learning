import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("0012559") for _ in range(rng.randint(1, 13))),)


EDGE = [("1",), ("0000",), ("255255255255",), ("256256256256",), ("1111111111111",), ("010010",), ("00000000000000000000",)]


def big():
    return [("25525511135",), ("11111111111111111111",), ("199219239255",)]


run(__file__, method="restoreIpAddresses", gen=gen, edge=EDGE, big=big, norm=sorted)
