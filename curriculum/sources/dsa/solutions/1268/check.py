import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    prods = sorted({"".join(rng.choice("abc") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 8))})
    rng.shuffle(prods)
    return (prods, "".join(rng.choice("abc") for _ in range(rng.randint(1, 4))))


EDGE = [(["a", "b"], "c"), (["havana"], "havana"), (["abc", "abd", "abe", "abf"], "ab"), (["a"], "aaaa")]


def big():
    import random, string
    r = random.Random(1268)
    prods = sorted({"".join(r.choice(string.ascii_lowercase[:3]) for _ in range(r.randint(1, 20))) for _ in range(1000)})
    return [(prods, "abcabcabcabcabcabcab" * 50), (prods, prods[500])]


run(__file__, method="suggestedProducts", gen=gen, edge=EDGE, big=big)
