import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 6)))
    if rng.random() < 0.5:                       # often build a close pair: rename letters, then shuffle
        letters = sorted(set(a))
        perm = letters[:]
        rng.shuffle(perm)
        m = dict(zip(letters, perm))
        b = "".join(rng.sample([m[c] for c in a], len(a)))
        if rng.random() < 0.3:
            b = b[:-1] + rng.choice("abcd")
    else:
        b = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 6)))
    return (a, b)


EDGE = [("a", "a"), ("a", "b"), ("a", "aa"), ("uau", "ssx"), ("aab", "abb"), ("aabbcc", "aaabbc"), ("abc", "abd")]


def big():
    import random
    r = random.Random(59)
    n = 10 ** 5
    w1 = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    m = dict(zip("abcdefghijklmnopqrstuvwxyz", "zyxwvutsrqponmlkjihgfedcba"))
    w2 = "".join(r.sample([m[c] for c in w1], n))
    return [(w1, w2), (w1, w2[:-1] + "a")]


run(__file__, method="closeStrings", gen=gen, edge=EDGE, big=big)
