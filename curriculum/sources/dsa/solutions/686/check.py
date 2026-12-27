import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    if rng.random() < 0.6:
        rep = a * 6
        i = rng.randrange(len(a))
        b = rep[i:i + rng.randint(1, 10)]
    else:
        b = "".join(rng.choice("abc") for _ in range(rng.randint(1, 8)))
    return (a, b)


def big():
    import random
    r = random.Random(686)
    a = "".join(r.choice("ab") for _ in range(10 ** 4))
    return [(a, (a * 3)[5000:15000]), ("a" * 9999 + "b", "a" * 10 ** 4), ("ab", "ab" * 5000 + "a")]


run(__file__, method="repeatedStringMatch", gen=gen, edge=[("a", "a"), ("aa", "a"), ("abc", "cabcabca"), ("abc", "d")], big=big)
