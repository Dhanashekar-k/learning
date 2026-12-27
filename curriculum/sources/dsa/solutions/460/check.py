import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, cap, calls, kmax):
    out = [("LFUCache", [cap])]
    for _ in range(calls):
        k = rng.randint(1, kmax)
        out.append(("put", [k, rng.randint(1, 100)]) if rng.random() < 0.5 else ("get", [k]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 3), rng.randint(1, 16), 5)


def big():
    import random
    r = random.Random(460)
    return [seq(r, 10 ** 4, 2 * 10 ** 5, 3 * 10 ** 4), seq(r, 1, 2 * 10 ** 5, 10)]


run(__file__, cls="LFUCache", design=True, gen=gen, big=big, limit=3.0)
