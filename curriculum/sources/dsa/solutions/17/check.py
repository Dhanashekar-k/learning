import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("23456789") for _ in range(rng.randint(0, 4))),)


EDGE = [("",), ("7",), ("9999",), ("2222",)]


def big():
    return [("7979",), ("2345",)]


run(__file__, method="letterCombinations", gen=gen, edge=EDGE, big=big, norm=sorted)
