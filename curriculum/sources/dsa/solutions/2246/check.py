import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, n, letters, path=False):
    parent = [-1] + [(v - 1 if path else rng.randrange(v)) for v in range(1, n)]
    return (parent, "".join(rng.choice(letters) for _ in range(n)))


def gen(rng):
    return make(rng, rng.randint(1, 10), "abc")


def big():
    import random, string
    r = random.Random(2246)
    n = 10 ** 5
    return [make(r, n, string.ascii_lowercase), make(r, n, "ab", path=True), ([-1] + list(range(n - 1)), "ab" * (n // 2))]


run(__file__, method="longestPath", gen=gen, edge=[([-1], "z"), ([-1, 0], "aa"), ([-1, 0, 0, 0], "aabc")], big=big)
