import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 7)))
    mode = rng.random()
    if mode < 0.4:
        t = "".join(rng.sample(s, len(s)))                          # a real anagram
    elif mode < 0.7:
        t = list(s); t[rng.randrange(len(t))] = rng.choice("abcd"); t = "".join(t)
    else:
        t = "".join(rng.choice("abc") for _ in range(rng.randint(1, 7)))
    return (s, t)


EDGE = [("a", "a"), ("a", "b"), ("a", "ab"), ("ab", "a"), ("aab", "abb"), ("abc", "cba"), ("z" * 5, "z" * 5)]


def big():
    import random
    r = random.Random(19)
    n = 5 * 10 ** 4
    s = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    t = "".join(r.sample(s, n))
    return [(s, t), (s, t[:-1] + ("a" if t[-1] != "a" else "b"))]


run(__file__, method="isAnagram", gen=gen, edge=EDGE, big=big)
