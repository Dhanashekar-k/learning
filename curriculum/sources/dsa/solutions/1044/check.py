import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    s = args[0]
    return len(out) == len(ref) and (out == "" or s.find(out) != s.rfind(out))


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(2, 12))),)


def big():
    import random
    r = random.Random(1044)
    return [("".join(r.choice("ab") for _ in range(3 * 10 ** 4)),), ("a" * (3 * 10 ** 4),), ("".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(3 * 10 ** 4)),)]


run(__file__, method="longestDupSubstring", gen=gen, edge=[("abcd",), ("aa",)], big=big, validate=valid, limit=4.0)
