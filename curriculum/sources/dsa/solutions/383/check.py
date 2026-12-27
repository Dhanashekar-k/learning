import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    note = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
    mag = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 8)))
    if rng.random() < 0.3:
        mag = "".join(rng.sample(note + mag, len(note + mag)))       # often buildable
    return (note, mag)


EDGE = [("a", "a"), ("a", "b"), ("aa", "a"), ("aa", "aa"), ("ab", "ba"), ("z", "abcdefghijklmnopqrstuvwxy"), ("abc", "aabbcc")]


def big():
    import random
    r = random.Random(23)
    n = 10 ** 5
    mag = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return [(mag[: n // 2], mag), (mag[:-1] + "a" * 1, "".join(sorted(mag))), ("z" * n, "z" * (n - 1) + "y")]


run(__file__, method="canConstruct", gen=gen, edge=EDGE, big=big)
