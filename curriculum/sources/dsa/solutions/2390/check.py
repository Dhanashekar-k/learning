import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    out, kept = [], 0
    for _ in range(rng.randint(1, 12)):
        if kept and rng.random() < 0.4:
            out.append("*"); kept -= 1
        else:
            out.append(rng.choice("abc")); kept += 1
    return ("".join(out),)


EDGE = [("a",), ("a*",), ("ab*",), ("ab**",), ("a*b*c",), ("erase*****",)]


def big():
    n = 10 ** 5
    return [("a" * (n // 2) + "*" * (n // 2),), ("ab*" * (n // 3),), ("z" * n,)]


run(__file__, method="removeStars", gen=gen, edge=EDGE, big=big)
