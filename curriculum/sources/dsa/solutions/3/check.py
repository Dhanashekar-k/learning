import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc d!") for _ in range(rng.randint(0, 9))),)


EDGE = [("",), (" ",), ("bbbbb",), ("abba",), ("dvdf",), ("tmmzuxt",), ("au",), ("abcdefg",)]


def big():
    import random, string
    r = random.Random(89)
    n = 5 * 10 ** 4
    chars = string.printable[:95]
    return [("".join(r.choice(chars) for _ in range(n)),), ("a" * n,), ((chars * (n // 95 + 1))[:n],)]


run(__file__, method="lengthOfLongestSubstring", gen=gen, edge=EDGE, big=big)
