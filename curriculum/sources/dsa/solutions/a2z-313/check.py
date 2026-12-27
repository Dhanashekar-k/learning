import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def subseq(a, b):
    it = iter(b)
    return all(ch in it for ch in a)


def valid(args, out, ref):
    a, b = args
    return len(out) == len(ref) and subseq(a, out) and subseq(b, out)


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(1, 6))), "".join(rng.choice("abc") for _ in range(rng.randint(1, 6))))


def big():
    import random
    r = random.Random(1092)
    return [("".join(r.choice("abcd") for _ in range(1000)), "".join(r.choice("abcd") for _ in range(1000)))]


run(__file__, method="shortestCommonSupersequence", gen=gen, edge=[("a", "b"), ("aa", "aa")], big=big, validate=valid, limit=3.0)
