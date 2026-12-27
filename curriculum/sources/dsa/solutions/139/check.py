import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    words = list({"".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))})
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 10)))
    return (s, words)


def big():
    import random, string
    r = random.Random(139)
    words = list({"".join(r.choice("ab") for _ in range(r.randint(1, 20))) for _ in range(1000)})
    s = "".join(r.choice(words) for _ in range(40))[:300]
    return [("a" * 299 + "b", ["a" * k for k in range(1, 21)]), (s, words),
            ("".join(r.choice(string.ascii_lowercase) for _ in range(300)), list(string.ascii_lowercase))]


run(__file__, method="wordBreak", gen=gen, edge=[("a", ["b"]), ("a", ["a"]), ("cars", ["car", "ca", "rs"])], big=big)
