import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (["".join(rng.choice("ab") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 8))],)


def big():
    import random
    r = random.Random(1023)
    base = "".join(r.choice("abc") for _ in range(440))
    words = [base[:i] for i in range(1, 441)] + ["".join(r.choice("abc") for _ in range(r.randint(1, 10))) for _ in range(5000)]
    return [(words,)]


run(__file__, method="longestValidWord", gen=gen, edge=[(["abc", "bc"],), (["b", "a"],)], big=big)
