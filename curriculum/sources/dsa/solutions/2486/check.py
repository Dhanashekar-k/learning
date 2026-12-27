import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 8)))
    t = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
    return (s, t)


EDGE = [("a", "a"), ("a", "b"), ("z", "abcde"), ("aaa", "aaaa"), ("abc", "cab"), ("ba", "ab"), ("abcde", "ace")]


def big():
    import random
    r = random.Random(107)
    n = 10 ** 5
    s = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return [(s, s[::2] + "z" * (n // 2)), ("a" * n, "a" * n), ("a" * n, "b" * n), (s, "".join(sorted(s)))]


run(__file__, method="appendCharacters", gen=gen, edge=EDGE, big=big)
