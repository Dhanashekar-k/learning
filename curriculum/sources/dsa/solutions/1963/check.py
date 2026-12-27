import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    half = rng.randint(1, 4)
    s = list("[" * half + "]" * half)
    rng.shuffle(s)
    return ("".join(s),)


EDGE = [("[]",), ("][",), ("]]][[[",), ("]]]][[[[",), ("[[]]",)]


def big():
    import random
    r = random.Random(1963)
    n = 10 ** 6
    s = list("[" * (n // 2) + "]" * (n // 2))
    r.shuffle(s)
    return [("".join(s),), ("]" * (n // 2) + "[" * (n // 2),)]


run(__file__, method="minSwaps", gen=gen, edge=EDGE, big=big)
