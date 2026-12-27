import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    vocab = ["a", "aa", "ab", "b", "ba", "c"]
    words = [rng.choice(vocab) for _ in range(rng.randint(1, 10))]
    return (words, rng.randint(1, len(set(words))))


EDGE = [(["a"], 1), (["b", "a", "c"], 3), (["aa", "a", "aa", "a"], 2), (["z"] * 5 + ["y"] * 5, 1)]


def big():
    import random, string
    r = random.Random(692)
    vocab = ["".join(r.choice(string.ascii_lowercase) for _ in range(r.randint(1, 10))) for _ in range(200)]
    words = [r.choice(vocab) for _ in range(500)]
    return [(words, len(set(words))), (words, 1)]


run(__file__, method="topKFrequent", gen=gen, edge=EDGE, big=big)
