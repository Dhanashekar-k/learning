import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 7)))
    p = ""
    while not p or (len(p) < 8 and rng.random() < 0.7):
        p += rng.choice(["a", "b", ".", "a*", "b*", ".*"])
    return (s, p[:20])


def big():
    return [("a" * 19 + "b", "a*" * 9 + "c"), ("a" * 20, ".*" * 10), ("ab" * 10, ".*b.*b.*b.*b.*b.*")]


run(__file__, method="isMatch", gen=gen, edge=[("a", "ab*"), ("aa", "a"), ("ab", ".*c"), ("a", ".*..a*")], big=big)
