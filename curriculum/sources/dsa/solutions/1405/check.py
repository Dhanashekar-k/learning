import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def accept(args, out, ref):
    a, b, c = args
    if not isinstance(out, str) or len(out) != len(ref) or set(out) - set("abc"):
        return False
    if out.count("a") > a or out.count("b") > b or out.count("c") > c:
        return False
    return "aaa" not in out and "bbb" not in out and "ccc" not in out


def gen(rng):
    while True:
        t = (rng.randint(0, 7), rng.randint(0, 7), rng.randint(0, 7))
        if sum(t):
            return t


EDGE = [(1, 0, 0), (0, 0, 9), (9, 1, 0), (2, 2, 2), (0, 9, 3), (5, 5, 0)]


def big():
    return [(100, 100, 100), (100, 0, 100), (100, 7, 3), (1, 1, 100)]


sys.setrecursionlimit(20000)
run(__file__, method="longestDiverseString", gen=gen, edge=EDGE, big=big, validate=accept)
