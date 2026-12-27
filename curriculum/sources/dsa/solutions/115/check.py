import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 12)))
    t = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    return (s, t)


def big():
    import random, string
    r = random.Random(115)
    s = "".join(r.choice(string.ascii_lowercase) for _ in range(1000))
    t = "".join(r.choice(string.ascii_lowercase) for _ in range(1000))
    return [(s, t), (s, s[::3])]


run(__file__, method="numDistinct", gen=gen, edge=[("a", "b"), ("abc", "abcd"), ("aaa", "aa")], big=big, limit=2.0)
