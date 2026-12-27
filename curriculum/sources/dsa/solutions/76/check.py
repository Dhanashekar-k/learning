import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collections import Counter
from harness import *


def covers(w, t):
    have = Counter(w)
    return all(have[c] >= k for c, k in Counter(t).items())


def valid(args, out, ref):
    # several shortest windows can exist on random inputs; any covering substring of the shortest length is right
    s, t = args
    if ref == "":
        return out == ""
    return len(out) == len(ref) and out in s and covers(out, t)


def gen(rng):
    s = "".join(rng.choice("abAB") for _ in range(rng.randint(1, 10)))
    t = "".join(rng.choice("abA") for _ in range(rng.randint(1, 4)))
    return (s, t)


EDGE = [("a", "a"), ("a", "aa"), ("a", "b"), ("ab", "b"), ("bba", "ab"), ("aA", "Aa"), ("abc", "abcd"), ("cabwefgewcwaefgcf", "cae")]


def big():
    import random
    r = random.Random(173)
    m = 10 ** 5
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    s = "".join(r.choice(letters) for _ in range(m))
    return [(s, "abcXYZ"), (s, s[1000:1100]), ("a" * m, "a" * (m // 2)), ("ab" * (m // 2), "b" * 10 + "a")]


run(__file__, method="minWindow", gen=gen, edge=EDGE, big=big, validate=valid)
