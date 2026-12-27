import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, kmax):
    out = [("MyHashMap", [])]
    for _ in range(calls):
        op = rng.choice(["put", "put", "get", "remove"])
        k = rng.randint(0, kmax)
        out.append((op, [k, rng.randint(0, 10 ** 6)] if op == "put" else [k]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), 6)


def big():
    import random
    r = random.Random(706)
    return [seq(r, 10 ** 4, 10 ** 6), seq(r, 10 ** 4, 50)]


run(__file__, cls="MyHashMap", design=True, gen=gen, big=big)
