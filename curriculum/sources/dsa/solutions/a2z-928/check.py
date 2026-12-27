import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(1, 12))), rng.randint(0, 4))


def big():
    import random, string
    r = random.Random(340)
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(5 * 10 ** 4)), 10)]


run(__file__, method="lengthOfLongestSubstringKDistinct", gen=gen, edge=[("abc", 0), ("aa", 1)], big=big)
