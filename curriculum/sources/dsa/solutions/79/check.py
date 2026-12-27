import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    R, C = rng.randint(1, 3), rng.randint(1, 3)
    board = [[rng.choice("ab") for _ in range(C)] for _ in range(R)]
    word = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    return (board, word)


EDGE = [([["a"]], "a"), ([["a"]], "b"), ([["a", "a"]], "aaa"), ([["a", "b"], ["c", "d"]], "abdc"), ([["a", "b"], ["c", "d"]], "abcd")]


def big():
    full = [["A"] * 6 for _ in range(6)]
    mixed = [list("ABCDEF"), list("GHIJKL"), list("MNOPQR"), list("STUVWX"), list("YZabcd"), list("efghij")]
    return [(full, "A" * 14 + "B"), (mixed, "ABCDEFLKJIHGMN"), (full, "A" * 15)]


run(__file__, method="exist", gen=gen, edge=EDGE, big=big, limit=2.0)
