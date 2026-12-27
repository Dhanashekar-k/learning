import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("abeiy") for _ in range(rng.randint(1, 10)))
    return (s, rng.randint(1, len(s)))


EDGE = [("a", 1), ("b", 1), ("rhythms", 4), ("aeiou", 5), ("bbbba", 1), ("abbbb", 5)]


def big():
    import random
    r = random.Random(263)
    n = 10 ** 5
    s = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return [(s, 1000), ("b" * n, 50), ("b" * (n - 5) + "aeiou", 5), (s, n)]


run(__file__, method="maxVowels", gen=gen, edge=EDGE, big=big)
