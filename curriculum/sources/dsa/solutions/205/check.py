import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    s = "".join(rng.choice("abc") for _ in range(n))
    if rng.random() < 0.5:
        perm = dict(zip("abc", rng.sample("xyz", 3)))
        t = "".join(perm[c] for c in s)
    else:
        t = "".join(rng.choice("xyz") for _ in range(n))
    return (s, t)


def big():
    import random, string
    r = random.Random(205)
    s = "".join(r.choice(string.ascii_letters) for _ in range(5 * 10 ** 4))
    return [(s, s.swapcase()), (s, s[::-1])]


run(__file__, method="isIsomorphic", gen=gen, edge=[("a", "a"), ("ab", "aa"), ("aa", "ab")], big=big)
