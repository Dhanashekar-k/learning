import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    return len(out) == len(ref) and all(w in out for w in args[0])


def gen(rng):
    pool = ["".join(rng.choice("abc") for _ in range(rng.randint(2, 4))) for _ in range(8)]
    words = []
    for w in pool:
        if w not in words and not any(w in x or x in w for x in words):
            words.append(w)
    return (words[:rng.randint(1, 5)],)


def big():
    import random
    r = random.Random(943)
    words = []
    while len(words) < 12:
        w = "".join(r.choice("ab") for _ in range(r.randint(8, 20)))
        if not any(w in x or x in w for x in words):
            words.append(w)
    return [(words,)]


run(__file__, method="shortestSuperstring", gen=gen, edge=[(["a"],), (["ab", "ba"],)], big=big, validate=valid, limit=4.0)
