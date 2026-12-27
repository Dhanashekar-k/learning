import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def log(rng):
    ident = "".join(rng.choice("ab1") for _ in range(rng.randint(1, 3)))
    words = rng.randint(1, 3)
    if rng.random() < 0.5:
        body = " ".join("".join(rng.choice("ab") for _ in range(rng.randint(1, 2))) for _ in range(words))
    else:
        body = " ".join("".join(rng.choice("12") for _ in range(rng.randint(1, 2))) for _ in range(words))
    return f"{ident} {body}"


def gen(rng):
    return ([log(rng) for _ in range(rng.randint(1, 8))],)


EDGE = [(["a1 9 2 3"],), (["b1 abc", "a1 abc"],), (["d2 5 5", "d1 3 3", "d3 1"],), (["x1 a b", "x2 a"],),
        (["a 1", "b c"],), (["g1 act car", "g1 act car"],)]


def big():
    import random
    r = random.Random(419)
    return [([log(r) + " " + "x" * 80 if i % 2 else log(r) for i in range(100)],)]


run(__file__, method="reorderLogFiles", gen=gen, edge=EDGE, big=big)
