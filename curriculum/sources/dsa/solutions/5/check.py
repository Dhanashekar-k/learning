import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))),)


def valid(args, out, ref):
    (s,) = args
    return isinstance(out, str) and out in s and out == out[::-1] and len(out) == len(ref)


def big():
    import random
    r = random.Random(5)
    return [("".join(r.choice("ab") for _ in range(1000)),), ("a" * 1000,), ("ab" * 500,)]


run(__file__, method="longestPalindrome", gen=gen, edge=[("a",), ("ac",), ("aaaa",), ("abacdfgdcaba",)], big=big, validate=valid)
