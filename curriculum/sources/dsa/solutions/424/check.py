import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("ABC") for _ in range(rng.randint(1, 10)))
    return (s, rng.randint(0, len(s)))


EDGE = [("A", 0), ("A", 1), ("ABCD", 0), ("ABBB", 0), ("AAAA", 2), ("ABAB", 2), ("BAAAB", 2), ("ABCDE", 5)]


def big():
    import random
    r = random.Random(101)
    n = 10 ** 5
    s = "".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(n))
    return [(s, 0), (s, 1000), ("A" * n, 0), ("AB" * (n // 2), n // 4)]


run(__file__, method="characterReplacement", gen=gen, edge=EDGE, big=big)
